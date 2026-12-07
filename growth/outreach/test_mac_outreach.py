"""Tests for mac_outreach.sh and its LaunchAgent template. No network, nothing loaded, runs on Linux."""
import os
import plistlib
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "mac_outreach.sh"


def sh(*args, env=None):
    e = {"PATH": os.environ["PATH"], "HOME": env.pop("HOME") if env and "HOME" in env else tempfile.mkdtemp()}
    e.update(env or {})
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=60)


class MacOutreachTests(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()

    def test_plist_schedule_and_env(self):
        r = sh("render-plist", env={"HOME": self.home})
        self.assertEqual(r.returncode, 0, r.stderr)
        pl = plistlib.loads(r.stdout.encode())
        self.assertEqual(pl["Label"], "com.gilventures.skillmaxx.outreach")
        self.assertEqual(pl["ProgramArguments"], ["/bin/bash", f"{self.home}/.local/share/skillmaxx/outreach-bin/mac_outreach.sh", "run"])
        slots = {(d["Weekday"], d["Hour"], d["Minute"]) for d in pl["StartCalendarInterval"]}
        want = {(d, h, m) for d in range(1, 6) for h in range(9, 17) for m in (0, 15, 30, 45)}
        self.assertEqual(slots, want)          # 9:00 ... 4:45 PM, Mon-Fri, every 15 minutes
        self.assertEqual(len(pl["StartCalendarInterval"]), 160)
        self.assertFalse(pl["RunAtLoad"])
        self.assertNotIn("__HOME__", r.stdout)
        for bad in ("SKILLMAXX_PRODUCTION", "SKILLMAXX_ALLOW_PUSH", "ZOHO_CREDS", "refresh_token"):
            self.assertNotIn(bad, r.stdout)

    def test_install_refuses_off_mac_and_without_confirm(self):
        r = sh("install", env={"HOME": self.home})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Mac only", r.stdout)
        r = sh("install", env={"HOME": self.home, "MAC_OUTREACH_TEST": "1"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("MAC_OUTREACH_CONFIRM=install", r.stdout)
        self.assertFalse((Path(self.home) / "Library/LaunchAgents/com.gilventures.skillmaxx.outreach.plist").exists())

    def test_run_holds_without_creds_or_with_loose_mode(self):
        r = sh("run", env={"HOME": self.home, "MAC_OUTREACH_TEST": "1"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("credentials file missing", r.stdout)
        sec = Path(self.home) / ".skillmaxx-secrets"
        sec.mkdir()
        f = sec / "zoho_skillmaxx.json"
        f.write_text("{}")
        f.chmod(0o644)
        r = sh("run", env={"HOME": self.home, "MAC_OUTREACH_TEST": "1"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("mode is 644, must be 600", r.stdout)

    def test_status_is_read_only_and_never_prints_creds(self):
        sec = Path(self.home) / ".skillmaxx-secrets"
        sec.mkdir()
        f = sec / "zoho_skillmaxx.json"
        f.write_text('{"refresh_token": "SECRET-VALUE-XYZ"}')
        f.chmod(0o600)
        before = sorted(str(p) for p in Path(self.home).rglob("*"))
        r = sh("status", env={"HOME": self.home})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("credentials file present, mode 600", r.stdout)
        self.assertIn("plist: not installed", r.stdout)
        self.assertNotIn("SECRET-VALUE-XYZ", r.stdout + r.stderr)
        self.assertEqual(before, sorted(str(p) for p in Path(self.home).rglob("*")))

    def test_sender_of_record_is_box_or_mac(self):
        self.assertIn((HERE / "SENDER").read_text().split()[0], ("box", "mac"))


if __name__ == "__main__":
    unittest.main()
