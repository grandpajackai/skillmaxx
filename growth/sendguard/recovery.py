"""Bounce-pause recovery (skill: outreach-list-hygiene-and-bounce-recovery, section B).

After the auditor trips the pause on bounces, this module (run at the end of the same audit):
  1. classifies each bounce notice: hard | soft | block | delay | unknown
  2. suppresses hard-bounced recipient addresses (hashed, same list as `sendguard suppress`)
  3. rewrites the PAUSED file so it says the SkillMaxx CEO agent recovers it under section B
     (the script never resumes; resume stays a separate, explicit command)
  4. flags that a full re-verify of the remaining queue and a COO sign-off are needed
     (both done by agents, not by this script)
  5. escalates to Brandon ("needs Brandon") only for: a block/spam bounce, a 24h bounce rate
     >= 5%, a second pause within 7 days, or a fix that needs money or a new account.

It writes counts and hashed addresses only into recovery.json, plus one alerts.log line
(the guard's existing alert log). Stdlib only. Never sends anything.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .ledger import Ledger
from .pause import PauseSwitch, _atomic_write, unacked
from .rules import redact, sha

ET = ZoneInfo("America/New_York")

RECOVERY_OWNER = "SkillMaxx CEO agent"
POLICY = "outreach-list-hygiene-and-bounce-recovery section B"
RECOVERY_NOTE = ("Recovery: the SkillMaxx CEO agent recovers this pause under "
                 "outreach-list-hygiene-and-bounce-recovery section B (re-verify the remaining queue, "
                 "COO sign-off, then resume at the next allowed window).")

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
OUR_DOMAINS = ("gilventures.ai", "googlemail.com", "google.com", "zoho.com")

BLOCK_RE = re.compile(
    r"\bspam\b|blocked|blacklist|blocklist|policy|reputation|\b5\.7\.\d+|\b5\.4\.1\b.*(?:access denied|rejected)|"
    r"rejected by|banned|listed at|barracuda|spamhaus|poor sender",
    re.I,
)
HARD_RE = re.compile(
    r"does not exist|no such user|user unknown|unknown user|recipient (?:address )?rejected|address not found|"
    r"mailbox (?:unavailable|not found)|no mailbox|account (?:that you tried to reach )?(?:does not exist|disabled)|"
    r"group you tried to contact|domain (?:not found|doesn't exist|does not exist)|\b5\.1\.[0-36]\b|\b5\.2\.1\b",
    re.I,
)
DELAY_RE = re.compile(r"warning message only|\bdelayed\b|\bdelay\b(?!.*failed)", re.I)
SOFT_RE = re.compile(r"mailbox full|quota|temporar|try again later|host not reachable|\b4\.\d\.\d+\b", re.I)
GROUP_RE = re.compile(r"group you tried to contact \(([^)]+)\)", re.I)
FINAL_RECIPIENT_RE = re.compile(r"(?:Final|Original)-Recipient:\s*(?:rfc822;)?\s*<?([^\s<>;,]+@[^\s<>;,]+)", re.I)
NOT_DELIVERED_RE = re.compile(
    r"(?:wasn't delivered to|could not be delivered to|failed permanently[^:]*:|delivery to the following recipient[s]? failed[^:]*:?)\s*<?([^\s<>;,]+@[^\s<>;,]+)",
    re.I,
)


def _is_ours(addr: str) -> bool:
    dom = addr.split("@", 1)[-1].lower()
    return any(dom == d or dom.endswith("." + d) for d in OUR_DOMAINS) or addr.lower().startswith(("mailer-daemon", "postmaster"))


def extract_recipient(text: str, sent_index: dict[str, list[str]] | None = None) -> str:
    """Bounced recipient address (lowercase) or ''. sent_index maps domain -> addresses we sent to."""
    t = text or ""
    for rx in (FINAL_RECIPIENT_RE, NOT_DELIVERED_RE):
        for m in rx.finditer(t):
            a = m.group(1).strip(".").lower()
            if not _is_ours(a):
                return a
    g = GROUP_RE.search(t)
    if g:
        local = g.group(1).strip().lower()
        # Google Group notice: find the domain of the quoted original message.
        for a in EMAIL_RE.findall(t):
            a = a.strip(".").lower()
            if a.startswith(local + "@") and not _is_ours(a):
                return a
        # Or match against what we sent (address on that domain with this local part).
        for dom, addrs in (sent_index or {}).items():
            for a in addrs:
                if a.split("@", 1)[0] == local:
                    return a
    for a in EMAIL_RE.findall(t):
        a = a.strip(".").lower()
        if not _is_ours(a):
            return a
    return ""


def classify_bounce(text: str, subject: str = "") -> str:
    """hard | soft | block | delay | unknown."""
    t = f"{subject}\n{text or ''}"
    if BLOCK_RE.search(t) and not HARD_RE.search(t):
        return "block"
    if DELAY_RE.search(subject or "") or (DELAY_RE.search(t) and "Action: failed" not in t):
        return "delay"
    if HARD_RE.search(t):
        return "hard"
    if SOFT_RE.search(t):
        return "soft"
    return "unknown"


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


class Recovery:
    def __init__(self, state_dir: Path):
        self.state_dir = Path(state_dir)
        self.events_file = self.state_dir / "bounce_events.json"     # hashed bounce events seen
        self.pauses_file = self.state_dir / "pause_history.json"     # pause episodes (start/end)
        self.recovery_file = self.state_dir / "recovery.json"        # current recovery status
        self.alerts = self.state_dir / "alerts.log"

    # ---------------------------------------------------------- events
    def record_bounces(self, events: list[dict], sent_index: dict[str, list[str]] | None = None) -> list[dict]:
        """Classify bounce events ({time_et, subject, body}); store new ones hashed. Returns all stored."""
        stored = _load(self.events_file, [])
        seen = {e["id"] for e in stored}
        for ev in events:
            if ev.get("type") != "bounce":
                continue
            body = ev.get("body") or ""
            subj = ev.get("subject") or ""
            t = ev.get("time_et")
            t_s = t.isoformat() if isinstance(t, datetime) else str(t or "")
            rcpt = extract_recipient(body, sent_index)
            kind = classify_bounce(body, subj)
            eid = sha(f"{t_s}|{rcpt}|{subj}")
            if eid in seen:
                continue
            stored.append({"id": eid, "time_et": t_s, "recipient_sha": sha(rcpt) if rcpt else "",
                           "recipient": rcpt, "kind": kind})
            seen.add(eid)
        stored = sorted(stored, key=lambda e: e["time_et"])[-500:]
        _atomic_write(self.events_file, json.dumps(stored, indent=1) + "\n")
        return stored

    # ---------------------------------------------------------- pause episodes
    def track_pause(self, paused: bool, now: datetime) -> list[dict]:
        hist = _load(self.pauses_file, [])
        open_eps = [h for h in hist if not h.get("end_et")]
        if paused and not open_eps:
            hist.append({"start_et": now.isoformat(), "end_et": ""})
        if not paused and open_eps:
            for h in open_eps:
                h["end_et"] = now.isoformat()
        _atomic_write(self.pauses_file, json.dumps(hist, indent=1) + "\n")
        return hist

    def pauses_in_7d(self, now: datetime) -> int:
        hist = _load(self.pauses_file, [])
        win = now - timedelta(days=7)
        n = 0
        for h in hist:
            try:
                if datetime.fromisoformat(h["start_et"]) >= win:
                    n += 1
            except Exception:
                continue
        return n

    # ---------------------------------------------------------- main
    def after_audit(self, audit: dict, events: list[dict], sent_times: list[datetime], *,
                    now: datetime, sent_index: dict[str, list[str]] | None = None,
                    needs_money_or_account: bool = False) -> dict:
        pause = PauseSwitch(self.state_dir)
        stored = self.record_bounces(events, sent_index)
        hist = self.track_pause(pause.is_paused(), now)
        if not pause.is_paused():
            doc = {"paused": False, "updated_et": now.strftime("%Y-%m-%d %H:%M:%S")}
            if self.recovery_file.exists():
                prev = _load(self.recovery_file, {})
                if prev.get("paused"):
                    prev.update(doc)
                    _atomic_write(self.recovery_file, json.dumps(prev, indent=2) + "\n")
            return doc

        # Open pause episode start.
        start = None
        for h in hist:
            if not h.get("end_et"):
                try:
                    start = datetime.fromisoformat(h["start_et"])
                except Exception:
                    start = None
        win = now - timedelta(hours=24)
        recent = []
        for e in stored:
            try:
                if datetime.fromisoformat(e["time_et"]) >= win:
                    recent.append(e)
            except Exception:
                continue
        sent_24h = sum(1 for t in sent_times if t and t >= win)
        # Hard bounces below are still suppressed for every recent notice; counts and escalation use only
        # notices that arrived after the last resume (acknowledged ones were already handled).
        fresh = unacked(recent, self.state_dir)
        bounce_24h = len([e for e in fresh if e["kind"] != "delay"])
        rate = round(bounce_24h / sent_24h, 4) if sent_24h else (1.0 if bounce_24h else 0.0)

        ledger = Ledger(self.state_dir)
        suppressed_now = []
        for e in recent:
            if e["kind"] == "hard" and e.get("recipient"):
                before = ledger.suppressed()
                ledger.suppress(e["recipient"])
                if sha(e["recipient"]) not in before:
                    suppressed_now.append(e["recipient_sha"])

        kinds: dict[str, int] = {}
        for e in fresh:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1

        escalate = []
        if kinds.get("block"):
            escalate.append("block or spam complaint in a bounce")
        if rate >= 0.05:
            escalate.append(f"24h bounce rate {rate:.1%} (>= 5%)")
        pauses_7d = self.pauses_in_7d(now)
        if pauses_7d >= 2:
            escalate.append(f"{pauses_7d} pauses in the last 7 days")
        if needs_money_or_account:
            escalate.append("fix needs money or a new account")

        info = pause.info()
        reason = info.get("reason", "")
        recovery = {
            "policy": POLICY,
            "recovered_by": RECOVERY_OWNER,
            "needs_reverify": True,
            "needs_coo_signoff": True,
            "escalate_to_brandon": bool(escalate),
            "escalation_reasons": escalate,
            "bounce_classes_24h": kinds,
            "bounces_24h": bounce_24h,
            "sent_24h": sent_24h,
            "bounce_rate_24h": rate,
            "hard_bounces_suppressed_now": len(suppressed_now),
            "pauses_7d": pauses_7d,
        }
        new_info = dict(info)
        new_info["recovery"] = recovery
        new_info["resume_note"] = RECOVERY_NOTE
        if info.get("recovery") != recovery or info.get("resume_note") != RECOVERY_NOTE:
            _atomic_write(pause.path, json.dumps(new_info, indent=1) + "\n")

        who = "needs Brandon" if escalate else f"{RECOVERY_OWNER} recovers under section B"
        alert = (f"Send guard paused: {reason}. {who}. Needs re-verify of the remaining queue + COO sign-off. "
                 f"Hard bounces suppressed now: {len(suppressed_now)}. 24h bounce rate {rate:.1%} "
                 f"({bounce_24h}/{sent_24h}).")
        doc = {"paused": True, "pause_reason": redact(reason), **recovery, "alert": redact(alert),
               "updated_et": now.strftime("%Y-%m-%d %H:%M:%S")}
        prev = _load(self.recovery_file, {})
        skip = {"updated_et", "alert", "hard_bounces_suppressed_now"}
        if {k: v for k, v in prev.items() if k not in skip} != {k: v for k, v in doc.items() if k not in skip}:
            with self.alerts.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"time_et": now.strftime("%Y-%m-%d %H:%M:%S"), "level": "critical" if escalate else "warn",
                                    "source": "recovery", "summary": redact(alert)[:400]}) + "\n")
        _atomic_write(self.recovery_file, json.dumps(doc, indent=2) + "\n")
        return doc
