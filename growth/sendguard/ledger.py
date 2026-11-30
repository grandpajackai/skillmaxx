"""Local, gitignored send ledger. Stores hashes and counts only: no addresses, no bodies."""
from __future__ import annotations

import fcntl
import json
import os
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .rules import addr_of, send_key, sha, to_et

ET = ZoneInfo("America/New_York")


@contextmanager
def locked(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path) + ".lock", os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


class Ledger:
    def __init__(self, state_dir: Path):
        self.state_dir = Path(state_dir)
        self.sent = self.state_dir / "sent_ledger.jsonl"
        self.blocked = self.state_dir / "blocked.jsonl"
        self.suppress_file = self.state_dir / "suppressed.txt"  # sha of address or domain, one per line
        self.declined_file = self.state_dir / "declined.txt"

    def rows(self) -> list[dict]:
        if not self.sent.exists():
            return []
        out = []
        for line in self.sent.read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except Exception:
                continue
        return out

    def _hashes(self, path: Path) -> set[str]:
        if not path.exists():
            return set()
        return {x.strip() for x in path.read_text(encoding="utf-8").splitlines() if x.strip()}

    def suppressed(self) -> set[str]:
        return self._hashes(self.suppress_file)

    def suppress(self, address_or_domain: str, declined: bool = False) -> None:
        """Add an address or domain to the never-contact list (stored hashed)."""
        h = sha(address_or_domain)
        for path in ([self.suppress_file] + ([self.declined_file] if declined else [])):
            with locked(path):
                if h not in self._hashes(path):
                    with path.open("a", encoding="utf-8") as f:
                        f.write(h + "\n")

    def context(self, msg: dict, now: datetime | None = None) -> dict:
        now = to_et(now or datetime.now(ET))
        day = now.strftime("%Y-%m-%d")
        rows = self.rows()
        today = [r for r in rows if str(r.get("time_et", "")).startswith(day)]
        chan: dict[str, int] = {}
        for r in today:
            if r.get("channel"):
                chan[r["channel"]] = chan.get(r["channel"], 0) + 1
        a = addr_of(msg.get("to") or "")
        since = None
        if rows:
            try:
                last = datetime.strptime(rows[-1]["time_et"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=ET)
                since = (now - last).total_seconds() / 60
            except Exception:
                since = None
        return {
            "minutes_since_last": since,
            "now": now,
            "sent_today": len(today),
            "first_touch_today": sum(1 for r in today if r.get("purpose") == "outreach_first"),
            "channel_today": chan,
            "sent_keys": {r.get("key") for r in rows if r.get("key")},
            "suppressed": self.suppressed(),
            "declined": bool(a) and (sha(a) in self._hashes(self.declined_file)
                                     or sha(a.split("@", 1)[1]) in self._hashes(self.declined_file)),
        }

    def record(self, msg: dict, now: datetime | None = None, path: Path | None = None, problems=None) -> None:
        now = to_et(now or datetime.now(ET))
        purpose = msg.get("purpose") or ""
        row = {"time_et": now.strftime("%Y-%m-%d %H:%M:%S"), "purpose": purpose,
               "to": sha(addr_of(msg.get("to") or "")) if msg.get("to") else "",
               "channel": str(msg.get("channel") or ""), "key": send_key(msg, purpose) if purpose else ""}
        if problems is not None:
            row["problems"] = list(problems)
        target = path or self.sent
        with locked(target):
            with target.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
