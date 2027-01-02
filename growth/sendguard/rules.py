"""The shared check library. Every check is a plain rule (no LLM, no network).

check_message(cfg, msg, ctx) -> sorted list of problem codes. Empty list = good.

msg keys (all optional except what a check needs):
  to, subject, body, purpose, channel, kind ("email"/"post"), sent_at (aware datetime or ISO),
  approval (Brandon's words, for approved_oneoff), inbound_text (what they wrote, for echo),
  intent (classifier label for auto replies), greeting_name (if the caller knows it)
ctx keys (filled by the gate from its ledger, or by a corpus case):
  now, sent_today, first_touch_today, channel_today {channel: n}, sent_keys (set of keys),
  minutes_since_last (minutes since the last recorded send),
  suppressed (set of sha256 of address/domain), declined (bool for this recipient)
Codes never contain message text or addresses, so they are safe to log.
"""
from __future__ import annotations

import hashlib
import re
from datetime import datetime
from typing import Any, Iterable
from zoneinfo import ZoneInfo

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

GENERIC_LOCAL_PARTS = {
    "info", "hello", "hi", "hey", "contact", "contactus", "support", "help", "helpdesk", "sales",
    "team", "admin", "office", "marketing", "press", "media", "pr", "partners", "partnerships",
    "customerservice", "customersupport", "customercare", "care", "service", "services", "orders",
    "order", "billing", "accounts", "shop", "store", "studio", "general", "enquiries", "inquiries",
    "enquiry", "inquiry", "mail", "email", "webmaster", "wholesale", "returns", "feedback", "jobs",
    "careers", "hr", "legal", "privacy", "security", "community", "social",
}
AUTOMATED_LOCAL_PARTS = {
    "noreply", "no-reply", "no_reply", "donotreply", "do-not-reply", "do_not_reply", "mailer-daemon",
    "postmaster", "bounce", "bounces", "notifications", "notification", "alerts", "automated", "auto",
    "daemon", "unsubscribe", "list", "newsletter", "news", "updates",
}

PLACEHOLDER_RE = re.compile(
    r"\{\{[^}]*\}\}|\{[a-z_]{3,30}\}|\[(?:first[ _]?name|name|company|brand|founder|contact|"
    r"postal address|address|your [a-z ]+|insert[^\]]*|todo[^\]]*|tbd)\]|<\s*insert[^>]*>|"
    r"\bTODO\b|\bTBD\b|\bXXX+\b|\bFIRST_?NAME\b|\bCOMPANY_?NAME\b|lorem ipsum|"
    r"123 main st|your (?:street|postal|mailing) address|address goes here|\bPLACEHOLDER\b",
    re.I)
SCRAPED_RE = re.compile(
    r"just a moment\.{0,3}|checking (?:if the site connection is secure|your browser)|enable javascript|"
    r"verify you are human|attention required|cloudflare|access denied|404 not found|page not found|"
    r"\b\d(?:\.\d)? out of 5 stars\b|[★☆]{2,}|\(\d[\d,]* reviews?\)|\b\d[\d,]* reviews\b|"
    r"add to (?:cart|bag)|skip to (?:main )?content|free shipping on (?:all )?orders|"
    r"sign in to your account|log ?in / sign ?up|accept (?:all )?cookies|we use cookies|"
    r"all rights reserved|©\s*\d{4}|founders?['’]? note|view all products",
    re.I)
GREETING_RE = re.compile(r"^\s*(?:hi|hey|hello|dear|good (?:morning|afternoon))[ ,]+([^\n,!:.]{1,40})[,!:.\n]",
                         re.I)
BAD_NAME_WORDS = {
    "login", "log in", "sign in", "signin", "account", "menu", "home", "shop", "cart", "bag", "search",
    "team", "there", "customer", "customers", "support", "info", "hello", "admin", "sales", "contact",
    "just a moment", "just a moment... team", "null", "none", "undefined", "nan", "user", "friend",
    "sir", "madam", "sir/madam", "owner", "founder", "the team", "website", "collection", "collections",
    "men", "women", "new arrivals", "sale",
}
PRODUCT_CODE_RE = re.compile(r"\b[A-Z]{1,5}[-_]?\d{3,}[A-Z0-9-]*\b|\b\d{5,}\b|\bSKU\b|\|\s*\w|\$\s*\d|\b(\w+) \1\b",
                             re.I)
