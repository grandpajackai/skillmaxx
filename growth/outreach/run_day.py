#!/usr/bin/env python3
"""Weekday sponsor-outreach sender: ONE email per run, then exit. Refuses to send if the postal address is unset.

Usage (from the repo root or this directory):
  python3 growth/outreach/run_day.py --date 2026-11-30
  python3 growth/outreach/run_day.py --date 2026-11-30 --dry-run     # no lock, no Zoho, no send

Queue files (optional, all in growth/outreach/queue-YYYY-MM-DD/):
  jobs.json     — list of new pitches: [company, to, subject, name, why, source?]
                  or a dict with company, to, subject, body, purpose (outreach_first
                  or approved_oneoff with approval text)
  fu.json       — list of follow-ups: [company, to] (in-thread Re: of the original subject)
                  or {company, to, subject, new_thread: true, purpose?, body|body_file?}
                  for a first follow-up sent as a new thread (needed when the original
                  subject contains a $ price and would trip product_code_subject)
  replies.json  — explicit in-thread replies: {company, to, subject, purpose, body|body_file}
  plan.py       — may define NEW and FU in the same shapes if the JSON files are absent

Pacing (fix for the Nov 25-27 mid-sleep restarts, see growth/guard/README.md):
  * Each run sends at most one email and exits. There is no sleep inside the process;
    the routine wakes about every 15 minutes, 9 AM-5 PM ET on weekdays.
  * The last send time is persisted (~/.skillmaxx-guard/outreach_pacing.json, plus the
    sent_at values in growth/outreach/sent/*-email-results.json). A run refuses to send if
    the last send (or send attempt) was under 15 minutes ago, or before the randomized
    15-25 minute gap picked at the last send has passed. A 90-second slack covers send
    duration and launchd jitter so a 15-minute wake can still fire.
  * /tmp/skillmaxx_outreach.lock holds a flock plus the holder's PID and start time.
    A second run exits; a lock held over 20 minutes is reported as stale.

Every send goes through zoho_mail.send(purpose=...), i.e. the send guard
(growth/sendguard + growth/guard/sendguard.json): window, caps, 15-minute floor,
opt-out line, exact postal address, person inbox only, never twice, pause switch.
Generic and automated inboxes (info@, hello@, sales@, support@, team@, noreply...) are
dropped from the queue and recorded as "needs named contact". Allowed sponsor role inboxes
(partnerships@, collaborations@, partners@, sponsorships@...) go out after named contacts. The daily cap is 20 if
any bounce landed in the previous 7 days, otherwise the ramp cap (max 30). Follow-ups are
skipped when PIPELINE.csv is flagged bounced, opted-out / do-not-contact, declined, or
replied, and when the mailbox already has a reply from that domain. Explicit replies.json
jobs are the exception: they continue an existing Sent thread (including a narrow
exemption from the BLOCK list) and still honor opt-outs. At the end of every
run the read-only auditor re-checks the Sent folder and bounces (sendguard.tick) and
writes the counts-only growth/guard/status.json.
"""
from __future__ import annotations

import argparse, datetime as dt, fcntl, html, json, os, random, re, socket, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
GROWTH = ROOT / "growth"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(GROWTH / "scripts"))
sys.path.insert(0, str(GROWTH))

import lib
import outreach_config
import zoho_mail as z
import guardlib
from sendguard import Blocked

ET = ZoneInfo("America/New_York")
LOCK_PATH = os.environ.get("SKILLMAXX_OUTREACH_LOCK", "/tmp/skillmaxx_outreach.lock")
PACING_PATH = Path(os.environ.get("SKILLMAXX_OUTREACH_PACING", "~/.skillmaxx-guard/outreach_pacing.json")).expanduser()
MIN_GAP_MIN = lib.MIN_GAP_SEC // 60
STALE_LOCK_MIN = 20
PIPELINE = ROOT / "growth" / "sponsors" / "PIPELINE.csv"
REPO_SENT_DIR = HERE / "sent"
# The Mac job keeps its results outside its checkout (the checkout is fast-forwarded every run).
SENT_DIR = Path(os.environ.get("SKILLMAXX_OUTREACH_SENT_DIR") or REPO_SENT_DIR).expanduser()
# ONE committed file says which machine sends sponsor email: "box" (Grok routine) or "mac" (LaunchAgent).
SENDER_FILE = HERE / "SENDER"
REPO_STATUS = HERE.parent / "guard" / "status.json"
PS = "P.S. If you'd like the weekly install results yourself, the SkillMaxx newsletter is free: https://skillmaxx.gilventures.ai/newsletter/"
# Domains that already replied (or otherwise must not get a generic first touch or fu1 nudge).
# Explicit replies.json jobs may continue an existing Sent thread to that domain only.
BLOCK = ("kinde.com", "workos.com", "liveblocks.io")
# Guard codes that mean "nothing can go out this run" (vs. a problem with one recipient).
SYSTEMIC = {"paused", "read_only_process", "outside_window", "too_soon_after_last_send", "over_daily_cap",
            "over_first_touch_cap", "missing_postal_address", "missing_opt_out_line"}


def new_body(name, why, facts_line):
    return f"""Hi {name},

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers nightly in Claude Code, Codex, Grok Build, Cursor and Pi (public logs: https://skillmaxx.gilventures.ai/reports/latest/). {facts_line}

{why}

Honest ask: would you take a founding Newsletter slot at $19/issue ($59/mo for 4)? Locked 6 months for the first 10 sponsors. Always labeled Sponsored; money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

We launched in Oct 2026, so the audience is small (hence the price). You'd get a monthly report with real numbers, even small ones.

A one-line "not now" helps too.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

{PS}
"""


