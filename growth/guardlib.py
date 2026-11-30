"""SkillMaxx wiring for the shared send guard (growth/sendguard, vendored from launch-kit).

One place that builds the email gate (Zoho) and the social gate (Bluesky, Buffer X/LinkedIn),
and writes the counts-only status file the Mac nightly copies into Brandon HQ.

State lives outside the repo clone: ~/.skillmaxx-guard/{email,social} (on the box
/home/box/.skillmaxx-guard). Tests point SKILLMAXX_GUARD_STATE at a temp dir.
Never sends or posts anything itself.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

GROWTH = Path(__file__).resolve().parent
if str(GROWTH) not in sys.path:
    sys.path.insert(0, str(GROWTH))

from sendguard import Blocked, Gate  # noqa: E402,F401
from sendguard.config import GuardConfig, load_config  # noqa: E402
from sendguard import status as status_mod  # noqa: E402
from sendguard.rules import EMAIL_RE, recipient_kind  # noqa: E402

ET = ZoneInfo("America/New_York")
EMAIL_CFG = GROWTH / "guard" / "sendguard.json"
SOCIAL_CFG = GROWTH / "guard" / "social.json"
COMBINED_STATUS = Path(os.environ.get("SKILLMAXX_GUARD_STATUS_OUT") or (GROWTH / "guard" / "status.json")).expanduser()
STATE_ENV = "SKILLMAXX_GUARD_STATE"

# Channels the social gate knows. Buffer channel ids (SkillMaxx org) map to these names.
BUFFER_CHANNELS = {
    "6adfb5c92f1f5ed648deaa83": "buffer:x",
    "6adfc4f12f1f5ed648df8e37": "buffer:linkedin",
    "6adfbe402f1f5ed648def519": "buffer:bluesky",  # not allowed: Bluesky posts go direct
}


def _overrides(sub: str, raw_path: Path) -> dict:
    base = os.environ.get(STATE_ENV)
    if not base:
        return {}
    d = Path(base).expanduser() / sub
    return {"state_dir": str(d), "status_path": str(d / "send-guard.json")}


def email_config(inject_postal: bool = True) -> GuardConfig:
    """Email rules. With inject_postal the exact approved postal address (config.env) is required."""
    cfg = load_config(GROWTH, path=EMAIL_CFG, overrides=_overrides("email", EMAIL_CFG))
    if inject_postal:
        sys.path.insert(0, str(GROWTH / "outreach"))
        from outreach_config import postal_address
        addr = postal_address()
        if addr:
            cfg.rules["postal_address"] = addr
    return cfg


def social_config() -> GuardConfig:
    return load_config(GROWTH, path=SOCIAL_CFG, overrides=_overrides("social", SOCIAL_CFG))


def email_gate() -> Gate:
    return Gate(email_config(inject_postal=True))


def social_gate() -> Gate:
    return Gate(social_config())


def inbox_class(address: str) -> str:
    """person | role | generic | automated | invalid, using the email rules' allowed role inboxes."""
    r = email_config(inject_postal=False).rules
    return recipient_kind(address, r.get("extra_generic_local_parts") or (), r.get("allowed_role_local_parts") or ())


def is_allowed_inbox(address: str) -> bool:
    """A person's inbox, or an allowed sponsor role inbox (partnerships@, collaborations@, ...)."""
    return inbox_class(address) in ("person", "role")


def is_person_inbox(address: str) -> bool:
    """True only for a person's inbox."""
    return inbox_class(address) == "person"


def post_msg(channel: str, text: str) -> dict:
    return {"purpose": "post", "channel": channel, "body": text or "", "kind": "post"}


def check_post(channel: str, text: str, queued: int | None = None, now: datetime | None = None) -> list[str]:
    """Problem codes for a public post (empty = OK). For Buffer, pass the channel's current queue size."""
    gate = social_gate()
    probs = list(gate.check(post_msg(channel, text), now))
    cap = gate.cfg.rule("buffer_max_queued_per_channel")
    if channel.startswith("buffer:") and cap is not None and queued is not None and int(queued) >= int(cap):
        probs.append("buffer_queue_full")
    return sorted(set(probs))


def _no_addresses(doc: dict) -> dict:
    txt = json.dumps(doc)
    if "@" in txt:
        txt = EMAIL_RE.sub("[address]", txt).replace("@", "(at)")
        doc = json.loads(txt)
    return doc


def outreach_host() -> str:
    """'box' or 'mac': which machine this process is (SKILLMAXX_OUTREACH_HOST overrides)."""
    h = (os.environ.get("SKILLMAXX_OUTREACH_HOST") or "").strip().lower()
    if h:
        return h
    return "mac" if sys.platform == "darwin" else "box"


def combined_status(now: datetime | None = None) -> dict:
    """Counts-only status for HQ: the email guard, with the social guard nested under "social"."""
    now = now or datetime.now(ET)
    email = status_mod.build(email_config(inject_postal=False), now)
    social = status_mod.build(social_config(), now)
    doc = dict(email)
    doc["sender_host"] = outreach_host()
    doc["social"] = {k: social.get(k) for k in ("state", "line", "paused", "paused_by", "pause_reason",
                                               "last_audit_et", "last_heartbeat_et", "corpus",
                                               "blocked_today", "warnings")}
    rank = {"ok": 0, "not_run": 1, "warn": 2, "paused": 3, "tripped": 4}
    if rank.get(social.get("state"), 0) > rank.get(email.get("state"), 0) and social.get("state") in {"paused", "tripped"}:
        doc["line"] = (doc.get("line") or "") + " " + (social.get("line") or "")
        if social.get("telegram_line"):
            doc["telegram_line"] = social["telegram_line"]
    doc["source"] = "box"
    return _no_addresses(doc)


def write_combined_status(path: Path | None = None, now: datetime | None = None) -> dict:
    doc = combined_status(now)
    p = Path(path or COMBINED_STATUS)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    return doc
