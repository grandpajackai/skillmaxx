# Brandon's queue: 2026-12-02 (Wed)

Numbers (prep brief, 2026-12-02 report): 1,022/1,194 installs passed, 453 add-ons, 28 need a key; per agent Claude Code 367/397, Codex 118/145, Grok Build 376/409, Cursor 55/80, Pi 106/163. https://skillmaxx.gilventures.ai/reports/2026-12-02/

Dropped the Dec 1 radar picks (mikenevermiss, citak_ilkay, DeaglePc, Captain_D_Red, pourlatifi_f, Rakshaweb3, DeepthiConnects) as stale: 24+ hours old. No @SkillMaxxAI mentions or hand replies since Nov 30, so no follow-ups. No X DMs or LinkedIn after-accepts due. New picks come from a live X search covering the last ~12 hours, and each one was re-read in full through the X API. LinkedIn picks passed the §0 check. Dropped from LinkedIn: Sentry (already in the pipeline), Slack's Maria José Hernández Roncancio (single publisher), Twilio's Jeff Blankenburg (LinkedIn-only, GitHub still shows Dynatrace), Twilio's Seline Chen (off-target title, May source), You.com's Jan Yake (LinkedIn-only).

## X 1 · @zeeg (David Cramer, Sentry founder, 37.5k followers): Sentry shipped a submit_feedback tool so agents file MCP bug reports straight into Sentry (35 likes, 4 replies, posted 10:46 PM ET Tue)
https://x.com/zeeg/status/2127972716519243872
Quotes @JuniorBySentry: "agents are your MCP server's primary users. now when a tool breaks, they file the bug report straight into Sentry." Their docs say agents tag each report missing, broken, confusing or idea, so the question asks what they're actually seeing.

```
Agents filing their own bug reports makes sense. SkillMaxx install-tests 453 skills, plugins and MCP servers nightly in 5 coding agents; the Sentry plugin installed clean in Claude Code, Codex, Grok Build and Pi last night. Early read: more "confusing" or "broken"?
```

## X 2 · @TekonBurns (6k followers): the real switching cost is your CLAUDE.md, MCP servers, slash commands and Cursor rules; Antigravity's /migrate-agent-settings moves them into one reversible plugin (27 likes, 10 replies, posted 7:20 PM ET Tue)
https://x.com/TekonBurns/status/2127920683116278051
You replied to him once on Nov 23, so this is a second touch, not a cold one.

```
The config really is the lock-in. Catch we keep seeing: an add-on that installs clean in one harness fails in another. SkillMaxx install-tests 453 agent add-ons nightly in 5 coding agents; last night Claude Code passed 367/397, Pi 106/163. After migrating, what broke first?
```

## X 3 · @Astrodevil_ (DevRel, 2.2k followers): a study found 97.1% of MCP tool descriptions have a defect; 4 steps to get an MCP server used (Registry, one-click install, clear tool text, track week-3 return) (7 replies, posted 12:30 AM ET)
https://x.com/Astrodevil_/status/2127998709992755335
Step 2 is one-click install, which is exactly what SkillMaxx tests.

```
Step 2 is where we see the drop-off. SkillMaxx runs the real install of 453 skills, plugins and MCP servers nightly in 5 coding agents: 1,022 of 1,194 passed last night, and 28 of the fails only needed an API key. Which of the 4 steps moved your week-3 numbers most?
```

## X 4 · @carelessdept (1.2k followers): the 10 Claude Code features worth knowing from 2.1.331–2.1.334 (3 replies, posted 5:03 AM ET)
https://x.com/carelessdept/status/2128067538420674572
#2 on his list: the PreSkillShellCommand hook lets you refuse a skill's inline shell commands while it loads. #1: skills from MCP servers (beta).

```
#2 is the sleeper for anyone installing other people's skills. SkillMaxx install-tests 453 skills, plugins and MCP servers nightly in 5 coding agents (Claude Code passed 367/397 last night). Hit a skill yet that truly needs its inline shell commands, or do most run fine without?
```

