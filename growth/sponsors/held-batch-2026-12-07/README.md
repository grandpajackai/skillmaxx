# Held first-touch batch — 2026-12-07

**Status: RELEASED 2026-12-07** for the seven first-touch emails, after Brandon approved sending the held emails ("Yes to sending the held emails, we should never hold, we need frequency and volume."). Six are queued for the Mac (`growth/outreach/queue-2026-12-07/jobs.json` and `queue-2026-12-08/jobs.json`; purpose `outreach_first`). **Morphik (`adi@morphik.ai`) was not re-queued:** Mac `purposes.jsonl` already has an `outreach_first` send on 2026-11-30 11:05 ET, and the Nov 30 email-results file later skipped a second attempt as "already in Sent". The never_twice rule would block another first touch. **Cerbos stays hand-submit only** (section 8 below); the partner-programme form is not submitted from the box and was not queued. Nothing has been sent from the box; no Zoho drafts. Under the Dec 5 rule, one yes also covers one scheduled first follow-up 7 days after a first touch actually goes out.


Numbers used (the only ones quoted): Dec 7 report, 1,072 of 1,243 installs passed across 464 add-ons (Claude Code 376/408, Codex 128/156, Grok Build 384/417, Cursor 66/91, Pi 118/171), https://skillmaxx.gilventures.ai/reports/2026-12-07/ . Founding sponsors booked: 0 of 10. Prices are the published founding rates on /advertise/.

All 8 bodies and subjects pass `sendguard.rules.check_copy` for `outreach_first` (re-checked 2026-12-07 after the founding-sponsor bonus line was added, read-only). Subjects avoid `$` amounts and long digit runs, because the send guard's `product_code_subject` rule blocks them, and the follow-up reuses the subject as `Re:`. That rule is why Dify, Arize, Teleport and Zenrows follow-ups were skipped on Dec 3. Every body ends with the CAN-SPAM opt-out line and the Gil Ventures LLC postal address. The Mac runner also appends the footer, and it de-duplicates if the opt-out line is already present.

Excluded on purpose: everyone already in `PIPELINE.csv` as Contacted, Replied, declined, bounced or opted-out; the 17 HELD pitches in `growth/sponsors/ad-kit-2026-12/`; the Sales Nav LinkedIn names. Also excluded are the 8 shared-inbox Target rows Brandon asked us to leave alone (Decagon, Synthflow, Tavus, Pulumi, Runloop, Restate, Nhost, Payload CMS). Their sites were re-checked Dec 7 and still show no named contact and no partnerships@/collaborations@-style inbox, so the Nov 30 role-inbox allowance doesn't apply. Payload's homepage exposes `james@payloadcms.com` only inside CMS author JSON, not as a published contact, so it isn't used. New Targets **Algolia** (partners@ is published for commercetools services work) and **PackyAPI** (shared contact@ inbox, plus a brand-fit question because it resells model APIs) are logged in PIPELINE.csv but not drafted.

## Recipients (8)

| # | Company | To | Type | Source (verified live 2026-12-07) | Priority |
|---|---|---|---|---|---|
| 1 | Temporal | aipartners@temporal.io | AI partner team inbox | https://temporal.io/partners/ai ("Questions? Reach us at aipartners@temporal.io") | RELEASED, queued Dec 8 |
| 2 | Fireworks AI | devrel@fireworks.ai | DevRel inbox | https://fireworks.ai/community (FAQ: "Can Fireworks support my YouTube channel or course? ... Email devrel@fireworks.ai") | RELEASED, queued Dec 8 |
| 3 | Morphik | adi@morphik.ai | named (Adi) | https://morphik.ai (already first-touched: purposes.jsonl outreach_first 2026-11-30 11:05 ET; a later Nov 30 run skipped as "already in Sent") | SKIPPED, already contacted |
| 4 | Neo4j | partners@neo4j.com | partners@ role inbox | https://neo4j.com/partners/neo4j-partner-program/ ("For partner related inquiries, please email partners@neo4j.com") | RELEASED, queued Dec 7 |
| 5 | AgentsNet | partners@agentsnet.ai | partners@ role inbox | https://agentsnet.ai/partners/ ("Email: partners@agentsnet.ai") | RELEASED, queued Dec 7 |
| 6 | Couchbase | partners@couchbase.com | partners@ role inbox | https://www.couchbase.com/contact/ (FAQ: "email partners@couchbase.com directly") | RELEASED, queued Dec 7 |
| 7 | Factory | partners@factory.com | partners@ role inbox | https://factory.ai/partners ("Email partners@factory.com"; page targets partner firms, so it's a stretch) | RELEASED, queued Dec 7 |
| 8 | Cerbos | form | partner-programme form | https://www.cerbos.dev/partner-programme (apply form; submitted by hand only) | not queued, hand-submit only |

---

## 1. Temporal — aipartners@temporal.io

**Subject:** durable agents, in front of people choosing agent tools