# Keep every existing quote marker. SkillMaxx local patch 2026-12-31: Zoho threaded
# replies append a separator like
#   ---- On Tue, 08 Dec 2026 02:02:58 -0500 Alex <a@example.com> wrote ----
# which the older "wrote:" / ">" / "original message" / "From:/Sent:" patterns miss
# when the inner "wrote:" line is absent or reformatted. Do not loosen any pattern.
QUOTE_RE = re.compile(
    r"\bwrote:\s*$|^\s*>|-----\s*original message|^from: .+\n(?:sent|date): |"
    r"-{2,}\s*On\b.+\bwrote\b\s*-{2,}",
    re.I | re.M)
FAMILY_RE = re.compile(
    r"\b(?:my|our) (?:daughter|son|wife|husband|kids|children|family|little one|baby|newborn)\b|"
    r"\bas a (?:parent|dad|father|mom|mother)\b", re.I)
DOLLAR_RE = re.compile(r"\$\s*\d")
OPT_OUT_RE = re.compile(r"unsubscribe|opt[ -]?out|reply\s+[\"“']?(?:stop|no|remove)[\"”']?|"
                        r"not interested\?|don['’]t want (?:more|these) emails|let me know and i won['’]t", re.I)
POSTAL_RE = re.compile(
    r"\b\d{1,6}\s+[A-Za-z0-9.' -]{2,40}\s(?:st|street|ave|avenue|rd|road|blvd|boulevard|dr|drive|ln|lane|"
    r"way|ct|court|pl|place|pkwy|parkway|hwy|highway|ter|terrace|cir|circle)\b\.?|\bp\.?\s?o\.?\s+box\s+\d+",
    re.I)


def sha(value: str) -> str:
    return hashlib.sha256((value or "").strip().lower().encode("utf-8")).hexdigest()[:24]


def addr_of(value: str) -> str:
    m = EMAIL_RE.search(value or "")
    return m.group(0).lower() if m else ""


def redact(text: str) -> str:
    return EMAIL_RE.sub("[address]", text or "")


def norm_subject(s: str) -> str:
    s = re.sub(r"^\s*((re|fwd?|fw)\s*:\s*)+", "", s or "", flags=re.I)
    return re.sub(r"\s+", " ", s).strip().lower()


def to_et(t: Any, tz: str = "America/New_York") -> datetime | None:
    if t is None or t == "":
        return None
    if isinstance(t, str):
        t = datetime.fromisoformat(t.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=ZoneInfo(tz))
    return t.astimezone(ZoneInfo(tz))


def in_window(window: dict | None, t: datetime) -> bool:
    if not window:
        return True
    t = to_et(t, window.get("tz", "America/New_York"))
    hm = t.strftime("%H:%M")
    return t.weekday() in set(window.get("weekdays", [0, 1, 2, 3, 4])) and window["start"] <= hm < window["end"]


def recipient_kind(address: str, extra_generic: Iterable[str] = (), allowed_roles: Iterable[str] = ()) -> str:
    """automated | generic | role | person | invalid. Never guesses a better address.

    "role" = a shared inbox the project explicitly allows (rules.allowed_role_local_parts, e.g.
    partnerships@ for sponsor pitches). SkillMaxx local patch 2026-11-30; upstream to launch-kit.
    An address with a no-reply tag anywhere in the local part (partners+noreply@) is automated.
    """
    a = addr_of(address)
    if not a:
        return "invalid"
    local = a.split("@", 1)[0]
    base = re.split(r"[+]", local)[0]
    if base in AUTOMATED_LOCAL_PARTS or base.startswith(("noreply", "no-reply", "donotreply", "bounce")):
        return "automated"
    if re.search(r"no-?reply|donotreply|do-not-reply", local):
        return "automated"
    if base in {x.lower() for x in allowed_roles}:
        return "role"
    if base in GENERIC_LOCAL_PARTS or base in {x.lower() for x in extra_generic}:
        return "generic"
    return "person"


