#!/usr/bin/env python3
"""Weekly "tools respond" smoke test for the top 25 keyless MCP servers (gap 4). Stdlib only. Called by testing/weekly.py.

Selection: catalog items of type mcp-server / npm-mcp-package that passed in the latest published nightly in at least one
agent (so they start with no credentials), that have a plain stdio command or a header-less https URL, ranked by GitHub stars
(data/meta/meta.json), then by how many agents passed, then slug. Top N (25).
Each server runs in the same throwaway sandbox as the nightly (testing/sbx.sh: bubblewrap on Linux, local Docker image on the
Mac; fresh HOME, no keys), through testing/mcp_smoke.py, which does initialize, tools/list and at most one safe read-only call.
Whole stage time-boxed (default 20 minutes): servers not started before the deadline are recorded as not run, never as failed.
Writes testing/smoke/DATE.json; the site shows the newest file as a separate 'tools respond' signal (never as 'Tested')."""
import concurrent.futures as cf, glob, json, os, re, shlex, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SBX = os.path.join(HERE, "sbx.sh")
KEEP_FILES = 8


def mcp_command(it):
    """('stdio', [argv]) | ('http', url) | None, from the Claude Code install command (same source the nightly tests use)."""
    c = (it.get("install") or {}).get("claude_code") or ""
    if "--transport http" in c or "--transport sse" in c:
        try: parts = shlex.split(c)
        except ValueError: return None
        if "--header" in parts or "-H" in parts or "sse" in parts: return None
        urls = [p for p in parts if p.startswith("https://")]
        return ("http", urls[0]) if len(urls) == 1 else None
    if " -- " in c:
        rest = c.split(" -- ", 1)[1]
        if "$" in rest or "`" in rest: return None
        try: argv = shlex.split(rest)
        except ValueError: return None
        if argv and argv[0] in ("npx", "uvx") and all(re.match(r"^[\w@%+=:,./\[\]^~-]+$", a) for a in argv): return ("stdio", argv)
    return None


def select(repo, n=25):
    items = json.load(open(os.path.join(repo, "data", "skills.json"), encoding="utf-8"))["items"]
    files = sorted(glob.glob(os.path.join(repo, "testing", "results", "*.json")))
    if not files: return [], None
    last = json.load(open(files[-1])); passed = {}
    for r in last.get("results", []):
        if r.get("status") == "pass": passed.setdefault(r["slug"], set()).add(r["agent"])
    try: meta = json.load(open(os.path.join(repo, "data", "meta", "meta.json")))
    except Exception: meta = {}
    cand = []
    for it in items:
        if it["type"] not in ("mcp-server", "npm-mcp-package") or it["slug"] not in passed: continue
        cmd = mcp_command(it)
        if not cmd: continue
        stars = (meta.get(it["slug"]) or {}).get("stars") or 0
        cand.append((-stars, -len(passed[it["slug"]]), it["slug"], it["name"], cmd))
    cand.sort()
    return [{"slug": s, "name": nm, "kind": c[0], "target": c[1], "stars": -st} for st, _, s, nm, c in cand[:n]], os.path.basename(files[-1])[:10]


def sandbox_env():
    env = dict(os.environ)
    if not env.get("SKILLMAXX_NPM_CACHE"):
        d = os.path.expanduser("~/Library/Caches/skillmaxx-npm") if sys.platform == "darwin" else os.path.join(os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "skillmaxx-npm")
        if os.path.isdir(d): env["SKILLMAXX_NPM_CACHE"] = d
    if not env.get("SKILLMAXX_UV_CACHE"):
        d = os.path.expanduser("~/Library/Caches/skillmaxx-uv") if sys.platform == "darwin" else os.path.join(os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "skillmaxx-uv")
        if os.path.isdir(d): env["SKILLMAXX_UV_CACHE"] = d
    return env


