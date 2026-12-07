#!/usr/bin/env python3
"""Weekly catalog refresh (gap 3). Stdlib only, Python 3.9+. Called by testing/weekly.py, never by itself on a schedule.

Re-pulls, for the add-ons already listed in data/skills.json:
  - the three official marketplace manifests (mp.json Claude Code, grok_mp.json Grok Build, codex_mp.json Codex);
  - description (only when it still equals the old manifest text, so hand edits are kept) and version;
  - the install commands that are derived from a marketplace listing (the formula build_data.py uses);
  - the latest version of npm / PyPI packages behind npx / uvx MCP servers (registry.npmjs.org, pypi.org).
Stars, last-updated, READMEs and logos come from fetch_meta.py (run by testing/weekly.py).
It never adds or removes a catalog item: marketplace additions, upstream removals/renames and deprecated
npm packages are written to growth/catalog/refresh-DATE.md for a human to decide.
It sets "generated" (shown on the site as "Data checked against official docs on ...") to today only when all
three manifests were fetched and passed sanity checks. Any failure raises RefreshError and writes nothing.
"""
import json, os, re, shlex, sys, urllib.parse, urllib.request, concurrent.futures as cf

CC_URL = "https://raw.githubusercontent.com/anthropics/claude-plugins-official/main/.claude-plugin/marketplace.json"
CX_URL = "https://raw.githubusercontent.com/openai/plugins/main/.agents/plugins/marketplace.json"
GK_URL = "https://raw.githubusercontent.com/xai-org/plugin-marketplace/main/.grok-plugin/marketplace.json"
CC_MP = "https://github.com/anthropics/claude-plugins-official"
CX_MP = "https://github.com/openai/plugins"
GK_MP = "https://github.com/xai-org/plugin-marketplace"
MANIFESTS = (("mp.json", CC_URL), ("grok_mp.json", GK_URL), ("codex_mp.json", CX_URL))
UA = {"User-Agent": "SkillMaxx-weekly-refresh/1.0 (+https://skillmaxx.gilventures.ai)"}


class RefreshError(Exception):
    pass


def http_json(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(8_000_000).decode("utf-8", "replace"))


def key(s):  # same normalisation as build_data.py
    return re.sub(r"[^a-z0-9]", "", s.lower().replace("-official", ""))


def dump(path, obj, indent=2, nl="\n"):
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=indent, ensure_ascii=False) + nl)


def load_manifests(root, fetch=http_json):
    """Fetch the three manifests; sanity-check each against the copy in the repo. Returns {file: (old, new)}."""
    out = {}
    for fn, url in MANIFESTS:
        old = json.load(open(os.path.join(root, fn)))
        try:
            new = fetch(url)
        except Exception as e:
            raise RefreshError(f"could not fetch {fn} from {url}: {type(e).__name__}: {e}")
        pl = new.get("plugins") if isinstance(new, dict) else None
        if not isinstance(pl, list) or not all(isinstance(p, dict) and p.get("name") for p in pl):
            raise RefreshError(f"{fn}: manifest has no plugins list")
        if len(pl) < max(1, int(0.7 * len(old["plugins"]))):
            raise RefreshError(f"{fn}: {len(pl)} plugins vs {len(old['plugins'])} in the repo copy (more than 30% fewer), not trusting it")
        if len({p["name"] for p in pl}) != len(pl):
            raise RefreshError(f"{fn}: duplicate plugin names")
        out[fn] = (old, new)
    return out


