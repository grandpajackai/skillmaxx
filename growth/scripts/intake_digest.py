#!/usr/bin/env python3
"""Daily summary of pending SkillMaxx form submissions (Mac LaunchAgent com.gilventures.skillmaxx.intake-digest).

Why: every listing submission used to wake a Grok routine through the alert webhook. Now the box watcher
(skillmaxx-watch/watch.py poll_intake) only POSTs the webhook for sponsor/advertising forms; listing
("skill") submissions are marked seen there and reported here instead, once a day, for free.

Read-only: one GET /inbox on the intake worker. It never sends DELETE (clearing a record is done by the
CEO agent after the listing PR merges). No email, no Grok, no webhook. Counts and public fields only: a
submitter's email address is never written to the report (it says "email given: yes").

  python3 growth/scripts/intake_digest.py [--dry-run] [--notify] [--out-dir DIR] [--env FILE]

--dry-run prints today's summary and writes nothing. Files written otherwise, under --out-dir
(default ~/.local/share/skillmaxx/intake-digest): YYYY-MM-DD.md, latest.json (what HQ reads), state.json.
Exit 0 on success, 2 when the worker could not be read (a failure line is still written to latest.json).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
DEFAULT_BASE = "https://skillmaxx-intake.skillmaxx.workers.dev"
# Forms that still go to the Grok alert webhook through the box watcher (sponsor / advertising money).
WEBHOOK_KINDS = {"sponsor-inquiry", "sponsor-assets"}
DIGEST_KINDS = {"skill"}
KIND_LABEL = {"skill": "Listing submissions", "sponsor-inquiry": "Sponsor inquiries", "sponsor-assets": "Sponsor assets"}


def read_env(path: Path) -> dict:
    out = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            k, _, v = line.partition("=")
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and not k.startswith("#"):
                out[k] = v
    except OSError:
        pass
    return out


def fetch_inbox(base: str, token: str, opener=urllib.request.urlopen) -> list[dict]:
    """GET /inbox only. (The worker lists at most 50 records.)"""
    req = urllib.request.Request(f"{base.rstrip('/')}/inbox", method="GET", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/json", "User-Agent": "skillmaxx-digest/1.0"})
    with opener(req, timeout=25) as r:
        data = json.loads(r.read().decode("utf-8") or "{}")
    if not data.get("ok"):
        raise ValueError("inbox response not ok")
    return [x for x in (data.get("submissions") or []) if isinstance(x, dict) and str(x.get("id", "")).startswith("smx_")]


def et_str(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ET).strftime("%Y-%m-%d %H:%M ET")
    except Exception:
        return iso or ""


def host_of(url: str) -> str:
    try:
        return (urlparse(url).hostname or "").removeprefix("www.")
    except Exception:
        return ""


def item_of(rec: dict) -> dict:
    kind = str(rec.get("kind") or "")
    f = rec.get("fields") if isinstance(rec.get("fields"), dict) else {}
    if kind == "skill":
        label = f"{f.get('name', '?')}"
        extra = host_of(str(f.get("source_url") or ""))
        extra = f"{extra}" + (f", {f['category']}" if f.get("category") else "")
    elif kind == "sponsor-inquiry":
        label = str(f.get("company") or f.get("name") or "(no name)")
        extra = str(f.get("ad_type") or "")
    elif kind == "sponsor-assets":
        label = str(f.get("company") or f.get("name") or "(no name)")
        extra = str(f.get("slot") or "")
    else:
        label, extra = f"(unknown form {kind})", ""
    return {"id": str(rec["id"]), "kind": kind, "received_et": et_str(str(rec.get("receivedAt") or "")),
            "label": label[:120], "detail": extra[:160], "email_given": bool(f.get("email")),
            "alerted_by_webhook": kind not in DIGEST_KINDS}


def summarize(subs: list[dict], seen_before: set[str], now: datetime) -> dict:
    items = sorted((item_of(s) for s in subs), key=lambda i: i["received_et"], reverse=True)
    for i in items:
        i["new_since_last_digest"] = i["id"] not in seen_before
    by_kind: dict[str, int] = {}
    for i in items:
        by_kind[i["kind"]] = by_kind.get(i["kind"], 0) + 1
    return {
        "schema_version": 1, "ok": True, "generated_et": now.strftime("%Y-%m-%d %H:%M:%S ET"),
        "pending_total": len(items), "new_since_last_digest": sum(1 for i in items if i["new_since_last_digest"]),
        "pending_digest_only": sum(1 for i in items if not i["alerted_by_webhook"]),
        "by_kind": by_kind, "capped_at_50": len(items) >= 50, "items": items,
        "note": "Read-only. Records stay in the worker inbox until the CEO agent clears them after the listing PR merges.",
    }


def headline(doc: dict) -> str:
    if not doc.get("ok"):
        return f"Intake digest: could not read the intake worker ({doc.get('error', 'error')})."
    n, new = doc["pending_total"], doc["new_since_last_digest"]
    if n == 0:
        return "Intake digest: inbox empty, nothing waiting."
    return (f"Intake digest: {n} pending ({new} new since the last digest), "
            f"{doc['pending_digest_only']} listing submission(s) waiting for the CEO agent.")


def to_markdown(doc: dict) -> str:
    L = [f"# SkillMaxx intake digest, {doc['generated_et']}", "", headline(doc), ""]
    if not doc.get("ok"):
        return "\n".join(L) + "\n"
    for kind, count in sorted(doc["by_kind"].items()):
        L.append(f"- {KIND_LABEL.get(kind, kind)}: {count}")
    if doc["capped_at_50"]:
        L.append("- The worker lists at most 50 records; there may be more waiting.")
    L += ["", "| New | Received | Form | Name | Detail | Email given | Webhook-alerted |", "|---|---|---|---|---|---|---|"]
    for i in doc["items"]:
        L.append(f"| {'NEW' if i['new_since_last_digest'] else ''} | {i['received_et']} | {i['kind']} | "
                 f"{i['label'].replace('|', '/')} | {i['detail'].replace('|', '/')} | "
                 f"{'yes' if i['email_given'] else 'no'} | {'yes' if i['alerted_by_webhook'] else 'no (digest only)'} |")
    L += ["", doc["note"], f"Record ids: {', '.join(i['id'] for i in doc['items']) or 'none'}", ""]
    return "\n".join(L)


def notify(text: str) -> None:
    """Local macOS notification (counts only). Best effort; never fails the job."""
    if sys.platform != "darwin":
        return
    try:
        text = text.replace('"', "'").replace("\\", "")
        subprocess.run(["osascript", "-e", f'display notification "{text}" with title "SkillMaxx intake"'],
                       timeout=10, check=False, capture_output=True)
    except Exception:
        pass


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def main(argv=None, opener=urllib.request.urlopen, now: datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--env", default="~/.skillmaxx-secrets/intake.env")
    ap.add_argument("--out-dir", default="~/.local/share/skillmaxx/intake-digest")
    ap.add_argument("--dry-run", action="store_true", help="print the summary, write nothing")
    ap.add_argument("--notify", action="store_true", help="local macOS notification when something is pending")
    a = ap.parse_args(argv)
    now = now or datetime.now(ET)
    out = Path(a.out_dir).expanduser()
    state = {}
    try:
        state = json.loads((out / "state.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    env = read_env(Path(a.env).expanduser())
    rc = 0
    try:
        if not env.get("INTAKE_READ_TOKEN"):
            raise ValueError("read token missing")
        subs = fetch_inbox(env.get("INTAKE_BASE") or DEFAULT_BASE, env["INTAKE_READ_TOKEN"], opener)
        doc = summarize(subs, set(state.get("seen_ids") or []), now)
    except urllib.error.HTTPError as e:
        doc, rc = {"ok": False, "generated_et": now.strftime("%Y-%m-%d %H:%M:%S ET"), "error": f"HTTP {e.code}"}, 2
    except Exception as e:
        doc, rc = {"ok": False, "generated_et": now.strftime("%Y-%m-%d %H:%M:%S ET"), "error": type(e).__name__}, 2
    md = to_markdown(doc)
    print(md)
    if a.dry_run:
        print("(dry run: nothing written, nothing deleted)")
        return rc
    day = now.strftime("%Y-%m-%d")
    atomic_write(out / f"{day}.md", md)
    atomic_write(out / "latest.json", json.dumps(doc, indent=2) + "\n")
    if doc.get("ok"):
        atomic_write(out / "state.json", json.dumps({"seen_ids": [i["id"] for i in doc["items"]],
                                                     "last_digest_et": doc["generated_et"]}) + "\n")
    if a.notify and (not doc.get("ok") or doc.get("pending_total")):
        notify(headline(doc))
    return rc


if __name__ == "__main__":
    sys.exit(main())
