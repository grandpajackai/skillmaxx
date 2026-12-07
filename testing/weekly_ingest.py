#!/usr/bin/env python3
"""Weekly registry auto-ingest (gap 5). Stdlib only, Python 3.9+. Called by testing/weekly.py as the last weekly stage,
right after the catalog refresh / meta / tools-respond stages. Never scheduled by itself, no new LaunchAgent.

What it does:
  1. Reads the public official MCP Registry (https://registry.modelcontextprotocol.io/v0/servers, latest version of each
     server, read-only, no key), following every page.
  2. Keeps servers that the nightly install test can actually run with no credentials:
       - status active;
       - a local stdio package on npm (run with npx) or PyPI (run with uvx);
       - no required or secret environment variable, no required argument without a fixed value, no {template} variables;
       - the package still exists on npm / PyPI.
     Hosted remote-only servers (streamable HTTP / SSE) are counted but not ingested: most need an account or key, and
     there is no public popularity signal for them.
  3. Dedupes against the catalog (data/skills.json): same npm / PyPI package in an install command, same GitHub repo
     (source_url / listings), same registry server name, or same slug. Also dedupes within the registry (one entry per
     package) and drops packages on data/npm_excluded.json.
  4. Ranks what is left by popularity = GitHub stars of the server's repository (GitHub GraphQL API, 100 repos per query,
     the machine's gh login). The npm downloads API rate-limits (HTTP 429) long before all scoped packages can be looked
     up, so it is not used. Candidates whose repository is missing, deleted or has 0 stars are not added. At most one
     candidate per GitHub repository. Adds the top N (default 25, SKILLMAXX_INGEST_LIMIT) to data/skills.json as untested candidates: type
     npm-mcp-package / mcp-server, every agent's compatibility "unknown", so the site shows "Not yet tested" until the next
     nightly install test (testing/run_tests.py tests every catalog item) has a result.
  5. Writes growth/catalog/ingest-DATE.md (added, next in line, skipped counts).

Safety: if the registry crawl fails or returns fewer than MIN_REGISTRY servers, it raises IngestError and writes nothing.
--dry-run computes everything and writes nothing.
"""
import concurrent.futures as cf, gzip, json, os, re, shlex, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

REGISTRY = "https://registry.modelcontextprotocol.io/v0/servers?limit=100&version=latest"
UA = {"User-Agent": "SkillMaxx-weekly-ingest/1.0 (+https://skillmaxx.gilventures.ai)", "Accept-Encoding": "gzip"}
DEFAULT_LIMIT = 25
MIN_REGISTRY = 1000
AGENTS = ("claude_code", "codex", "grok_build", "cursor", "pi")
TEMPLATE = re.compile(r"\{[^}]*\}")
LEAK = re.compile(r"\{#|#\}|\{%|%\}|\{\{|\}\}")


class IngestError(Exception):
    pass


