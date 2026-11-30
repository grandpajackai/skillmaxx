"""The front door. Put Gate.enforce() (or Gate.send()) inside the real send/post function.

Fails closed: a missing purpose, an unknown purpose, a pause, a read-only process,
a rule problem, or ANY error inside the gate itself blocks the message.
"""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

from .config import GuardConfig, load_config
from .ledger import Ledger
from .pause import PauseSwitch
from .rules import check_message, to_et

READONLY_ENV = "SENDGUARD_READONLY"


class Blocked(Exception):
    def __init__(self, problems: list[str]):
        self.problems = list(problems)
        super().__init__("send blocked: " + ", ".join(self.problems))


class Gate:
    def __init__(self, cfg: GuardConfig):
        self.cfg = cfg
        self.pause = PauseSwitch(cfg.state_dir)
        self.ledger = Ledger(cfg.state_dir)

    @classmethod
    def for_project(cls, project_dir: str | Path, **kw: Any) -> "Gate":
        return cls(load_config(project_dir, **kw))

    def check(self, msg: dict, now: datetime | None = None, ctx: dict | None = None) -> list[str]:
        """Problem codes for this message. Never raises: an internal error is a problem."""
        try:
            problems: list[str] = []
            if os.environ.get(READONLY_ENV) == "1":
                problems.append("read_only_process")
            if self.pause.is_paused():
                problems.append("paused")
            c = self.ledger.context(msg, now) if ctx is None else ctx
            if now is not None:
                c = {**c, "now": to_et(now)}
            problems += check_message(self.cfg, msg, c)
            return sorted(set(problems))
        except Exception as exc:  # fail closed
            return [f"gate_error:{type(exc).__name__}"]

    def enforce(self, msg: dict, now: datetime | None = None) -> None:
        problems = self.check(msg, now)
        if problems:
            try:
                self.ledger.record(msg, now, path=self.ledger.blocked, problems=problems)
            except Exception:
                pass
            raise Blocked(problems)

    def record_sent(self, msg: dict, now: datetime | None = None) -> None:
        self.ledger.record(msg, now)

    def send(self, msg: dict, send_fn: Callable[[dict], Any], now: datetime | None = None) -> Any:
        """enforce -> send_fn(msg) -> record. A send_fn error is re-raised and not recorded as sent."""
        self.enforce(msg, now)
        result = send_fn(msg)
        self.record_sent(msg, now)
        return result
