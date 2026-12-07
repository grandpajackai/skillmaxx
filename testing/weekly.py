#!/usr/bin/env python3
"""Weekly catalog job. Runs INSIDE the existing Mac nightly (testing/local_nightly.sh, after the nightly tests
and the nightly publish, under the same lock). Stdlib only, Python 3.9+. No LaunchAgent, no new schedule.

  Stages (in order): refresh (testing/weekly_refresh.py), meta (stars, updated, READMEs, logos via fetch_meta.py),
  smoke (testing/weekly_smoke.py: tools-respond check of the top 25 keyless MCP servers, 20 min time box),
  ingest (testing/weekly_ingest.py: registry auto-ingest, gap 5; adds up to 25 new keyless npm / PyPI MCP servers from
  the official MCP Registry as untested candidates, ranked by GitHub stars).
  Each stage works in its OWN clone ($STATE/weekly/repo, reset to origin/master), never in the nightly worktree
  $STATE/work. After each stage the site is built and review/check_built_site.py must pass; a stage that fails,
  times out or touches files outside the data paths is rolled back and the others still publish.
  Publishing: one data/weekly-DATE branch, a PR, wait for the required "build" check, squash-merge (same gh
  login and method as testing/publish_nightly.sh). Never pushes master, never force-pushes, never sets
  SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH.
  Non-fatal by design: exit status is always 0 unless --strict. Status: $STATE/weekly-status.json, log: stdout.

Due when (America/New_York date of the 02:00 run = D): never ran before; or D is a Monday (the Sunday-night run)
and the last success was 5+ days ago; or the last success was 8+ days ago. Two failed attempts since the last
success pause it for 6 days. Skipped when the run starts after 04:30 ET (the nightly ran long): it is due again
the next night. SKILLMAXX_WEEKLY=0 turns it off. --force ignores all of this.

usage: weekly.py --state DIR [--primary DIR] [--today YYYY-MM-DD] [--repo-dir DIR] [--meta-from DIR]
                 [--stages a,b] [--force] [--dry-run] [--budget-min N] [--strict]
"""
import argparse, datetime, json, os, shutil, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("SKILLMAXX_REPO", "grandpajackai/skillmaxx")
SITE = os.environ.get("SKILLMAXX_SITE", "https://skillmaxx.gilventures.ai")
ALLOWED = ("mp.json", "grok_mp.json", "codex_mp.json", "data/", "src/assets/logos/", "growth/catalog/", "testing/smoke/")
LATE_HOUR, LATE_MIN = 4, 30


def d2(s): return datetime.date.fromisoformat(s)


def due(st, today, force=False):
    """(bool, reason) from the state dict {"last_success": date|None, "failures": [dates since last success]}."""
    if force: return True, "forced"
    last = st.get("last_success")
    fails = [f for f in st.get("failures", []) if 0 <= (d2(today) - d2(f)).days < 6]
    if len(fails) >= 2: return False, f"backoff: {len(fails)} failed attempts in the last 6 days"
    if not last: return True, "first run"
    ds = (d2(today) - d2(last)).days
    if ds < 5: return False, f"last success {ds} day(s) ago"
    if d2(today).isoweekday() == 1: return True, "Monday (Sunday-night run)"
    if ds >= 8: return True, f"catch-up, last success {ds} days ago"
    return False, f"not Monday, last success {ds} days ago"


def too_late(now):
    return (now.hour, now.minute) >= (LATE_HOUR, LATE_MIN) and now.hour < 12


class Ctx:
    def __init__(self, a, now):
        self.a = a; self.today = a.today; self.state = a.state; self.primary = a.primary
        self.t0 = time.time(); self.budget = a.budget_min * 60; self.procs = []; self.summary = {}
        self.repo = None; self.base = None; self.notes = []

    def log(self, *m): print("weekly:", *m, flush=True)
    def left(self): return self.budget - (time.time() - self.t0)

    def run(self, cmd, timeout, cwd=None, env=None, check=False):
        """Run in its own session; kill the whole group on timeout. Returns (rc, output)."""
        timeout = max(5, min(timeout, self.left() + 30))
        p = subprocess.Popen(cmd, cwd=cwd or self.repo, env={**os.environ, **(env or {})}, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, start_new_session=True)
        self.procs.append(p)
        try:
            out, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill(p); out, _ = p.communicate(); out = (out or "") + f"\nTIMEOUT after {int(timeout)}s"; p.returncode = 124
        finally:
            if p in self.procs: self.procs.remove(p)
        if check and p.returncode != 0: raise RuntimeError(f"{cmd[0]} {cmd[1] if len(cmd) > 1 else ''} failed ({p.returncode}): {out[-400:]}")
        return p.returncode, out

    def git(self, *args, timeout=120, check=True):
        return self.run(["git", *args], timeout, check=check)


