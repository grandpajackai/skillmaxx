#!/usr/bin/env python3
"""Fail when a type "skill" catalog entry cannot be install-tested by the nightly harness.

testing/run_tests.py builds a standalone-skill case only when item["skill"]["source"]
and item["skill"]["name"] are both set. Entries that cannot be installed that way
must set skill.untestable to a non-empty reason.

Usage: python3 review/check_skill_sources.py [data/skills.json]
"""
import json
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "data/skills.json"
items = json.load(open(path, encoding="utf-8"))["items"]
bad = []
checked = 0
for it in items:
    if it.get("type") != "skill":
        continue
    checked += 1
    slug = it.get("slug") or "<missing slug>"
    sk = it.get("skill") or {}
    source = (sk.get("source") or "").strip() if isinstance(sk.get("source"), str) else ""
    name = (sk.get("name") or "").strip() if isinstance(sk.get("name"), str) else ""
    reason = sk.get("untestable")
    marked = isinstance(reason, str) and reason.strip()
    if source and name:
        continue
    if marked and not source and not name:
        continue
    if marked and (source or name):
        bad.append(f"{slug}: skill.untestable is set, but skill.source/skill.name are incomplete")
        continue
    missing = []
    if not source:
        missing.append("skill.source")
    if not name:
        missing.append("skill.name")
    bad.append(f"{slug}: type skill is missing {', '.join(missing)} (or skill.untestable with a reason)")

print(f"checked {checked} type skill entries: {len(bad)} problem(s)")
for line in bad:
    print("  " + line)
sys.exit(1 if bad else 0)
