"""Send guard: the shared safety net for anything that sends email or posts publicly.

Six parts, one shape for every project (rules stay per project):
  1. rules      - one rules file (guard/sendguard.json) that defines a good message
  2. gate       - Gate.enforce() inside the real send/post function; fails closed
  3. auditor    - read-only re-check of what actually went out; trips the pause
  4. pause      - one switch (guard/state/PAUSED); auto-trips; bounce pauses are recovered by the CEO agent under section B
  5. corpus     - past real mistakes (guard/corpus.json) replayed and kept blocked
  6. heartbeat  - daily self-test + "are the right jobs on/off and running"

Stdlib only. No network, no LLM, never sends or posts anything itself.
Run inside a job that already exists (see tick.py); no new LaunchAgent needed.
"""
from __future__ import annotations

__version__ = "1.0.0"

from .config import GuardConfig, load_config  # noqa: E402,F401
from .gate import Blocked, Gate  # noqa: E402,F401
from .pause import PauseSwitch  # noqa: E402,F401