def kill(p):
    try: os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        try: p.kill()
        except Exception: pass


def prepare_repo(ctx):
    a = ctx.a
    if a.repo_dir:
        ctx.repo = os.path.abspath(a.repo_dir)
    else:
        ctx.repo = os.path.join(a.state, "weekly", "repo")
        os.makedirs(os.path.dirname(ctx.repo), exist_ok=True)
        if not os.path.isdir(os.path.join(ctx.repo, ".git")):
            ctx.run(["git", "clone", "-q", f"https://github.com/{REPO}.git", ctx.repo], 300, cwd=a.state, check=True)
        ctx.git("fetch", "-q", "origin", "+refs/heads/master:refs/remotes/origin/master", check=True)
        ctx.git("checkout", "-q", "-f", "-B", "weekly/work", "origin/master", check=True)
        ctx.git("clean", "-fdq", check=True)
    nm = os.path.join(ctx.repo, "node_modules")
    if not os.path.exists(nm) and a.primary and os.path.isdir(os.path.join(a.primary, "node_modules")):
        os.symlink(os.path.join(a.primary, "node_modules"), nm)
    ctx.base = ctx.git("rev-parse", "HEAD", check=True)[1].strip()


def changed_files(ctx):
    out = ctx.git("status", "--porcelain", "--untracked-files=all", check=True)[1]
    return [l[3:].strip().strip('"') for l in out.splitlines() if l.strip()]


def validate(ctx):
    """Build the site and run the QA gate. Raises on failure."""
    bad = [f for f in changed_files(ctx) if not f.startswith(ALLOWED) and f not in ALLOWED]
    if bad: raise RuntimeError(f"stage touched files outside the data paths: {bad[:5]}")
    sp = os.path.join(ctx.repo, "data", "skills.json")
    items = json.load(open(sp, encoding="utf-8"))["items"]
    slugs = [i["slug"] for i in items]
    if len(set(slugs)) != len(slugs): raise RuntimeError("duplicate slugs in data/skills.json")
    old = json.loads(ctx.git("show", f"{ctx.base}:data/skills.json", check=True)[1])["items"]
    if len(items) < 0.98 * len(old): raise RuntimeError(f"catalog shrank from {len(old)} to {len(items)} items")
    if not os.path.exists(os.path.join(ctx.repo, "node_modules")): raise RuntimeError("no node_modules, cannot build to validate")
    env = {"SITE_URL": SITE, "PATH_PREFIX": "/"}
    rc, out = ctx.run(["npx", "@11ty/eleventy", "--quiet"], 300, env=env)
    if rc != 0: raise RuntimeError("eleventy build failed: " + out[-400:])
    rc, out = ctx.run([sys.executable, "review/check_built_site.py", "_site"], 120)
    if rc != 0: raise RuntimeError("check_built_site failed: " + out[-400:])


def rollback(ctx):
    ctx.git("reset", "-q", "--hard", "HEAD", check=False)
    ctx.git("clean", "-fdq", check=False)


def commit(ctx, msg):
    if not changed_files(ctx): return False
    ctx.git("add", "-A", check=True)
    ctx.git("-c", "user.name=grandpajackai", "-c", "user.email=grandpajackai@gmail.com", "commit", "-qm", msg, check=True)
    return True


# ---- stages -------------------------------------------------------------------------------------------------
def stage_refresh(ctx):
    sys.path.insert(0, HERE)
    import weekly_refresh as wr
    S = wr.refresh(ctx.repo, ctx.today)
    os.makedirs(os.path.join(ctx.repo, "growth", "catalog"), exist_ok=True)
    open(os.path.join(ctx.repo, "growth", "catalog", f"refresh-{ctx.today}.md"), "w").write(wr.report_md(S, ctx.today))
    return {"descriptions": len(S["updated_description"]), "versions": len(S["updated_version"]), "install_commands": len(S["updated_install"]),
            "removed_upstream": len(S["removed_upstream"]), "new_upstream": sum(len(v) for v in S["new_upstream"].values()),
            "npm_deprecated": len(S["npm_deprecated"]), "checked_date": ctx.today}


