"""Daily self-test. Read-only; it can only trip the pause.

1. Replays the regression corpus: a past mistake that would now get through trips the pause.
2. Scheduled jobs: launchctl must show each label in guard/sendguard.json "jobs" as loaded/unloaded.
3. Staleness: each "stale_checks" file (and the auditor, if configured) ran recently.
4. Optional project extras: extra_checks() -> list of problem strings (e.g. "login refresh failed").
"""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timedelta
from typing import Callable, Iterable
from zoneinfo import ZoneInfo

from .config import GuardConfig, _expand
from .corpus import replay
from .gate import READONLY_ENV
from .pause import PauseSwitch, _atomic_write
from .rules import redact, to_et
from . import status as status_mod

ET = ZoneInfo("America/New_York")


def launchctl_labels(runner: Callable[[], str] | None = None) -> set[str] | None:
    """Labels launchctl reports as loaded. None if launchctl is unavailable (not macOS)."""
    try:
        out = runner() if runner else subprocess.run(["launchctl", "list"], capture_output=True, text=True,
                                                     timeout=20).stdout
    except Exception:
        return None
    labels = set()
    for line in (out or "").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[-1] != "Label":
            labels.add(parts[-1])
    return labels


def file_age_hours(path, now: datetime) -> float | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        t = doc.get("time_et") or doc.get("updated_et") or doc.get("generated_at")
        if t:
            return (now - to_et(t)).total_seconds() / 3600
    except Exception:
        pass
    try:
        return (now.timestamp() - path.stat().st_mtime) / 3600
    except Exception:
        return None


def run_heartbeat(cfg: GuardConfig, now: datetime | None = None,
                  launchctl_runner: Callable[[], str] | None = None,
                  extra_checks: Callable[[], Iterable[str]] | None = None) -> dict:
    os.environ[READONLY_ENV] = "1"
    now = to_et(now or datetime.now(ET))
    problems: list[str] = []
    warnings: list[str] = []
    rep = replay(cfg)
    if rep["got_through"]:
        problems.append(f"{len(rep['got_through'])} past mistake(s) would now get through the rules")
    warnings += rep["weakened"][:5]
    if rep["good_rejected"]:
        warnings.append(f"{len(rep['good_rejected'])} known-good message(s) would now be blocked")
    if rep["bad"] == 0:
        warnings.append("the mistakes list is empty; add past mistakes to guard/corpus.json")
    if cfg.jobs:
        labels = launchctl_labels(launchctl_runner)
        if labels is None:
            warnings.append("could not read launchctl")
        else:
            for label, want in cfg.jobs.items():
                if label.startswith("_"):
                    continue
                on = label in labels
                if want == "loaded" and not on:
                    problems.append(f"{label} should be on but is off")
                elif want == "unloaded" and on:
                    problems.append(f"{label} should be off but is on")
    for chk in cfg.stale_checks:
        path = _expand(chk["path"], cfg.project_dir)
        age = file_age_hours(path, now)
        max_h = float(chk.get("max_age_hours", 26))
        if chk.get("weekdays_only") and now.weekday() >= 5:
            continue
        if age is None:
            warnings.append(f"{chk.get('name', path.name)} has no record yet")
        elif age > max_h:
            problems.append(f"{chk.get('name', path.name)} last ran {age:.0f}h ago (expected under {max_h:.0f}h)")
    if cfg.auditor.get("enabled", True) and cfg.auditor.get("expect_runs", False):
        age = file_age_hours(cfg.state_dir / "auditor_last.json", now)
        lim = float(cfg.auditor.get("interval_minutes", 30)) / 60 * 4 + 1
        if age is None or age > max(lim, 3):
            problems.append("the sent-mail/post check has not run recently")
    if extra_checks:
        try:
            problems += [str(x) for x in extra_checks() or []]
        except Exception as exc:
            problems.append(f"extra check failed: {type(exc).__name__}")
    if rep["got_through"]:
        PauseSwitch(cfg.state_dir).trip("daily self-test: a past mistake would get through the rules", "auto")
    report = {"time_et": now.strftime("%Y-%m-%d %H:%M:%S"),
              "corpus": {"bad": rep["bad"], "blocked": rep["blocked"], "good": rep["good"]},
              "got_through": rep["got_through"][:20], "problems": [redact(p) for p in problems],
              "warnings": [redact(w) for w in warnings]}
    _atomic_write(cfg.state_dir / "heartbeat_last.json", json.dumps(report, indent=2) + "\n")
    status_mod.write(cfg, now)
    return report
