# Queue for Thu 2026-12-10

Three new verified-founder first-touch emails (`outreach_first`, person inboxes, each with a `hygiene` source). No follow-ups (`fu.json` is empty). `run_day.py` loads this folder when `--date` is 2026-12-10. The Mac LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master`, then sends at most one email per run with a random 20–60 minute gap, weekdays 9 AM–5 PM ET. The runner appends the opt-out line and the Gil Ventures LLC postal footer at send time (`lib.append_footer`). Nothing is sent from the box.

| Company | To | Founder | Source |
|---|---|---|---|
| AnythingLLM | rambat1010@gmail.com | Timothy Carambat, founder (Mintplex Labs) | his commits in Mintplex-Labs/anything-llm; profile bio |
| Ollama | jmorganca@gmail.com | Jeffrey Morgan, co-founder/CEO | his GitHub profile email |
| Unsloth | danielhanchen@gmail.com | Daniel Han, co-founder | his commits in unslothai/unsloth-zoo |

**Thursday Dec 10 total: 3.** Under the 20/day cap (20/day through Dec 14). More sourcing can follow in a second PR.