# ---- http -----------------------------------------------------------------------------------------------------------
def http_json(url, timeout=40, retries=2):
    last = None
    for i in range(retries + 1):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip": b = gzip.decompress(b)
                return json.loads(b.decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            last = e
        except Exception as e:
            last = e
        time.sleep(1.5 * (i + 1))
    raise last


def fetch_registry(fetch=http_json, max_pages=3000, deadline=None):
    out, cur, pages = [], None, 0
    while pages < max_pages:
        if deadline and time.time() > deadline: raise IngestError("registry crawl ran out of time")
        url = REGISTRY + ("&cursor=" + urllib.parse.quote(cur, safe="") if cur else "")
        try:
            d = fetch(url)
        except Exception as e:
            raise IngestError(f"registry page {pages + 1} failed: {type(e).__name__}: {e}")
        srv = d.get("servers") if isinstance(d, dict) else None
        if not isinstance(srv, list): raise IngestError("registry page has no servers list")
        out += srv; pages += 1
        cur = (d.get("metadata") or {}).get("nextCursor")
        if not cur: break
    if len(out) < MIN_REGISTRY:
        raise IngestError(f"registry returned only {len(out)} servers (floor {MIN_REGISTRY}), not trusting it")
    return out, pages


def github_stars(repos, runner=None, batch=100, workers=4):
    """{owner/repo (lowercase): stars or None} from the GitHub GraphQL API, 100 repos per query, using the machine's gh login.
    Returns (stars, error). error is set when gh is missing / not logged in or every query failed."""
    repos = sorted({r.lower() for r in repos if r and "/" in r})
    if not repos: return {}, None
    if runner is None:
        if shutil.which("gh") is None: return {}, "gh not installed"
        def runner(q):
            p = subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, text=True, timeout=90)
            try: return json.loads(p.stdout)
            except Exception: raise RuntimeError(("gh api graphql failed: " + (p.stderr or "")[-200:]).strip())
    batches = [repos[i:i + batch] for i in range(0, len(repos), batch)]
    def one(b):
        parts = []
        for i, r in enumerate(b):
            o, n = r.split("/", 1)
            parts.append(f"r{i}: repository(owner: {json.dumps(o)}, name: {json.dumps(n)}) {{ stargazerCount }}")
        try:
            d = runner("query {" + " ".join(parts) + "}")
        except Exception as e:
            return b, None, str(e)[:200]
        data = d.get("data") if isinstance(d, dict) else None
        if not isinstance(data, dict): return b, None, "no data"
        return b, {r: ((data.get(f"r{i}") or {}).get("stargazerCount")) for i, r in enumerate(b)}, None
    stars, errors = {}, []
    with cf.ThreadPoolExecutor(workers) as ex:
        for b, res, err in ex.map(one, batches):
            if res is None: errors.append(err); continue
            stars.update(res)
    if errors and not stars: return {}, errors[0]
    return stars, None


def package_exists(kind, name, fetch=http_json):
    url = ("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@")) if kind == "npm" else ("https://pypi.org/pypi/" + urllib.parse.quote(name, safe="") + "/json")
    try:
        fetch(url); return True
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None
    except Exception:
        return None


# ---- registry -> candidates ------------------------------------------------------------------------------------------
def official(e):
    return (e.get("_meta") or {}).get("io.modelcontextprotocol.registry/official") or {}


NPX_BOOL_FLAGS = {"-y", "--yes", "-q", "--quiet", "--ignore-scripts", "--no-audit", "--no-fund", "--prefer-offline"}
UVX_OPTIONS = {"--from", "--with", "--python", "--with-requirements", "--with-editable", "-w", "--isolated", "--no-cache",
               "--refresh", "--offline", "--index", "--default-index", "--extra", "--no-sources", "--prerelease"}
UVX_VALUE_FLAGS = {"--from", "--with", "--python", "--with-requirements", "--with-editable", "-w", "--index", "--default-index", "--extra"}


def arg_items(args):
    """[(kind, flag_or_value, value_or_None)] from registry argument objects, or None if an argument needs user input."""
    out = []
    for a in args or []:
        if a.get("variables"): return None
        v = a.get("value", a.get("default"))
        if v is not None and TEMPLATE.search(str(v)): return None
        if a.get("type") == "named":
            n = a.get("name")
            if not n: return None
            if v is None:
                if a.get("isRequired"): return None
                continue  # optional flag without a value: leave it out
            n = str(n)
            out.append(("named", n if n.startswith("-") else "--" + n, str(v)))
        else:
            if v is None:
                if a.get("isRequired"): return None
                continue
            out.append(("positional", str(v), None))
    return out