def pkg_of(cmd):
    """('npm'|'pypi', name) for an MCP start command that runs `npx -y <pkg>` or `uvx <pkg>`, else None."""
    if not cmd:
        return None
    try:
        parts = shlex.split(cmd)
    except ValueError:
        return None
    if not parts:
        return None
    if parts[0] == "npx":
        i = 1
        while i < len(parts) and parts[i].startswith("-"):
            if parts[i] in ("-p", "--package") and i + 1 < len(parts):
                return ("npm", re.sub(r"(?<=.)@[^@/]*$", "", parts[i + 1]))
            i += 1
        if i < len(parts) and re.match(r"^(@[a-z0-9][\w.-]*/)?[a-z0-9][\w.-]*(@[\w.^~<>=*-]+)?$", parts[i], re.I):
            return ("npm", re.sub(r"(?<=.)@[^@/]*$", "", parts[i]))
    if parts[0] == "uvx":
        rest = [p for p in parts[1:] if not p.startswith("-")]
        if "--from" in parts:
            return None
        if rest and re.match(r"^[A-Za-z0-9][\w.-]*$", rest[0]):
            return ("pypi", rest[0])
    return None


def latest_version(kind, name, fetch=http_json):
    """(version, deprecated_message|None) or (None, None)."""
    try:
        if kind == "npm":
            d = fetch("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@") + "/latest", 15)
            return d.get("version"), d.get("deprecated") or None
        d = fetch("https://pypi.org/pypi/" + urllib.parse.quote(name) + "/json", 15)
        return (d.get("info") or {}).get("version"), None
    except Exception:
        return None, None


def refresh(root, today, fetch=http_json, fetch_pkg=None, workers=8):
    """Apply the refresh to files under root. Returns a summary dict. Raises RefreshError before writing anything."""
    fetch_pkg = fetch_pkg or (lambda kind, name: latest_version(kind, name, fetch))
    mf = load_manifests(root, fetch)
    sp = os.path.join(root, "data", "skills.json")
    data = json.load(open(sp, encoding="utf-8"))
    items = data["items"]
    by_key = {key(i["slug"]): i for i in items}
    S = {"updated_description": [], "updated_version": [], "updated_install": [], "removed_upstream": [],
         "new_upstream": {}, "npm_deprecated": [], "versions_checked": 0, "version_lookup_failed": []}
    src = {"claude_code": ("mp.json", CC_MP), "grok_build": ("grok_mp.json", GK_MP), "codex": ("codex_mp.json", CX_MP)}
    news = {fn: {key(p["name"]): p for p in new["plugins"]} for fn, (old, new) in mf.items()}
    olds = {fn: {key(p["name"]): p for p in old["plugins"]} for fn, (old, new) in mf.items()}
    # 1. marketplace-listed plugins
    for it in items:
        if it["type"] != "plugin":
            continue
        k = key(it["slug"]); s = it["slug"]
        listed = [fn for fn, url in (("mp.json", CC_MP), ("grok_mp.json", GK_MP), ("codex_mp.json", CX_MP)) if url in it.get("listings", [])]
        gone = [fn for fn in listed if k not in news[fn]]
        if gone:
            ren = (mf["mp.json"][1].get("renames") or {}).get(s)
            S["removed_upstream"].append(f"{s} ({', '.join(gone)}{'; renamed upstream to ' + ren if ren else ''})")
        # description: first of Claude Code, Grok manifests (build_data.py order); only when not hand edited
        for fn in ("mp.json", "grok_mp.json"):
            n, o = news[fn].get(k), olds[fn].get(k)
            if n and n.get("description") and o is not None:
                new_d = n["description"][:300]
                if new_d != it.get("description") and it.get("description") == (o.get("description") or "")[:300]:
                    it["description"] = new_d; S["updated_description"].append(s)
                break
        ver = None
        for fn in ("mp.json", "grok_mp.json"):
            n = news[fn].get(k)
            if n and isinstance(n.get("version"), str) and n["version"].strip():
                ver = n["version"].strip(); break
        if ver and it.get("version") != ver:
            it["version"] = ver; S["updated_version"].append(s)
        canon = {}
        if CC_MP in it.get("listings", []) and k in news["mp.json"]:
            canon["claude_code"] = f"/plugin install {s}@claude-plugins-official"
        if GK_MP in it.get("listings", []) and k in news["grok_mp.json"]:
            canon["grok_build"] = f"grok plugin install {s} --trust"
        if CX_MP in it.get("listings", []) and k in news["codex_mp.json"]:
            canon["codex"] = f"codex plugin add {s}@openai-curated"
        for a, cmd in canon.items():
            if it["install"].get(a) != cmd:
                it["install"][a] = cmd; S["updated_install"].append(f"{s}:{a}")
    for fn, label in (("mp.json", "Claude Code"), ("grok_mp.json", "Grok Build"), ("codex_mp.json", "Codex")):
        S["new_upstream"][label] = sorted(p["name"] for kk, p in news[fn].items() if kk not in by_key)
    # 2. npm / PyPI packages behind MCP servers
    todo = []
    for it in items:
        if it["type"] not in ("npm-mcp-package", "mcp-server"):
            continue
        c = (it.get("install") or {}).get("claude_code") or ""
        if " -- " in c:
            p = pkg_of(c.split(" -- ", 1)[1])
            if p:
                todo.append((it, p))
    with cf.ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda t: fetch_pkg(*t[1]), todo))
    for (it, (kind, name)), (v, dep) in zip(todo, res):
        if v is None:
            S["version_lookup_failed"].append(f"{it['slug']} ({name})"); continue
        S["versions_checked"] += 1
        if it.get("version") != v:
            it["version"] = v; S["updated_version"].append(it["slug"])
        if dep:
            S["npm_deprecated"].append(f"{it['slug']} ({name}): {str(dep)[:120]}")
    # 3. write (manifests first only after everything above succeeded)
    for fn, (old, new) in mf.items():
        dump(os.path.join(root, fn), new)
    prev = data.get("generated")
    data["generated"] = today
    dump(sp, data, nl="")
    S["generated"] = {"from": prev, "to": today}
    return S


