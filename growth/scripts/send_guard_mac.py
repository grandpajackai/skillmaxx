#!/usr/bin/env python3
"""Mac side of the SkillMaxx send guard (called hourly by testing/local_nightly.sh's watchdog).

The box can't write to the Mac, so the box outreach routine commits the counts-only
growth/guard/status.json. This helper, on the Mac:
  1. copies that box status into ~/.local/share/skillmaxx/send-guard.json (what HQ reads),
  2. once a day after 8 AM ET runs the read-only self-test here: replays both mistakes lists
     and checks launchctl has com.gilventures.skillmaxx.nightly loaded,
  3. merges the two, counts only (no addresses, no message text).
Never sends, posts, or changes the box's pause switch.

  python3 growth/scripts/send_guard_mac.py --box-status FILE --out FILE --state DIR
      [--live-guard-state DIR]   rebuild the Mac status from the LIVE guard files (PAUSED, auditor, heartbeat)
                                 instead of trusting an old outreach status.json (fixes a stale "tripped")
      [--skip-selftest]          reuse the last self-test heartbeat instead of running it (every outreach run)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

GROWTH = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GROWTH))
from sendguard.config import load_config  # noqa: E402
from sendguard.rules import EMAIL_RE, to_et  # noqa: E402
from sendguard.tick import tick  # noqa: E402

ET = ZoneInfo("America/New_York")
MAC_JOBS = {"com.gilventures.skillmaxx.nightly": "loaded"}
OUTREACH_LABEL = "com.gilventures.skillmaxx.outreach"


def mac_jobs(launchagents: Path | None = None) -> dict:
    """The nightly always; the outreach sender once its LaunchAgent plist is installed."""
    jobs = dict(MAC_JOBS)
    la = launchagents or Path.home() / "Library" / "LaunchAgents"
    if (la / f"{OUTREACH_LABEL}.plist").is_file():
        jobs[OUTREACH_LABEL] = "loaded"
    return jobs


def pick_status(box: dict, mac_outreach: dict) -> dict:
    """After the Mac takes over sending, its own outreach status is the live one; use whichever is newer.
    A pause on either side is kept visible."""
    if not mac_outreach:
        return box
    if not box or (mac_outreach.get("updated_et") or "") >= (box.get("updated_et") or ""):
        doc, other, where = dict(mac_outreach), box, "box"
        doc["source"] = "mac outreach"
    else:
        doc, other, where = dict(box), mac_outreach, "mac outreach"
        doc["source"] = "box"
    if other and other.get("paused") and not doc.get("paused"):
        doc["paused"] = True
        doc["state"] = "paused"
        doc["line"] = f"Safety check: {doc.get('name', 'SkillMaxx')} is PAUSED on the {where} side: {other.get('pause_reason') or ''}".strip()
    return doc


def _read(path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}


def live_status(guard_state: Path, now: datetime) -> dict:
    """Counts-only status rebuilt from the live guard files on this Mac (read-only: never writes PAUSED,
    auditor_state.json or the purposes log). Same shape as the outreach job's status.json."""
    os.environ["SKILLMAXX_GUARD_STATE"] = str(guard_state)
    os.environ.setdefault("SKILLMAXX_OUTREACH_HOST", "mac")
    import guardlib  # noqa: E402  (reads SKILLMAXX_GUARD_STATE at call time)
    doc = guardlib.combined_status(now)
    doc["source"] = "mac outreach"
    return doc


def mac_selftest(state: Path, now: datetime, launchctl_runner=None, run: bool = True) -> dict:
    """Daily self-test on the Mac for the email and social rules. Returns the latest reports.
    With run=False it only reads the last heartbeat each side wrote (no tick)."""
    out = {}
    for name, cfg_file in (("email", "sendguard.json"), ("social", "social.json")):
        d = state / name
        if run:
            cfg = load_config(GROWTH, path=GROWTH / "guard" / cfg_file,
                              overrides={"state_dir": str(d), "status_path": str(d / "mac-status.json"),
                                         "jobs": mac_jobs() if name == "email" else {}})
            tick(cfg=cfg, launchctl_runner=launchctl_runner, now=now)
        out[name] = _read(d / "heartbeat_last.json")
    os.environ.pop("SENDGUARD_READONLY", None)
    return out


def merge(box: dict, mac: dict, now: datetime) -> dict:
    doc = dict(box) if box else {
        "schema_version": 1, "slug": "skillmaxx", "name": "SkillMaxx sponsor email", "owner": "SkillMaxx CEO",
        "business_key": "skillmaxx", "kind": "email", "state": "not_run",
        "line": "Safety check: SkillMaxx sponsor email has no box status yet (growth/guard/status.json not on master).",
        "telegram_line": "", "paused": False, "warnings": []}
    problems, warnings = [], list(doc.get("warnings") or [])
    hb_times = [doc.get("last_heartbeat_et") or ""]
    corpus = {"bad": 0, "still_blocked": 0, "good": 0}
    for name, rep in (mac or {}).items():
        if not rep:
            continue
        hb_times.append(rep.get("time_et") or "")
        problems += [f"{name}: {p}" for p in rep.get("problems") or []]
        c = rep.get("corpus") or {}
        corpus["bad"] += int(c.get("bad", 0)); corpus["still_blocked"] += int(c.get("blocked", 0))
        corpus["good"] += int(c.get("good", 0))
    if corpus["bad"]:
        doc["corpus"] = corpus
    latest = max([t for t in hb_times if t] or [""])
    doc["last_heartbeat_et"] = latest
    upd = doc.get("updated_et") or ""
    if box and upd:
        try:
            age = now - to_et(upd.replace(" ", "T"))
            if age > timedelta(days=3):
                warnings.append(f"box guard status is {age.days} days old (outreach routine has not committed it)")
        except Exception:
            pass
    doc["mac_selftest"] = {"time_et": latest, "problems": problems[:10]}
    name = doc.get("name", "SkillMaxx")
    if doc.get("state") not in ("paused", "tripped"):
        if problems or (warnings and doc.get("state") != "warn"):
            doc["state"] = "warn"
            doc["line"] = f"Safety check: {name} needs a look: {(problems or warnings)[0]}"
        elif doc.get("state") == "not_run" and latest:
            doc["state"] = "ok"
            doc["line"] = f"Safety check: {name} all good (last self-test {latest})."
    doc["warnings"] = warnings[:10]
    doc["copied_to_mac_et"] = now.strftime("%Y-%m-%d %H:%M:%S")
    txt = EMAIL_RE.sub("[address]", json.dumps(doc)).replace("@", "(at)")
    return json.loads(txt)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--box-status", required=True)
    ap.add_argument("--mac-outreach-status", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--state", required=True)
    ap.add_argument("--live-guard-state", default="", help="rebuild the Mac outreach status from this guard dir")
    ap.add_argument("--skip-selftest", action="store_true")
    a = ap.parse_args(argv)
    now = datetime.now(ET)
    state = Path(a.state).expanduser()
    try:
        mac = mac_selftest(state, now, run=not a.skip_selftest)
    except Exception as exc:
        mac = {"email": {"time_et": "", "problems": [f"self-test error: {type(exc).__name__}"]}}
    mac_out = _read(a.mac_outreach_status) if a.mac_outreach_status else {}
    if a.live_guard_state:
        try:
            mac_out = live_status(Path(a.live_guard_state).expanduser(), now)
        except Exception:
            pass  # fall back to the outreach job's own status.json
    box = pick_status(_read(a.box_status), mac_out)
    doc = merge(box, mac, now)
    out = Path(a.out).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, out)
    print(f"send guard status: {doc.get('state')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
