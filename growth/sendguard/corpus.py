"""Regression corpus: every real past mistake, replayed through the rules, must stay blocked.

guard/corpus.json:
  {"bad":  [{"id": "...", "why": "...", "message": {...}, "ctx": {...}, "expect": ["code", ...]}],
   "good": [{"id": "...", "message": {...}, "ctx": {...}}]}
Corpus files with real addresses stay local (gitignore guard/corpus.local.json); the committed
corpus uses example.com addresses and synthetic copy shaped like the real mistake.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import GuardConfig
from .rules import check_message, send_key, sha, to_et

ET = ZoneInfo("America/New_York")
DEFAULT_NOW = "2026-11-23T11:00:00-05:00"  # a Monday inside the usual window


def load(paths: list[Path]) -> dict:
    out = {"bad": [], "good": []}
    for p in paths:
        if p and Path(p).exists():
            doc = json.loads(Path(p).read_text(encoding="utf-8"))
            out["bad"] += doc.get("bad") or []
            out["good"] += doc.get("good") or []
    return out


def corpus_paths(cfg: GuardConfig) -> list[Path]:
    paths = []
    if cfg.corpus_path:
        paths.append(cfg.corpus_path)
        paths.append(cfg.corpus_path.with_name(cfg.corpus_path.stem + ".local.json"))
    return paths


def _ctx(case: dict) -> dict:
    c = dict(case.get("ctx") or {})
    c["now"] = to_et(c.get("now") or case.get("message", {}).get("sent_at") or DEFAULT_NOW)
    c["sent_keys"] = set(c.get("sent_keys") or [])
    c["suppressed"] = {sha(x) for x in (c.get("suppressed") or [])}
    if c.pop("already_sent", False):
        m = case.get("message") or {}
        c["sent_keys"].add(send_key(m, m.get("purpose") or ""))
    return c


def case_problems(cfg: GuardConfig, case: dict) -> set[str]:
    """Message cases go through the rules; event cases (bounce or 429 storms) through the spike check."""
    if case.get("events") is not None:
        from .auditor import spike_reason
        now = to_et((case.get("ctx") or {}).get("now") or DEFAULT_NOW)
        return {"spike_trips_pause"} if spike_reason(cfg, case["events"], now)[2] else set()
    return set(check_message(cfg, case.get("message") or {}, _ctx(case)))


def replay(cfg: GuardConfig, corpus: dict | None = None) -> dict:
    corpus = corpus if corpus is not None else load(corpus_paths(cfg))
    got_through, weakened, good_rejected = [], [], []
    for case in corpus.get("bad", []):
        probs = case_problems(cfg, case)
        if not probs:
            got_through.append(case.get("id", "?"))
        lost = sorted(set(case.get("expect") or []) - probs)
        if probs and lost:
            weakened.append(f"{case.get('id', '?')}: no longer flags {', '.join(lost)}")
    for case in corpus.get("good", []):
        probs = sorted(case_problems(cfg, case))
        if probs:
            good_rejected.append(f"{case.get('id', '?')}: {', '.join(probs)}")
    bad_n = len(corpus.get("bad", []))
    return {"bad": bad_n, "blocked": bad_n - len(got_through), "good": len(corpus.get("good", [])),
            "got_through": got_through, "weakened": weakened, "good_rejected": good_rejected}