def stage_meta(ctx, only=None):
    """Stars, last-updated, README and logo refresh. Reuses tonight's nightly fetch_meta output (read-only copy) when it is
    fresh, so the weekly job does not repeat 5-10 minutes of public GitHub fetches; otherwise runs fetch_meta.py."""
    src = ctx.a.meta_from
    reuse = (src and not only and os.path.isfile(os.path.join(src, "meta.json"))
             and time.time() - os.path.getmtime(os.path.join(src, "meta.json")) < 36 * 3600)
    if reuse:
        shutil.copy2(os.path.join(src, "meta.json"), os.path.join(ctx.repo, "data", "meta", "meta.json"))
        rd = os.path.join(src, "readme")
        if os.path.isdir(rd): shutil.copytree(rd, os.path.join(ctx.repo, "data", "meta", "readme"), dirs_exist_ok=True)
        logos = os.path.join(src, "..", "..", "src", "assets", "logos")
        if os.path.isdir(logos): shutil.copytree(logos, os.path.join(ctx.repo, "src", "assets", "logos"), dirs_exist_ok=True)
        return {"source": "tonight's nightly fetch_meta (copied read-only)"}
    cmd = [sys.executable, "fetch_meta.py"] + (["--only", ",".join(only)] if only else [])
    rc, out = ctx.run(cmd, min(600, max(60, ctx.left())), env={"SKILLMAXX_AGENTS": os.environ.get("SKILLMAXX_AGENTS", "/workspace/agents")})
    if rc != 0: raise RuntimeError("fetch_meta.py failed: " + out[-300:])
    return {"source": "fetch_meta.py", "only": len(only) if only else "all"}


def stage_smoke(ctx):
    sys.path.insert(0, HERE)
    import weekly_smoke
    mins = float(os.environ.get("SKILLMAXX_SMOKE_MINUTES", "20"))
    return weekly_smoke.run(ctx.repo, ctx.today, deadline_s=int(max(60, min(mins * 60, ctx.left() - 180))), jobs=int(os.environ.get("SKILLMAXX_SMOKE_JOBS", "4")))


def stage_ingest(ctx):
    """Registry auto-ingest (gap 5): new keyless npm / PyPI MCP servers from the official MCP Registry, deduped against the
    catalog, top N by GitHub stars, added to data/skills.json as untested candidates."""
    sys.path.insert(0, HERE)
    import weekly_ingest
    limit = int(os.environ.get("SKILLMAXX_INGEST_LIMIT", str(weekly_ingest.DEFAULT_LIMIT)))
    S, chosen, _ = weekly_ingest.ingest(ctx.repo, ctx.today, limit=limit, dry_run=False, budget_s=int(max(120, ctx.left() - 120)))
    return {"registry_servers": S["registry_servers"], "installable_packages": S["installable_packages"],
            "new_candidates": S["new_candidates"], "added": S["added"], "limit": S["limit"],
            "added_slugs": [c["slug"] for c in chosen]}


STAGES = [("refresh", stage_refresh, 480), ("meta", stage_meta, 660), ("smoke", stage_smoke, 1500), ("ingest", stage_ingest, 900)]


# ---- publish ------------------------------------------------------------------------------------------------
def publish(ctx, summary):
    if ctx.a.dry_run:
        ctx.log("dry run: not pushing"); return {"published": False, "reason": "dry-run"}
    if shutil.which("gh") is None: return {"published": False, "reason": "gh not installed"}
    if ctx.run(["gh", "auth", "status"], 30)[0] != 0: return {"published": False, "reason": "gh not logged in"}
    br = f"data/weekly-{ctx.today}-{datetime.datetime.now().strftime('%H%M')}"
    rc, out = ctx.git("push", "-q", "origin", f"HEAD:refs/heads/{br}", check=False)
    if rc != 0: return {"published": False, "reason": "push failed: " + out[-200:]}
    ok = [k for k, v in summary.items() if v.get("ok")]
    title = f"data: weekly catalog refresh {ctx.today} ({', '.join(ok)})"
    body = ("Automatic weekly job (testing/weekly.py, inside the Mac nightly, no Grok). Data files only; each stage was built and passed "
            "review/check_built_site.py before it was committed.\n\n" + "\n".join(f"- **{k}**: {json.dumps(v)}" for k, v in summary.items()))
    rc, pr = ctx.run(["gh", "pr", "create", "-R", REPO, "--base", "master", "--head", br, "--title", title, "--body", body], 60)
    if rc != 0: return {"published": False, "reason": "gh pr create failed: " + pr[-200:]}
    pr = pr.strip().splitlines()[-1]
    ctx.log("PR", pr)
    for i in range(3):
        rc, _ = ctx.run(["gh", "pr", "checks", pr, "-R", REPO, "--required", "--watch", "--interval", "30"], 15 * 60)
        if rc != 0:
            ctx.run(["gh", "pr", "close", pr, "-R", REPO, "--delete-branch", "--comment", "Required check failed; the weekly job drops this PR and tries again next week."], 60)
            return {"published": False, "pr": pr, "reason": "required check failed"}
        rc, out = ctx.run(["gh", "pr", "merge", pr, "-R", REPO, "--squash", "--delete-branch"], 90)
        if rc == 0: return {"published": True, "pr": pr}
        ctx.run(["gh", "pr", "update-branch", pr, "-R", REPO], 60)
    return {"published": False, "pr": pr, "reason": "could not merge"}


