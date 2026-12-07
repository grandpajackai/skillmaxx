"""Run the auditor and heartbeat from a job that already exists (no new LaunchAgent).

Call tick() at the end of the project's existing scheduled job (poster, daily run, watchdog).
It runs the auditor when its interval has passed and the heartbeat once a day after
heartbeat.after_hour_et. It never raises: a guard error is logged and shown on HQ, and the
host job carries on. It never sends.
"""
from __future__ import annotations

import json
import traceback
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable, Iterable
from zoneinfo import ZoneInfo

from .auditor import run_audit
from .config import GuardConfig, load_config
from .heartbeat import run_heartbeat
from .pause import _atomic_write
from .rules import to_et
from . import status as status_mod

ET = ZoneInfo("America/New_York")


def _stamps(cfg: GuardConfig) -> dict:
    try:
        return json.loads((cfg.state_dir / "tick.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def due(cfg: GuardConfig, now: datetime) -> dict:
    st = _stamps(cfg)
    audit_due = True
    if st.get("audit_et"):
        audit_due = now - to_et(st["audit_et"]) >= timedelta(minutes=float(cfg.auditor.get("interval_minutes", 30)))
    hb_due = (now.hour >= int(cfg.heartbeat.get("after_hour_et", 8))
              and st.get("heartbeat_day") != now.strftime("%Y-%m-%d"))
    return {"audit": audit_due, "heartbeat": hb_due}


def tick(project_dir: str | Path | None = None, *, cfg: GuardConfig | None = None,
         fetch_sent: Callable | None = None, fetch_events: Callable | None = None,
         extra_checks: Callable[[], Iterable[str]] | None = None,
         launchctl_runner: Callable[[], str] | None = None,
         now: datetime | None = None, force: bool = False,
         recovery_context: Callable[[], dict] | None = None) -> dict:
    out: dict = {"ran": []}
    try:
        cfg = cfg or load_config(project_dir)
        now = to_et(now or datetime.now(ET))
        d = due(cfg, now)
        st = _stamps(cfg)
        if fetch_sent and (force or d["audit"]):
            out["audit"] = run_audit(cfg, fetch_sent, fetch_events, now)
            st["audit_et"] = now.isoformat()
            out["ran"].append("audit")
        if force or d["heartbeat"]:
            out["heartbeat"] = run_heartbeat(cfg, now, launchctl_runner, extra_checks)
            st["heartbeat_day"] = now.strftime("%Y-%m-%d")
            out["ran"].append("heartbeat")
        _atomic_write(cfg.state_dir / "tick.json", json.dumps(st) + "\n")
        try:
            from .recovery import Recovery
            ctx = recovery_context() if recovery_context else {}
            out["recovery"] = Recovery(cfg.state_dir).after_audit(
                out.get("audit") or {}, list(ctx.get("events") or []), list(ctx.get("sent_times") or []),
                now=now, sent_index=ctx.get("sent_index"))
        except Exception as exc:
            out["recovery_error"] = f"{type(exc).__name__}: {exc}"[:300]
        out["status"] = status_mod.write(cfg, now)
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"
        try:
            if cfg is not None:
                with (cfg.state_dir / "alerts.log").open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"level": "warn", "source": "tick", "summary": out["error"][:300],
                                        "trace": traceback.format_exc()[-800:]}) + "\n")
        except Exception:
            pass
    return out