def greeting_name(body: str) -> str:
    m = GREETING_RE.search(body or "")
    return m.group(1).strip() if m else ""


def bad_greeting(name: str, extra: Iterable[str] = ()) -> bool:
    if not name:
        return False
    n = name.strip().lower().rstrip(".")
    if n in BAD_NAME_WORDS or n in {x.lower() for x in extra}:
        return True
    if SCRAPED_RE.search(name) or "..." in name or "@" in name:
        return True
    letters = re.sub(r"[^A-Za-z]", "", name)
    if len(letters) >= 3 and letters.isupper():  # "LOGIN", "KOIO"
        return True
    if re.search(r"\d|[|/\\<>{}\[\]]", name):
        return True
    return len(name.split()) > 3


def shingles(text: str, n: int = 8) -> set[str]:
    words = re.findall(r"[a-z0-9']+", (text or "").lower())
    return {" ".join(words[i:i + n]) for i in range(max(0, len(words) - n + 1))}


def is_echo(body: str, inbound: str, n: int = 8, share: float = 0.35) -> bool:
    """True if our reply mostly repeats their message back (the Made In failure)."""
    theirs = shingles(inbound, n)
    if not theirs:
        return False
    ours = shingles(body, n)
    if not ours:
        return False
    overlap = len(ours & theirs)
    return overlap >= 2 and (overlap / len(ours) >= share or overlap / len(theirs) >= 0.5)


def _list(v: Any) -> list:
    return list(v or [])


def check_copy(cfg, msg: dict, purpose_cfg: dict | None = None) -> list[str]:
    """Copy rules that apply to every message, whoever sends it."""
    r = cfg.rules
    p: list[str] = []
    skip = set((purpose_cfg or {}).get("skip_checks") or [])
    subject = msg.get("subject") or ""
    body = msg.get("body") or ""
    both = subject + "\n" + body
    if r.get("block_placeholders") and PLACEHOLDER_RE.search(both):
        p.append("unfilled_placeholder")
    if r.get("block_scraped_text") and "scraped_text" not in skip and SCRAPED_RE.search(both):
        p.append("scraped_text")
    if r.get("block_bad_greeting_names") and "bad_greeting_name" not in skip:
        name = msg.get("greeting_name") or greeting_name(body)
        if bad_greeting(name, _list(r.get("bad_greeting_names"))):
            p.append("bad_greeting_name")
    if (r.get("block_product_code_subjects") and "product_code_subject" not in skip and subject
            and PRODUCT_CODE_RE.search(subject)):
        p.append("product_code_subject")
    if subject and r.get("max_subject_chars") and len(subject) > int(r["max_subject_chars"]):
        p.append("subject_too_long")
    if r.get("block_quoted_text") and not (purpose_cfg or {}).get("allow_quoted_text") and QUOTE_RE.search(body):
        p.append("quoted_text")
    if r.get("block_echo") and msg.get("inbound_text") and is_echo(body, msg["inbound_text"]):
        p.append("echoes_sender")
    if r.get("block_pricing"):
        stripped = body
        for ok in _list(r.get("allowed_dollar_phrases")):
            stripped = stripped.replace(ok, "")
        if DOLLAR_RE.search(stripped):
            p.append("pricing_or_number")
    if r.get("block_family_mentions") and FAMILY_RE.search(body):
        p.append("family_mention")
    low = both.lower()
    if any(x.lower() in low for x in _list(r.get("banned_phrases"))):
        p.append("banned_phrase")
    if any(x.lower() not in low for x in _list(r.get("required_phrases"))):
        p.append("missing_required_phrase")
    if r.get("require_opt_out_line") and not OPT_OUT_RE.search(body):
        p.append("missing_opt_out_line")
    if r.get("require_postal_address"):
        exact = (r.get("postal_address") or "").strip()
        if exact:
            if exact.lower() not in body.lower():
                p.append("missing_postal_address")
        elif not POSTAL_RE.search(body):
            p.append("missing_postal_address")
    if r.get("min_body_chars") and len(body.strip()) < int(r["min_body_chars"]):
        p.append("body_too_short")
    if r.get("max_body_chars") and len(body) > int(r["max_body_chars"]):
        p.append("body_too_long")
    return p