def start_command(p):
    """Argv that starts the stdio server from a registry package object, or (None, reason).

    npx: options (-y, -p PKG, --package=PKG) come before the package / command; positional runtime arguments that are not
    npx options are the command npx runs, placed after the package (e.g. `npx -y firebase-tools mcp`).
    uvx: runtime options (e.g. --from PKG) come before the package; positionals after it."""
    rt = p.get("registryType")
    hint = (p.get("runtimeHint") or "").strip()
    if rt == "npm":
        if hint not in ("", "npx"): return None, "runtime hint " + hint[:20]
    elif rt == "pypi":
        if hint not in ("", "uvx"): return None, "runtime hint " + hint[:20]
    else:
        return None, "package type " + str(rt)
    for ev in p.get("environmentVariables") or []:
        if ev.get("isRequired") or ev.get("isSecret"): return None, "needs an environment variable / key"
    rargs = arg_items(p.get("runtimeArguments"))
    pargs = arg_items(p.get("packageArguments"))
    if rargs is None or pargs is None: return None, "needs an argument value"
    ident = p.get("identifier") or ""
    if not ident or TEMPLATE.search(ident): return None, "no package identifier"
    tail = []
    for kind, a, v in pargs:
        tail += [a] if v is None else [a, v]
    if rt == "npm":
        opts, positionals, use_package_flag, i = [], [], False, 0
        while i < len(rargs):
            kind, a, v = rargs[i]
            if kind == "named":
                opts += [a] if v is None else [f"{a}={v}"]
                if a in ("-p", "--package"): use_package_flag = True
                i += 1; continue
            if a in NPX_BOOL_FLAGS:
                opts.append(a); i += 1; continue
            if a in ("-p", "--package"):
                if i + 1 >= len(rargs) or rargs[i + 1][0] != "positional": return None, "dangling -p"
                opts += [a, rargs[i + 1][1]]; use_package_flag = True; i += 2; continue
            if a.startswith("-"):
                opts.append(a); i += 1; continue  # other npx option with inline value, e.g. --package=x
            positionals.append(a); i += 1
        if "-y" not in opts and "--yes" not in opts: opts.insert(0, "-y")
        if use_package_flag:
            argv = ["npx"] + opts + positionals + tail
            if not positionals: return None, "no command after -p"
        elif positionals:
            argv = ["npx"] + opts + [ident] + [x for x in positionals if x != ident] + tail
        else:
            argv = ["npx"] + opts + [ident] + tail
    else:
        # uvx [uvx options] PACKAGE [arguments for the server]. Registry runtime arguments mix uvx options (--from,
        # --with, --python) with server arguments; only the known uvx options go before the package.
        before, after, i = [], [], 0
        while i < len(rargs):
            kind, a, v = rargs[i]
            flag = a.split("=", 1)[0]
            if flag in UVX_OPTIONS:
                if v is not None and kind == "named" and "=" not in a:
                    before += [a, v]
                elif v is None and flag in UVX_VALUE_FLAGS and "=" not in a and i + 1 < len(rargs) and rargs[i + 1][0] == "positional":
                    before += [a, rargs[i + 1][1]]; i += 1
                else:
                    before.append(a if v is None or "=" in a else f"{a}={v}")
            elif a == ident and kind == "positional":
                pass  # the package repeated as a command name
            else:
                after += [a] if v is None else [a, v]
            i += 1
        has_from = any(t == "--from" or t.startswith("--from=") for t in before)
        argv = ["uvx"] + before + ([] if has_from and after else [ident]) + after + tail
    if any(TEMPLATE.search(t) or t is None for t in argv): return None, "template variable"
    if any(("$" in t) or ("`" in t) for t in argv): return None, "shell expansion in command"
    return argv, None


def gh_repo(u):
    m = re.search(r"github\.com[:/]+([^/\s]+)/([^/\s#?]+)", u or "")
    if not m: return None
    return (m.group(1) + "/" + re.sub(r"\.git$", "", m.group(2))).lower()


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def slugify(s):
    s = s.lower().lstrip("@")
    s = re.sub(r"[^a-z0-9._-]+", "-", s).strip("-._")
    s = re.sub(r"-{2,}", "-", s)
    return s or "mcp-server"