```
Hi Temporal team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. Last night's run: 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

Your AI partners page talks about reaching the engineers who ship AI to production. Our readers are that same crowd one step earlier: they're choosing what to bolt onto their coding agent, and "what happens when a long agent run dies halfway" is the question that keeps coming up.

Honest ask: would you take a founding newsletter slot at $19 an issue ($59/mo for 4)? It's one labeled block, about 50 words and a link. We launched in October, so the list is small (hence the price), and money never changes a test result. Zero of our 10 founding slots are booked, so you wouldn't be crowded.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

One question I'm curious about either way: are your AI partners shipping agent skills or MCP servers yet, or is it mostly SDK integrations so far?

A one-line "not now" helps too.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 2. Fireworks AI — devrel@fireworks.ai

**Subject:** a small newsletter for people wiring models into coding agents

```
Hi Fireworks DevRel,

Your community page says to email you if a channel or course could use Fireworks support, so here I am.

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in five coding agents (Claude Code, Codex, Grok Build, Cursor, Pi) and publishes the logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

The people reading us are exactly the ones swapping models under their agents to see what's faster and cheaper. Would a founding newsletter slot be worth trying: $19 an issue ($59/mo for 4), one labeled block, about 50 words and a link? We're two months old and small, which is why it's priced like a sandwich. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Curious too: when builders move a coding agent onto Fireworks, what breaks first for them, config or tool calling?

Even "not a fit" is a helpful answer.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 3. Morphik — adi@morphik.ai

**Subject:** multimodal RAG, in front of agent builders

```
Hi Adi,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes what installed, with logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

Retrieval comes up constantly with the people reading our results. Once an agent can install tools, the next question is what it can actually look things up in, and PDFs-with-diagrams is where most setups fall over.

Honest ask: would you take a founding newsletter slot at $19 an issue ($59/mo for 4)? It's one labeled block, about 50 words and a link, locked for 6 months for the first 10 sponsors (none booked yet). We launched in October, so the audience is small, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

A quick "not now" is genuinely useful too.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 4. Neo4j — partners@neo4j.com

**Subject:** graph memory for agents, in front of people picking agent tools

```
Hi partners team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

I'm writing to the Neo4j partners inbox, but this isn't a reseller inquiry, so feel free to forward it to whoever owns developer marketing. Our readers are developers deciding which MCP servers and memory tools to give their coding agents, and graph-backed agent memory is a topic they keep circling.

The ask is small: a founding newsletter slot at $19 an issue ($59/mo for 4), one labeled block, about 50 words and a link. We launched in October, so the list is small and the price matches. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If it's useful, I'd also love to know which Neo4j MCP server you'd want developers to try first.

A one-line "not now" helps too.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 5. AgentsNet — partners@agentsnet.ai

**Subject:** agent-to-agent messaging, in front of MCP users

```
Hi AgentsNet team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

Your partners page says AgentsNet works as a plain stdio MCP server in any client, which is exactly the claim our nightly runs check. Listing is free: if you'd like it in the nightly tests, submit it at https://skillmaxx.gilventures.ai/submit/ and the results go public whether or not you ever pay us.

Separately, an honest ask: would a founding Category slot ($15/mo) or a newsletter slot ($19 an issue) be worth a try? Everything paid is labeled Sponsored, and money never changes a test result. We're two months old, so the audience is small, hence the prices.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Which client do your users install AgentsNet into most today?

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 6. Couchbase — partners@couchbase.com

**Subject:** a data layer for agents, in front of agent builders

```
Hi Couchbase partners team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

This is a small marketing-partnership note rather than a reseller application, so please forward it if someone else owns developer marketing. Our readers are developers choosing what their coding agents connect to, and "where does the agent keep its state" is a recurring question.

The ask: a founding newsletter slot at $19 an issue ($59/mo for 4), one labeled block, about 50 words and a link. We launched in October, so the list is small and the price matches. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

A one-line "not now" is genuinely helpful.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 7. Factory — partners@factory.com (lower priority)

**Subject:** coding agents, and the people who install-test them nightly

```
Hi Factory team,

I'm Brandon. I know your partners page is aimed at firms, so this is a slightly sideways note; please forward it if someone else owns developer marketing.

I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. Last night 1,072 of 1,243 installs passed across 464 add-ons. https://skillmaxx.gilventures.ai/reports/2026-12-07/

Our readers are developers actively comparing coding agents and what to plug into them, which is the crowd Droids compete for. Would a founding newsletter slot be worth a try: $19 an issue ($59/mo for 4), one labeled block, about 50 words and a link? We're two months old, so the list is small, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Do Droids load agent skills or MCP servers the same way Claude Code does? If so, we'd happily add Droid as a sixth agent in the tests, sponsor or not.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130
```

## 8. Cerbos — partner-programme form (submit by hand only)

**Form:** https://www.cerbos.dev/partner-programme. Use company SkillMaxx (Gil Ventures LLC), the skillmaxx@gilventures.ai email and the site https://skillmaxx.gilventures.ai .

**Message field:**

```
Hi Cerbos team. I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, with public logs (Dec 7: 1,072 of 1,243 installs passed across 464 add-ons, https://skillmaxx.gilventures.ai/reports/2026-12-07/). This is a small marketing-partnership idea, not a reseller application. Our readers are developers deciding what their agents are allowed to touch, and authorization for agents keeps coming up. Would a founding newsletter slot ($19 an issue, labeled, about 50 words and a link) be worth trying? We're early and small, and money never changes a test result. Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge. A "not now" helps too. Not interested? Reply "no thanks" and I won't email again. Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130.
```