def fu1_body():
    import datetime as _dt
    _d = _dt.date.today()
    _sun = _d - _dt.timedelta(days=(_d.weekday() + 1) % 7)
    _wk = "%d-%02d" % _sun.isocalendar()[:2]
    return f"""Hi again, one nudge, then I'll leave you alone.

Since my last note we published this week's install scorecard: https://skillmaxx.gilventures.ai/reports/week/{_wk}/

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If sponsoring isn't a fit, a one-line "not now" is genuinely helpful, and so is "test this instead".

Brandon

{PS}
"""


def latest_facts_line():
    reports = ROOT / "src" / "_data" / "reports.json"
    if reports.is_file():
        try:
            data = json.loads(reports.read_text())
            latest = data.get("latest") or data
            passed = latest.get("passed") or latest.get("pass")
            total = latest.get("total") or latest.get("judgeable") or latest.get("runs")
            if passed is not None and total is not None:
                return f"Last night {passed} of {total} installs passed."
        except Exception:
            pass
    return "Nightly results are public on the reports page."


def load_json(path: Path, default):
    return json.loads(path.read_text()) if path.is_file() else default


def load_queue(day: str):
    qdir = HERE / f"queue-{day}"
    jobs = load_json(qdir / "jobs.json", None)
    fus = load_json(qdir / "fu.json", None)
    if jobs is None or fus is None:
        sys.path.insert(0, str(qdir))
        try:
            import plan  # type: ignore
        except ImportError:
            plan = None
        if jobs is None:
            jobs = list(getattr(plan, "NEW", []) or [])
        if fus is None:
            fus = list(getattr(plan, "FU", []) or [])
    return qdir, jobs or [], fus or []


def job_company(x) -> str:
    """Company name from a jobs.json / fu.json row (list) or a dict follow-up."""
    if isinstance(x, dict):
        return str(x.get("company") or "")
    return str(x[0])


def job_to(x) -> str:
    """Recipient from a jobs.json / fu.json row (list) or a dict follow-up."""
    if isinstance(x, dict):
        return str(x.get("to") or "")
    return str(x[1])



FREEMAIL_DOMAINS = {"gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com", "icloud.com",
                    "proton.me", "protonmail.com", "me.com", "aol.com", "pm.me"}


