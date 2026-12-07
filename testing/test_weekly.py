"""Tests for the weekly catalog job (testing/weekly.py, testing/weekly_refresh.py). Offline, runs on Linux.
Run: python3 -m unittest testing.test_weekly  (or python3 testing/test_weekly.py)"""
import copy, json, os, shutil, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import weekly, weekly_refresh as wr  # noqa: E402


class DueTests(unittest.TestCase):
    def test_first_run_and_force(self):
        self.assertTrue(weekly.due({}, "2026-12-08")[0])
        self.assertTrue(weekly.due({"last_success": "2026-12-07"}, "2026-12-08", force=True)[0])

    def test_monday_after_five_days(self):
        self.assertTrue(weekly.due({"last_success": "2026-12-08"}, "2026-12-14")[0])      # Monday, 6 days
        self.assertFalse(weekly.due({"last_success": "2026-12-11"}, "2026-12-14")[0])     # Monday, only 3 days
        self.assertFalse(weekly.due({"last_success": "2026-12-08"}, "2026-12-13")[0])     # Sunday run, 5 days, not Monday
        self.assertFalse(weekly.due({"last_success": "2026-12-08"}, "2026-12-15")[0])     # Tuesday, 7 days: wait for catch-up
        self.assertTrue(weekly.due({"last_success": "2026-12-08"}, "2026-12-16")[0])      # 8 days: catch-up

    def test_backoff_after_two_failures(self):
        st = {"last_success": "2026-12-01", "failures": ["2026-12-08", "2026-12-09"]}
        self.assertFalse(weekly.due(st, "2026-12-10")[0])
        self.assertTrue(weekly.due(st, "2026-12-15")[0])  # failures are 6+ days old
        self.assertFalse(weekly.due({"failures": ["2026-12-08", "2026-12-09"]}, "2026-12-10")[0])  # also before the first success

    def test_too_late(self):
        import datetime as dt
        z = dt.timezone(dt.timedelta(hours=-5))
        self.assertFalse(weekly.too_late(dt.datetime(2026, 12, 8, 4, 29, tzinfo=z)))
        self.assertTrue(weekly.too_late(dt.datetime(2026, 12, 8, 4, 30, tzinfo=z)))
        self.assertTrue(weekly.too_late(dt.datetime(2026, 12, 8, 9, 0, tzinfo=z)))


def fake_fetch_factory(mutate=None, shrink=False):
    cc = json.load(open(REPO / "mp.json")); gk = json.load(open(REPO / "grok_mp.json")); cx = json.load(open(REPO / "codex_mp.json"))
    if mutate: mutate(cc, gk, cx)
    if shrink: cc["plugins"] = cc["plugins"][:10]
    def fetch(url, timeout=0):
        if url == wr.CC_URL: return copy.deepcopy(cc)
        if url == wr.GK_URL: return copy.deepcopy(gk)
        if url == wr.CX_URL: return copy.deepcopy(cx)
        raise OSError("offline: " + url)
    return fetch


class RefreshTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        for f in ("mp.json", "grok_mp.json", "codex_mp.json"): shutil.copy(REPO / f, self.d)
        os.makedirs(os.path.join(self.d, "data")); shutil.copy(REPO / "data/skills.json", os.path.join(self.d, "data"))
        self.skills0 = json.load(open(os.path.join(self.d, "data/skills.json")))
    def tearDown(self): shutil.rmtree(self.d)
    def skills(self): return json.load(open(os.path.join(self.d, "data/skills.json")))
    pkg = staticmethod(lambda kind, name: ("9.9.9", "use something else" if name.endswith("server-memory") else None))

    def test_updates_unedited_description_version_and_keeps_edits(self):
        edited = next(i for i in self.skills0["items"] if i["type"] == "plugin" and i["slug"] in {p["name"] for p in json.load(open(REPO / "mp.json"))["plugins"]})
        plain = next(i for i in self.skills0["items"] if i["type"] == "plugin" and i["slug"] != edited["slug"] and i["slug"] in {p["name"] for p in json.load(open(REPO / "mp.json"))["plugins"]} and i["description"])
        sp = os.path.join(self.d, "data/skills.json"); data = self.skills0
        for i in data["items"]:
            if i["slug"] == edited["slug"]: i["description"] = "HAND EDITED text"
        wr.dump(sp, data, nl="")
        def mut(cc, gk, cx):
            for p in cc["plugins"]:
                if p["name"] in (edited["slug"], plain["slug"]): p["description"] = "NEW upstream text"; p["version"] = "3.1.4"
        S = wr.refresh(self.d, "2026-12-08", fetch_factory := fake_fetch_factory(mut), self.pkg)
        got = {i["slug"]: i for i in self.skills()["items"]}
        self.assertEqual(got[plain["slug"]]["description"], "NEW upstream text")
        self.assertEqual(got[edited["slug"]]["description"], "HAND EDITED text")
        self.assertEqual(got[plain["slug"]]["version"], "3.1.4")
        self.assertEqual(self.skills()["generated"], "2026-12-08")
        self.assertTrue(any("server-memory" in x for x in S["npm_deprecated"]))
        self.assertEqual(len(self.skills()["items"]), len(self.skills0["items"]))  # never adds or removes
        self.assertIn("mcp-memory", [i["slug"] for i in self.skills()["items"] if i.get("version") == "9.9.9"])

    def test_corrects_a_broken_install_command(self):
        sp = os.path.join(self.d, "data/skills.json"); data = self.skills0
        it = next(i for i in data["items"] if i["type"] == "plugin" and wr.CC_MP in i["listings"])
        it["install"]["claude_code"] = "/plugin install wrong"; wr.dump(sp, data, nl="")
        S = wr.refresh(self.d, "2026-12-08", fake_fetch_factory(), self.pkg)
        self.assertIn(f"{it['slug']}:claude_code", S["updated_install"])
        got = next(i for i in self.skills()["items"] if i["slug"] == it["slug"])
        self.assertEqual(got["install"]["claude_code"], f"/plugin install {it['slug']}@claude-plugins-official")

    def test_fetch_failure_or_shrunk_manifest_writes_nothing(self):
        before = open(os.path.join(self.d, "data/skills.json")).read(); mp = open(os.path.join(self.d, "mp.json")).read()
        for fetch in (lambda url, timeout=0: (_ for _ in ()).throw(OSError("down")), fake_fetch_factory(shrink=True)):
            with self.assertRaises(wr.RefreshError): wr.refresh(self.d, "2026-12-08", fetch, self.pkg)
        self.assertEqual(open(os.path.join(self.d, "data/skills.json")).read(), before)
        self.assertEqual(open(os.path.join(self.d, "mp.json")).read(), mp)

    def test_removed_and_new_upstream_are_reported_not_applied(self):
        victim = next(i["slug"] for i in self.skills0["items"] if i["type"] == "plugin" and wr.CC_MP in i["listings"])
        def mut(cc, gk, cx):
            cc["plugins"] = [p for p in cc["plugins"] if p["name"] != victim] + [{"name": "brand-new-plugin", "description": "x", "source": "./x"}]
        S = wr.refresh(self.d, "2026-12-08", fake_fetch_factory(mut), self.pkg)
        self.assertTrue(any(x.startswith(victim) for x in S["removed_upstream"]))
        self.assertIn("brand-new-plugin", S["new_upstream"]["Claude Code"])
        self.assertIn(victim, [i["slug"] for i in self.skills()["items"]])
        self.assertNotIn("brand-new-plugin", [i["slug"] for i in self.skills()["items"]])
        self.assertIn("brand-new-plugin", wr.report_md(S, "2026-12-08"))

    def test_pkg_of(self):
        self.assertEqual(wr.pkg_of("npx -y @modelcontextprotocol/server-memory"), ("npm", "@modelcontextprotocol/server-memory"))
        self.assertEqual(wr.pkg_of("npx -y foo@1.2.3 serve"), ("npm", "foo"))
        self.assertEqual(wr.pkg_of("npx -y github:Aethelgard-Systems/agent-postbox serve"), None)
        self.assertEqual(wr.pkg_of("uvx mcp-server-git"), ("pypi", "mcp-server-git"))
        self.assertIsNone(wr.pkg_of("uvx --from claimidx[server] claimidx-mcp"))
        self.assertIsNone(wr.pkg_of("snyk mcp -t stdio"))


