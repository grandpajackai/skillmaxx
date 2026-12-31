#!/usr/bin/env python3
"""Zoho Mail REST helper for skillmaxx@gilventures.ai. No secrets in this file.

Credentials are read from $ZOHO_CREDS (default /home/box/.skillmaxx-secrets/zoho_skillmaxx.json),
a JSON file with client_id, client_secret, refresh_token. Values are never printed.

Usage:
  zoho_mail.py folders                              list folders (incl. Spam) with ids
  zoho_mail.py list FOLDER [--limit N]              list messages in a folder (name or id)
  zoho_mail.py search "SEARCHKEY" [--limit N]       Zoho search syntax, e.g. "sender:weaviate.io"
  zoho_mail.py find TEXT [--folders Inbox,Spam,Sent] list messages whose from/to/subject contains TEXT
  zoho_mail.py content FOLDER_ID MESSAGE_ID         print a message body (html)
  zoho_mail.py send --purpose P --to A --subject S (--body-file F | --body TEXT) [--html] [--cc C]
                    [--approval TEXT] [--intent I --inbound-file F] [--dry-run]
  zoho_mail.py reply MESSAGE_ID --purpose P --to A --subject S (--body-file F | --body TEXT) [--html] [--dry-run]
       reply keeps MESSAGE_ID as the thread id. It POSTs a new message (no action=reply):
       Zoho's reply action appends the quoted thread after the pre-send check. The
       documented Send Email API has no In-Reply-To field and the reply API has no
       flag to suppress quoting, so the body the guard checked is the body Zoho sends.
       Threading uses the Re: subject the caller already set.

Sending is an outside action: only send what Brandon approved.
send() refuses to call the API while SKILLMAXX_POSTAL_ADDRESS is unset
(see growth/outreach/config.env). CLI --dry-run is allowed and does not send.

Send guard (growth/sendguard, rules in growth/guard/sendguard.json): send() and reply()
require a purpose (outreach_first | outreach_followup | outreach_final | auto_reply |
approved_oneoff) and go through Gate.send(), which holds the message on a pause
(~/.skillmaxx-guard/email/PAUSED), a broken rule, or any guard error. The raw Zoho POST
refuses to run unless the gate called it. CLI one-offs need --purpose approved_oneoff
--approval "Brandon's words"; auto replies need --intent and --inbound-file.
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request, html as htmlmod
from pathlib import Path

GROWTH = Path(__file__).resolve().parent.parent
if str(GROWTH) not in sys.path:
    sys.path.insert(0, str(GROWTH))
from sendguard import Blocked  # noqa: E402  (re-exported for callers: zoho_mail.Blocked)
from sendguard.rules import addr_of, norm_subject, recipient_kind, sha  # noqa: E402

PURPOSES = ("outreach_first", "outreach_followup", "outreach_final", "auto_reply", "approved_oneoff")
_GATE_PASS = object()  # only the gate's send function holds this; raw sends without it are refused


class ZohoSendError(Exception):
    """Zoho answered a send with a non-200. Not recorded as sent by the guard."""
    def __init__(self, status, payload):
        self.status, self.payload = status, payload
        super().__init__(f"Zoho send HTTP {status}")

CREDS = os.environ.get("ZOHO_CREDS", "/home/box/.skillmaxx-secrets/zoho_skillmaxx.json")
ACCOUNT = os.environ.get("ZOHO_ACCOUNT_ID", "7217576000000008002")
FROM = os.environ.get("ZOHO_FROM", "Brandon at SkillMaxx <skillmaxx@gilventures.ai>")
API = f"https://mail.zoho.com/api/accounts/{ACCOUNT}"
TOKEN_URL = "https://accounts.zoho.com/oauth/v2/token"
CACHE = os.path.join(os.path.dirname(CREDS), ".zoho_access_token.json")

def _http(method, url, body=None, headers=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try: return e.code, json.loads(txt)
        except Exception: return e.code, {"raw": txt[:500]}

def token(force=False):
    if not force and os.path.exists(CACHE):
        c = json.load(open(CACHE))
        if c.get("exp", 0) > time.time() + 60: return c["access_token"]
    c = json.load(open(CREDS))
    q = urllib.parse.urlencode({"refresh_token": c["refresh_token"], "client_id": c["client_id"],
                                "client_secret": c["client_secret"], "grant_type": "refresh_token"})
    st, j = _http("POST", f"{TOKEN_URL}?{q}")
    if st != 200 or "access_token" not in j:
        sys.exit(f"token refresh failed: HTTP {st} {j.get('error', '')}")
    fd = os.open(CACHE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"access_token": j["access_token"], "exp": time.time() + int(j.get("expires_in", 3600))}, f)
    return j["access_token"]

def call(method, path, body=None, params=None, _gate_pass=None):
    if method.upper() != "GET" and path.startswith("/messages") and _gate_pass is not _GATE_PASS:
        raise PermissionError("refused: Zoho sends must go through zoho_mail.send()/reply() and the send guard")
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for attempt in range(2):
        h = {"Authorization": "Zoho-oauthtoken " + token(force=attempt > 0), "Accept": "application/json"}
        if body is not None: h["Content-Type"] = "application/json"
        st, j = _http(method, url, body, h)
        if st != 401: return st, j
    return st, j

def folders():
    st, j = call("GET", "/folders")
    if st != 200: sys.exit(f"folders failed: HTTP {st} {j}")
    return j["data"]

def folder_id(name):
    if str(name).isdigit(): return str(name)
    for f in folders():
        if f["folderName"].lower() == name.lower() or f.get("folderType", "").lower() == name.lower():
            return f["folderId"]
    sys.exit(f"no folder {name}")

def list_folder(name, limit=200):
    fid, out, start = folder_id(name), [], 1
    while True:
        st, j = call("GET", "/messages/view", params={"folderId": fid, "start": start, "limit": min(100, limit - len(out)), "includeto": "true"})
        if st != 200: sys.exit(f"list failed: HTTP {st} {j}")
        d = j.get("data", []); out += d
        if len(d) < 100 or len(out) >= limit: return out
        start += 100

def search(key, limit=200):
    st, j = call("GET", "/messages/search", params={"searchKey": key, "limit": limit, "includeto": "true",
                                                    "receivedTime": int(time.time() * 1000) + 60000})
    if st != 200: sys.exit(f"search failed: HTTP {st} {j}")
    return j.get("data", [])

def content(fid, mid):
    st, j = call("GET", f"/folders/{fid}/messages/{mid}/content")
    if st != 200: sys.exit(f"content failed: HTTP {st} {j}")
    return j["data"].get("content", "")

def _body(a):
    b = open(a.body_file).read() if a.body_file else a.body
    if a.html: return b, "html"
    return b, "plaintext"

def _require_postal_address():
    outreach = Path(__file__).resolve().parent.parent / "outreach"
    outreach_s = str(outreach)
    if outreach_s not in sys.path:
        sys.path.insert(0, outreach_s)
    from outreach_config import require_postal_address
    require_postal_address()

def _gate():
    import guardlib
    return guardlib.email_gate()

# Zoho's documented reply API (POST /messages/{id}, action=reply) has no parameter
# to omit the quoted original. On 2026-12-31 that append happened after our
# pre-send check. The documented Send Email API (POST /messages) has no
# In-Reply-To / refHeader fields (those exist only on Save Draft). Replies
# therefore go out as a new message with the same content the guard checked.
ZOHO_REPLY_QUOTE_MARKER = "---- On Zoho reply path wrote ----"


def body_zoho_will_send(body, reply_to_mid=None, action=None):
    """Body Zoho will actually transmit.

    A new-message POST sends `body` unchanged. If a caller still sets
    action=reply, Zoho appends the quoted thread after this process returns,
    so the guard must see a quote marker before send.
    """
    text = body or ""
    if (action or "").lower() == "reply":
        if ZOHO_REPLY_QUOTE_MARKER not in text:
            text = text + "\n" + ZOHO_REPLY_QUOTE_MARKER + "\n"
    return text


def _raw_send(p, reply_to_mid, gate_pass):
    """The one function that POSTs mail to Zoho. Refuses unless called by the gate.

    Always POST /messages. reply_to_mid is ignored here so a leftover action=reply
    cannot make Zoho append quoted text after the guard check.
    """
    if gate_pass is not _GATE_PASS:
        raise PermissionError("refused: raw Zoho send called outside the send guard")
    if (p or {}).get("action") == "reply":
        raise PermissionError("refused: Zoho action=reply appends quoted thread after the send guard")
    path = "/messages"
    st, j = call("POST", path, p, _gate_pass=gate_pass)
    if st != 200:
        raise ZohoSendError(st, j)
    return st, j

def _remember_purpose(gate, msg, result):
    """Hashes only: lets the read-only auditor match a Sent message to the purpose it went out with."""
    try:
        mid = str(((result or (0, {}))[1].get("data") or {}).get("messageId") or "")
        row = {"mid": mid, "to": sha(addr_of(msg.get("to") or "")), "subj": sha(norm_subject(msg.get("subject") or "")),
               "purpose": msg.get("purpose"), "approved": bool(msg.get("approval")),
               "time_et": time.strftime("%Y-%m-%d %H:%M:%S")}
        d = gate.cfg.state_dir
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "purposes.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except Exception:
        pass

def send(to, subject, body, fmt="plaintext", cc=None, reply_to_mid=None, *, purpose,
         approval=None, intent=None, inbound_text=None, gate=None, now=None):
    """Send (or reply when reply_to_mid is set) through the send guard. purpose is required.

    Replies are posted as a new message so Zoho cannot append a quoted thread after
    the pre-send check. The guard runs on the body Zoho will send.
    Returns (http_status, json). Raises zoho_mail.Blocked when the guard holds the message.
    """
    _require_postal_address()
    if not purpose:
        raise Blocked(["missing_purpose"])
    if cc and purpose != "approved_oneoff":
        raise Blocked(["cc_needs_approved_oneoff"])
    if cc and any(recipient_kind(x) == "automated" for x in str(cc).split(",")):
        raise Blocked(["automated_inbox"])
    p = {"fromAddress": FROM, "toAddress": to, "subject": subject, "content": body, "mailFormat": fmt}
    if cc: p["ccAddress"] = cc
    # Do not set action=reply: Zoho would append the quoted thread after this check.
    checked = body_zoho_will_send(body, reply_to_mid, p.get("action"))
    msg = {"purpose": purpose, "to": to, "subject": subject, "body": checked, "kind": "email"}
    if approval: msg["approval"] = approval
    if intent: msg["intent"] = intent
    if inbound_text: msg["inbound_text"] = inbound_text
    g = gate or _gate()
    try:
        result = g.send(msg, lambda m: _raw_send(p, reply_to_mid, _GATE_PASS), now)
    except ZohoSendError as e:
        return e.status, e.payload
    _remember_purpose(g, msg, result)
    return result

def reply(mid, to, subject, body, fmt="plaintext", cc=None, *, purpose, approval=None, intent=None,
          inbound_text=None, gate=None, now=None):
    return send(to, subject, body, fmt, cc, reply_to_mid=mid, purpose=purpose, approval=approval,
                intent=intent, inbound_text=inbound_text, gate=gate, now=now)

def check(to, subject, body, *, purpose, approval=None, intent=None, inbound_text=None, gate=None, now=None,
          reply_to_mid=None, action=None):
    """Dry run: the guard's problem codes for this message. Never contacts Zoho.

    Pass reply_to_mid / action=reply only to simulate a Zoho reply POST; the check
    then runs on the body Zoho would send, including an appended quote marker.
    """
    if not purpose:
        return ["missing_purpose"]
    checked = body_zoho_will_send(body, reply_to_mid, action)
    msg = {"purpose": purpose, "to": to, "subject": subject, "body": checked, "kind": "email",
           "approval": approval or "", "intent": intent or "", "inbound_text": inbound_text or ""}
    return (gate or _gate()).check(msg, now)

def show(ms):
    for m in ms:
        t = time.strftime("%Y-%m-%d %H:%M", time.localtime(int(m.get("receivedTime") or m.get("sentDateInGMT") or 0) / 1000))
        print(f"{t}  f={m.get('folderId')} m={m.get('messageId')}  from={m.get('fromAddress')}  to={htmlmod.unescape(m.get('toAddress') or '')[:60]}  {m.get('subject')}")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("folders")
    p = sp.add_parser("list"); p.add_argument("folder"); p.add_argument("--limit", type=int, default=50)
    p = sp.add_parser("search"); p.add_argument("key"); p.add_argument("--limit", type=int, default=50)
    p = sp.add_parser("find"); p.add_argument("text"); p.add_argument("--folders", default="Inbox,Spam,Sent")
    p = sp.add_parser("content"); p.add_argument("fid"); p.add_argument("mid")
    for n in ("send", "reply"):
        p = sp.add_parser(n)
        if n == "reply": p.add_argument("mid")
        p.add_argument("--to", required=True); p.add_argument("--subject", required=True); p.add_argument("--cc")
        p.add_argument("--body"); p.add_argument("--body-file"); p.add_argument("--html", action="store_true"); p.add_argument("--dry-run", action="store_true")
        p.add_argument("--purpose", required=True, choices=PURPOSES)
        p.add_argument("--approval", default=""); p.add_argument("--intent", default=""); p.add_argument("--inbound-file")
    a = ap.parse_args()
    if a.cmd == "folders":
        for f in folders(): print(f"{f['folderId']}  {f['folderName']}  ({f.get('folderType', '')})")
    elif a.cmd == "list": show(list_folder(a.folder, a.limit))
    elif a.cmd == "search": show(search(a.key, a.limit))
    elif a.cmd == "find":
        t = a.text.lower()
        for fn in a.folders.split(","):
            show([m for m in list_folder(fn, 1000) if t in " ".join(str(m.get(k, "")) for k in ("fromAddress", "toAddress", "subject", "sender")).lower()])
    elif a.cmd == "content": print(content(a.fid, a.mid))
    else:
        body, fmt = _body(a)
        inbound = open(a.inbound_file).read() if a.inbound_file else ""
        if a.dry_run:
            probs = check(a.to, a.subject, body, purpose=a.purpose, approval=a.approval, intent=a.intent, inbound_text=inbound)
            print(f"DRY RUN {a.cmd} purpose={a.purpose} fmt={fmt} chars={len(body)} guard={'ok' if not probs else 'BLOCKED ' + ','.join(probs)}")
            return
        try:
            st, j = send(a.to, a.subject, body, fmt, a.cc, getattr(a, "mid", None), purpose=a.purpose,
                         approval=a.approval, intent=a.intent, inbound_text=inbound)
        except Blocked as e:
            sys.exit(f"HELD by the send guard: {', '.join(e.problems)}")
        print(f"HTTP {st} {j.get('status', {}).get('description', '')} messageId={j.get('data', {}).get('messageId', '')}")
        if st != 200: sys.exit(1)

if __name__ == "__main__":
    main()
