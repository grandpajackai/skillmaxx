---
layout: base.njk
title: "SkillMaxx #7: 1,072 of 1,243 agent add-on installs passed"
desc: "Issue #7 of SkillMaxx Weekly: 1,072 of 1,243 installs of skills, plugins and MCP servers passed on Dec 13, 2026. 1 fixed, 7 broke, 19 flaky."
permalink: /newsletter/issue-7/
ogType: article
issue: 7
issueDate: "2026-12-13"
date: 2026-12-13
tags: issues
week: "2026-50"
jsonld: {"@context": "https://schema.org", "@type": "Article", "headline": "SkillMaxx #7: 1,072 of 1,243 agent add-on installs passed", "datePublished": "2026-12-13", "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"}, "image": "https://skillmaxx.gilventures.ai/assets/newsletter/skillmaxx-banner-1200x300.png"}
---
<div class="wrap prose nlissue">
<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #7</p>
<h1 class="ph">SkillMaxx #7: 1,072 of 1,243 agent add-on installs passed</h1>
<p class="lead">1,072 of 1,243 installs passed on Dec 13. <span class="muted">Test data from Dec 7 to Dec 13, 2026.</span></p>

![SkillMaxx](/assets/newsletter/skillmaxx-banner-1200x300.png)

## hey, Brandon here 👋

This week we ran 7 nightly install tests (Dec 7 to Dec 13) of agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, 87.9% of the installs we can judge without an API key passed. That's up from 87.7% on Dec 6 (0.2 points).

**1** install started working, **7** broke (failed two nights running) and **19** add-ons flipped between pass and fail.

This issue is put together automatically from our nightly test logs, and every number links to the report it came from.

## 📊 This week's numbers (Dec 13)

**1,072 of 1,243 installs passed** (87.9% of the 1,220 we can judge without an API key).

Night by night: Dec 7 1,072/1,243 · Dec 8 1,073/1,243 · Dec 9 1,071/1,243 · Dec 10 1,070/1,243 · Dec 11 1,070/1,243 · Dec 12 1,074/1,243 · Dec 13 1,072/1,243.

**By agent on Dec 13** (installs we can judge without an API key):

| Agent | Passed | Rate |
|---|---|---|
| Claude Code | 376 / 403 | 93.3% |
| Grok Build | 383 / 413 | 92.7% |
| Codex | 129 / 151 | 85.4% |
| Cursor | 66 / 86 | 76.7% |
| Pi | 118 / 167 | 70.7% |

**Standout:** [MCP time (reference)](/skills/mcp-time/) installed clean in all 5 agents this week with no flakes. Time and timezone conversion.

**Fixed:** [Hyperframes](/skills/hyperframes/). **Broke:** [Sumup](/skills/sumup/), [mcp-local-rag](/skills/mcp-local-rag/), [Deepeval](/skills/deepeval/), [Hyperframes](/skills/hyperframes/), [comfyui-mcp](/skills/comfyui-mcp/) (7 installs total). **Flaky:** [comfyui-mcp](/skills/comfyui-mcp/), [mcp-local-rag](/skills/mcp-local-rag/), [@dangahagan/weather-mcp](/skills/dangahagan-weather-mcp/), [Hyperframes](/skills/hyperframes/), [Runway Dev](/skills/runway-api/) and 14 more.

Full report: [skillmaxx.gilventures.ai/reports/2026-12-13/](/reports/2026-12-13/) · Week chart: [skillmaxx.gilventures.ai/reports/week/2026-50/](/reports/week/2026-50/) · Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)

## 📝 On the blog

- Wednesday: [Best agent add-on categories by pass rate (Dec 9 check): 1,071 of 1,243 passed](/blog/midweek-2026-50/)
- Sunday: [Week 2026-50 scorecard: Grok Build (98.2%) vs Claude Code (98.4%) plugins](/blog/week-2026-50/)

## 👀 On our radar (not tested by us yet)

- [Show HN: Frostbyte – A lightweight Linear alternative for you and Claude Code](https://getfrostbyte.dev/?via=hn) (58 pts, [HN](https://news.ycombinator.com/item?id=50802246))
- [Amazon Ergo vs. Claude: A Code Review Benchmark](https://kodus.io/en/amazon-ergo-vs-claude/) (33 pts, [HN](https://news.ycombinator.com/item?id=50795511))
- [Show HN: Hotline – Text or call local Claude Code and Codex from your phone](https://github.com/1broseidon/hotline) (8 pts, [HN](https://news.ycombinator.com/item?id=50813415))
- [Show HN: Callhome – Open-source, zero-auth MCP callback server in Go](https://github.com/casco-hq/callhome) (8 pts, [HN](https://news.ycombinator.com/item?id=50807727))

Want one of these in the nightly run? Reply with the name.

## 🔧 Tip of the week

**Retry once before you give up on an install.** 19 add-ons passed on some nights and failed on others this week, usually because of a slow download or a network timeout, not a real bug. Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🙏 Tell us

1. **One tool you want tested** before you install it.
2. **Did we get your tool wrong?** Send the link and we'll rerun it and fix the page.

I read every reply.

---

**Sponsor:** This spot is open. Founding rate: **$19 for 1 issue** (or **$59/mo for 4 issues**, about $15 each). Placements are always labeled; see [skillmaxx.gilventures.ai/advertise/](/advertise/)

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
