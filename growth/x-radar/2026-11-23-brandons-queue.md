# Brandon's queue, Mon Nov 23, 2026 (~8:00 AM ET, daily queue routine)

Numbers come only from the prep brief (/home/box/skillmaxx-prep/out/2026-11-23/queue.md). The threads were re-read live through the X API at about 8:05 AM ET. There's no radar file for the last 2 days. Picks come from a live search over the last ~12h. Additions only: the dashboard's 2:10 AM Monday list already holds the LinkedIn items (Chris Griffing, the 4 after-accepts, Lakshay/Simantak/Vivek). No DMs are due (BRANDON-OUTREACH.md). Promises: add Sogni-AI/sogni-creative-agent-skill and Commonwealth-Bank-of-Australia/CodeCheck to data/skills.json if Brandon posts #1/#4.

---
## Full queue message as delivered
# Your SkillMaxx queue: Mon Nov 23 (~25 min)
Last night (Nov 23 report): 905 of 1,085 installs passed across 430 add-ons. https://skillmaxx.gilventures.ai/reports/2026-11-23/
These are additions to the Monday list already at the top of your dashboard (Chris Griffing, the 4 after-accepts, and the 3 LinkedIn connection requests). Do those first. I didn't add more LinkedIn picks, so you aren't doubling up. Sunday's X replies are now 20+ hours old: skip them. No DMs are due today. Nothing here has been posted or sent.

## 1. X replies (tap Open post, then Reply, then paste; space them out)

