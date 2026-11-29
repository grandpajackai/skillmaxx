---
layout: base.njk
title: "SkillMaxx #5: 908 of 1,094 agent add-on installs passed"
desc: "Issue #5 of SkillMaxx Weekly: 908 of 1,094 installs of skills, plugins and MCP servers passed on Nov 29, 2026. 53 fixed, 32 broke, 45 flaky."
permalink: /newsletter/issue-5/
ogType: article
issue: 5
issueDate: "2026-11-29"
date: 2026-11-29
tags: issues
week: "2026-48"
jsonld: {"@context": "https://schema.org", "@type": "Article", "headline": "SkillMaxx #5: 908 of 1,094 agent add-on installs passed", "datePublished": "2026-11-29", "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"}, "image": "https://skillmaxx.gilventures.ai/assets/newsletter/skillmaxx-banner-1200x300.png"}
---
<div class="wrap prose nlissue">
<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #5</p>
<h1 class="ph">SkillMaxx #5: 908 of 1,094 agent add-on installs passed</h1>
<p class="lead">908 of 1,094 installs passed on Nov 29. <span class="muted">Test data from Nov 23 to Nov 29, 2026.</span></p>

![SkillMaxx](/assets/newsletter/skillmaxx-banner-1200x300.png)

## hey, Brandon here 👋

Hope you had a good Thanksgiving week. Our nightly sandboxes kept running right through the holiday so you can see which add-ons held steady and which ones slipped.

This week we ran 7 nightly install tests (Nov 23 to Nov 29) of agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, 85.2% of the installs we can judge without an API key passed. That's up from 77.7% on Nov 22 (7.5 points).

**53** installs started working, **32** broke (failed two nights running) and **45** add-ons flipped between pass and fail.

This issue is put together automatically from our nightly test logs, and every number links to the report it came from.

## 📊 This week's numbers (Nov 29)

**908 of 1,094 installs passed** (85.2% of the 1,066 we can judge without an API key).

Night by night: Nov 23 905/1,085 · Nov 24 921/1,085 · Nov 25 921/1,085 · Nov 26 920/1,085 · Nov 27 925/1,085 · Nov 28 909/1,094 · Nov 29 908/1,094.

**By agent on Nov 29** (installs we can judge without an API key):

| Agent | Passed | Rate |
|---|---|---|
| Grok Build | 353 / 384 | 91.9% |
| Claude Code | 341 / 371 | 91.9% |
| Codex | 96 / 119 | 80.7% |
| Pi | 85 / 138 | 61.6% |
| Cursor | 33 / 54 | 61.1% |

**Standout:** [MCP time (reference)](/skills/mcp-time/) installed clean in all 5 agents this week with no flakes. Time and timezone conversion.

**Fixed:** [@bitbonsai/mcpvault](/skills/bitbonsai-mcpvault/), [@next-ai-drawio/mcp-server](/skills/next-ai-drawio-mcp-server/), [aiterm-mcp](/skills/aiterm-mcp/), [korean-law-mcp](/skills/korean-law-mcp/), [mbox-mcp](/skills/mbox-mcp/) (53 installs total). **Broke:** [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [@cyanheads/pubmed-mcp-server](/skills/cyanheads-pubmed-mcp-server/), [@putervision/vision-memory-mcp](/skills/putervision-vision-memory-mcp/), [browser-devtools-mcp](/skills/browser-devtools-mcp/), [Chrome DevTools](/skills/chrome-devtools/) (32 installs total). **Flaky:** [mcp-local-rag](/skills/mcp-local-rag/), [browser-devtools-mcp](/skills/browser-devtools-mcp/), [Hyperframes](/skills/hyperframes/), [comfyui-mcp](/skills/comfyui-mcp/), [@rigour-labs/mcp](/skills/rigour-labs-mcp/) and 40 more.

Full report: [skillmaxx.gilventures.ai/reports/2026-11-29/](/reports/2026-11-29/) · Week chart: [skillmaxx.gilventures.ai/reports/week/2026-48/](/reports/week/2026-48/) · Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)

## 📝 On the blog

- Wednesday: [Why npm MCP servers fail more than plugins (Nov 25 check): 921 of 1,085 passed](/blog/midweek-2026-48/)
- Sunday: [Week 2026-48 scorecard: 908 of 1,066 passed, and why Pi lags on plugins](/blog/week-2026-48/)

## 🔍 Spotlight: Cross-agent MCP compatibility

If you use more than one coding agent, MCP servers are the fastest way to keep the same tools across setups. Official reference servers and clean npm packages behave almost identically across Claude Code, Codex, Grok Build, Cursor and Pi once slow npm downloads are cached ahead of time. Browse every server tested in all five agents on [Best MCP servers](/best/mcp-servers/) or our [Cursor MCP guide](/guides/best-mcp-servers-cursor/).

**This week's receipt (Nov 29):** 20 of 57 tested MCP servers connected cleanly in all 5 coding agents.

## 👀 On our radar (not tested by us yet)

- [Does Task Framing Change How Claude Code Works? A Preliminary Study](https://xinyadu.github.io/blog/claude-code-sabotage.html) (964 pts, [HN](https://news.ycombinator.com/item?id=50676390))
- [Google Will Make AI Agents Use Its MCP Servers. The Gmail One Can't Send Email](https://techstackups.com/articles/google-workspace-ai-agents-mcp/) (422 pts, [HN](https://news.ycombinator.com/item?id=50653477))
- [Show HN: An agent skill that optimizes code with falsifiable hypotheses](https://chszlab.github.io/AgenticAlgorithmEngineering/) (136 pts, [HN](https://news.ycombinator.com/item?id=50611593))
- [Back up your Claude Code sessions and use them on any machine](https://session-vault.dev/) (31 pts, [HN](https://news.ycombinator.com/item?id=50655243))

Want one of these in the nightly run? Reply with the name.

## 🧭 Why one bad night does not mark a tool broken

A single failed install in a clean sandbox can come from a registry blip or a slow package host. That is why SkillMaxx retries every failure once in a fresh container, labels flip-floppers as flaky, and waits for two bad nights in a row before calling anything broken. Full rules: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🔧 Tip of the week

**Retry once before you give up on an install.** 45 add-ons passed on some nights and failed on others this week, usually because of a slow download or a network timeout, not a real bug. Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🙏 Tell us

1. **One MCP server or plugin you want tested** before you wire it into your setup.
2. **Did we get your tool wrong?** Send the link and we will rerun it and fix the page.
3. **Which breakdown helps you more:** cross-agent MCP tables or per-agent plugin lists?

I read every reply.

---

**Sponsor:** This spot is open. Founding rate: **$19 for 1 issue** (or **$59/mo for 4 issues**, about $15 each). Placements are always labeled; see [skillmaxx.gilventures.ai/advertise/](/advertise/) BFCM (through Nov 30 ET): Category and Newsletter founding slots lock for 12 months; Featured is $19 for December (code `BFCM-FEATURED-DEC`, one slot).

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
