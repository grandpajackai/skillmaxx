"""Per-project guard config (guard/sendguard.json). Rules live here, code is shared."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DEFAULT_RULES: dict[str, Any] = {
    # timing
    "send_window": {"weekdays": [0, 1, 2, 3, 4], "start": "09:00", "end": "17:00", "tz": "America/New_York"},
    # volume
    "daily_cap": 30,
    "first_touch_cap": None,
    "per_channel_daily_cap": None,
    "min_minutes_between_sends": None,
    "allowed_channels": [],
    # recipients (email)
    "block_generic_inboxes": True,
    "generic_inbox_allowed_purposes": ["approved_oneoff"],
    "extra_generic_local_parts": [],
    "never_twice": True,
    "honor_suppression": True,
    # copy
    "block_placeholders": True,
    "block_scraped_text": True,
    "block_bad_greeting_names": True,
    "bad_greeting_names": [],
    "block_product_code_subjects": True,
    "block_quoted_text": True,
    "block_echo": True,
    "block_pricing": False,
    "allowed_dollar_phrases": [],
    "block_family_mentions": True,
    "banned_phrases": [],
    "required_phrases": [],
    "require_opt_out_line": False,
    "require_postal_address": False,
    "max_subject_chars": 90,
    "min_body_chars": 20,
    "max_body_chars": None,
    # auto replies
    "auto_reply_intents": ["interested", "question"],
}

DEFAULT_PURPOSES: dict[str, dict[str, Any]] = {
    "outreach_first": {"counts_as_first_touch": True},
    "outreach_followup": {},
    "auto_reply": {"needs_intent": True, "allow_quoted_text": False},
    "approved_oneoff": {"needs_approval": True, "skip_checks": ["scraped_text", "bad_greeting_name", "outside_window"]},
    "post": {},
}


@dataclass
class GuardConfig:
    project_dir: Path
    slug: str
    name: str
    owner: str
    kind: str  # "email" or "post"
    business_key: str
    rules: dict[str, Any]
    purposes: dict[str, dict[str, Any]]
    state_dir: Path
    status_path: Path
    auditor: dict[str, Any] = field(default_factory=dict)
    heartbeat: dict[str, Any] = field(default_factory=dict)
    jobs: dict[str, str] = field(default_factory=dict)
    stale_checks: list[dict[str, Any]] = field(default_factory=list)
    corpus_path: Path | None = None
    raw: dict[str, Any] = field(default_factory=dict)

    def rule(self, key: str, default: Any = None) -> Any:
        return self.rules.get(key, default)


def _expand(path: str, base: Path) -> Path:
    p = Path(str(path)).expanduser()
    return p if p.is_absolute() else (base / p)


def load_config(project_dir: str | Path, path: str | Path | None = None,
                overrides: dict[str, Any] | None = None) -> GuardConfig:
    project_dir = Path(project_dir).expanduser().resolve()
    cfg_path = Path(path) if path else project_dir / "guard" / "sendguard.json"
    raw: dict[str, Any] = json.loads(cfg_path.read_text(encoding="utf-8"))
    if overrides:
        raw = {**raw, **overrides}
    slug = str(raw.get("slug") or project_dir.name)
    rules = {**DEFAULT_RULES, **(raw.get("rules") or {})}
    purposes = {k: dict(v) for k, v in DEFAULT_PURPOSES.items()}
    for k, v in (raw.get("purposes") or {}).items():
        purposes[k] = {**purposes.get(k, {}), **(v or {})}
    allowed = raw.get("allowed_purposes")
    if allowed:
        purposes = {k: v for k, v in purposes.items() if k in set(allowed)}
    state_dir = _expand(raw.get("state_dir") or "guard/state", project_dir)
    status_path = _expand(raw.get("status_path") or f"~/.local/share/{slug}/send-guard.json", project_dir)
    corpus = raw.get("corpus_path", "guard/corpus.json")
    return GuardConfig(
        project_dir=project_dir,
        slug=slug,
        name=str(raw.get("name") or slug),
        owner=str(raw.get("owner") or ""),
        kind=str(raw.get("kind") or "email"),
        business_key=str(raw.get("business_key") or slug.replace("-", "_")),
        rules=rules,
        purposes=purposes,
        state_dir=state_dir,
        status_path=status_path,
        auditor={"interval_minutes": 30, "bounce_spike": 3, "error_spike": 3, "spike_window_hours": 24,
                 **(raw.get("auditor") or {})},
        heartbeat={"after_hour_et": 8, "stale_hours": 26, **(raw.get("heartbeat") or {})},
        jobs=dict(raw.get("jobs") or {}),
        stale_checks=list(raw.get("stale_checks") or []),
        corpus_path=_expand(corpus, project_dir) if corpus else None,
        raw=raw,
    )