**1 · ~9:00 AM: @Sogni_Protocol, MCP + agent skill launch** (38.6k followers, 2 replies so far, posted 6:12 AM ET)
Open post: https://x.com/Sogni_Protocol/status/2124823298529771862
```
Nice touch that `sogni-agent doctor --json` gives the agent a clean pass/fail. SkillMaxx install-tests 430 agent add-ons nightly across Claude Code, Codex, Cursor, Grok Build and Pi; adding your skill to the run. Cursor isn't in the setup list yet: planned, or just undocumented?
```
(Checked first: their docs and their own thread list setup for Claude Code, Codex, Hermes and Claude Desktop. Cursor isn't mentioned anywhere.)

**2 · ~10:30 AM: @TekonBurns, Claude Code /usage auto-fix** (4.9k followers, 69 likes, 12 replies, posted 3:35 AM ET)
Open post: https://x.com/TekonBurns/status/2124783762647253405
```
The Attribution rows in /usage are the sleeper part: they split usage by skill, plugin and individual MCP server. SkillMaxx install-tests 430 agent add-ons nightly across 5 coding agents and posts what breaks. Has a plugin or MCP server surprised you as a top row yet?
```
(Checked first: Claude Code's cost docs confirm /usage splits usage by skill, subagent, plugin and MCP server. Every reply so far is about the cache line, so this angle is new.)

**3 · ~12:30 PM: @dextune, awesome-agent-skills (1,497+ skills)** (4.7k followers, 3 replies, posted 1:00 AM ET)
Open post: https://x.com/dextune/status/2124744760741249191
```
Linking every skill back to its source repo is the right call. SkillMaxx install-tests 430 agent add-ons nightly in Claude Code, Codex, Cursor, Grok Build and Pi; last night 905 of 1,085 installs passed. Which agent do you run skills in most?
```

**4 · Optional, ~3:00 PM: @humayun_x, CommBank open-sources CodeCheck** (Claude Code + Codex security plugin; small account but an active thread)
Open post: https://x.com/humayun_x/status/2124747260932083839
```
The second sub-agent verdict is what makes this one worth forking. SkillMaxx install-tests 430 agent add-ons nightly across Claude Code, Codex, Cursor, Grok Build and Pi; adding CodeCheck to tonight's run. Seen a fork pick up maintenance yet?
```

Skipped: @theo on Gemini subscriptions and Pi (12h old, 200+ replies, and it's about terms of service, not add-ons); @hwchase17's agent-runtime thread (13h old, 111 replies).

## 2. Reddit (comments only, at least 5 minutes apart)

**r/ClaudeAI**: search `which MCP using tokens` or `usage limit plugin` (sort New, past week). Pick a thread where someone's burning through limits.
```
If you're on Pro/Max, /usage now has an attribution breakdown: it shows what share of your recent usage came from each skill, subagent, plugin and individual MCP server, plus recommendation rows (like "Trim CLAUDE.md · 49k tokens per request"). Press d or w to switch between the last 24 hours and 7 days.

The usual top rows are a big CLAUDE.md and an MCP server with huge tool results. Turning that server off for one session and comparing is the fastest check.

(Disclosure: I run SkillMaxx, which install-tests agent add-ons every night, so I live in /usage.)
```

**r/mcp** (later in the day): search `mcp tools not showing` or `mcp server not connecting` (sort New, past week).
```
Fastest way to tell if it's the server or the client: every agent has a list command.

- Claude Code: claude mcp list
- Codex: codex mcp list
- Cursor CLI: cursor-agent mcp list (anything other than "ready" means no tools)

If it fails in all of them, it's the server, usually a missing env var or API key. If it fails in only one, it's that client's config.

Disclosure: I run SkillMaxx. We install-test 430 agent add-ons nightly across 5 coding agents, and last night 905 of 1,085 installs passed.
```

## 3. Monday: founder video + build-in-public drafts (for your review)

**Founder video (~45 sec, phone selfie)**
```
[Hook] You installed an MCP server and your agent still can't see it. Here's the ten-second check.

[Who] I'm Brandon. I run SkillMaxx. Every night we install 430 agent add-ons (skills, plugins and MCP servers) in Claude Code, Codex, Cursor, Grok Build and Pi, and publish what actually installs. Last night 905 of 1,085 installs passed.

[Tip] After you install anything, run your agent's list command: claude mcp list, codex mcp list, or cursor-agent mcp list. If it doesn't say connected or ready, your agent can't use it, whatever the README says.

[CTA] The report is free every morning at skillmaxx.gilventures.ai. Tell me what we should test next.
```
(This backs up today's Claude Code MCP carousel.)

**Post A: build in public** (one tap to open as a new post: https://x.com/intent/post?text=Building%20SkillMaxx%20in%20public.%0A%0AEvery%20night%20we%20install%20430%20agent%20add-ons%20in%205%20coding%20agents%2C%20in%20fresh%20sandboxes.%0ALast%20night%20905%20of%201%2C085%20installs%20passed.%0A%0AThe%20report%20is%20free%20every%20morning%3A%20https%3A%2F%2Fskillmaxx.gilventures.ai%2Freports%2Flatest%2F%0A%0AWhat%20should%20we%20test%20next%3F)
```
Building SkillMaxx in public.

Every night we install 430 agent add-ons in 5 coding agents, in fresh sandboxes.
Last night 905 of 1,085 installs passed.

The report is free every morning: https://skillmaxx.gilventures.ai/reports/latest/

What should we test next?
```
**Post B: by agent** (https://x.com/intent/post?text=Last%20night's%20install%20run%2C%20by%20agent%3A%0A%0AGrok%20Build%20352%2F389%0AClaude%20Code%20341%2F374%0ACodex%2095%2F122%0APi%2085%2F143%0ACursor%2032%2F57%0A%0ASame%20kind%20of%20add-ons%2C%20very%20different%20results%20per%20agent.%20Check%20yours%20before%20you%20install%3A%20https%3A%2F%2Fskillmaxx.gilventures.ai%2Freports%2F2026-11-23%2F)
```
Last night's install run, by agent:

Grok Build 352/389
Claude Code 341/374
Codex 95/122
Pi 85/143
Cursor 32/57

Same kind of add-ons, very different results per agent. Check yours before you install: https://skillmaxx.gilventures.ai/reports/2026-11-23/
```
**Post C: tip** (https://x.com/intent/post?text=One%20habit%20from%20running%201%2C085%20agent%20add-on%20installs%20every%20night%3A%0A%0AAfter%20any%20MCP%20install%2C%20run%20the%20list%20command.%0Aclaude%20mcp%20list%0Acodex%20mcp%20list%0Acursor-agent%20mcp%20list%0A%0AIf%20it%20doesn't%20say%20connected%20or%20ready%2C%20your%20agent%20can't%20use%20it%2C%20whatever%20the%20README%20says.)
```
One habit from running 1,085 agent add-on installs every night:

After any MCP install, run the list command.
claude mcp list
codex mcp list
cursor-agent mcp list

If it doesn't say connected or ready, your agent can't use it, whatever the README says.
```

## Notes
- Promises if you send the X replies: I'll add Sogni-AI/sogni-creative-agent-skill and Commonwealth-Bank-of-Australia/CodeCheck to the nightly run.
- Bluesky: nothing needed from you. Two open wishlist ideas from @claimidx stay on my list.
- An optional draft is in growth/daily/2026-11-23.md: Chrome DevTools broke in Pi 2 nights running. It's about a third-party tool, not us. Say the word if you want it posted.
