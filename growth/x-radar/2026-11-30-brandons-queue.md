# Brandon's queue: 2026-11-30 (Mon)

Numbers (prep brief, 2026-11-30 report): 907/1,094 installs passed, 433 add-ons; per agent Claude Code 340/377, Codex 96/125, Grok Build 352/389, Cursor 34/60, Pi 85/143.
Sun Nov 29 radar picks dropped as stale (22+ h). No @SkillMaxxAI hand replies over the weekend, so no follow-ups. No DMs or LinkedIn after-accepts due. Picks from a live X search (last ~12 h), each thread re-read via the X API. LinkedIn people checked with §0 (Ory/Aeneas Rekkas dropped: newest dated source Aug 25, 2026, >90 days; You.com/Jan Yake dropped: LinkedIn-only). Skipped @waldekm (engaged 3x in 14 days) and a second @RoundtableSpace post (GStack) to avoid two replies to one account.

## X 1 · @RoundtableSpace: the 10 most-starred Claude Code skill repos (49k views, 16 replies, posted 6:15 AM ET)
https://x.com/RoundtableSpace/status/2127360745717305552

```
Install-side data: SkillMaxx install-tests 433 agent add-ons nightly in Claude Code, Codex, Cursor, Grok Build and Pi. Last night superpowers passed in 4 of them and mattpocock/skills in 3. If every skill costs context each session, which 3 would you keep?
```

## X 2 · @heyrimsha: 10 GitHub repos that turn Codex into a game-dev toolkit (151 likes, 245 bookmarks, only 2 replies, posted 4:09 AM ET)
https://x.com/heyrimsha/status/2127329199367364962

```
Solid list, and the "setup still matters" line is the real one. SkillMaxx install-tests 433 skills, plugins and MCP servers every night in Claude Code, Codex, Cursor, Grok Build and Pi. Of these 10, which did you actually wire into Codex, and which stayed bookmarked?
```

## X 3 · @samsom32450: Chrome DevTools MCP 1.14 (network mocks, service workers, CSS, perf traces; 12 likes, 8 replies, posted 11:53 PM ET Sun)
https://x.com/samsom32450/status/2127264656788205805

```
Good breakdown. SkillMaxx install-tests chrome-devtools-mcp every night with 432 other agent add-ons, and last night it installed cleanly in Claude Code and Grok Build. Of the five, which has saved you the most time in a real bug hunt so far?
```

## X 4 · @Tuminha_dds: Google Chrome's Modern Web Guidance skill set (posted 3:00 AM ET)
https://x.com/Tuminha_dds/status/2127311781768921390

```
legacy-scan first is the right order. SkillMaxx install-tests 433 agent add-ons every night in Claude Code, Codex, Cursor, Grok Build and Pi, and Modern Web Guidance installed cleanly in Claude Code and Grok Build last night. Did the scan flag anything you didn't expect?
```

## Reddit · r/ClaudeAI: search "too many skills" or "skills context" (sort New, past week)

```
Worth knowing: Claude Code loads each installed skill's name and description at the start of every session, and only reads the full SKILL.md when it decides to use one. So idle skills are cheap but not free, and a pile of overlapping ones (three different "planning" skills) can make it pick the wrong one.

What's worked for me: keep the few you actually invoke, and uninstall anything you haven't triggered in two weeks. If two skills cover the same job, keep one.

(Disclosure: I run SkillMaxx, which install-tests agent skills, plugins and MCP servers every night, so I uninstall a lot of them.)
```

## Reddit · r/mcp (at least 5 min after the first): search "npx mcp" or "mcp server stopped working" (sort New, past week)

```
If your config runs servers with `npx -y some-mcp-server`, you're pulling whatever is latest every time the client starts. That's convenient until a release changes tool names or breaks startup, and then it looks like your client is broken.

Pinning the version (`npx -y some-mcp-server@1.2.3`) and bumping it on purpose makes it much easier to tell a server change from a client problem. After a bump, run your client's list command (`claude mcp list`, `codex mcp list`) to confirm it still connects.

Disclosure: I run SkillMaxx. We install-test 433 skills, plugins and MCP servers every night across 5 coding agents.
```

## LinkedIn · Matthias Kraaz, COO, Windsor.ai
https://www.linkedin.com/in/mkraaz — bylined as COO on windsor.ai's Windsor MCP page (updated Nov 17, 2026), plus his LinkedIn post from Nov 20, 2026

```
Hi Matthias, the Windsor.ai plugin installed clean in Claude Code and Grok Build in last night's SkillMaxx install tests. Write actions wait for confirmation and new campaigns start paused, a smart default. Do most teams start read-only, or turn on writes in week one? Would love to connect.
```

## LinkedIn · Ali Haghani, Co-founder & CEO, Circleback
https://www.linkedin.com/in/alihaghani — listed as Founder/CEO on Circleback's live YC page, posted about Circleback updates on LinkedIn Nov 3, 2026, and committed the Claude Code plugin himself

```
Hi Ali, the Circleback plugin installed clean in Claude Code and Grok Build in last night's SkillMaxx install tests. It connects Claude Code to your hosted MCP, so what do people pull in most: meeting context before a task, or action items into code? Would love to connect.
```

## Founder video

```
[Hook] Everyone's sharing "top 10 skill repos" lists. Before you install three of them, do one check.

[Who] I'm Brandon. I run SkillMaxx. Every night we install 433 skills, plugins and MCP servers in Claude Code, Codex, Cursor, Grok Build and Pi, and publish what actually installs. Last night 907 of 1,094 installs passed.

[Tip] Make sure the repo ships a package for the agent you actually use. A Claude Code plugin is not a Codex plugin. Then, after you install, run your agent's plugin or MCP list command and confirm it shows as enabled before you trust it.

[Proof] Example: superpowers passed in Claude Code, Codex, Grok Build and Pi last night.

[Ask] Which skill repo should we add to tonight's run? Drop it in the comments.

[CTA] The full nightly report is at skillmaxx.gilventures.ai.
```

## Post 1 · Last night's scoreboard

```
Last night's SkillMaxx run: 907 of 1,094 installs passed across 433 skills, plugins and MCP servers.

Grok Build 352/389
Claude Code 340/377
Codex 96/125
Pi 85/143
Cursor 34/60

Every fail has its log. What should we test tonight?
skillmaxx.gilventures.ai/reports/2026-11-30/
```

## Post 2 · Tip: before you install from a top-10 list

```
Picking from a "top 10 skill repos" list? Two checks first:

1. Does it ship for your agent? A Claude Code plugin isn't a Codex plugin.
2. After install, check your agent's plugin or MCP list says enabled.

Last night superpowers passed in Claude Code, Codex, Grok Build and Pi.
```

Status: delivered, nothing posted or sent.