def run_one(t, timeout=150, env=None):
    """Run mcp_smoke.py for one target in the sandbox. Always returns a result dict (never raises)."""
    if t["kind"] == "stdio": inner = "python3 /tmp/smx-testing/mcp_smoke.py stdio -- " + " ".join(shlex.quote(a) for a in t["target"])
    else: inner = "python3 /tmp/smx-testing/mcp_smoke.py http " + shlex.quote(t["target"])
    bad = {"outcome": "no_response", "tools": 0, "call": None}
    try:
        p = subprocess.Popen(["bash", SBX, "", inner], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env or os.environ, start_new_session=True)
        try: out, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid, 9)
            except Exception: p.kill()
            p.communicate(); return {**bad, "detail": f"no answer within {timeout}s (start + list + one call)"}
    except Exception as e:
        return {**bad, "detail": f"could not run sandbox: {type(e).__name__}"[:120]}
    for line in reversed(out.splitlines()):
        if line.startswith("SMOKE "):
            try:
                r = json.loads(line[6:]); r.setdefault("tools", 0); r.setdefault("call", None); return r
            except Exception: break
    if "refusing an unsandboxed run" in out: return {**bad, "detail": "SANDBOX_UNAVAILABLE"}
    tail = " ".join(out.strip().splitlines()[-2:])[:140]
    return {**bad, "detail": ("did not start or did not speak MCP: " + tail) if tail else "did not start or did not speak MCP"}


def run(repo, today, deadline_s=1200, jobs=4, n=25, runner=run_one, now=time.time):
    targets, basis = select(repo, n)
    if not targets: raise RuntimeError("no keyless MCP servers selected (no results file or none passed)")
    env = sandbox_env(); t_end = now() + deadline_s; results, not_run = {}, []
    def work(t):
        if now() >= t_end: return t, None
        return t, runner(t, timeout=int(min(150, max(20, t_end - now()))), env=env)
    with cf.ThreadPoolExecutor(jobs) as ex:
        for t, r in ex.map(work, targets):
            if r is None: not_run.append(t["slug"]); continue
            r["name"] = t["name"]; r["kind"] = t["kind"]; r["stars"] = t["stars"]; results[t["slug"]] = r
    # Harness problems must not be published as server failures: these servers all started in tonight's nightly.
    if any(r.get("detail") == "SANDBOX_UNAVAILABLE" for r in results.values()): raise RuntimeError("sandbox unavailable (no bwrap, or Docker not running): nothing published")
    if results and sum(r["outcome"] == "no_response" for r in results.values()) > 0.6 * len(results):
        raise RuntimeError(f"{sum(r['outcome'] == 'no_response' for r in results.values())} of {len(results)} servers gave no response although all started in tonight's nightly: treating it as a harness or network problem, nothing published")
    if not results: raise RuntimeError("no server was started before the time box ended")
    sandbox = "bubblewrap" if (sys.platform != "darwin" and subprocess.run(["which", "bwrap"], capture_output=True).returncode == 0) else "Docker (skillmaxx-sandbox:local, not privileged)"
    out = {"date": today, "run_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "selected_from_nightly": basis, "sandbox": sandbox + ", fresh HOME, no credentials/API keys",
           "method": "initialize, tools/list, then at most one read-only tools/call (annotated readOnlyHint, or a read-style name) with arguments only from schema defaults/enums",
           "selected": len(targets), "ran": len(results), "not_run": not_run,
           "counts": {k: sum(1 for r in results.values() if r["outcome"] == k) for k in ("responds", "listed", "no_response")}, "results": results}
    d = os.path.join(repo, "testing", "smoke"); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{today}.json"), "w") as f: json.dump(out, f, indent=1, ensure_ascii=False); f.write("\n")
    for old in sorted(glob.glob(os.path.join(d, "*.json")))[:-KEEP_FILES]: os.remove(old)
    return {k: out[k] for k in ("selected", "ran", "counts")} | {"not_run": len(not_run)}


if __name__ == "__main__":
    import argparse, datetime
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", default=os.path.dirname(HERE)); ap.add_argument("--today", default=datetime.date.today().isoformat())
    ap.add_argument("--minutes", type=float, default=20); ap.add_argument("--n", type=int, default=25); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--list", action="store_true", help="only print the selection")
    a = ap.parse_args()
    if a.list:
        t, basis = select(a.repo, a.n); print(f"from nightly {basis}:"); [print(f"{x['slug']:40} {x['kind']:5} stars={x['stars']}") for x in t]
    else: print(json.dumps(run(a.repo, a.today, int(a.minutes * 60), a.jobs, a.n)))