def git(cwd, *a): return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout


class OrchestratorTests(unittest.TestCase):
    """The orchestrator with stub stages in a throwaway git repo (no network, no build)."""
    def setUp(self):
        self.tmp = tempfile.mkdtemp(); self.repo = os.path.join(self.tmp, "repo"); os.makedirs(self.repo)
        git(self.repo, "init", "-q", "-b", "master"); git(self.repo, "config", "user.email", "t@t"); git(self.repo, "config", "user.name", "t")
        os.makedirs(os.path.join(self.repo, "data")); json.dump({"generated": "x", "items": [{"slug": "a"}, {"slug": "b"}]}, open(os.path.join(self.repo, "data/skills.json"), "w"))
        os.makedirs(os.path.join(self.repo, "node_modules"))
        open(os.path.join(self.repo, ".gitignore"), "w").write("node_modules\n_site/\n")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "init")
        self.state = os.path.join(self.tmp, "state")
        self._stages, self._validate = weekly.STAGES, weekly.validate
        weekly.validate = self.fake_validate
    def tearDown(self):
        weekly.STAGES, weekly.validate = self._stages, self._validate; shutil.rmtree(self.tmp)
    def fake_validate(self, ctx):  # the path guard + catalog checks of the real validate, without the 11ty build
        bad = [f for f in weekly.changed_files(ctx) if not f.startswith(weekly.ALLOWED) and f not in weekly.ALLOWED]
        if bad: raise RuntimeError(f"stage touched files outside the data paths: {bad}")
        if any(open(os.path.join(ctx.repo, f)).read().find("BREAK") >= 0 for f in weekly.changed_files(ctx) if os.path.isfile(os.path.join(ctx.repo, f))):
            raise RuntimeError("check_built_site failed")
    def go(self, *extra, stages=None):
        if stages is not None: weekly.STAGES = stages
        return weekly.main(["--state", self.state, "--repo-dir", self.repo, "--today", "2026-12-08", "--dry-run", "--now", "2026-12-08T02:30:00-05:00", *extra])

    def test_good_stage_commits_bad_stages_roll_back_and_others_survive(self):
        def good(ctx): open(os.path.join(ctx.repo, "data/good.txt"), "w").write("ok"); return {"n": 1}
        def breaks(ctx): open(os.path.join(ctx.repo, "data/bad.txt"), "w").write("BREAK"); return {}
        def outside(ctx): open(os.path.join(ctx.repo, "src_secret.txt"), "w").write("x"); return {}
        def boom(ctx): raise RuntimeError("kaboom")
        self.go(stages=[("breaks", breaks, 60), ("outside", outside, 60), ("boom", boom, 60), ("good", good, 60)])
        log = git(self.repo, "log", "--format=%s"); self.assertIn("data: weekly good", log)
        for n in ("breaks", "outside", "boom"): self.assertNotIn(f"weekly {n}", log)
        self.assertFalse(os.path.exists(os.path.join(self.repo, "data/bad.txt")))
        self.assertFalse(os.path.exists(os.path.join(self.repo, "src_secret.txt")))
        self.assertTrue(os.path.exists(os.path.join(self.repo, "data/good.txt")))

    def test_dry_run_never_writes_state(self):
        self.go(stages=[("noop", lambda c: {}, 60)])
        self.assertFalse(os.path.exists(os.path.join(self.state, "weekly-state.json")))

    def test_stage_timeout_does_not_stall(self):
        import time
        def slow(ctx): rc, out = ctx.run(["sleep", "30"], 5); raise RuntimeError(f"rc {rc}")
        t = time.time(); self.go(stages=[("slow", slow, 60)]); self.assertLess(time.time() - t, 20)

    def test_never_raises_and_exits_zero_on_internal_error(self):
        self.assertEqual(weekly.main(["--state", self.state, "--repo-dir", os.path.join(self.tmp, "does-not-exist"), "--today", "2026-12-08", "--dry-run", "--now", "2026-12-08T02:30:00-05:00"]), 0)

    def test_late_start_skips(self):
        out = weekly.main(["--state", self.state, "--repo-dir", self.repo, "--today", "2026-12-08", "--now", "2026-12-08T05:10:00-05:00"])
        self.assertEqual(out, 0); self.assertEqual(json.load(open(os.path.join(self.state, "weekly-status.json")))["skipped"], "late start")
        self.assertFalse(os.path.exists(os.path.join(self.state, "weekly-state.json")))

    def test_publish_with_stub_gh_and_state_update(self):
        bindir = os.path.join(self.tmp, "bin"); os.makedirs(bindir); log = os.path.join(self.tmp, "gh.log")
        open(os.path.join(bindir, "gh"), "w").write(f"#!/bin/sh\necho \"$@\" >> {log}\ncase \"$1 $2\" in 'pr create') echo https://github.com/x/y/pull/9;; esac\nexit 0\n")
        os.chmod(os.path.join(bindir, "gh"), 0o755)
        remote = os.path.join(self.tmp, "remote.git"); git(self.tmp, "init", "-q", "--bare", remote); git(self.repo, "remote", "add", "origin", remote)
        weekly.STAGES = [("good", lambda c: (open(os.path.join(c.repo, "data/g.txt"), "w").write("1"), {})[1], 60)]
        old = os.environ["PATH"]; os.environ["PATH"] = bindir + os.pathsep + old
        try:
            weekly.main(["--state", self.state, "--repo-dir", self.repo, "--today", "2026-12-08", "--now", "2026-12-08T02:30:00-05:00"])
        finally: os.environ["PATH"] = old
        calls = open(log).read()
        self.assertIn("pr create", calls); self.assertIn("pr checks", calls); self.assertIn("pr merge", calls); self.assertIn("--squash", calls)
        self.assertNotIn("--force", calls)
        self.assertIn("data/weekly-2026-12-08", git(remote, "branch", "--list", "data/*"))
        self.assertEqual(json.load(open(os.path.join(self.state, "weekly-state.json")))["last_success"], "2026-12-08")

    def test_failed_check_closes_pr_and_records_failure(self):
        bindir = os.path.join(self.tmp, "bin"); os.makedirs(bindir)
        open(os.path.join(bindir, "gh"), "w").write("#!/bin/sh\ncase \"$1 $2\" in 'pr create') echo https://github.com/x/y/pull/9;; 'pr checks') exit 1;; esac\nexit 0\n")
        os.chmod(os.path.join(bindir, "gh"), 0o755)
        remote = os.path.join(self.tmp, "remote.git"); git(self.tmp, "init", "-q", "--bare", remote); git(self.repo, "remote", "add", "origin", remote)
        weekly.STAGES = [("good", lambda c: (open(os.path.join(c.repo, "data/g.txt"), "w").write("1"), {})[1], 60)]
        old = os.environ["PATH"]; os.environ["PATH"] = bindir + os.pathsep + old
        try: weekly.main(["--state", self.state, "--repo-dir", self.repo, "--today", "2026-12-08", "--now", "2026-12-08T02:30:00-05:00"])
        finally: os.environ["PATH"] = old
        st = json.load(open(os.path.join(self.state, "weekly-state.json")))
        self.assertNotIn("last_success", st); self.assertEqual(st["failures"], ["2026-12-08"])


class NightlyHookTests(unittest.TestCase):
    def test_hook_present_nonfatal_and_default_on(self):
        s = (REPO / "testing/local_nightly.sh").read_text()
        i = s.index("publish_nightly.sh"); j = s.index('python3 "$ROOT/testing/weekly.py"', i)
        self.assertLess(i, j)
        line = s[j:j + 400]
        self.assertIn("non-fatal", s[i:j + 600]); self.assertIn("||", line)
        self.assertNotIn("SKILLMAXX_PRODUCTION=yes", s[i:])
        # no LaunchAgent plist is created or edited by the weekly job
        for f in ("weekly.py", "weekly_refresh.py"):
            self.assertNotIn("LaunchAgents", (REPO / "testing" / f).read_text())


if __name__ == "__main__":
    unittest.main()
