---
layout: base.njk
title: "SkillMaxx #8: 1,076 of 1,247 agent add-on installs passed"
desc: "Issue #8 of SkillMaxx Weekly: 1,076 of 1,247 installs of skills, plugins and MCP servers passed on Dec 20, 2026. 0 fixed, 2 broke, 23 flaky."
permalink: /newsletter/issue-8/
ogType: article
issue: 8
issueDate: "2026-12-20"
date: 2026-12-20
tags: issues
week: "2026-51"
jsonld: {"@context": "https://schema.org", "@type": "Article", "headline": "SkillMaxx #8: 1,076 of 1,247 agent add-on installs passed", "datePublished": "2026-12-20", "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"}, "image": "https://skillmaxx.gilventures.ai/assets/newsletter/skillmaxx-banner-1200x300.png"}
---
<div class="wrap prose nlissue">
<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #8</p>
<h1 class="ph">SkillMaxx #8: 1,076 of 1,247 agent add-on installs passed</h1>
<p class="lead">1,076 of 1,247 installs passed on Dec 20. <span class="muted">Test data from Dec 14 to Dec 20, 2026.</span></p>

![SkillMaxx](/assets/newsletter/skillmaxx-banner-1200x300.png)

## hey, Brandon here 👋

This week we ran 7 nightly install tests (Dec 14 to Dec 20) of agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, 87.9% of the installs we can judge without an API key passed. That's flat from 87.9% on Dec 13.

**0** installs started working, **2** broke (failed two nights running) and **23** add-ons flipped between pass and fail.

This issue is put together automatically from our nightly test logs, and every number links to the report it came from.

## 📊 This week's numbers (Dec 20)

**1,076 of 1,247 installs passed** (87.9% of the 1,224 we can judge without an API key).

Night by night: Dec 14 1,075/1,243 · Dec 15 1,076/1,243 · Dec 16 1,076/1,246 · Dec 17 1,076/1,246 · Dec 18 1,077/1,246 · Dec 19 1,077/1,247 · Dec 20 1,076/1,247.

**By agent on Dec 20** (installs we can judge without an API key):

| Agent | Passed | Rate |
|---|---|---|
| Claude Code | 376 / 404 | 93.1% |
| Grok Build | 384 / 413 | 93.0% |
| Codex | 129 / 152 | 84.9% |
| Cursor | 67 / 87 | 77.0% |
| Pi | 120 / 168 | 71.4% |

**Standout:** [MCP time (reference)](/skills/mcp-time/) installed clean in all 5 agents this week with no flakes. Time and timezone conversion.

**Broke:** [Hyperframes](/skills/hyperframes/), [mcp-local-rag](/skills/mcp-local-rag/). **Flaky:** [comfyui-mcp](/skills/comfyui-mcp/), [mcp-local-rag](/skills/mcp-local-rag/), [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [Hyperframes](/skills/hyperframes/), [agent-postbox](/skills/agent-postbox/) and 18 more.

Full report: [skillmaxx.gilventures.ai/reports/2026-12-20/](/reports/2026-12-20/) · Week chart: [skillmaxx.gilventures.ai/reports/week/2026-51/](/reports/week/2026-51/) · Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)

## 📝 On the blog

- Wednesday: [Skills vs plugins vs MCP servers (Dec 16 check): 1,076 of 1,246 passed](/blog/midweek-2026-51/)
- Sunday: [Week 2026-51 scorecard: Pi MCP (58.2%) vs plugins (66.7%) across 7 runs](/blog/week-2026-51/)

## 👀 On our radar (not tested by us yet)

- [Brazil's Nubank will provide an MCP server for AI agents](https://nu-mcp.nubank.com.br/?lang=en) (133 pts, [HN](https://news.ycombinator.com/item?id=50899739))
- [Launch HN: AgentJam (YC W25) – Allow your agent to speak to any agent on the web](https://news.ycombinator.com/item?id=50891739) (83 pts)
- [Show HN: An open-source linter for SKILL.md where every rule quotes the docs](https://github.com/skillland-io/skill-validator) (34 pts, [HN](https://news.ycombinator.com/item?id=50889337))
- [Claude Code is killing the Clean Code star](https://news.ycombinator.com/item?id=50957745) (10 pts)

Want one of these in the nightly run? Reply with the name.

## 🔧 Tip of the week

**Retry once before you give up on an install.** 23 add-ons passed on some nights and failed on others this week, usually because of a slow download or a network timeout, not a real bug. Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🙏 Tell us

1. **One tool you want tested** before you install it.
2. **Did we get your tool wrong?** Send the link and we'll rerun it and fix the page.

I read every reply.

---

<aside class="nlsponsor nlsponsor-branded" aria-label="Sponsor" style="--sb:#818CF8">
<div class="nlsponsor-top"><span class="nlsponsor-logo"><img src="/assets/sponsors/browserless-mark.svg" alt="Browserless logo" width="44" height="44" loading="lazy"></span><span class="nlsponsor-badges"><span class="nlsponsor-kicker">Sponsor</span><span class="nlsponsor-badge">Founding Sponsor</span></span></div>
<p class="nlsponsor-name">Browserless</p>
<p class="nlsponsor-copy">Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands. Your agent gets in, and gets it done.</p>
<figure class="nlsponsor-art"><img src="/assets/sponsors/browserless-showcase-1200x675.png" alt="Browserless Founding Sponsor spotlight graphic for SkillMaxx Weekly" width="1200" height="675" decoding="async"></figure>
<p class="nlsponsor-links"><a href="/skills/browserless/">Browserless MCP listing</a> · paid placements never change test results.</p>
<div class="nlsponsor-foot"><p class="nlsponsor-cta"><a href="https://www.browserless.io/?utm_source=skillmaxx&amp;utm_medium=sponsorship&amp;utm_campaign=skillmaxx_sponsorship_2026" rel="noopener sponsored">Visit browserless.io <span aria-hidden="true">&#8594;</span></a></p><span class="nlsponsor-domain">browserless.io</span></div>
</aside>

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
