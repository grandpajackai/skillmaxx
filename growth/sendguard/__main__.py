"""python3 -m sendguard <command> --project DIR

  status                    what the guard sees (no addresses)
  corpus                    replay the mistakes list; exit 1 if any would get through
  heartbeat                 run the daily self-test now
  tick                      what an existing job calls (heartbeat only from the CLI)
  pause --reason TEXT       stop all sending/posting for this project
  resume --approval TEXT    Brandon's words; removes the pause
  suppress VALUE [--declined]  add an address or domain to the never-contact list (hashed)
  vendor --dest DIR         copy this module into a project (DIR/sendguard)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="sendguard")
    ap.add_argument("cmd")
    ap.add_argument("value", nargs="?")
    ap.add_argument("--project", default=".")
    ap.add_argument("--reason", default="")
    ap.add_argument("--approval", default="")
    ap.add_argument("--declined", action="store_true")
    ap.add_argument("--dest", default="")
    a = ap.parse_args(argv)
    if a.cmd == "vendor":
        if not a.dest:
            print("--dest is required")
            return 2
        src = Path(__file__).resolve().parent
        dst = Path(a.dest).expanduser() / "sendguard"
        dst.mkdir(parents=True, exist_ok=True)
        for f in src.glob("*.py"):
            shutil.copy2(f, dst / f.name)
        print(f"copied sendguard into {dst}")
        return 0
    from .config import load_config
    cfg = load_config(a.project)
    if a.cmd == "status":
        from . import status
        print(json.dumps(status.write(cfg), indent=2))
        return 0
    if a.cmd == "corpus":
        from .corpus import replay
        rep = replay(cfg)
        print(json.dumps(rep, indent=2))
        return 1 if rep["got_through"] else 0
    if a.cmd in {"heartbeat", "tick"}:
        from .tick import tick
        print(json.dumps(tick(cfg=cfg, force=a.cmd == "heartbeat"), indent=2, default=str))
        return 0
    from .pause import PauseSwitch
    sw = PauseSwitch(cfg.state_dir)
    if a.cmd == "pause":
        sw.pause(a.reason or "paused by hand", by="brandon")
        print("paused")
        return 0
    if a.cmd == "resume":
        sw.resume(a.approval)
        print("resumed")
        return 0
    if a.cmd == "suppress":
        from .ledger import Ledger
        Ledger(cfg.state_dir).suppress(a.value or "", declined=a.declined)
        print("added (stored hashed)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