PKG_RE = re.compile(r"(?:^|\s)(?:npx|uvx)\s+(.*)$")


def catalog_packages(it):
    """npm / PyPI package names that appear in an item's install commands."""
    out = set()
    for v in (it.get("install") or {}).values():
        if not v: continue
        c = v.split(" -- ", 1)[1] if " -- " in v else v
        m = PKG_RE.search(c)
        if not m: continue
        try: toks = shlex.split(m.group(1))
        except ValueError: continue
        i = 0; frm = None
        while i < len(toks):
            t = toks[i]
            if t in ("-y", "--yes", "-q", "--quiet"): i += 1; continue
            if t == "--from" and i + 1 < len(toks): frm = toks[i + 1]; i += 2; continue
            if t in ("-p", "--package") and i + 1 < len(toks): out.add(toks[i + 1].lower()); i += 2; continue
            if t.startswith("-"): i += 1; continue
            out.add(t.lower()); break
        if frm: out.add(frm.lower()); out.add(re.sub(r"\[.*\]$", "", frm.lower()))
    return out


def catalog_index(items):
    idx = {"pkgs": set(), "repos": set(), "registry": set(), "slugs": set()}
    for it in items:
        idx["slugs"].add(it["slug"]); idx["slugs"].add(norm(it["slug"]))
        idx["pkgs"] |= catalog_packages(it)
        for u in [it.get("source_url") or ""] + list(it.get("listings") or []):
            r = gh_repo(u)
            if r: idx["repos"].add(r)
        for k in ("registry_name",):
            if it.get(k): idx["registry"].add(it[k].lower())
        m = re.search(r"official MCP registry \(([^)]+)\)", it.get("notes") or "")
        if m: idx["registry"].add(m.group(1).lower())
    return idx


def registry_candidates(entries):
    """Returns (candidates, stats). One candidate per (package type, package)."""
    stats = {"registry_servers": len(entries), "active": 0, "remote_only": 0, "not_installable": 0}
    reasons = {}
    by_pkg = {}
    for e in entries:
        st = official(e).get("status")
        if st and st != "active": continue
        if official(e).get("isLatest") is False: continue
        stats["active"] += 1
        s = e.get("server") or {}
        local = [p for p in s.get("packages") or [] if p.get("registryType") in ("npm", "pypi") and (p.get("transport") or {}).get("type") == "stdio"]
        if not local:
            if s.get("remotes"): stats["remote_only"] += 1
            continue
        best = None
        for p in local:
            argv, why = start_command(p)
            if argv: best = (p, argv); break
            reasons[why] = reasons.get(why, 0) + 1
        if not best:
            stats["not_installable"] += 1; continue
        p, argv = best
        k = (p["registryType"], p["identifier"].lower())
        if k in by_pkg: continue
        repo = gh_repo((s.get("repository") or {}).get("url"))
        by_pkg[k] = {"registry_name": s.get("name") or "", "kind": p["registryType"], "package": p["identifier"], "argv": argv,
                     "title": s.get("title") or "", "description": s.get("description") or "", "repo": repo,
                     "version": p.get("version") or s.get("version")}
    stats["installable_packages"] = len(by_pkg)
    stats["skip_reasons"] = reasons
    return list(by_pkg.values()), stats


def dedupe(cands, idx, excluded):
    keep, dup = [], {"package": 0, "repo": 0, "registry_name": 0, "slug": 0, "excluded": 0}
    for c in cands:
        pkg = c["package"].lower()
        if pkg in excluded or re.sub(r"\[.*\]$", "", pkg) in excluded: dup["excluded"] += 1; continue
        if pkg in idx["pkgs"] or re.sub(r"\[.*\]$", "", pkg) in idx["pkgs"]: dup["package"] += 1; continue
        if c["registry_name"].lower() in idx["registry"]: dup["registry_name"] += 1; continue
        if c["repo"] and c["repo"] in idx["repos"]: dup["repo"] += 1; continue
        sl = slugify(c["package"])
        if sl in idx["slugs"] or norm(sl) in idx["slugs"]: dup["slug"] += 1; continue
        c["slug"] = sl
        keep.append(c)
    return keep, dup