def check_recipient(cfg, msg: dict, purpose: str, ctx: dict) -> list[str]:
    r = cfg.rules
    p: list[str] = []
    to = msg.get("to") or ""
    if cfg.kind == "post" and not to:
        return p
    kind = recipient_kind(to, _list(r.get("extra_generic_local_parts")), _list(r.get("allowed_role_local_parts")))
    if kind == "invalid":
        p.append("bad_recipient")
    elif kind == "automated":
        p.append("automated_inbox")
    elif kind == "generic" and r.get("block_generic_inboxes") and \
            purpose not in set(_list(r.get("generic_inbox_allowed_purposes"))):
        p.append("generic_inbox")
    if r.get("honor_suppression"):
        a = addr_of(to)
        sup = ctx.get("suppressed") or set()
        if a and (sha(a) in sup or sha(a.split("@", 1)[1]) in sup):
            p.append("suppressed_recipient")
        if ctx.get("declined"):
            p.append("after_a_no")
    return p


def send_key(msg: dict, purpose: str) -> str:
    """Never-twice key: recipient (or channel) + purpose family + subject (or text for posts)."""
    who = addr_of(msg.get("to") or "") or ("channel:" + str(msg.get("channel") or ""))
    fam = "first" if purpose == "outreach_first" else purpose
    what = norm_subject(msg.get("subject") or "") if msg.get("subject") else sha(msg.get("body") or "")
    if purpose == "outreach_first":
        what = ""  # one first touch per recipient, whatever the subject
    return sha(f"{who}|{fam}|{what}")


def check_volume_timing(cfg, msg: dict, purpose: str, purpose_cfg: dict, ctx: dict) -> list[str]:
    r = cfg.rules
    p: list[str] = []
    skip = set(purpose_cfg.get("skip_checks") or [])
    now = to_et(msg.get("sent_at") or ctx.get("now") or datetime.now(ZoneInfo("America/New_York")))
    if "outside_window" not in skip and not in_window(r.get("send_window"), now):
        p.append("outside_window")
    cap = r.get("daily_cap")
    if cap is not None and int(ctx.get("sent_today", 0)) >= int(cap):
        p.append("over_daily_cap")
    fcap = r.get("first_touch_cap")
    if fcap is not None and purpose_cfg.get("counts_as_first_touch") and int(ctx.get("first_touch_today", 0)) >= int(fcap):
        p.append("over_first_touch_cap")
    gap = r.get("min_minutes_between_sends")
    since = ctx.get("minutes_since_last")
    # 90s slack so a 15-minute LaunchAgent wake is not lost to send duration / launchd jitter.
    if gap is not None and since is not None and float(since) + 1.5 < float(gap):
        p.append("too_soon_after_last_send")
    chans = _list(r.get("allowed_channels"))
    if chans and str(msg.get("channel") or "") not in set(chans):
        p.append("channel_not_allowed")
    ccap = r.get("per_channel_daily_cap")
    if ccap is not None and msg.get("channel"):
        if int((ctx.get("channel_today") or {}).get(str(msg["channel"]), 0)) >= int(ccap):
            p.append("over_channel_cap")
    if r.get("never_twice") and send_key(msg, purpose) in (ctx.get("sent_keys") or set()):
        p.append("duplicate_send")
    return p


def check_message(cfg, msg: dict, ctx: dict | None = None) -> list[str]:
    """All rules for one message. Purpose rules first, then copy, recipient, volume and timing."""
    ctx = ctx or {}
    purpose = msg.get("purpose") or ""
    p: list[str] = []
    if not purpose:
        return ["missing_purpose"]
    if purpose not in cfg.purposes:
        return ["unknown_purpose"]
    pc = cfg.purposes[purpose]
    if pc.get("needs_approval") and len((msg.get("approval") or "").strip()) < 8:
        p.append("missing_approval")
    if pc.get("needs_intent") and (msg.get("intent") or "") not in set(cfg.rules.get("auto_reply_intents") or []):
        p.append("auto_reply_not_interested")
    p += check_copy(cfg, msg, pc)
    p += check_recipient(cfg, msg, purpose, ctx)
    p += check_volume_timing(cfg, msg, purpose, pc, ctx)
    return sorted(set(p))
