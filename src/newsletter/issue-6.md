---
layout: base.njk
title: "SkillMaxx #6: 1,066 of 1,243 agent add-on installs passed"
desc: "Issue #6 of SkillMaxx Weekly: 1,066 of 1,243 installs of skills, plugins and MCP servers passed on Dec 6, 2026. 14 fixed, 5 broke, 39 flaky."
permalink: /newsletter/issue-6/
ogType: article
issue: 6
issueDate: "2026-12-06"
date: 2026-12-06
tags: issues
week: "2026-49"
jsonld: {"@context": "https://schema.org", "@type": "Article", "headline": "SkillMaxx #6: 1,066 of 1,243 agent add-on installs passed", "datePublished": "2026-12-06", "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"}, "image": "https://skillmaxx.gilventures.ai/assets/newsletter/skillmaxx-banner-1200x300.png"}
---
<div class="wrap prose nlissue">
<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #6</p>
<h1 class="ph">SkillMaxx #6: 1,066 of 1,243 agent add-on installs passed</h1>
<p class="lead">1,066 of 1,243 installs passed on Dec 6. <span class="muted">Test data from Nov 30 to Dec 6, 2026.</span></p>

![SkillMaxx](/assets/newsletter/skillmaxx-banner-1200x300.png)

## hey, Brandon here 👋

First full week of December. Teams are locking down their coding setups before year-end freezes, so this issue focuses on separating credential-gated tools from genuinely broken installs.

This week we ran 7 nightly install tests (Nov 30 to Dec 6) of agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, 87.7% of the installs we can judge without an API key passed. That's up from 85.2% on Nov 29 (2.5 points).

**14** installs started working, **5** broke (failed two nights running) and **39** add-ons flipped between pass and fail.

This issue is put together automatically from our nightly test logs, and every number links to the report it came from.

## 📊 This week's numbers (Dec 6)

**1,066 of 1,243 installs passed** (87.7% of the 1,215 we can judge without an API key).

Night by night: Nov 30 907/1,094 · Dec 1 914/1,094 · Dec 2 1,022/1,194 · Dec 3 1,068/1,243 · Dec 4 1,066/1,243 · Dec 5 1,057/1,243 · Dec 6 1,066/1,243.

**By agent on Dec 6** (installs we can judge without an API key):

| Agent | Passed | Rate |
|---|---|---|
| Claude Code | 375 / 402 | 93.3% |
| Grok Build | 382 / 412 | 92.7% |
| Codex | 127 / 150 | 84.7% |
| Cursor | 65 / 85 | 76.5% |
| Pi | 117 / 166 | 70.5% |

**Standout:** [MCP time (reference)](/skills/mcp-time/) installed clean in all 5 agents this week with no flakes. Time and timezone conversion.

**Fixed:** [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [@next-ai-drawio/mcp-server](/skills/next-ai-drawio-mcp-server/), [@putervision/vision-memory-mcp](/skills/putervision-vision-memory-mcp/), [@ironbee-ai/devtools](/skills/ironbee-ai-devtools/), [@benborla29/mcp-server-mysql](/skills/benborla29-mcp-server-mysql/) (14 installs total). **Broke:** [Convex](/skills/convex/), [comfyui-mcp](/skills/comfyui-mcp/), [@benborla29/mcp-server-mysql](/skills/benborla29-mcp-server-mysql/) (5 installs total). **Flaky:** [mcp-local-rag](/skills/mcp-local-rag/), [Hyperframes](/skills/hyperframes/), [comfyui-mcp](/skills/comfyui-mcp/), [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [korean-law-mcp](/skills/korean-law-mcp/) and 34 more.

Full report: [skillmaxx.gilventures.ai/reports/2026-12-06/](/reports/2026-12-06/) · Week chart: [skillmaxx.gilventures.ai/reports/week/2026-49/](/reports/week/2026-49/) · Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)

## 📝 On the blog

- Wednesday: [API-key failures vs broken MCP servers (Dec 2 check): 1,022 of 1,194 passed](/blog/midweek-2026-49/)
- Sunday: [Week 2026-49 scorecard: Codex MCP (52.5%) vs Claude Code & Cursor](/blog/week-2026-49/)

## 🔍 Spotlight: Plugins vs. standalone skills vs. MCP servers

SkillMaxx tracks three formats in one catalog: marketplace plugins, standalone Agent Skills (`SKILL.md` installed via `npx skills add`), and MCP servers (reference and npm). Plugins pack metadata and commands cleanly inside one agent's marketplace, while standalone skills and MCP servers aim to work across all five CLIs. See how each format is verified on [How we test](/how-we-test/).

**This week by format (Dec 6):** Plugins 760/800 (95.0%) · npm MCP 102/225 (45.3%) · Reference MCP 54/68 (79.4%) · Agent Skills 150/150 (100.0%).

## 👀 On our radar (not tested by us yet)

- [From one Claude Code session to a team of agents](https://rjcorwin.github.io/blog/from-one-claude-code-session-to-a-team-of-agents.html) (62 pts, [HN](https://news.ycombinator.com/item?id=50710011))
- [Tell HN: It's not just Claude, Codex (6.2-Astra Ultra) is also sabotaging work](https://news.ycombinator.com/item?id=50722618) (18 pts)
- [Show HN: Fewer – I cut 86% of Claude Code tokens with the same answers](https://github.com/hazemdawahi/fewer) (12 pts, [HN](https://news.ycombinator.com/item?id=50701867))
- [Rebuilding the Metabase MCP server: lessons for MCP tool design](https://www.metabase.com/blog/mcp-tool-design-lessons) (11 pts, [HN](https://news.ycombinator.com/item?id=50748452))

Want one of these in the nightly run? Reply with the name.

## 🛡️ Sandbox note: Why missing API keys are not bugs

Our nightly containers start with an empty home folder and zero API keys or logins. Any SaaS MCP server or plugin that asks for a token at startup fails our keyless check and gets grouped under needs your key rather than broken. Open any listing from [today's report](/reports/latest/) to inspect the exact error line and required environment variable.

## 🔧 Tip of the week

**Retry once before you give up on an install.** 39 add-ons passed on some nights and failed on others this week, usually because of a slow download or a network timeout, not a real bug. Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🙏 Tell us

1. **One skill repo or MCP server you want added** to the nightly sandbox run ([submit here](/submit/)).
2. **Did our keyless sandbox mislabel a credential-gated tool?** Reply with the URL and we will inspect the log.
3. **Which coding agent is your daily driver right now:** Claude Code, Codex, Grok Build, Cursor, or Pi?

I read every reply.

---

**Sponsor:** This spot is open. Founding rate: **$19 for 1 issue** (or **$59/mo for 4 issues**, about $15 each). Placements are always labeled; see [skillmaxx.gilventures.ai/advertise/](/advertise/)

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
