---
layout: base.njk
title: "SkillMaxx #9: 1,077 of 1,247 agent add-on installs passed"
desc: "Issue #9 of SkillMaxx Weekly: 1,077 of 1,247 installs of skills, plugins and MCP servers passed on Dec 27, 2026. 5 fixed, 6 broke, 16 flaky."
permalink: /newsletter/issue-9/
ogType: article
issue: 9
issueDate: "2026-12-27"
date: 2026-12-27
tags: issues
week: "2026-52"
jsonld: {"@context": "https://schema.org", "@type": "Article", "headline": "SkillMaxx #9: 1,077 of 1,247 agent add-on installs passed", "datePublished": "2026-12-27", "author": {"@type": "Organization", "name": "SkillMaxx"}, "publisher": {"@type": "Organization", "name": "SkillMaxx"}, "image": "https://skillmaxx.gilventures.ai/assets/newsletter/skillmaxx-banner-1200x300.png"}
---
<div class="wrap prose nlissue">
<p class="crumbs"><a href="/">SkillMaxx</a> / <a href="/newsletter/">Newsletter</a> / Issue #9</p>
<h1 class="ph">SkillMaxx #9: 1,077 of 1,247 agent add-on installs passed</h1>
<p class="lead">1,077 of 1,247 installs passed on Dec 27. <span class="muted">Test data from Dec 21 to Dec 27, 2026.</span></p>

![SkillMaxx](/assets/newsletter/skillmaxx-banner-1200x300.png)

## hey, Brandon here 👋

This week we ran 7 nightly install tests (Dec 21 to Dec 27) of agent skills, plugins and MCP servers in Claude Code, Codex, Grok Build, Cursor and Pi. On the latest night, 88.4% of the installs we can judge without an API key passed. That's up from 88.3% on Dec 20 (0.1 points).

**5** installs started working, **6** broke (failed two nights running) and **16** add-ons flipped between pass and fail.

This issue is put together automatically from our nightly test logs, and every number links to the report it came from.

## 📊 This week's numbers (Dec 27)

**1,077 of 1,247 installs passed** (88.4% of the 1,218 we can judge without an API key).

Night by night: Dec 21 1,077/1,247 · Dec 22 1,077/1,247 · Dec 23 1,080/1,247 · Dec 24 1,080/1,247 · Dec 25 1,078/1,247 · Dec 26 1,076/1,247 · Dec 27 1,077/1,247.

**By agent on Dec 27** (installs we can judge without an API key):

| Agent | Passed | Rate |
|---|---|---|
| Claude Code | 374 / 402 | 93.0% |
| Grok Build | 383 / 413 | 92.7% |
| Codex | 130 / 150 | 86.7% |
| Cursor | 68 / 85 | 80.0% |
| Pi | 122 / 168 | 72.6% |

**Standout:** [MCP time (reference)](/skills/mcp-time/) installed clean in all 5 agents this week with no flakes. Time and timezone conversion.

**Fixed:** [gdharness](/skills/gdharness/), [Spanner](/skills/spanner/) (5 installs total). **Broke:** [Vibe Prospecting](/skills/vibe-prospecting/), [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [mcp-local-rag](/skills/mcp-local-rag/), [Hyperframes](/skills/hyperframes/) (6 installs total). **Flaky:** [comfyui-mcp](/skills/comfyui-mcp/), [Hyperframes](/skills/hyperframes/), [@rigour-labs/mcp](/skills/rigour-labs-mcp/), [agent-postbox](/skills/agent-postbox/), [mcp-local-rag](/skills/mcp-local-rag/) and 11 more.

Full report: [skillmaxx.gilventures.ai/reports/2026-12-27/](/reports/2026-12-27/) · Week chart: [skillmaxx.gilventures.ai/reports/week/2026-52/](/reports/week/2026-52/) · Is your tool safe today? [skillmaxx.gilventures.ai/reports/latest/](/reports/latest/)

## 📝 On the blog

- Wednesday: [Mid-week check, Dec 23: 1,080 of 1,247 agent add-on installs passed](/blog/midweek-2026-52/)
- Sunday: [Agent add-on installs, week of Dec 21, 2026: 1,077 of 1,218 passed](/blog/week-2026-52/)

## 👀 On our radar (not tested by us yet)

- [Ask HN: Where did you move to from Claude Code](https://news.ycombinator.com/item?id=51002896) (1413 pts)
- [4k malicious agent skills on skills.sh deliver a Windows infostealer](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (334 pts, [HN](https://news.ycombinator.com/item?id=50992330))
- [Show HN: Pi, Claude Code and OpenCode plugin that switches when you hit refusals](https://github.com/day50-dev/unrefuse) (144 pts, [HN](https://news.ycombinator.com/item?id=51001491))
- [Compute on Demand – P2P GPU Compute Marketplace and MCP Server on Base](https://github.com/Pinchloaf/compute-on-demand-mainnet) (9 pts, [HN](https://news.ycombinator.com/item?id=51069464))

Want one of these in the nightly run? Reply with the name.

## 🔧 Tip of the week

**Retry once before you give up on an install.** 16 add-ons passed on some nights and failed on others this week, usually because of a slow download or a network timeout, not a real bug. Here's how we tell the two apart: [flaky vs broken installs](/guides/flaky-vs-broken/).

## 🙏 Tell us

1. **One tool you want tested** before you install it.
2. **Did we get your tool wrong?** Send the link and we'll rerun it and fix the page.

I read every reply.

---

<aside class="nlsponsor nlsponsor-branded" aria-label="Sponsor" style="--sb:#818CF8">
<div class="nlsponsor-top"><span class="nlsponsor-logo"><img src="/assets/sponsors/browserless-mark.svg" alt="Browserless logo" width="44" height="44" loading="lazy"></span><span class="nlsponsor-badges"><span class="nlsponsor-kicker">Sponsor</span><span class="nlsponsor-badge">Founding Sponsor</span></span></div>
<p class="nlsponsor-name">Browserless</p>
<p class="nlsponsor-copy">Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands. Your agent gets in, and gets it done.</p>
<figure class="nlsponsor-art"><img src="/assets/sponsors/browserless-showcase-1200x675.png" alt="Browserless Founding Sponsor spotlight graphic for SkillMaxx Weekly" width="1200" height="675" loading="lazy" decoding="async"></figure>
<p class="nlsponsor-links"><a href="/skills/browserless/">Browserless listing</a> · paid placements never change test results.</p>
<div class="nlsponsor-foot"><p class="nlsponsor-cta"><a href="https://www.browserless.io/?utm_source=skillmaxx&amp;utm_medium=sponsorship&amp;utm_campaign=skillmaxx_sponsorship_2026" rel="noopener sponsored">Visit browserless.io <span aria-hidden="true">&#8594;</span></a></p><span class="nlsponsor-domain">browserless.io</span></div>
</aside>

Built a skill? We'll run it through all five agents: [skillmaxx.gilventures.ai/submit/](/submit/)

</div>
{% include "nlembed.njk" %}
