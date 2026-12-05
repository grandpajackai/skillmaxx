#!/usr/bin/env python3
"""Sunday recap on Brandon's Mac (LaunchAgent com.gilventures.skillmaxx.sunday-recap).

Runs growth/prep/prep.py recap (no LLM, no sends) and writes the brief to
~/.local/share/skillmaxx/recap/YYYY-MM-DD.md plus latest.md and latest.json.
Shows a local macOS notification. Never emails, posts, calls a webhook, or deletes.
Never sets SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH. Never touches the nightly work/ tree.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
DEFAULT_CHECKOUT = "~/.local/share/skillmaxx/outreach"
DEFAULT_OUT = "~/.local/share/skillmaxx/recap"


def _refuse_work_tree(checkout: Path) -> None:
    parts = checkout.resolve().parts
    if "skillmaxx" in parts:
        rest = parts[parts.index("skillmaxx") + 1 :]
        if "work" in rest:
            raise SystemExit(f"refusing to use the nightly work/ tree ({checkout})")


def notify(text: str, title: str = "SkillMaxx recap") -> None:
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


def headline(doc: dict, day: str) -> str:
    facts = (doc.get("facts") or {}).get("latest_report") or {}
    if facts.get("pass") is not None and facts.get("total") is not None:
        addons = facts.get("addons")
        extra = f", {addons} add-ons" if addons is not None else ""
        return (f"Sunday recap: {facts['date']} report {facts['pass']:,}/{facts['total']:,} "
                f"installs passed{extra}. Saved to recap/{day}.md.")
    return f"Sunday recap for {day} is ready in recap/{day}.md."


def run_prep(prep: Path, checkout: Path, day: str, tmp: Path, offline: bool) -> None:
    cmd = [sys.executable, str(prep), "recap", "--date", day, "--out", str(tmp)]
    if offline:
        cmd.append("--offline")
    env = {k: v for k, v in os.environ.items()
           if k not in ("SKILLMAXX_PRODUCTION", "SKILLMAXX_ALLOW_PUSH")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(checkout), env=env, timeout=180)
    if r.returncode != 0:
        err = (r.stderr or r.stdout or "").strip()[-800:]
        raise SystemExit(f"prep.py recap failed (rc={r.returncode}): {err}")


def main(argv=None) -> int:
    os.environ.pop("SKILLMAXX_PRODUCTION", None)
    os.environ.pop("SKILLMAXX_ALLOW_PUSH", None)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--checkout", default=DEFAULT_CHECKOUT)
    ap.add_argument("--out-dir", default=DEFAULT_OUT)
    ap.add_argument("--date", help="week-ending date YYYY-MM-DD (default: today ET)")
    ap.add_argument("--offline", action="store_true", help="pass --offline to prep.py (tests)")
    ap.add_argument("--dry-run", action="store_true", help="print the recap, write nothing")
    ap.add_argument("--notify", action="store_true", help="local macOS notification")
    a = ap.parse_args(argv)
    now = datetime.now(ET)
    day = a.date or now.date().isoformat()
    checkout = Path(a.checkout).expanduser()
    out = Path(a.out_dir).expanduser()
    prep = checkout / "growth" / "prep" / "prep.py"
    _refuse_work_tree(checkout)
    if not prep.is_file():
        raise SystemExit(f"prep.py not found in checkout ({prep})")
    tmp = Path(tempfile.mkdtemp(prefix="skillmaxx-recap-"))
    try:
        run_prep(prep, checkout, day, tmp, a.offline)
        md_path = tmp / "recap.md"
        js_path = tmp / "recap.json"
        if not md_path.is_file():
            raise SystemExit("prep.py recap wrote no recap.md")
        md = md_path.read_text(encoding="utf-8")
        doc = {}
        if js_path.is_file():
            try:
                doc = json.loads(js_path.read_text(encoding="utf-8"))
            except ValueError:
                doc = {}
        print(md)
        if a.dry_run:
            print("(dry run: nothing written, nothing posted)")
            return 0
        atomic_write(out / f"{day}.md", md)
        atomic_write(out / "latest.md", md)
        if js_path.is_file():
            atomic_write(out / f"{day}.json", js_path.read_text(encoding="utf-8"))
            atomic_write(out / "latest.json", js_path.read_text(encoding="utf-8"))
        draft = tmp / "newsletter-draft.md"
        if draft.is_file():
            atomic_write(out / "newsletter-draft.md", draft.read_text(encoding="utf-8"))
        print(f"sunday_recap: wrote {out / (day + '.md')} and {out / 'latest.md'}")
        if a.notify:
            notify(headline(doc, day))
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
