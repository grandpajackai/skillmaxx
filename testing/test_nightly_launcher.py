"""Tests for testing/nightly_launcher.sh (repointing the hourly Mac nightly). No network, runs on Linux.

Builds a throwaway origin repo from this checkout, a fake HOME with the current-style plist pointing at an
old "trial" checkout, then checks install (backup + repoint, schedule unchanged), run, sync-once and rollback.
"""
import os
import plistlib
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LABEL = "com.gilventures.skillmaxx.nightly"


def run(cmd, env=None, cwd=None, check=True):
    r = subprocess.run(cmd, env=env, cwd=cwd, capture_output=True, text=True, timeout=120)
    if check and r.returncode != 0:
        raise AssertionError(f"{cmd} -> {r.returncode}\n{r.stdout}\n{r.stderr}")
    return r


class NightlyLauncherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        src = cls.tmp / "seed"
        shutil.copytree(REPO, src, ignore=shutil.ignore_patterns(".git", "node_modules", "_site", "__pycache__", ".venv"))
        g = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
        run(["git", "init", "-q", "-b", "master", str(src)])
        run(g + ["-C", str(src), "add", "-A"])
        run(g + ["-C", str(src), "commit", "-qm", "seed"])
        cls.origin = cls.tmp / "origin.git"
        run(["git", "clone", "-q", "--bare", str(src), str(cls.origin)])

    def setUp(self):
        self.home = Path(tempfile.mkdtemp(dir=self.tmp))
        self.primary = self.home / "Projects" / "skillmaxx-local-trial"
        run(["git", "clone", "-q", str(self.origin), str(self.primary)])
        self.la = self.home / "Library" / "LaunchAgents"
        self.la.mkdir(parents=True)
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.home), "SKILLMAXX_LAUNCHER_TEST": "1",
                    "SKILLMAXX_NIGHTLY_REPO_URL": str(self.origin)}
        old = run(["bash", str(self.primary / "testing" / "mac_nightly.sh"), "print-plist"], env=self.env).stdout
        self.plist = self.la / f"{LABEL}.plist"
        self.plist.write_text(old)
        self.old = plistlib.loads(old.encode())
        self.launcher = str(REPO / "testing" / "nightly_launcher.sh")

    def test_install_backs_up_and_repoints_only_the_program(self):
        r = run(["bash", self.launcher, "install"], env=self.env, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SKILLMAXX_NIGHTLY_MOVE=yes", r.stdout)
        run(["bash", self.launcher, "install"], env=dict(self.env, SKILLMAXX_NIGHTLY_MOVE="yes"))
        new = plistlib.loads(self.plist.read_bytes())
        state = self.home / ".local/share/skillmaxx"
        self.assertEqual(new["ProgramArguments"], ["/bin/bash", str(state / "nightly-bin/nightly_launcher.sh"), "run", "--launchd"])
        self.assertEqual(new["EnvironmentVariables"]["SKILLMAXX_PRIMARY"], str(self.primary))
        for k in ("Label", "StartCalendarInterval", "StandardOutPath", "StandardErrorPath", "WorkingDirectory"):
            self.assertEqual(new[k], self.old[k], k)
        self.assertEqual(len(new["StartCalendarInterval"]), 24)
        self.assertNotIn("SKILLMAXX_PRODUCTION", new["EnvironmentVariables"])
        self.assertNotIn("SKILLMAXX_ALLOW_PUSH", new["EnvironmentVariables"])
        backups = list((state / "backup").glob(f"{LABEL}.plist.*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(plistlib.loads(backups[0].read_bytes()), self.old)
        self.assertTrue((state / "nightly-src/.git").is_dir())
        self.assertTrue((state / "nightly-bin/nightly_launcher.sh").is_file())
        # Re-running install is idempotent (primary read from the new plist).
        run(["bash", self.launcher, "install"], env=dict(self.env, SKILLMAXX_NIGHTLY_MOVE="yes"))
        self.assertEqual(plistlib.loads(self.plist.read_bytes())["EnvironmentVariables"]["SKILLMAXX_PRIMARY"], str(self.primary))

    def test_rollback_restores_original(self):
        run(["bash", self.launcher, "install"], env=dict(self.env, SKILLMAXX_NIGHTLY_MOVE="yes"))
        run(["bash", self.launcher, "rollback"], env=self.env)
        self.assertEqual(plistlib.loads(self.plist.read_bytes()), self.old)

    def test_run_and_sync_once_write_send_guard_status(self):
        run(["bash", self.launcher, "install"], env=dict(self.env, SKILLMAXX_NIGHTLY_MOVE="yes"))
        state = self.home / ".local/share/skillmaxx"
        env = dict(self.env, SKILLMAXX_SEND_GUARD_ANY_OS="1", SKILLMAXX_PRIMARY=str(self.primary))
        r = run(["bash", str(state / "nightly-bin/nightly_launcher.sh"), "sync-once"], env=env)
        self.assertIn("send-guard.json written", r.stdout)
        self.assertTrue((state / "send-guard.json").is_file())
        self.assertNotIn("@", (state / "send-guard.json").read_text())
        (state / "send-guard.json").unlink()
        # The hourly launchd call outside 02 ET: watchdog only, which now includes the status copy.
        r = run(["bash", str(state / "nightly-bin/nightly_launcher.sh"), "run", "--launchd"],
                env=dict(env, SKILLMAXX_EASTERN_HOUR="03"))
        self.assertIn("not 02. Not running", r.stdout)
        self.assertTrue((state / "send-guard.json").is_file())
        self.assertFalse((state / "work").exists(), "the hourly call must not create or touch work/")


if __name__ == "__main__":
    unittest.main()
