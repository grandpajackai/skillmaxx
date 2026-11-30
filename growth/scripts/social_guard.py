#!/usr/bin/env python3
"""Send guard for SkillMaxx posts that do not go through a script: X and LinkedIn via the
Grok Buffer connector (create_post). Rules: growth/guard/social.json. Never posts anything.

The Buffer routine runs this BEFORE every Buffer create_post and only posts on exit 0,
then records the post AFTER the connector call succeeded:

  python3 growth/scripts/social_guard.py check  --channel buffer:x --text-file post.txt --queued N --due 2026-12-02T09:30:00-05:00
  python3 growth/scripts/social_guard.py record --channel buffer:x --text-file post.txt --due 2026-12-02T09:30:00-05:00
  python3 growth/scripts/social_guard.py status

--channel takes buffer:x | buffer:linkedin | bluesky, or a SkillMaxx Buffer channel id.
--queued is how many posts that Buffer channel already has queued (free plan: at most 10).
Bluesky through Buffer and Instagram are not allowed channels (held as channel_not_allowed).
Exit codes: 0 ok, 1 held (problem codes printed, no text), 2 usage error.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

GROWTH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, GROWTH)
import guardlib  # noqa: E402


def _text(a) -> str:
    if a.text_file:
        return open(a.text_file, encoding="utf-8").read().strip()
    return (a.text or "").strip()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "record", "status"])
    ap.add_argument("--channel", default="")
    ap.add_argument("--text", default="")
    ap.add_argument("--text-file")
    ap.add_argument("--queued", type=int)
    ap.add_argument("--due", default="", help="ISO time the post is scheduled for (caps count that day)")
    a = ap.parse_args(argv)
    if a.cmd == "status":
        print(json.dumps(guardlib.combined_status().get("social"), indent=2))
        return 0
    channel = guardlib.BUFFER_CHANNELS.get(a.channel, a.channel)
    text = _text(a)
    if not channel or not text:
        print("need --channel and --text/--text-file")
        return 2
    from datetime import datetime
    due = datetime.fromisoformat(a.due) if a.due else None
    probs = guardlib.check_post(channel, text, queued=a.queued, now=due)
    if a.cmd == "check":
        print("ok" if not probs else "HOLD " + ",".join(probs))
        return 0 if not probs else 1
    # record: the connector already posted; log it so never-twice and the daily cap count it.
    gate = guardlib.social_gate()
    gate.record_sent(guardlib.post_msg(channel, text), due)
    print("recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
