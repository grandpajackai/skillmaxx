"""One pause switch per project: guard/state/PAUSED.

Any sender checks it (through the gate). The auditor and heartbeat trip it on their own.
Clearing it needs an approval text, recorded in the alerts log (bounce pauses: CEO agent under section B). Clearing an alert never resumes.
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")


def now_s() -> str:
    return datetime.now(ET).strftime("%Y-%m-%d %H:%M:%S %Z")


ACK_FILE = "bounce_ack.json"


def bounce_ack_cutoff(state_dir: Path) -> datetime | None:
    """Time of the last resume. Bounce notices that arrived at or before it were seen (hard ones suppressed,
    queue re-verified, sign-off given) when the pause was cleared, so they never count toward a new spike."""
    try:
        doc = json.loads((Path(state_dir) / ACK_FILE).read_text(encoding="utf-8"))
        t = datetime.fromisoformat(str(doc["acked_through_et"]))
        return t if t.tzinfo else t.replace(tzinfo=ET)
    except Exception:
        return None


def unacked(events, state_dir: Path, key: str = "time_et"):
    """Events whose bounce notice arrived after the last resume (all of them when there was no resume)."""
    cut = bounce_ack_cutoff(state_dir)
    if cut is None:
        return list(events)
    out = []
    for e in events:
        try:
            t = e.get(key)
            t = datetime.fromisoformat(t.replace("Z", "+00:00")) if isinstance(t, str) else t
            if t is not None and t.tzinfo is None:
                t = t.replace(tzinfo=ET)
            if t is None or t > cut:
                out.append(e)
        except Exception:
            out.append(e)  # unreadable time: keep counting it (fail safe)
    return out


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


class PauseSwitch:
    def __init__(self, state_dir: Path):
        self.state_dir = Path(state_dir)
        self.path = self.state_dir / "PAUSED"
        self.log = self.state_dir / "alerts.log"

    def is_paused(self) -> bool:
        return self.path.exists()

    def info(self) -> dict:
        if not self.path.exists():
            return {}
        try:
            return json.loads(self.path.read_text(encoding="utf-8") or "{}")
        except Exception:
            return {"by": "unknown", "reason": "pause file present (unreadable)"}

    def _log(self, entry: dict) -> None:
        self.state_dir.mkdir(parents=True, exist_ok=True)
        with self.log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"time_et": now_s(), **entry}) + "\n")

    def trip(self, reason: str, source: str = "auto") -> None:
        """Pause everything. Keeps the first reason if already paused."""
        from .rules import redact
        reason = redact(reason)[:300]
        if not self.path.exists():
            _atomic_write(self.path, json.dumps({"by": source, "reason": reason, "time_et": now_s()}) + "\n")
        self._log({"level": "critical", "source": source, "summary": f"paused: {reason}"})

    def pause(self, reason: str, by: str = "brandon") -> None:
        self.trip(reason, source=by)

    def resume(self, approval: str, now: datetime | None = None) -> None:
        """Resume. The approval text is required and logged. After a bounce pause the SkillMaxx CEO agent
        resumes under outreach-list-hygiene-and-bounce-recovery section B once the queue is re-verified and the
        COO has signed off; Brandon is needed only when the recovery flags escalate_to_brandon."""
        if len((approval or "").strip()) < 8:
            raise ValueError("resume needs Brandon's words, e.g. --approval 'Brandon: resume, 11/25 9:10 AM'")
        # Acknowledge every bounce notice that exists right now: the 24h window must not re-trip on them.
        _atomic_write(self.state_dir / ACK_FILE, json.dumps(
            {"acked_through_et": (now or datetime.now(ET)).isoformat(), "by": "resume"}) + "\n")
        if self.path.exists():
            self.path.unlink()
        from .rules import redact
        self._log({"level": "info", "source": "brandon", "summary": "resumed", "approval": redact(approval)[:200]})
