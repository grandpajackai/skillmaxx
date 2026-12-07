#!/usr/bin/env python3
"""Tests for the Mac weekly pipeline-count job. No network, no LaunchAgent load, runs on Linux."""
import csv
import json
import os
import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "growth" / "scripts" / "pipeline_weekly.sh"
PY = ROOT / "growth" / "scripts" / "pipeline_weekly.py"
BAD = ("zoho_mail.send", "createRecord", "com.atproto.repo", "api.twitter.com", "api.x.com",
       "SKILLMAXX_PRODUCTION=", "SKILLMAXX_ALLOW_PUSH=", "SKILLMAXX_ALERT_WEBHOOK",
       "DELETE /inbox", "api.stripe.com", "stripe.Charge")


def sh(*args, env=None, timeout=30):
    e = {"PATH": os.environ["PATH"], "HOME": tempfile.mkdtemp()}
    e.update(env or {})
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True, env=e, timeout=timeout)


def py(*args, env=None, timeout=30):
    e = {**os.environ, "PATH": os.environ["PATH"]}
    e.update(env or {})
    e.pop("SKILLMAXX_PRODUCTION", None)
    e.pop("SKILLMAXX_ALLOW_PUSH", None)
    return subprocess.run([sys.executable, str(PY), *args], capture_output=True, text=True, env=e, timeout=timeout)