# ---- catalog items ---------------------------------------------------------------------------------------------------
def mcp_name(slug):
    n = re.sub(r"[^a-z0-9]", "", slug.lower())[-20:] or "srv"
    return ("s" + n)[:20] if n[0].isdigit() else n


def clean_text(t, n=300):
    t = re.sub(r"\s+", " ", t or "").strip()
    t = LEAK.sub("", t)
    return t[:n]


def make_item(c, today, stars):
    slug = c["slug"]; name = mcp_name(slug)
    argv = c["argv"]; cmd = " ".join(shlex.quote(a) for a in argv)
    cursor = "~/.cursor/mcp.json: " + json.dumps({"mcpServers": {name: {"command": argv[0], "args": argv[1:]}}}, separators=(",", ":"))
    pkg_url = ("https://www.npmjs.com/package/" + c["package"]) if c["kind"] == "npm" else ("https://pypi.org/project/" + c["package"] + "/")
    repo_url = ("https://github.com/" + c["repo"]) if c["repo"] else None
    listings = [u for u in (repo_url, pkg_url) if u]
    title = clean_text(c["title"], 80)
    return {
        "slug": slug,
        "name": title or c["package"],
        "description": clean_text(c["description"]),
        "source_url": repo_url or pkg_url,
        "category": "mcp servers",
        "type": "npm-mcp-package" if c["kind"] == "npm" else "mcp-server",
        "install": {
            "claude_code": f"claude mcp add {name} -- {cmd}",
            "codex": f"codex mcp add {name} -- {cmd}",
            "grok_build": f"grok mcp add {name} -- {cmd}",
            "cursor": cursor,
            "pi": f"pi mcp add {name} -- {cmd}",
        },
        "compatibility": {a: "unknown" for a in AGENTS},
        "compat_sources": {a: None for a in AGENTS},
        "listings": listings,
        "listing_url": repo_url or pkg_url,
        "notes": (f"Untested candidate, auto-ingested on {today} from the official MCP registry ({c['registry_name']}). "
                  f"Popularity: {stars:,} GitHub stars on {c['repo']}. The install command is built from the registry's "
                  f"package entry (keyless stdio). Not tested yet: the next nightly install test picks it up."),
    }


