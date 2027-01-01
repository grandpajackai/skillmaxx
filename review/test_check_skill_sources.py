#!/usr/bin/env python3
"""Offline tests for review/check_skill_sources.py. No network."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHECK = os.path.join(HERE, "check_skill_sources.py")


def run(path):
    return subprocess.run([sys.executable, CHECK, path], capture_output=True, text=True)


def write(items):
    fd, path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"items": items}, f)
    return path


fails = 0

catalog = run(os.path.join(ROOT, "data/skills.json"))
if catalog.returncode != 0:
    fails += 1
    print("FAIL catalog:", catalog.stdout + catalog.stderr)

ok = write([
    {"slug": "ok-skill", "type": "skill", "skill": {"source": "owner/repo", "name": "ok-skill"}},
    {"slug": "zip-skill", "type": "skill", "skill": {"untestable": "zip only, no git source"}},
    {"slug": "plugin", "type": "plugin"},
])
r = run(ok)
os.unlink(ok)
if r.returncode != 0:
    fails += 1
    print("FAIL valid fixture:", r.stdout + r.stderr)

missing = write([{"slug": "no-source", "type": "skill"}])
r = run(missing)
os.unlink(missing)
if r.returncode == 0 or "no-source" not in r.stdout:
    fails += 1
    print("FAIL missing source should fail:", r.stdout + r.stderr)

blank = write([{"slug": "blank-reason", "type": "skill", "skill": {"untestable": "  "}}])
r = run(blank)
os.unlink(blank)
if r.returncode == 0:
    fails += 1
    print("FAIL blank untestable reason should fail:", r.stdout + r.stderr)

print("ok" if not fails else f"{fails} failures")
sys.exit(1 if fails else 0)