def report_md(S, today):
    def lst(xs, n=40):
        xs = list(xs)
        return ", ".join(f"`{x}`" for x in xs[:n]) + (f" and {len(xs) - n} more" if len(xs) > n else "") if xs else "none"
    L = [f"# Catalog refresh {today}", "",
         f"Data-checked date moved from {S['generated']['from']} to {S['generated']['to']}. Written by `testing/weekly_refresh.py` (part of the weekly job, `growth/listings/WEEKLY-JOB.md`).", "",
         f"- Descriptions updated (marketplace text changed, not hand edited): {len(S['updated_description'])}: {lst(S['updated_description'])}",
         f"- Versions updated: {len(S['updated_version'])} ({S['versions_checked']} npm/PyPI lookups ok, {len(S['version_lookup_failed'])} failed)",
         f"- Install commands corrected from marketplace listings: {len(S['updated_install'])}: {lst(S['updated_install'])}",
         "", "## Needs a human decision (the refresh never adds or removes items)", "",
         f"- Listed here, no longer in the marketplace manifest it cites: {lst(S['removed_upstream'])}"]
    for label, names in S["new_upstream"].items():
        L.append(f"- New in the {label} marketplace, not in our catalog ({len(names)}): {lst(names)}")
    L.append(f"- Deprecated npm packages: {lst(S['npm_deprecated'])}")
    if S["version_lookup_failed"]:
        L.append(f"- Version lookup failed (left unchanged): {lst(S['version_lookup_failed'])}")
    return "\n".join(L) + "\n"


def main(argv):
    import argparse, datetime
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--today", default=datetime.date.today().isoformat())
    a = ap.parse_args(argv)
    S = refresh(a.root, a.today)
    os.makedirs(os.path.join(a.root, "growth", "catalog"), exist_ok=True)
    open(os.path.join(a.root, "growth", "catalog", f"refresh-{a.today}.md"), "w").write(report_md(S, a.today))
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in S.items() if k != "new_upstream"}), {k: len(v) for k, v in S["new_upstream"].items()})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except RefreshError as e:
        print(f"refresh: {e}", file=sys.stderr); sys.exit(1)