def exact_sent_to(messages: list, to: str) -> list:
    """Sent messages addressed to exactly this recipient."""
    want = (to or "").strip().lower()
    out = []
    for m in messages:
        found = re.findall(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", html.unescape(m.get("toAddress") or "").lower())
        if want and want in found:
            out.append(m)
    return out


def _recipients(messages: list) -> set:
    out = set()
    for m in messages:
        out.update(re.findall(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", html.unescape(m.get("toAddress") or "").lower()))
    return out


def prior_sent_conflict(x, sent: list, mine: list) -> str:
    """'' when a new first-touch may go out; otherwise why it is skipped as already contacted.

    Default: any earlier Sent message to the recipient's domain blocks a new first-touch. A recipient on a
    freemail domain (gmail.com, ...) shares that domain with unrelated people, so only an earlier send to the
    exact address blocks it.
    A dict job with "prior_role_inbox": "<role address>" is a fresh first note to a named founder at a
    company we only emailed at a role inbox (skill outreach-list-hygiene-and-bounce-recovery, section A).
    It is allowed only when the job's recipient is a different, person-class address and every earlier
    Sent message to that domain went to the named role address. Anything else (a prior send to this
    address, or to any other address at the domain) still blocks it.
    """
    role = (x.get("prior_role_inbox") or "").strip().lower() if isinstance(x, dict) else ""
    to = job_to(x).strip().lower()
    dom = to.split("@", 1)[1] if "@" in to else ""
    if not role:
        if dom in FREEMAIL_DOMAINS:
            return "already in Sent (this address)" if exact_sent_to(sent, to) else ""
        return "already in Sent" if mine else ""
    if role == to:
        return "prior_role_inbox equals recipient"
    if guardlib.inbox_class(to) != "person":
        return "founder first note needs a person inbox"
    if exact_sent_to(sent, to):
        return "already in Sent (this address)"
    if dom in FREEMAIL_DOMAINS:
        return ""
    role_dom = role.split("@", 1)[1] if "@" in role else ""
    if role_dom != dom:
        return "prior_role_inbox is on another domain"
    prior = _recipients(mine)
    if any(a != role for a in prior):
        return "already in Sent (another address at this domain)"
    return ""


def approved_generic(x) -> bool:
    """True when a job is a Brandon-approved one-off (generic inboxes allowed by the existing guard rule)."""
    return (
        isinstance(x, dict)
        and (x.get("purpose") or "") == "approved_oneoff"
        and len((x.get("approval") or "").strip()) >= 8
    )


def compose_new(x, facts_line: str = ""):
    """Build a first-touch: (subject, body with footer, purpose, approval).

    List rows stay on the standard new_body() template (purpose outreach_first).
    A dict with a body sends that letter as written (held pitches, bonus line included).
    Purpose defaults to outreach_first. approved_oneoff is allowed only when the job
    carries Brandon's approval text — the send guard already permits generic inboxes
    for that purpose; this file does not change the send guard.
    """
    if isinstance(x, dict):
        subj = (x.get("subject") or "").strip()
        raw = (x.get("body") or "").strip()
        if not subj or not raw:
            raise ValueError("new job dict needs subject and body")
        purpose = (x.get("purpose") or "outreach_first").strip()
        approval = (x.get("approval") or "").strip() or None
        if purpose == "approved_oneoff" and not approval:
            raise ValueError("approved_oneoff needs Brandon's approval text")
        return subj, lib.append_footer(raw), purpose, approval
    return x[2], lib.append_footer(new_body(x[3], x[4], facts_line)), "outreach_first", None


def compose_fu1(x, thread_msg, qdir: Path):
    """Build a first follow-up: (subject, body with footer, purpose, reply_to_mid).

    The default [company, to] row stays in the original thread with a Re: subject.
    A dict with new_thread=true and a price-free subject starts a new thread
    (reply_to_mid is None) so the guard's product_code_subject rule is not tripped
    by a Re: of a first-touch subject that contained a $ amount. The send guard
    is still applied unchanged.
    """
    if isinstance(x, dict) and x.get("new_thread"):
        subj = (x.get("subject") or "").strip()
        if not subj:
            raise ValueError("new_thread follow-up missing subject")
        if x.get("body") or x.get("body_file"):
            body = reply_letter(x, qdir)
        else:
            body = lib.append_footer(fu1_body())
        purpose = x.get("purpose") or "outreach_followup"
        return subj, body, purpose, None
    if not thread_msg:
        raise ValueError("in-thread follow-up needs the Sent message")
    subj = html.unescape(thread_msg.get("subject") or "")
    subj = subj if subj.lower().startswith("re:") else ("Re: " + subj if subj else "Re:")
    body = lib.append_footer(fu1_body())
    return subj, body, "outreach_followup", thread_msg["messageId"]


def load_replies(qdir: Path) -> list:
    """Explicit in-thread replies: [{company, to, subject, purpose, body|body_file}]."""
    return list(load_json(qdir / "replies.json", []) or [])


def reply_letter(item: dict, qdir: Path) -> str:
    """Body of a replies.json job, with the opt-out line and postal footer appended."""
    if item.get("body"):
        raw = item["body"]
    elif item.get("body_file"):
        name = str(item["body_file"])
        if not name or Path(name).is_absolute() or ".." in Path(name).parts:
            raise ValueError("invalid body_file")
        path = (qdir / name).resolve()
        if path.parent != qdir.resolve():
            raise ValueError("body_file outside queue dir")
        raw = path.read_text(encoding="utf-8")
    else:
        raise ValueError("reply missing body or body_file")
    return lib.append_footer(raw)


def latest_sent_to(messages: list, to: str):
    """Newest Sent message addressed to this recipient, or None."""
    needle = (to or "").lower()
    mine = [m for m in messages if needle in addrs(m)]
    if not mine:
        return None

    def _ts(m):
        try:
            return int(m.get("receivedTime") or 0)
        except (TypeError, ValueError):
            return 0

    return max(mine, key=_ts)



def inbound_match_key(to: str) -> str:
    """Key for the Sent / inbound-from-domain checks: the exact address on free-mail domains
    (gmail.com etc. are shared by strangers), otherwise the recipient's domain."""
    to = (to or "").strip().lower()
    dom = to.split("@", 1)[1] if "@" in to else ""
    return to if dom in FREEMAIL_DOMAINS else dom


def inbound_from_recipient(inbox: list, to: str) -> list:
    """Inbox/Spam messages from the recipient (free-mail: exact address) or its company domain."""
    key = inbound_match_key(to)
    return [
        m for m in inbox
        if key and key in (m.get("fromAddress") or "").lower()
        and "mailer-daemon" not in (m.get("fromAddress") or "").lower()
        and "postmaster" not in (m.get("fromAddress") or "").lower()
    ]


def addrs(m):
    return (m.get("toAddress") or "").lower()


# ---------------------------------------------------------------- lock (flock + PID)

def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except Exception:
        return False


def acquire_lock(path: str | None = None, now: dt.datetime | None = None):
    """(file handle, note) when acquired; (None, reason) when another run holds it.

    The lock file records {"pid", "started_et", "host"}. flock is released by the kernel when
    the holder dies, so a leftover file from a dead holder is reported and overwritten.
    """
    now = now or lib.now_et()
    path = path or LOCK_PATH
    fh = open(path, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.seek(0)
        info = _parse_lock(fh.read())
        fh.close()
        pid = info.get("pid")
        started = info.get("started_et")
        age = None
        if started:
            try:
                age = (now - dt.datetime.fromisoformat(started)).total_seconds() / 60
            except Exception:
                age = None
        if pid and not _pid_alive(int(pid)):
            return None, f"locked: recorded pid {pid} is not running but the flock is held (stale holder, e.g. a forked child); not sending"
        if age is not None and age > STALE_LOCK_MIN:
            return None, (f"STALE LOCK: pid {pid} has held {path} for {age:.0f} min (one send takes a few minutes). "
                          "It may be an old run_day.py sleeping between sends; check it before killing it. Not sending.")
        return None, f"locked by pid {pid or '?'} since {started or '?'}; not sending"
    fh.seek(0)
    prev = _parse_lock(fh.read())
    note = ""
    if prev.get("pid") and int(prev["pid"]) != os.getpid():
        note = f"previous holder pid {prev['pid']} (started {prev.get('started_et', '?')}) exited without clearing the lock"
    fh.seek(0)
    fh.truncate()
    fh.write(json.dumps({"pid": os.getpid(), "started_et": now.isoformat(), "host": socket.gethostname()}) + "\n")
    fh.flush()
    return fh, note


def _parse_lock(text: str) -> dict:
    text = (text or "").strip()
    if not text:
        return {}
    try:
        d = json.loads(text)
        return d if isinstance(d, dict) else {}
    except Exception:
        m = re.match(r"(\d+)", text)
        return {"pid": int(m.group(1))} if m else {}


def release_lock(fh) -> None:
    if not fh:
        return
    try:
        fh.seek(0)
        fh.truncate()
        fh.flush()
        fcntl.flock(fh, fcntl.LOCK_UN)
    finally:
        fh.close()


# ---------------------------------------------------------------- pacing (persisted last send)

def _parse_sent_at(s: str) -> dt.datetime | None:
    s = (s or "").replace(" ET", "").strip()
    if not s:
        return None
    try:
        t = dt.datetime.fromisoformat(s)
    except ValueError:
        try:
            t = dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None
    return t.replace(tzinfo=ET) if t.tzinfo is None else t.astimezone(ET)


def load_pacing(path: Path | None = None) -> dict:
    try:
        return json.loads(Path(path or PACING_PATH).read_text())
    except Exception:
        return {}


def save_pacing(doc: dict, path: Path | None = None) -> None:
    path = Path(path or PACING_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(doc, indent=1) + "\n")
    os.replace(tmp, path)


def last_send_from_results(sent_dir: Path | None = None, today: dt.date | None = None) -> dt.datetime | None:
    """Latest sent_at (any HTTP status: an attempt counts) in the last 3 days of results files."""
    today = today or lib.now_et().date()
    best = None
    for k in range(3):
        f = Path(sent_dir or SENT_DIR) / f"{(today - dt.timedelta(days=k)).isoformat()}-email-results.json"
        if not f.is_file():
            continue
        try:
            doc = json.loads(f.read_text())
        except Exception:
            continue
        for r in doc.get("sent") or []:
            t = _parse_sent_at(r.get("sent_at") or "")
            if t and (best is None or t > best):
                best = t
    return best


def sender_of_record() -> str:
    try:
        return SENDER_FILE.read_text().split()[0].strip().lower()
    except (OSError, IndexError):
        return ""


def sender_hold(host: str | None = None) -> str:
    """'' when this machine may send; otherwise why it must hold.

    Box and Mac can't both send: only the host named in growth/outreach/SENDER sends, and a host also
    holds while the OTHER machine's committed guard status (growth/guard/status.json) says paused.
    """
    host = host or guardlib.outreach_host()
    rec = sender_of_record()
    if rec not in ("box", "mac"):
        return f"no sender of record (growth/outreach/SENDER is {rec or 'missing'}); holding"
    if rec != host:
        return f"not the sender of record (SENDER={rec}, this host={host}); holding"
    st = load_json(REPO_STATUS, {})
    if st.get("paused") and (st.get("sender_host") or "box") != host:
        return f"the {st.get('sender_host') or 'box'} send guard is PAUSED (committed status.json); CEO agent recovers under section B"
    return ""


def last_send_all(today: dt.date) -> dt.datetime | None:
    """Latest sent_at across this machine's results and the committed repo results (the other sender)."""
    ts = [last_send_from_results(d, today) for d in {Path(SENT_DIR), Path(REPO_SENT_DIR)}]
    ts = [t for t in ts if t]
    return max(ts) if ts else None


def merge_repo_results(res: dict, day: str) -> int:
    """When results live outside the repo (Mac), fold in today's committed sends (from the box) so the
    daily cap, the never-twice check and the 20-minute floor count them. Returns rows added."""
    if Path(SENT_DIR).resolve() == Path(REPO_SENT_DIR).resolve():
        return 0
    other = load_json(Path(REPO_SENT_DIR) / f"{day}-email-results.json", {})
    have = {(r.get("company"), r.get("kind"), r.get("to")) for r in res["sent"]}
    n = 0
    for r in other.get("sent") or []:
        k = (r.get("company"), r.get("kind"), r.get("to"))
        if k not in have:
            res["sent"].append(dict(r, from_repo=True))
            have.add(k)
            n += 1
    return n


def pacing_check(now: dt.datetime, pacing: dict, results_last: dt.datetime | None) -> tuple[bool, str]:
    """(ok, reason). Refuse if the last send/attempt was < 15 min ago or before the picked random gap."""
    times = [results_last] + [_parse_sent_at(pacing.get(k) or "") for k in ("last_sent_at", "last_attempt_at")]
    times = [t for t in times if t]
    last = max(times) if times else None
    slack = getattr(lib, "GAP_SLACK_SEC", 90)
    if last:
        elapsed = (now - last).total_seconds()
        if elapsed < lib.MIN_GAP_SEC - slack:
            mins = elapsed / 60
            return False, f"too soon: last send {last.strftime('%H:%M')} ET was {mins:.0f} min ago (minimum {MIN_GAP_MIN})"
    nnb = _parse_sent_at(pacing.get("next_not_before") or "")
    if nnb and now + dt.timedelta(seconds=slack) < nnb:
        return False, f"too soon: next send allowed at {nnb.strftime('%H:%M')} ET (random 15-25 min gap)"
    return True, ""


def mark_attempt(now: dt.datetime, path: Path | None = None) -> dict:
    """Persist BEFORE the API call, so a run that dies mid-send still counts as a send."""
    doc = load_pacing(path)
    gap = lib.sleep_seconds()
    doc.update({"last_attempt_at": now.isoformat(), "next_not_before": (now + dt.timedelta(seconds=gap)).isoformat(),
                "pid": os.getpid()})
    save_pacing(doc, path)
    return doc


def mark_sent(now: dt.datetime, http: int, path: Path | None = None) -> None:
    doc = load_pacing(path)
    doc["last_result_http"] = http
    if http == 200:
        doc["last_sent_at"] = now.isoformat()
    save_pacing(doc, path)


# ---------------------------------------------------------------- read-only auditor feeds

def _html_text(s: str) -> str:
    s = re.sub(r"(?i)<br\s*/?>|</(?:div|p|li|tr)>", "\n", s or "")
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s)


def _msg_time(m: dict, now: dt.datetime | None = None) -> dt.datetime | None:
    """When a Zoho message was really sent/received, in ET.

    Use receivedTime (true epoch ms). Zoho's sentDateInGMT is NOT a true epoch for this account:
    on 2026-11-30 a send at 09:08:35 ET came back as sentDateInGMT = 17:08:35 ET (+8h), which made
    the auditor flag it outside_window and pause sending. sentDateInGMT is only a fallback when
    receivedTime is missing, and is ignored if it lies in the future.
    """
    now = now or lib.now_et()
    v = m.get("receivedTime")
    if v:
        try:
            return dt.datetime.fromtimestamp(int(v) / 1000, tz=ET)
        except Exception:
            pass
    v = m.get("sentDateInGMT")
    if v:
        try:
            t = dt.datetime.fromtimestamp(int(v) / 1000, tz=ET)
            if t <= now + dt.timedelta(minutes=5):
                return t
        except Exception:
            pass
    return None


def purpose_for_sent(rec: dict | None, subject: str = "", body: str = "") -> str:
    """Purpose the auditor should apply to a message already in Sent.

    When this host recorded the send, use that purpose. When the record is missing
    (the other host sent it), a Re:/Fwd: subject or a quoted reply-chain in the
    Sent copy is a follow-up, which may include thread quotes. Defaulting those
    to outreach_first false-trips quoted_text (Mac pause on 2026-12-01).
    """
    if rec and rec.get("purpose"):
        return rec["purpose"]
    subj = (subject or "").strip()
    if subj.lower().startswith(("re:", "fw:", "fwd:")):
        return "outreach_followup"
    from sendguard.rules import QUOTE_RE
    if body and QUOTE_RE.search(body):
        return "outreach_followup"
    return "outreach_first"


def _purpose_index(state_dir: Path) -> tuple[dict, dict]:
    by_mid, by_key = {}, {}
    f = Path(state_dir) / "purposes.jsonl"
    if f.is_file():
        for line in f.read_text().splitlines():
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("mid"):
                by_mid[str(r["mid"])] = r
            by_key[(r.get("to"), r.get("subj"))] = r
    return by_mid, by_key


def _ledger_keys_near(cfg, t, minutes: int = 30) -> set:
    """Keys of sent_ledger.jsonl rows written within 'minutes' of t (the guard's own record of a send)."""
    from sendguard.ledger import Ledger
    keys = set()
    for r in Ledger(cfg.state_dir).rows():
        try:
            rt = dt.datetime.strptime(r.get("time_et", ""), "%Y-%m-%d %H:%M:%S").replace(tzinfo=ET)
        except Exception:
            continue
        if r.get("key") and abs((rt - t).total_seconds()) <= minutes * 60:
            keys.add(r["key"])
    return keys


def make_fetch_sent(cfg):
    from sendguard.rules import addr_of, norm_subject, send_key, sha
    cutoff = _parse_sent_at(cfg.auditor.get("audit_from_et") or "")

    def fetch_sent(since):
        floor = max([t for t in (since, cutoff) if t] or [None]) if (since or cutoff) else None
        by_mid, by_key = _purpose_index(cfg.state_dir)
        out = []
        for m in z.list_folder("Sent", 200):
            t = _msg_time(m)
            if t is None or (floor and t < floor):
                continue
            to = html.unescape(m.get("toAddress") or "")
            subj = html.unescape(m.get("subject") or "")
            by_id = by_mid.get(str(m.get("messageId")))
            rec = by_id or by_key.get((sha(addr_of(to)), sha(norm_subject(subj))))
            try:
                body = _html_text(z.content(m["folderId"], m["messageId"]))
            except BaseException:
                body = ""
            purpose = purpose_for_sent(rec, subj, body)
            msg = {"id": str(m.get("messageId")), "sent_at": t.isoformat(), "purpose": purpose, "to": to,
                   "subject": subj, "body": body}
            # Did this guard send it? A purposes.jsonl row for this exact message id, or a sent_ledger.jsonl
            # row for the same recipient and purpose written at the time. The (to, subject) fallback above
            # is NOT proof: a manual Re: reply shares it with the cold email it answers (Dec 10 Joel pause).
            near = _ledger_keys_near(cfg, t)
            msg["logged"] = bool(by_id) or any(send_key(msg, p) in near for p in (cfg.purposes or {}))
            for k in ("inReplyTo", "references", "in_reply_to"):
                if m.get(k):
                    msg[k] = m[k]
            if rec and rec.get("approved") and purpose == "approved_oneoff":
                msg["approval"] = "recorded at send time"
            out.append(msg)
        return out
    return fetch_sent


def make_fetch_events(cfg):
    cutoff = _parse_sent_at(cfg.auditor.get("audit_from_et") or "")

    def fetch_events(since):
        ev = []
        for folder in ("Inbox", "Spam"):
            try:
                msgs = z.list_folder(folder, 200)
            except BaseException:
                continue
            for m in msgs:
                frm = (m.get("fromAddress") or "").lower()
                subj = (m.get("subject") or "").lower()
                t = _msg_time(m)
                if t is None or (cutoff and t < cutoff):
                    continue
                if ("mailer-daemon" in frm or "postmaster" in frm
                        or re.search(r"undeliver|delivery status notification|delivery has failed|returned mail|failure notice", subj)):
                    try:
                        body = _html_text(z.content(m["folderId"], m["messageId"]))
                    except BaseException:
                        body = ""
                    ev.append({"type": "bounce", "time_et": t.isoformat(), "subject": subj, "body": body,
                               "id": str(m.get("messageId") or "")})
        return ev
    return fetch_events


_RECOVERY_CACHE: dict = {}


def make_recovery_context(cfg):
    """Bounce notices (with bodies) + our send times for the bounce-recovery step. Read-only; cached per run."""
    def ctx():
        if "v" in _RECOVERY_CACHE:
            return _RECOVERY_CACHE["v"]
        events = make_fetch_events(cfg)(None)
        sent_times: list = []
        sent_index: dict = {}
        try:
            for m in z.list_folder("Sent", 400):
                t = _msg_time(m)
                if t is not None:
                    sent_times.append(t)
                for a in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", html.unescape(m.get("toAddress") or "")):
                    a = a.lower()
                    sent_index.setdefault(a.split("@", 1)[1], [])
                    if a not in sent_index[a.split("@", 1)[1]]:
                        sent_index[a.split("@", 1)[1]].append(a)
        except BaseException:
            pass
        _RECOVERY_CACHE["v"] = {"events": events, "sent_times": sent_times, "sent_index": sent_index}
        return _RECOVERY_CACHE["v"]
    return ctx


def run_guard_tick(now: dt.datetime | None = None) -> dict:
    """Auditor (at the end of every run) + daily self-test, then the counts-only status file. Never raises."""
    from sendguard.tick import tick
    try:
        cfg = guardlib.email_config(inject_postal=False)
        out = tick(cfg=cfg, fetch_sent=make_fetch_sent(cfg), fetch_events=make_fetch_events(cfg), now=now,
                   recovery_context=make_recovery_context(cfg))
    except BaseException as exc:  # zoho_mail uses sys.exit on API errors
        out = {"error": f"{type(exc).__name__}: {exc}"[:300]}
    finally:
        os.environ.pop("SENDGUARD_READONLY", None)
    try:
        guardlib.write_combined_status()
    except Exception as exc:
        out["status_error"] = f"{type(exc).__name__}"
    return out


# ---------------------------------------------------------------- one run

def needs_named_contact(to: str) -> str:
    """'' for a person's inbox or an allowed sponsor role inbox; otherwise why it was dropped."""
    kind = guardlib.inbox_class(to)
    if kind in ("person", "role"):
        return ""
    local = (to or "").split("@", 1)[0].lower()
    return f"needs named contact ({kind} inbox {local}@)"


def rank_jobs(jobs: list) -> list:
    """Carried-over jobs (dict with "carry_over": n) first, in n order; then named contacts,
    then allowed role inboxes (partnerships@, collaborations@...); stable."""
    order = {"person": 0, "role": 1}

    def key(x):
        carry = x.get("carry_over") if isinstance(x, dict) else None
        try:
            carry = int(carry) if carry is not None else None
        except (TypeError, ValueError):
            carry = None
        return (0, carry) if carry is not None else (1, order.get(guardlib.inbox_class(job_to(x)), 2))

    return sorted(jobs, key=key)


def mirror_hq_status() -> str:
    """Copy the LIVE guard state to the file Brandon HQ reads (~/.local/share/skillmaxx/send-guard.json) so a
    cleared pause or a fresh trip shows within one run, even on queue-empty and outside-window runs.
    Read-only on the guard (never touches PAUSED, auditor_state.json or work/); never sends; never raises."""
    if sys.platform != "darwin" and os.environ.get("SKILLMAXX_HQ_MIRROR") != "1":
        return "skipped (not a Mac)"
    try:
        base = Path(os.environ.get("SKILLMAXX_HQ_DIR") or "~/.local/share/skillmaxx").expanduser()
        sys.path.insert(0, str(HERE.parent / "scripts"))
        import send_guard_mac
        guard = os.environ.get("SKILLMAXX_GUARD_STATE") or "~/.skillmaxx-guard"
        rc = send_guard_mac.main(["--box-status", str(base / "send-guard-box.json"),
                                  "--live-guard-state", guard, "--skip-selftest",
                                  "--out", str(base / "send-guard.json"), "--state", str(base / "send-guard-state")])
        return f"rc={rc}"
    except BaseException as exc:  # never let the HQ copy break or mask a run
        return f"error {type(exc).__name__}"


def main(argv=None):
    try:
        return _main(argv)
    finally:
        if "--dry-run" not in (argv if argv is not None else sys.argv[1:]):
            print(json.dumps({"hq_status_mirror": mirror_hq_status()}), flush=True)


def _main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--date", default=dt.datetime.now(ET).strftime("%Y-%m-%d"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ramp-cap", type=int, default=lib.RAMP_CAP)
    ap.add_argument("--no-tick", action="store_true", help="skip the auditor/status step (tests)")
    args = ap.parse_args(argv)

    # Hold the batch before touching the lock or the mailbox.
    outreach_config.require_postal_address()

    qdir, new_jobs, fu_jobs = load_queue(args.date)
    new_jobs, fu_jobs = rank_jobs(new_jobs), rank_jobs(fu_jobs)
    replies = load_replies(qdir)
    res_path = Path(SENT_DIR) / f"{args.date}-email-results.json"
    res = load_json(res_path, {"date": args.date, "sent": [], "skipped": [], "bounces": [], "stopped": None})
    res.setdefault("needs_named_contact", [])
    res.setdefault("runs", [])
    merge_repo_results(res, args.date)

    def save():
        res_path.parent.mkdir(parents=True, exist_ok=True)
        res_path.write_text(json.dumps(res, indent=1) + "\n")

    rows = lib.load_pipeline(PIPELINE) if PIPELINE.is_file() else []
    today = dt.date.fromisoformat(args.date)
    cap = lib.daily_cap(today, lib.bounce_dates_from_pipeline(rows), args.ramp_cap)
    now = lib.now_et()

    if args.dry_run:
        gate = guardlib.email_gate()
        pacing = load_pacing()
        ok, why = pacing_check(now, pacing, last_send_all(now.date()))
        hold = sender_hold()
        addr = outreach_config.postal_address()
        print(f"DRY RUN date={args.date} (one send per run; no lock, no Zoho, no email)")
        print("hold lifted: yes")
        print(f"postal address: {addr}")
        print("footer:")
        print(lib.can_spam_footer(addr))
        print(f"daily cap: {cap}; sent today: {sum(1 for r in res['sent'] if r.get('http') == 200)}")
        print(f"pacing: {'ok to send now' if ok else why}")
        print(f"guard paused: {'YES' if gate.pause.is_paused() else 'no'}; in window now: {lib.in_send_window(now)}")
        print(f"host: {guardlib.outreach_host()}; sender of record: {sender_of_record() or 'missing'}; "
              f"{'HOLD: ' + hold if hold else 'this host may send'}")
        facts = latest_facts_line()
        for x in new_jobs:
            drop = "" if approved_generic(x) else needs_named_contact(job_to(x))
            if drop:
                print(f"  new  {job_company(x)}: DROP {drop}")
                continue
            try:
                subj, body, purpose, approval = compose_new(x, facts)
            except ValueError as exc:
                print(f"  new  {job_company(x)}: DROP {exc}")
                continue
            probs = z.check(job_to(x), subj, body, purpose=purpose, approval=approval, gate=gate, now=now)
            print(f"  new  {job_company(x)}: purpose={purpose}, guard {'ok' if not probs else ','.join(probs)}")
        for x in fu_jobs:
            drop = needs_named_contact(job_to(x))
            if drop:
                print(f"  fu1  {job_company(x)}: DROP {drop}")
                continue
            if isinstance(x, dict) and x.get("new_thread"):
                try:
                    subj, body, purpose, mid = compose_fu1(x, None, qdir)
                except ValueError as exc:
                    print(f"  fu1  {job_company(x)}: DROP {exc}")
                    continue
                probs = z.check(job_to(x), subj, body, purpose=purpose, gate=gate, now=now)
                print(f"  fu1  {job_company(x)}: new thread, mid={mid}, guard {'ok' if not probs else ','.join(probs)}")
                continue
            print(f"  fu1  {job_company(x)}: checked at send time (needs the Sent thread)")
        for item in replies:
            drop = needs_named_contact(item.get("to") or "")
            if drop:
                print(f"  reply {item.get('company')}: DROP {drop}")
                continue
            try:
                body = reply_letter(item, qdir)
            except ValueError as exc:
                print(f"  reply {item.get('company')}: DROP {exc}")
                continue
            subj = item.get("subject") or "Re: (looked up at send time)"
            purpose = item.get("purpose") or "outreach_followup"
            probs = z.check(item["to"], subj, body, purpose=purpose, gate=gate, now=now)
            print(f"  reply {item.get('company')}: guard {'ok' if not probs else ','.join(probs)}")
        print("No email sent.")
        return 0

    lock, note = acquire_lock(None, now)
    if not lock:
        print(note, flush=True)
        return 3 if "STALE" in note else 0
    run = {"pid": os.getpid(), "started_et": now.strftime("%Y-%m-%d %H:%M:%S"), "result": ""}
    if note:
        run["lock_note"] = note
    try:
        run["result"] = _one_send(args, res, save, rows, cap, new_jobs, fu_jobs, replies, qdir, now)
    finally:
        res["runs"].append(run)
        res["runs"] = res["runs"][-40:]
        save()
        if not args.no_tick:
            t = run_guard_tick()
            print(json.dumps({"guard": {k: t.get(k) for k in ("ran", "error")},
                              "status": (t.get("status") or {}).get("state")}), flush=True)
        release_lock(lock)
    print(json.dumps({"run": run["result"]}), flush=True)
    return 0


def _one_send(args, res, save, rows, cap, new_jobs, fu_jobs, replies, qdir, now) -> str:
    """At most ONE send. Returns a short result string; also sets res['stopped'] when the day is done."""
    if not lib.in_send_window(now):
        return "outside window (9 AM-5 PM ET weekdays)"
    gate = guardlib.email_gate()
    if gate.pause.is_paused():
        return "send guard PAUSED (CEO agent recovers under section B; needs Brandon only if flagged)"
    hold = sender_hold()
    if hold:
        return hold
    ok, why = pacing_check(now, load_pacing(), last_send_all(now.date()))
    if not ok:
        return why
    sent_ok = sum(1 for r in res["sent"] if r.get("http") == 200)
    if sent_ok >= cap:
        res["stopped"] = f"daily cap {cap}"
        return res["stopped"]
    if res.get("stopped", "") and str(res["stopped"]).startswith("HTTP"):
        return f"stopped earlier today: {res['stopped']}"

    facts = latest_facts_line()
    done = {(r["company"], r["kind"]) for r in res["sent"]} | {(r["company"], r["kind"]) for r in res["skipped"]}
    done |= {(r["company"], r["kind"]) for r in res["needs_named_contact"]}

    def skip(c, k, why):
        res["skipped"].append({"company": c, "reason": why, "kind": k})
        done.add((c, k))
        save()
        print({"skipped": c, "kind": k, "reason": why}, flush=True)

    def nextjob():
        for x in replies:
            if (x.get("company"), "reply") not in done:
                return ("reply", x)
        nn = sum(1 for r in res["sent"] if r.get("kind") == "new" and r.get("http") == 200)
        nf = sum(1 for r in res["sent"] if r.get("kind") == "fu1" and r.get("http") == 200)
        want_fu = nn >= 2 * (nf + 1)  # interleave 2 new, then 1 follow-up
        if want_fu:
            for x in fu_jobs:
                if (job_company(x), "fu1") not in done:
                    return ("fu1", x)
        for x in new_jobs:
            if (job_company(x), "new") not in done:
                return ("new", x)
        for x in fu_jobs:
            if (job_company(x), "fu1") not in done:
                return ("fu1", x)
        return None

    S = inbox = None
    while True:
        job = nextjob()
        if not job:
            res["stopped"] = "queue empty"
            return "queue empty"
        kind, x = job
        if kind == "reply":
            company, to = x.get("company") or "", x.get("to") or ""
        else:
            company, to = job_company(x), job_to(x)
        dom = to.split("@", 1)[1].lower() if "@" in to else ""

        drop = "" if (kind == "new" and approved_generic(x)) else needs_named_contact(to)
        if drop:
            res["needs_named_contact"].append({"company": company, "kind": kind, "reason": drop})
            done.add((company, kind))
            save()
            print({"needs_named_contact": company, "kind": kind}, flush=True)
            continue
        if PIPELINE.is_file() and kind == "fu1":
            reason = lib.should_skip_followup(lib.pipeline_row_for(rows, company, to))
            if reason:
                skip(company, kind, reason)
                continue
        if any(dom.endswith(b) for b in BLOCK) and kind != "reply":
            skip(company, kind, "blocklisted inbound thread")
            continue

        if S is None:
            S = z.list_folder("Sent", 400)
            inbox = z.list_folder("Inbox", 300) + z.list_folder("Spam", 100)
        # Free-mail domains (gmail.com etc.) are shared by strangers: match the exact address, not the domain.
        mkey = inbound_match_key(to)
        mine = [m for m in S if mkey in addrs(m)]
        others = inbound_from_recipient(inbox, to)
        opted = False
        for m in others:
            try:
                body = z.content(m["folderId"], m["messageId"])
            except BaseException:
                body = m.get("subject") or ""
            if lib.is_opt_out_text((m.get("subject") or "") + "\n" + body):
                opted = True
                if PIPELINE.is_file():
                    row = lib.pipeline_row_for(rows, company, to)
                    if row:
                        new_row = lib.mark_opted_out(row)
                        for i, r in enumerate(rows):
                            if r is row or (r.get("company") == row.get("company")
                                            and r.get("contact_detail") == row.get("contact_detail")):
                                rows[i] = new_row
                                break
                        lib.write_pipeline(PIPELINE, rows, list(rows[0].keys()))
                break
        if opted:
            skip(company, kind, "opt-out / do-not-contact reply")
            continue
        others = [m for m in others if not lib.is_opt_out_text(m.get("subject") or "")]
        if others and kind != "reply" and not (kind == "new" and all("mailer" in (m.get("fromAddress") or "") for m in others)):
            skip(company, kind, "inbound from domain")
            continue
        approval = None
        if kind == "reply":
            # BLOCK still applies to new/fu1. An explicit reply may continue only this recipient's Sent thread.
            m = latest_sent_to(S, to)
            if not m:
                skip(company, kind, "no existing Sent thread to reply in")
                continue
            subj = x.get("subject") or ""
            if not subj:
                prev = html.unescape(m.get("subject") or "")
                subj = prev if prev.lower().startswith("re:") else ("Re: " + prev if prev else "Re:")
            try:
                body = reply_letter(x, qdir)
            except ValueError as exc:
                skip(company, kind, str(exc))
                continue
            purpose, mid = (x.get("purpose") or "outreach_followup"), m["messageId"]
        elif kind == "new":
            prior = prior_sent_conflict(x, S, mine)
            if prior:
                skip(company, kind, prior)
                continue
            try:
                subj, body, purpose, approval = compose_new(x, facts)
            except ValueError as exc:
                skip(company, kind, str(exc))
                continue
            mid = None
        else:
            if len(mine) < 1:
                skip(company, kind, f"{len(mine)} in Sent, expected >=1")
                continue
            m = mine[0]
            age = (time.time() * 1000 - int(m["receivedTime"])) / 86400000
            if age < 7:
                skip(company, kind, "too recent")
                continue
            try:
                subj, body, purpose, mid = compose_fu1(x, m, qdir)
            except ValueError as exc:
                skip(company, kind, str(exc))
                continue

        problems = z.check(to, subj, body, purpose=purpose, approval=approval, gate=gate, now=lib.now_et())
        if problems:
            if SYSTEMIC & set(problems):
                return "send guard held the run: " + ",".join(problems)
            skip(company, kind, "send guard: " + ",".join(problems))
            continue

        t0 = lib.now_et()
        mark_attempt(t0)
        try:
            st, jr = z.send(to, subj, body, reply_to_mid=mid, purpose=purpose, approval=approval, gate=gate, now=t0)
        except Blocked as e:
            skip(company, kind, "send guard: " + ",".join(e.problems))
            return "send guard held the send: " + ",".join(e.problems)
        rec = {
            "company": company,
            "to": to,
            "subject": subj,
            "kind": kind,
            "purpose": purpose,
            "http": st,
            "zoho_messageId": (jr.get("data") or {}).get("messageId", ""),
            "sent_at": t0.strftime("%Y-%m-%d %H:%M:%S ET"),
            "via": "Zoho Mail API (send guard)",
        }
        mark_sent(t0, st)
        res["sent"].append(rec)
        save()
        print(rec, flush=True)
        if st == 429 or st >= 500:
            res["stopped"] = f"HTTP {st}"
            return f"stopped: HTTP {st}"
        return f"sent 1 ({kind} {company}, HTTP {st}); exiting, next run in ~15 min"


if __name__ == "__main__":
    sys.exit(main())