# ---- main flow -------------------------------------------------------------------------------------------------------
def ingest(root, today, limit=None, dry_run=False, fetch=http_json, stars_fn=None, exists=None, budget_s=720):
    limit = int(limit or os.environ.get("SKILLMAXX_INGEST_LIMIT", DEFAULT_LIMIT))
    t0 = time.time()
    entries, pages = fetch_registry(fetch, deadline=t0 + budget_s * 0.6)
    cands, stats = registry_candidates(entries)
    sp = os.path.join(root, "data", "skills.json")
    data = json.load(open(sp, encoding="utf-8"))
    idx = catalog_index(data["items"])
    try:
        excluded = {k.lower() for k in json.load(open(os.path.join(root, "data", "npm_excluded.json"))) if not k.startswith("_")}
    except Exception:
        excluded = set()
    keep, dup = dedupe(cands, idx, excluded)
    stats.update({"already_in_catalog": dup, "new_candidates": len(keep), "registry_pages": pages})
    stars_fn = stars_fn or github_stars
    stars, err = stars_fn({c["repo"] for c in keep if c["repo"]})
    if err: raise IngestError(f"GitHub stars lookup failed ({err}); no popularity ranking, nothing added")
    for c in keep:
        c["stars"] = stars.get(c["repo"]) if c["repo"] else None
    ranked = sorted([c for c in keep if (c["stars"] or 0) > 0], key=lambda c: (-c["stars"], c["package"].lower()))
    exists = exists or (lambda kind, name: package_exists(kind, name, fetch))
    chosen, gone, unknown, repos_used = [], [], 0, set()
    checked = 0
    for c in ranked:
        if len(chosen) >= limit or checked >= max(limit * 4, limit + 20): break
        if c["repo"] in repos_used: continue
        checked += 1
        ok = exists(c["kind"], c["package"])
        if ok is False: gone.append(c["package"]); continue
        if ok is None: unknown += 1
        repos_used.add(c["repo"])
        chosen.append(c)
    items = [make_item(c, today, c["stars"] or 0) for c in chosen]
    taken = set(idx["slugs"])
    for it in items:
        base = it["slug"]; n = 2
        while it["slug"] in taken or norm(it["slug"]) in taken:
            it["slug"] = f"{base}-{n}"; n += 1
        taken.add(it["slug"])
    stats.update({"limit": limit, "added": len(items), "package_gone": gone, "existence_unknown": unknown,
                  "with_stars": len(ranked),
                  "no_stars_or_no_repo": len(keep) - len(ranked),
                  "seconds": int(time.time() - t0)})
    chosen_ids = {id(c) for c in chosen}
    nxt = [c for c in ranked if id(c) not in chosen_ids][:15]
    if not dry_run and items:
        data["items"].extend(items)
        with open(sp, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, indent=2, ensure_ascii=False))
    report = report_md(stats, chosen, nxt, today, dry_run)
    if not dry_run:
        os.makedirs(os.path.join(root, "growth", "catalog"), exist_ok=True)
        open(os.path.join(root, "growth", "catalog", f"ingest-{today}.md"), "w", encoding="utf-8").write(report)
    return stats, chosen, report


def report_md(S, chosen, nxt, today, dry_run):
    d = S["already_in_catalog"]
    L = [f"# Registry auto-ingest {today}" + (" (dry run, nothing written)" if dry_run else ""), "",
         "Written by `testing/weekly_ingest.py` (gap 5, last stage of the weekly job `testing/weekly.py` inside the Mac nightly).", "",
         f"- Official MCP Registry: {S['registry_servers']} latest-version records in {S['registry_pages']} pages, {S['active']} active.",
         f"- Keyless local stdio packages (npm with npx, PyPI with uvx): {S['installable_packages']}. Hosted remote-only servers not ingested: {S['remote_only']}.",
         f"- Already in the catalog (skipped): package {d['package']}, GitHub repo {d['repo']}, registry name {d['registry_name']}, slug {d['slug']}; on the npm excluded list {d['excluded']}.",
         f"- New candidates: {S['new_candidates']}. Added this run: {S['added']} (limit {S['limit']} per weekly run, ranked by GitHub stars; at most one per repository).",
         ""]
    L += ["## Added as untested candidates" if not dry_run else "## Would be added as untested candidates", ""]
    for c in chosen:
        L.append(f"- `{c['slug']}`: {c['kind']} `{c['package']}`, {(c['stars'] or 0):,} GitHub stars, registry `{c['registry_name']}`")
    if not chosen: L.append("- none")
    L += ["", "## Next in line (popularity order)", ""]
    for c in nxt:
        L.append(f"- {c['kind']} `{c['package']}`, {(c['stars'] or 0):,} GitHub stars")
    if S.get("package_gone"):
        L += ["", "Skipped, package no longer on npm / PyPI: " + ", ".join(f"`{p}`" for p in S["package_gone"])]
    return "\n".join(L) + "\n"


def main(argv):
    import argparse, datetime
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", default=datetime.date.today().isoformat())
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--dry-run", action="store_true", help="compute and print; write nothing")
    a = ap.parse_args(argv)
    try:
        S, chosen, report = ingest(a.root, a.today, a.limit, a.dry_run)
    except IngestError as e:
        print("ingest: FAILED:", e); return 1
    print(report)
    print(json.dumps({k: v for k, v in S.items()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