def fixture(rows):
    root = Path(tempfile.mkdtemp())
    d = root / "growth" / "sponsors"
    d.mkdir(parents=True)
    with (d / "PIPELINE.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["company", "status"])
        w.writeheader()
        for company, status in rows:
            w.writerow({"company": company, "status": status})
    return root


class PipelineWeeklyTests(unittest.TestCase):
    def test_source_never_sends_or_sets_production(self):
        for src in (SCRIPT.read_text(encoding="utf-8"), PY.read_text(encoding="utf-8"),
                    (ROOT / "growth/scripts/com.gilventures.skillmaxx.pipeline-weekly.plist.template").read_text(encoding="utf-8")):
            for bad in BAD:
                self.assertNotIn(bad, src, bad)

    def test_plist_schedule(self):
        home = tempfile.mkdtemp()
        r = sh("render-plist", env={"HOME": home})
        self.assertEqual(r.returncode, 0, r.stderr)
        pl = plistlib.loads(r.stdout.encode())
        self.assertEqual(pl["Label"], "com.gilventures.skillmaxx.pipeline-weekly")
        self.assertEqual(pl["ProgramArguments"], [
            "/bin/bash", f"{home}/.local/share/skillmaxx/pipeline-weekly-bin/pipeline_weekly.sh", "run"])
        interval = pl["StartCalendarInterval"]
        self.assertEqual((interval["Weekday"], interval["Hour"], interval["Minute"]), (1, 8, 0))
        self.assertFalse(pl["RunAtLoad"])
        self.assertNotIn("__HOME__", r.stdout)
        self.assertNotIn("SKILLMAXX_PRODUCTION", r.stdout)
        self.assertNotIn("SKILLMAXX_ALLOW_PUSH", r.stdout)
        self.assertIn("pipeline-weekly-launchd.log", r.stdout)

    def test_install_refuses_off_mac(self):
        home = tempfile.mkdtemp()
        r = sh("install", env={"HOME": home})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Mac only", r.stdout)
        self.assertFalse((Path(home) / "Library/LaunchAgents/com.gilventures.skillmaxx.pipeline-weekly.plist").exists())

    def test_refuses_work_tree(self):
        tmp = Path(tempfile.mkdtemp())
        work = tmp / "skillmaxx" / "work"
        (work / "growth" / "sponsors").mkdir(parents=True)
        (work / "growth" / "sponsors" / "PIPELINE.csv").write_text("company,status\nA,Target\n")
        r = py("--checkout", str(work), "--out-dir", str(tmp / "out"), "--dry-run")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("work/ tree", r.stderr + r.stdout)

    def test_counts_and_first_run_baseline(self):
        checkout = fixture([("Acme", "Contacted"), ("Beta", "Contacted"), ("Gamma", "Target"), ("Delta", "Replied")])
        out = Path(tempfile.mkdtemp())
        r = py("--checkout", str(checkout), "--out-dir", str(out), "--date", "2026-12-07")  # Monday
        self.assertEqual(r.returncode, 0, r.stderr)
        md = (out / "2026-12-07.md").read_text(encoding="utf-8")
        self.assertEqual(md, (out / "latest.md").read_text(encoding="utf-8"))
        self.assertIn("week of 2026-12-07", md)
        self.assertIn("- Contacted: 2", md)
        self.assertIn("- Target: 1", md)
        self.assertIn("- Replied: 1", md)
        self.assertIn("- Total rows: 4", md)
        self.assertIn("No prior week on file yet", md)
        self.assertIn("skipped: no free local Stripe source", md)
        self.assertNotIn("vs last week", md)
        doc = json.loads((out / "latest.json").read_text(encoding="utf-8"))
        self.assertEqual(doc["counts"], {"Contacted": 2, "Replied": 1, "Target": 1})
        self.assertEqual(doc["total"], 4)
        self.assertFalse(doc["wow"]["have_baseline"])
        self.assertFalse(doc["stripe"]["included"])
        self.assertTrue((out / "week-2026-12-07.json").is_file())

    def test_week_over_week_and_dry_run(self):
        checkout = fixture([("Acme", "Contacted"), ("Beta", "Contacted"), ("Gamma", "Target"),
                            ("Delta", "Replied"), ("Epsilon", "Replied")])
        out = Path(tempfile.mkdtemp())
        # Prior Monday snapshot (week of 2026-11-30).
        prior = {
            "week_monday": "2026-11-30", "counts": {"Contacted": 3, "Target": 2, "Replied": 1, "Lost": 1},
            "total": 7,
        }
        (out / "week-2026-11-30.json").write_text(json.dumps(prior), encoding="utf-8")
        r = py("--checkout", str(checkout), "--out-dir", str(out), "--date", "2026-12-07", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dry run: nothing written", r.stdout)
        self.assertIn("Contacted: 2 (-1 vs last week)", r.stdout)
        self.assertIn("Target: 1 (-1 vs last week)", r.stdout)
        self.assertIn("Replied: 2 (+1 vs last week)", r.stdout)
        self.assertIn("Total rows: 5 (-2 vs last week)", r.stdout)
        self.assertIn("Lost: 0 (was 1, -1)", r.stdout)
        # dry-run must not overwrite the prior snapshot or write latest
        self.assertFalse((out / "latest.md").exists())
        self.assertEqual(json.loads((out / "week-2026-11-30.json").read_text())["total"], 7)
        r = py("--checkout", str(checkout), "--out-dir", str(out), "--date", "2026-12-07")
        self.assertEqual(r.returncode, 0, r.stderr)
        doc = json.loads((out / "latest.json").read_text(encoding="utf-8"))
        self.assertTrue(doc["wow"]["have_baseline"])
        self.assertEqual(doc["wow"]["deltas"]["Contacted"], -1)
        self.assertEqual(doc["wow"]["deltas"]["Replied"], 1)
        self.assertEqual(doc["wow"]["deltas"]["Lost"], -1)
        self.assertEqual(doc["wow"]["total_delta"], -2)

    def test_real_repo_csv_smoke(self):
        r = py("--checkout", str(ROOT), "--out-dir", tempfile.mkdtemp(), "--date", "2026-12-05", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        # Counts come from the live CSV, so derive them instead of hard-coding a week's numbers.
        from collections import Counter
        with open(ROOT / "growth" / "sponsors" / "PIPELINE.csv", newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        counts = Counter((row.get("status") or "").strip() for row in rows)
        self.assertIn(f"Total rows: {len(rows)}", r.stdout)
        self.assertIn(f"Contacted: {counts['Contacted']}", r.stdout)
        self.assertIn("skipped: no free local Stripe source", r.stdout)

    def test_midweek_run_does_not_write_week_snapshot(self):
        checkout = fixture([("Acme", "Target")])
        out = Path(tempfile.mkdtemp())
        r = py("--checkout", str(checkout), "--out-dir", str(out), "--date", "2026-12-05")  # Saturday
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((out / "2026-12-05.md").is_file())
        self.assertTrue((out / "latest.md").is_file())
        self.assertFalse((out / "week-2026-11-30.json").exists())
        self.assertIn("No prior week on file yet", (out / "latest.md").read_text())

    def test_shell_run_skip_fetch(self):
        home = Path(tempfile.mkdtemp())
        base = home / ".local" / "share" / "skillmaxx"
        checkout = fixture([("Acme", "Target")])
        r = sh("run", env={
            "HOME": str(home),
            "PIPELINE_WEEKLY_BASE": str(base),
            "PIPELINE_WEEKLY_CHECKOUT": str(checkout),
            "PIPELINE_WEEKLY_SKIP_FETCH": "1",
        })
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        md = (base / "pipeline-weekly" / "latest.md").read_text(encoding="utf-8")
        self.assertIn("- Target: 1", md)
        self.assertIn("No prior week on file yet", md)


if __name__ == "__main__":
    unittest.main()
