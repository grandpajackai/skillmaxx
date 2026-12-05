#!/usr/bin/env python3
"""Weekly sponsor pipeline count on Brandon's Mac (LaunchAgent com.gilventures.skillmaxx.pipeline-weekly).

Counts growth/sponsors/PIPELINE.csv by status, shows week-over-week change against the previous
Monday snapshot in ~/.local/share/skillmaxx/pipeline-weekly/, and skips Stripe unless a free
local source already exists (none does today: no Stripe CLI, no local exporter).
Writes YYYY-MM-DD.md, latest.md, latest.json and week-YYYY-MM-DD.json, and shows a local
notification. Never emails, posts, calls a webhook, or deletes. Never sets
SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH. Never touches the nightly work/ tree.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import socket
import subprocess
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
DEFAULT_CHECKOUT = "~/.local/share/skillmaxx/outreach"
DEFAULT_OUT = "~/.local/share/skillmaxx/pipeline-weekly"


def _refuse_work_tree(checkout: Path) -> None:
    parts = checkout.resolve().parts
    if "skillmaxx" in parts:
        rest = parts[parts.index("skillmaxx") + 1 :]
        if "work" in rest:
            raise SystemExit(f"refusing to use the nightly work/ tree ({checkout})")


def notify(text: str, title: str = "SkillMaxx pipeline") -> None:
    """Local macOS notification. Best effort; never fails the job."""
    if sys.platform != "darwin":
        return
    try:
        text = text.replace('"', "'").replace("\\", "")[:200]
        subprocess.run(
            ["osascript", "-e", f'display notification "{text}" with title "{title}"'],
            timeout=10, check=False, capture_output=True,
        )
    except Exception:
        pass


def atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".tmp{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def monday_of(d: date) -> date:
    return d - timedelta(days=d.isoweekday() - 1)


def source_sha(checkout: Path) -> str:
    try:
        return subprocess.run(
            ["git", "-C", str(checkout), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=10,
        ).stdout.strip()
    except Exception:
        return ""


def stamp() -> str:
    return datetime.now(ET).strftime("%Y-%m-%d %H:%M %Z") + f" on {socket.gethostname().split('.')[0]}"


def counts_from_csv(path: Path):
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    c: dict[str, int] = {}
    for r in rows:
        key = r.get("status") or "?"
        c[key] = c.get(key, 0) + 1
    return dict(sorted(c.items(), key=lambda x: (-x[1], x[0]))), len(rows)


def fmt_delta(n: int) -> str:
    if n > 0:
        return f"+{n}"
    return str(n)


def wow(current: dict[str, int], total: int, previous: dict | None) -> dict:
    if not previous:
        return {"have_baseline": False, "deltas": {}, "total_delta": None,
                "previous_week": None, "previous_total": None}
    prev_counts = previous.get("counts") or {}
    prev_total = int(previous.get("total") or 0)
    keys = sorted(set(current) | set(prev_counts), key=lambda k: (-current.get(k, 0), k))
    deltas = {k: current.get(k, 0) - int(prev_counts.get(k) or 0) for k in keys}
    return {
        "have_baseline": True,
        "deltas": deltas,
        "total_delta": total - prev_total,
        "previous_week": previous.get("week_monday"),
        "previous_total": prev_total,
        "previous_source": previous.get("path"),
    }


def load_previous(out: Path, week_monday: date) -> dict | None:
    prev = week_monday - timedelta(days=7)
    path = out / f"week-{prev.isoformat()}.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    data["path"] = str(path)
    return data


def stripe_note() -> dict:
    """Stripe charge count only from a free local source that already exists. None does."""
    return {
        "included": False,
        "reason": ("skipped: no free local Stripe source (no Stripe CLI, no local charge export). "
                   "This job does not call the Stripe API or use a Grok connector."),
    }


def headline(doc: dict) -> str:
    counts = doc.get("counts") or {}
    total = doc.get("total", 0)
    bits = [f"{k} {v}" for k, v in list(counts.items())[:4]]
    line = f"Pipeline weekly: {total} rows"
    if bits:
        line += " — " + ", ".join(bits)
    wow_d = doc.get("wow") or {}
    if wow_d.get("have_baseline"):
        moved = [f"{k} {fmt_delta(n)}" for k, n in (wow_d.get("deltas") or {}).items() if n]
        if moved:
            line += ". WoW: " + ", ".join(moved[:5])
        else:
            line += ". WoW: no change"
    else:
        line += ". First snapshot (no prior week on file)"
    if not (doc.get("stripe") or {}).get("included"):
        line += ". Stripe skipped"
    return line[:200]


def to_markdown(doc: dict) -> str:
    week = doc["week_monday"]
    L = [
        f"# SkillMaxx sponsor pipeline count — week of {week} (generated {doc['generated']})",
        "",
        f"Counts from growth/sponsors/PIPELINE.csv at {doc.get('source_sha') or 'the checkout'}. "
        "Files and a local notification only; nothing was emailed or posted.",
        "",
        "## Counts by status",
    ]
    wow_d = doc.get("wow") or {}
    deltas = wow_d.get("deltas") or {}
    for k, v in (doc.get("counts") or {}).items():
        if wow_d.get("have_baseline"):
            L.append(f"- {k}: {v} ({fmt_delta(deltas.get(k, 0))} vs last week)")
        else:
            L.append(f"- {k}: {v}")
    total = doc.get("total", 0)
    if wow_d.get("have_baseline"):
        L.append(f"- Total rows: {total} ({fmt_delta(wow_d.get('total_delta') or 0)} vs last week)")
    else:
        L.append(f"- Total rows: {total}")
    L += ["", "## Week-over-week"]
    if wow_d.get("have_baseline"):
        L.append(f"Compared to week of {wow_d.get('previous_week')} "
                 f"(from {Path(wow_d.get('previous_source') or '').name}):")
        moved = [k for k, n in deltas.items() if n]
        if not moved and (wow_d.get("total_delta") or 0) == 0:
            L.append("- No change in any status count.")
        else:
            for k in moved:
                L.append(f"- {k}: {doc['counts'].get(k, 0)} (was {doc['counts'].get(k, 0) - deltas[k]}, {fmt_delta(deltas[k])})")
    else:
        L.append("No prior week on file yet; this run is the baseline.")
    stripe = doc.get("stripe") or {}
    L += ["", "## Stripe", stripe.get("reason") or "skipped"]
    L += ["", "This job only counts and notifies. It does not draft outreach, check Beehiiv, or edit the dashboard.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    os.environ.pop("SKILLMAXX_PRODUCTION", None)
    os.environ.pop("SKILLMAXX_ALLOW_PUSH", None)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checkout", default=DEFAULT_CHECKOUT)
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    ap.add_argument("--date", help="run date YYYY-MM-DD (default: today ET); week key is that week's Monday")
    ap.add_argument("--dry-run", action="store_true", help="print the report, write nothing")
    ap.add_argument("--notify", action="store_true", help="local macOS notification")
    a = ap.parse_args(argv)
    now = datetime.now(ET)
    day = date.fromisoformat(a.date) if a.date else now.date()
    week_monday = monday_of(day)
    checkout = Path(a.checkout).expanduser()
    out = Path(a.out_dir).expanduser()
    csv_path = checkout / "growth" / "sponsors" / "PIPELINE.csv"
    _refuse_work_tree(checkout)
    if not csv_path.is_file():
        raise SystemExit(f"PIPELINE.csv not found in checkout ({csv_path})")
    counts, total = counts_from_csv(csv_path)
    previous = load_previous(out, week_monday)
    doc = {
        "schema_version": 1,
        "generated": stamp(),
        "date": day.isoformat(),
        "week_monday": week_monday.isoformat(),
        "source_sha": source_sha(checkout),
        "counts": counts,
        "total": total,
        "wow": wow(counts, total, previous),
        "stripe": stripe_note(),
        "note": "files and notification only",
    }
    md = to_markdown(doc)
    print(md)
    if a.dry_run:
        print("(dry run: nothing written, nothing posted)")
        return 0
    payload = json.dumps(doc, indent=2) + "\n"
    atomic_write(out / f"{day.isoformat()}.md", md)
    atomic_write(out / "latest.md", md)
    atomic_write(out / f"{day.isoformat()}.json", payload)
    atomic_write(out / "latest.json", payload)
    # Official WoW baseline is the Monday run only, so a mid-week kickstart cannot
    # become next Monday's "last week" after a two-day gap.
    if day == week_monday:
        atomic_write(out / f"week-{week_monday.isoformat()}.json", payload)
    print(f"pipeline_weekly: wrote {out / (day.isoformat() + '.md')} and {out / 'latest.md'}")
    if a.notify:
        notify(headline(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
