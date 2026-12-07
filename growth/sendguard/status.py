"""Standard status file HQ reads: ~/.local/share/<slug>/send-guard.json (counts only, no addresses)."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import GuardConfig
from .pause import PauseSwitch, _atomic_write
from .rules import redact

ET = ZoneInfo("America/New_York")
SCHEMA_VERSION = 1


def read_json(path: Path) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return {}


def build(cfg: GuardConfig, now: datetime | None = None) -> dict:
    now = now or datetime.now(ET)
    sd = cfg.state_dir
    pause = PauseSwitch(sd)
    audit = read_json(sd / "auditor_last.json")
    hb = read_json(sd / "heartbeat_last.json")
    blocked_today = 0
    day = now.astimezone(ET).strftime("%Y-%m-%d")
    bl = sd / "blocked.jsonl"
    if bl.exists():
        blocked_today = sum(1 for line in bl.read_text(encoding="utf-8").splitlines() if f'"time_et": "{day}' in line)
    warnings = list(hb.get("warnings") or []) + list(audit.get("warnings") or [])
    info = pause.info()
    if pause.is_paused():
        state = "tripped" if info.get("by") == "auto" else "paused"
    elif hb.get("problems"):
        state = "warn"
    elif warnings:
        state = "warn"
    elif not hb:
        state = "not_run"
    else:
        state = "ok"
    who = cfg.name
    rec = info.get("recovery") or {}
    if state == "tripped" and rec:
        line = f"Safety check: {who} sending is STOPPED automatically. {info.get('reason', '')}".strip()
        if rec.get("escalate_to_brandon"):
            tg = f"{who}: sending stopped. Needs Brandon: {'; '.join(rec.get('escalation_reasons') or [])}."
        else:
            tg = (f"{who}: sending stopped by the safety check. The {rec.get('recovered_by', 'CEO agent')} recovers it "
                  "under section B: re-verify the queue, COO sign-off, then resume.")
    elif state == "tripped":
        line = f"Safety check: {who} sending is STOPPED automatically. {info.get('reason', '')}".strip()
        tg = f"{who}: sending stopped by the safety check. Look at HQ before resuming."
    elif state == "paused":
        line = f"Safety check: {who} sending is paused ({info.get('reason', 'by Brandon')})."
        tg = ""
    elif state == "warn":
        first = (hb.get("problems") or warnings or ["see the guard report"])[0]
        line = f"Safety check: {who} needs a look: {first}"
        tg = ""
    elif state == "not_run":
        line = f"Safety check: {who} is set up but the daily self-test has not run yet."
        tg = ""
    else:
        line = f"Safety check: {who} all good (last self-test {hb.get('time_et', '?')})."
        tg = ""
    corpus = hb.get("corpus") or {}
    return {
        "schema_version": SCHEMA_VERSION,
        "slug": cfg.slug,
        "name": cfg.name,
        "owner": cfg.owner,
        "business_key": cfg.business_key,
        "kind": cfg.kind,
        "state": state,
        "line": redact(line)[:300],
        "telegram_line": redact(tg)[:160],
        "paused": pause.is_paused(),
        "paused_by": info.get("by", ""),
        "pause_reason": redact(info.get("reason", ""))[:300],
        "recovery": {k: rec.get(k) for k in ("recovered_by", "needs_reverify", "needs_coo_signoff",
                                             "escalate_to_brandon", "escalation_reasons")} if rec else {},
        "last_audit_et": audit.get("time_et", ""),
        "last_heartbeat_et": hb.get("time_et", ""),
        "heartbeat_ok": bool(hb) and not hb.get("problems"),
        "corpus": {"bad": corpus.get("bad", 0), "still_blocked": corpus.get("blocked", 0),
                   "good": corpus.get("good", 0)},
        "blocked_today": blocked_today,
        "warnings": [redact(w)[:200] for w in warnings][:10],
        "updated_et": now.astimezone(ET).strftime("%Y-%m-%d %H:%M:%S"),
    }


def write(cfg: GuardConfig, now: datetime | None = None) -> dict:
    doc = build(cfg, now)
    try:
        _atomic_write(cfg.status_path, json.dumps(doc, indent=2) + "\n")
    except Exception:
        pass
    return doc