# ---- main ---------------------------------------------------------------------------------------------------
def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--state", required=True); ap.add_argument("--primary", default="")
    ap.add_argument("--today", default=datetime.datetime.now().date().isoformat())
    ap.add_argument("--repo-dir", default=""); ap.add_argument("--meta-from", default="")
    ap.add_argument("--stages", default=""); ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--strict", action="store_true")
    ap.add_argument("--budget-min", type=int, default=int(os.environ.get("SKILLMAXX_WEEKLY_BUDGET_MIN", "45")))
    ap.add_argument("--now", default="", help="ISO datetime with offset, for tests (default: now in America/New_York)")
    a = ap.parse_args(argv)
    if os.environ.get("SKILLMAXX_WEEKLY", "1") == "0": print("weekly: SKILLMAXX_WEEKLY=0, off"); return 0
    if os.environ.get("SKILLMAXX_AUTO_PUBLISH", "1") == "0": print("weekly: SKILLMAXX_AUTO_PUBLISH=0 (the same switch that turns off the nightly publish), off"); return 0
    try:
        from zoneinfo import ZoneInfo
        now = datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now(ZoneInfo("America/New_York"))
    except Exception:
        now = datetime.datetime.fromisoformat(a.now) if a.now else datetime.datetime.now()
    os.makedirs(a.state, exist_ok=True)
    sf = os.path.join(a.state, "weekly-state.json")
    try: st = json.load(open(sf))
    except Exception: st = {}
    ok, why = due(st, a.today, a.force)
    ctx = Ctx(a, now)
    ctx.log(f"{a.today}: {'due' if ok else 'not due'} ({why})")
    status = {"date": a.today, "due": ok, "reason": why, "started": now.isoformat(timespec="seconds"), "stages": {}}
    def save_status():
        if not a.dry_run: json.dump(status, open(os.path.join(a.state, "weekly-status.json"), "w"), indent=1)
    if not ok: return 0
    if not a.force and too_late(now):
        ctx.log(f"started at {now:%H:%M} ET, after {LATE_HOUR}:{LATE_MIN:02d}: the nightly ran long, skipping tonight"); status["skipped"] = "late start"; save_status(); return 0
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("weekly budget exceeded")))
    signal.alarm(ctx.budget + 15 * 60)
    rc = 0
    try:
        prepare_repo(ctx)
        want = [s for s in a.stages.split(",") if s]
        for name, fn, cap in STAGES:
            if want and name not in want: continue
            t = time.time(); r = {"ok": False}
            if ctx.left() < 60: r["error"] = "out of time budget"; status["stages"][name] = r; ctx.log(name, "skipped: out of time"); continue
            try:
                deadline_cap = min(cap, ctx.left())
                signal.alarm(int(deadline_cap) + 60)  # a hung stage cannot outlive its cap by much
                res = fn(ctx)
                validate(ctx)
                r.update(res or {}); r["ok"] = True; r["committed"] = commit(ctx, f"data: weekly {name} {ctx.today}")
            except BaseException as e:
                if isinstance(e, KeyboardInterrupt): raise
                r["error"] = f"{type(e).__name__}: {e}"[:400]; rollback(ctx)
                for p in list(ctx.procs): kill(p)
            r["seconds"] = int(time.time() - t); status["stages"][name] = r
            ctx.log(name, "ok" if r["ok"] else "FAILED", json.dumps(r)[:500]); save_status()
            signal.alarm(ctx.budget + 15 * 60)
        ahead = int(ctx.git("rev-list", "--count", f"{ctx.base}..HEAD", check=True)[1].strip() or 0)
        if ahead:
            status["publish"] = publish(ctx, status["stages"])
        else:
            status["publish"] = {"published": False, "reason": "nothing to publish"}
        ctx.log("publish:", json.dumps(status["publish"]))
        good = any(v.get("ok") for v in status["stages"].values())
        pub = status["publish"]
        if not a.dry_run:
            if good and (pub.get("published") or pub.get("reason") == "nothing to publish"):
                st = {"last_success": a.today, "failures": []}
            else:
                st.setdefault("failures", []).append(a.today); st["failures"] = st["failures"][-6:]
            json.dump(st, open(sf, "w"))
        rc = 0 if good else 1
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        status["error"] = f"{type(e).__name__}: {e}"[:400]; ctx.log("FAILED", status["error"]); rc = 1
        if not a.dry_run:
            st.setdefault("failures", []).append(a.today); st["failures"] = st["failures"][-6:]; json.dump(st, open(sf, "w"))
        for p in list(ctx.procs): kill(p)
    finally:
        signal.alarm(0)
        status["finished"] = datetime.datetime.now().isoformat(timespec="seconds"); save_status()
    if a.dry_run: print(json.dumps(status, indent=1))
    return rc if a.strict else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
