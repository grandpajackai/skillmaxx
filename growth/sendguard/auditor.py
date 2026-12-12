"""The back door: re-check what actually went out. Read-only by contract.

The project supplies fetch_sent(since) -> list[msg] (read from its Sent folder, post log,
or the live post/page) and optionally fetch_events(since) -> list[{"type": "bounce"|"error"|
"rate_limited"|"auto_reply", "time_et": ...}]. Each msg needs a stable "id" and "sent_at".
On any rule problem, or a bounce/error spike, the pause switch trips.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timedelta
from typing import Callable, Iterable
from zoneinfo import ZoneInfo

from .config import GuardConfig
from .gate import READONLY_ENV
from .ledger import locked
from .pause import PauseSwitch, _atomic_write, unacked
from .rules import check_copy, check_recipient, in_window, redact, send_key, to_et
from . import status as status_mod

ET = ZoneInfo("America/New_York")
REPLY_SUBJECT_RE = re.compile(r"^\s*(?:re|fwd?)\s*:", re.I)
REPLY_HEADER_KEYS = ("in_reply_to", "inReplyTo", "references", "References", "In-Reply-To")


def is_human_reply(m: dict) -> bool:
    """True when a Sent message is clearly part of an existing thread: a Re:/Fwd:/Fw: subject
    (case-insensitive) or a reply header (inReplyTo / references) in the message dict."""
    if REPLY_SUBJECT_RE.match(m.get("subject") or ""):
        return True
    return any(m.get(k) for k in REPLY_HEADER_KEYS)


def skip_as_manual_reply(m: dict) -> bool:
    """A message the guard has no record of sending (fetch_sent sets logged=False) that is a threaded
    reply was written by a person in Zoho, not sent by the automation, so cold-email rules
    (duplicate_send, outside_window, quoted_text, caps) do not apply. Anything logged, any unlogged
    non-reply, and any caller that does not say (no "logged" key) is audited normally.
    Dec 10 2026: Brandon's manual Re: to Joel Griffith tripped the pause as a cold outreach_first."""
    return m.get("logged") is False and is_human_reply(m)


# Caps and duplicates are counted across what actually went out (state below), not from the ledger.


def _state(cfg: GuardConfig) -> dict:
    p = cfg.state_dir / "auditor_state.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"audited_ids": [], "day_counts": {}, "keys": {}}


def spike_reason(cfg: GuardConfig, events: Iterable[dict], now: datetime) -> tuple[int, int, str]:
    """(bounces, errors, reason). reason is "" unless a spike should trip the pause.
    A Buffer 429 storm counts as errors ("rate_limited"); one 429 alone is a quiet pause, not a trip."""
    hours = float(cfg.auditor.get("spike_window_hours", 24))
    win = now - timedelta(hours=hours)
    recent = [e for e in events if e.get("time_et") and to_et(e["time_et"]) >= win]
    bounces = sum(1 for e in recent if e.get("type") == "bounce")
    errors = sum(1 for e in recent if e.get("type") in {"error", "rate_limited"})
    if bounces >= int(cfg.auditor.get("bounce_spike", 3)):
        return bounces, errors, f"{bounces} bounces in the last {hours:g}h"
    if errors >= int(cfg.auditor.get("error_spike", 3)):
        return bounces, errors, f"{errors} send/post errors or rate limits in the last {hours:g}h"
    return bounces, errors, ""


def run_audit(cfg: GuardConfig, fetch_sent: Callable[[datetime | None], Iterable[dict]],
              fetch_events: Callable[[datetime | None], Iterable[dict]] | None = None,
              now: datetime | None = None) -> dict:
    os.environ[READONLY_ENV] = "1"  # this process may never send
    now = to_et(now or datetime.now(ET))
    pause = PauseSwitch(cfg.state_dir)
    sp = cfg.state_dir / "auditor_state.json"
    with locked(sp):
        st = _state(cfg)
        seen = set(st.get("audited_ids") or [])
        since = to_et(st["last_run_et"]) if st.get("last_run_et") else None
        violations: list[dict] = []
        checked = 0
        manual_replies = 0
        for m in fetch_sent(since) or []:
            mid = str(m.get("id") or "")
            if not mid or mid in seen:
                continue
            checked += 1
            if skip_as_manual_reply(m):
                manual_replies += 1
                seen.add(mid)
                continue
            purpose = m.get("purpose") or "outreach_first"
            pc = cfg.purposes.get(purpose, {})
            probs = set(check_copy(cfg, m, pc)) | set(check_recipient(cfg, m, purpose, {}))
            t = to_et(m.get("sent_at")) if m.get("sent_at") else None
            if t is not None:
                if "outside_window" not in set(pc.get("skip_checks") or []) and not in_window(cfg.rule("send_window"), t):
                    probs.add("outside_window")
                day = t.strftime("%Y-%m-%d")
                st["day_counts"][day] = st["day_counts"].get(day, 0) + 1
                cap = cfg.rule("daily_cap")
                if cap is not None and st["day_counts"][day] > int(cap):
                    probs.add("over_daily_cap")
            k = send_key(m, purpose)
            if cfg.rule("never_twice") and k in st["keys"]:
                probs.add("duplicate_send")
            st["keys"][k] = now.strftime("%Y-%m-%d")
            if m.get("approval") and purpose == "approved_oneoff":
                probs -= {"generic_inbox"}
            if probs:
                violations.append({"id": mid[-12:], "problems": sorted(probs)})
            seen.add(mid)
        events = list(fetch_events(since) if fetch_events else [])
        # Bounces already seen when the pause was last resumed do not count again (recount bug, Dec 8 2026).
        events = [e for e in events if e.get("type") != "bounce"] + unacked([e for e in events if e.get("type") == "bounce"], cfg.state_dir)
        bounces, errors, spike = spike_reason(cfg, events, now)
        warnings: list[str] = []
        tripped_reason = ""
        if violations:
            codes = sorted({c for v in violations for c in v["problems"]})
            tripped_reason = f"{len(violations)} message(s) that went out broke the rules: {', '.join(codes)}"
        elif spike:
            tripped_reason = spike
        elif bounces:
            warnings.append(f"{bounces} bounce(s) in the last day")
        if tripped_reason:
            pause.trip(tripped_reason, source="auto")
        st["audited_ids"] = list(seen)[-5000:]
        days = sorted(st["day_counts"])[-30:]
        st["day_counts"] = {d: st["day_counts"][d] for d in days}
        st["keys"] = {k: v for k, v in st["keys"].items() if v >= (days[0] if days else "")}
        st["last_run_et"] = now.isoformat()
        _atomic_write(sp, json.dumps(st) + "\n")
    report = {"time_et": now.strftime("%Y-%m-%d %H:%M:%S"), "checked": checked, "manual_replies_skipped": manual_replies, "violations": violations,
              "bounces_24h": bounces, "errors_24h": errors, "tripped": bool(tripped_reason),
              "reason": redact(tripped_reason), "warnings": warnings}
    _atomic_write(cfg.state_dir / "auditor_last.json", json.dumps(report, indent=2) + "\n")
    status_mod.write(cfg, now)
    return report