## X 5 · @harikesh_devops (3.4k followers): "You don't need 20 MCP servers installed, two solid ones connected to your daily tools will change how you work." (11 replies, posted 11:56 PM ET Tue)
https://x.com/harikesh_devops/status/2127990369728205011
Short take with active replies. Optional 5th.

```
Agreed, and fewer servers means fewer things to break on the next update. SkillMaxx install-tests 453 skills, plugins and MCP servers nightly in Claude Code, Codex, Cursor, Grok Build and Pi, and 172 of 1,194 installs failed last night. Which two made your cut?
```

## Reddit · r/ClaudeAI: search "skill not triggering" OR "skill not being used" (sort New, past week)
https://www.reddit.com/r/ClaudeAI/search/?q=skill+not+triggering&sort=new&t=week

```
Usually it's the description, not the skill body. Claude Code only sees each skill's name and description up front and reads the full SKILL.md once it decides to use it, so a vague description ("helps with docs") rarely gets picked.

What fixed it for me: write the description as what it does plus when to use it ("Use when the user asks to update the changelog after a merge"), and mention the words people actually type. Then start a fresh session, because skills are loaded when the session starts, and check /plugin (or your skills folder) that it shows as enabled.

(Disclosure: I run SkillMaxx, which install-tests agent skills, plugins and MCP servers every night, so I see a lot of skills that install fine and then never fire.)
```

## Reddit · r/mcp (at least 5 min after the first): search "not calling my tool" OR "tool descriptions" (sort New, past week)
https://www.reddit.com/r/mcp/search/?q=tool+descriptions&sort=new&t=week

```
The model picks tools almost entirely from the name and description you return in tools/list, so that text is doing more work than people expect.

A pattern that helps: for each tool, say what it does, when to use it (and when not to, if another tool overlaps), and what it returns. Keep tool names distinct, so search_issues and find_issue don't compete. If the client still skips it, ask the agent directly "which tool would you use for X and why", and the answer usually shows which description is confusing it.

Disclosure: I run SkillMaxx. We install-test 453 skills, plugins and MCP servers every night across 5 coding agents.
```

## LinkedIn · Chris Kim, Senior Developer Relations Engineer, Box
https://www.linkedin.com/in/chriskim96 (search: Chris Kim Box "Developer Relations")
Box blog bylines Oct 22 and Aug 31, 2026, plus his Oct 13 commits to box/skills. Box plugin passed in Claude Code, Grok Build and Pi last night.

```
Hi Chris, Box's skills plugin installed clean in Claude Code, Grok Build and Pi in last night's SkillMaxx install tests. Your Oct 22 post lists Codex, but we found only config.toml notes, no Box entry in openai/plugins. Which Codex install path do you recommend? Would love to connect.
```

## LinkedIn · Manish Kurse, Product Manager, Growth (AI onboarding and integration tools), Stripe
https://www.linkedin.com/in/manishkurse (search: Manish Kurse Stripe)
Co-author of Stripe's coding-agent evals post on stripe.dev (Nov 19, 2026), and his own site says PM at Stripe. Stripe plugin passed in Claude Code, Codex and Grok Build last night.

```
Hi Manish, the Stripe plugin installed clean in Claude Code, Codex and Grok Build in last night's SkillMaxx install tests. Your evals ran Grok via OpenCode, not Grok Build. Now that the plugin installs natively there, will Grok Build join the harness list? Would love to connect.
```

## LinkedIn · Varun Anand, Co-Founder & Head of Operations, Clay
https://www.linkedin.com/in/vaanand (search: Varun Anand Clay co-founder)
Named co-founder and Head of Operations in AI Magazine's Nov 16, 2026 article on Clay's $7.1bn valuation, and in Contrary Research. Very senior, cold. Clay plugin passed in Claude Code and Grok Build last night.

```
Hi Varun, the Clay plugin installed clean in Claude Code and Grok Build in last night's SkillMaxx install tests. Codex needs marketplace add plus a manual Plugins-menu install. Is a one-line codex plugin add for clay planned, or is that step deliberate? Would love to connect.
```

Status: delivered, nothing posted or sent.
