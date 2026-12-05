#!/usr/bin/env python3
"""Tests for the Mac Sunday recap job. No network, no LaunchAgent load, runs on Linux."""
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth" / "scripts" / "sunday_recap.sh"
PY = ROOT / "growth" / "scripts" / "sunday_recap.py"
BAD = ("zoho_mail.send", "createRecord", "com.atproto.repo", "api.twitter.com", "api.x.com",
       "SKILLMAXX_PRODUCTION=", "SKILLMAXX_ALLOW_PUSH=", "SKILLMAXX_ALERT_WEBHOOK",
       "DELETE /inbox", "Beehiiv", "stripe.Charge")


def sh(*args, env=None, timeout=60):
    e = {"PATH": os.environ["PATH"], "HOME": tempfile.mkdtemp()}
    e.update(env or {})
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=timeout)


def py(*args, env=None, timeout=180):
    e = {**os.environ, "PATH": os.environ["PATH"]}
    e.update(env or {})
    e.pop("SKILLMAXX_PRODUCTION", None)
    e.pop("SKILLMAXX_ALLOW_PUSH", None)
    return subprocess.run([sys.executable, str(PY), *args], capture_output=True, text=True, env=e, timeout=timeout)


class SundayRecapTests(unittest.TestCase):
    def test_source_never_sends_or_sets_production(self):
        for src in (SCRIPT.read_text(encoding="utf-8"), PY.read_text(encoding="utf-8"),
                    (ROOT / "growth/scripts/com.gilventures.skillmaxx.sunday-recap.plist.template").read_text(encoding="utf-8")):
            for bad in BAD:
                self.assertNotIn(bad, src, bad)

    def test_plist_schedule(self):
        home = tempfile.mkdtemp()
        r = sh("render-plist", env={"HOME": home})
        self.assertEqual(r.returncode, 0, r.stderr)
        pl = plistlib.loads(r.stdout.encode())
        self.assertEqual(pl["Label"], "com.gilventures.skillmaxx.sunday-recap")
        self.assertEqual(pl["ProgramArguments"], [
            "/bin/bash", f"{home}/.local/share/skillmaxx/recap-bin/sunday_recap.sh", "run"])
        interval = pl["StartCalendarInterval"]
        self.assertEqual((interval["Weekday"], interval["Hour"], interval["Minute"]), (0, 18, 0))
        self.assertFalse(pl["RunAtLoad"])
        self.assertNotIn("__HOME__", r.stdout)
        self.assertNotIn("SKILLMAXX_PRODUCTION", r.stdout)
        self.assertNotIn("SKILLMAXX_ALLOW_PUSH", r.stdout)
        self.assertIn("sunday-recap-launchd.log", r.stdout)

    def test_install_refuses_off_mac(self):
        home = tempfile.mkdtemp()
        r = sh("install", env={"HOME": home})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Mac only", r.stdout)
        self.assertFalse((Path(home) / "Library/LaunchAgents/com.gilventures.skillmaxx.sunday-recap.plist").exists())

    def test_refuses_work_tree(self):
        tmp = Path(tempfile.mkdtemp())
        work = tmp / "skillmaxx" / "work"
        work.mkdir(parents=True)
        r = py("--checkout", str(work), "--out-dir", str(tmp / "out"), "--dry-run", "--offline")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("work/ tree", r.stderr + r.stdout)

    def test_dry_run_and_write_latest(self):
        out = Path(tempfile.mkdtemp())
        r = py("--checkout", str(ROOT), "--out-dir", str(out), "--date", "2026-11-29",
               "--offline", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        self.assertIn("Sunday recap prep — week ending 2026-11-29", r.stdout)
        self.assertIn("dry run: nothing written", r.stdout)
        self.assertEqual(list(out.iterdir()), [])
        r = py("--checkout", str(ROOT), "--out-dir", str(out), "--date", "2026-11-29", "--offline")
        self.assertEqual(r.returncode, 0, r.stderr[-800:])
        dated = (out / "2026-11-29.md").read_text(encoding="utf-8")
        latest = (out / "latest.md").read_text(encoding="utf-8")
        self.assertEqual(dated, latest)
        self.assertIn("Sunday recap prep — week ending 2026-11-29", dated)
        self.assertTrue((out / "latest.json").is_file())
        self.assertTrue((out / "2026-11-29.json").is_file())
        # Must not have created production flags or touched a work tree.
        self.assertFalse((out / "work").exists())

    def test_shell_run_skip_fetch_writes(self):
        home = Path(tempfile.mkdtemp())
        base = home / ".local" / "share" / "skillmaxx"
        r = sh("run", env={
            "HOME": str(home),
            "SUNDAY_RECAP_BASE": str(base),
            "SUNDAY_RECAP_CHECKOUT": str(ROOT),
            "SUNDAY_RECAP_SKIP_FETCH": "1",
            "SUNDAY_RECAP_OFFLINE": "1",
        }, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr[-800:] + r.stdout[-800:])
        recap_dir = base / "recap"
        latest = list(recap_dir.glob("*.md"))
        self.assertTrue((recap_dir / "latest.md").is_file(), latest)
        self.assertIn("Sunday recap prep", (recap_dir / "latest.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
