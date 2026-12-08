# Queue for Tue 2026-12-08

Nine first-touch emails plus the seven first follow-ups already queued in `fu.json`. The first-touches are from Brandon's Dec 7 approval to send the held emails ("Yes to sending the held emails, we should never hold, we need frequency and volume."). They are person inboxes only, purpose `outreach_first`, and they keep the founding-sponsor bonus line from PR #213 plus the CAN-SPAM footer. `run_day.py` loads this folder when `--date` (default: today) is 2026-12-08. The Mac LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master`, then sends at most one email per run with a random 20–60 minute gap. Daily cap is 30 (no bounce in the last 7 days), so all seven should go out Tuesday between 9 AM and 5 PM ET. The runner appends the opt-out line and the Gil Ventures LLC postal footer at send time (`lib.append_footer`). Nothing is sent from the box.


## First touches (`jobs.json`) — 9, all person inboxes, `outreach_first`

Queued 2026-12-07. Nothing sent from the box. Each letter is the approved held draft (not the generic `new_body()` template). Bodies already include the bonus line and the Gil Ventures LLC footer; `lib.append_footer` will not double the opt-out.

| Company | To | Source batch | Subject |
|---|---|---|---|
| Superpowers | jesse@fsck.com | ad-kit-2026-12 | Superpowers went 36 for 36 in our nightly install tests |
| Postiz | nevo@gitroom.com | ad-kit-2026-12 | Postiz has passed 36 nights in a row |
| Marmicode | kitchen@marmicode.io | ad-kit-2026-12 | angular-testing: 18 nights, 5 agents, zero failures |
| Superdesign | dev@superdesign.dev | ad-kit-2026-12 | founding sponsor of our Design page? |
| Fireworks AI | devrel@fireworks.ai | held-batch-2026-12-07 | a small newsletter for people wiring models into coding agents |
| Temporal | aipartners@temporal.io | held-batch-2026-12-07 | durable agents, in front of people choosing agent tools |
| Lovable | creators@lovable.dev | ad-kit-2026-12 | we install Lovable every night (it behaves) |
| Base44 | affiliates@base44.com | ad-kit-2026-12 | Base44 passes our nightly install tests (36 for 36) |
| MCPJam | founders@mcpjam.com | ad-kit-2026-12 | two teams that test MCP servers for fun |

`rank_jobs` still puts person inboxes first (all nine already are). Follow-ups interleave after every two new sends, so Tuesday's mix is 9 first-touches + 7 fu1s = 16 emails, under the daily cap of 30 (no bounce in the last 7 days as of Dec 7) and inside a 9 AM–5 PM ET window at the usual 20–60 minute gap. Ten of the remaining released first-touches were moved to `queue-2026-12-07/` so Monday's later Mac runs are not empty; four stay in `queue-2026-12-09/`.

## First follow-ups (`fu.json`) — 7

| Company | To | Kind / purpose | First touch | Due | Why it's eligible |
|---|---|---|---|---|---|
| Sendbird | partnerships@sendbird.com | `fu1` / `outreach_followup` | 2026-11-27 (messageId 1795798043546138400) | 2026-12-04 | Allowed role inbox (partnerships@, published on https://sendbird.com/partners). Original subject has no price, so the `Re:` subject passes `product_code_subject`. Due Dec 4, after the Dec 3 queue was built, so it was never queued. In-thread `Re:`. |
| AgentOps | adam@agentops.ai | `fu1` / `outreach_followup` | 2026-11-30 (messageId 1796047716558155100) | 2026-12-07 | Named contact. First touch went out 9:08 AM ET Nov 30, but PIPELINE.csv still said Target (fixed in the earlier Dec 8 queue PR). In-thread `Re:`. |
| Arize AI | partnerships@arize.com | `fu1` / `outreach_followup`, **new thread** | 2026-11-13 (messageId 1794585802761138400) | 2026-11-19 | Dec 3 fu1 was skipped (`product_code_subject`: original subject has `$19`). Queued again with a price-free subject as a new thread. Same published address. |
| Teleport | partnerships@goteleport.com | `fu1` / `outreach_followup`, **new thread** | 2026-11-16 (messageId 1794848605311155300) | 2026-11-23 | Same Dec 3 skip; new thread, price-free subject. |
| Dify | business@dify.ai | `fu1` / `outreach_followup`, **new thread** | 2026-11-23 (messageId 1795454456997041600) | 2026-11-30 | Same Dec 3 skip; new thread, price-free subject. `business@` is a published address (https://dify.ai/partners). |
| Zenrows | partnerships@zenrows.com | `fu1` / `outreach_followup`, **new thread** | 2026-11-23 (messageId 1795460497392042000) | 2026-11-30 | Same Dec 3 skip; new thread, price-free subject. |
| Stack AI | founders@stack-ai.com | `fu1` / `outreach_followup`, **new thread** | 2026-11-27 (messageId 1795798800016155100) | 2026-12-04 | Never queued on Dec 3 (due Dec 4). Left out of the first Dec 8 draft because a `Re:` of the `$19` subject would trip the same rule. `founders@` is published on https://stack-ai.com/contact. |

New-thread rows are dicts in `fu.json` (`new_thread: true`, `purpose: outreach_followup`, a subject with no `$` amount). `run_day.py` sends them with no `In-Reply-To`, so they are a new thread. The body is the standard fu1 letter (`fu1_body()`: latest weekly scorecard link, a one-line "not now", the opt-out line, and the Gil Ventures LLC postal footer). The send guard is not edited; a `Re:` of the original priced subject would still be blocked.

Subjects for the five new-thread rows:

- Arize AI: "following up, in front of people picking agent tools"
- Teleport: "following up, in front of people wiring agent identity"
- Dify: "following up, in front of people building agent workflows"
- Zenrows: "following up, in front of people wiring up scraping"
- Stack AI: "following up, in front of people building agent workflows"

The purpose of each send is a single first follow-up (`outreach_followup`, kind `fu1`). None of these has a second follow-up planned. Under the Dec 5 rule, any later touch needs Brandon's OK. The standard fu1 body now also includes the founding-sponsor bonus line from PR #213.

Checks done 2026-12-07: all seven rows are `Contacted` in PIPELINE.csv (no reply, decline, bounce or opt-out logged). Mac sent logs and `outreach-state/sent` show the Dec 3 skips for Dify, Arize AI, Teleport and Zenrows, and no successful follow-up for any of the five. A Zoho Sent/Inbox/Spam scan on 2026-12-04 (box outreach prep) showed 1 Sent message and 0 follow-ups for each, with no inbound from those domains. At send time `run_day.py` re-checks Zoho Inbox/Spam for the domain and skips on any inbound mail or opt-out. At send time `rank_jobs` still puts person inboxes ahead of role inboxes, so the Tuesday order is AgentOps, Dify, Stack AI, Sendbird, Arize AI, Teleport, then Zenrows, with the usual 20–60 minute gap.

## Not queued (and why)

- **Dify, Arize AI, Teleport, Zenrows, and Stack AI** are now queued above as new-thread fu1s (task SC-5, authorized under the batch-plus-one-follow-up rule). They are not left out.
- **Brave Search API, Coder, RevenueCat, BrowserStack:** fu1 went out Dec 3. A second follow-up needs Brandon's explicit OK.
- **The other Nov 23–27 first touches (Cursor, Apidog, Namespace, Northflank, Dagger, QA Wolf, Windsurf, PromptLayer, Steel, Zed, Glean, SigNoz, Superblocks, Appsmith, ToolJet, Budibase, Hygraph, Elastic, SingleStore, Rasa, Cleanlab, Speechmatics, Hume AI, and the Nov 23 hello@/sales@/contact@ rows):** shared inboxes (hello@, hi@, sales@, contact@, info@, team@). These stay held under the Nov 30 named-contact rule (see `queue-2026-12-03/needs-named-contact.json`).
- **Ably:** unmanaged-inbox auto-reply on Nov 27. Do not follow up.
- **Kinde:** in-thread pricing reply sent 9:00 AM ET Dec 7 (queue-2026-12-07). WorkOS and Liveblocks stay blocklisted. n8n is still held for Brandon. Autonomous (Warm - inbound) is never in a queue.
- **Second follow-ups / 14+ day rows:** none queued. The repo shows no explicit approval for them.

## Update Dec 7 ~5:10 PM ET: cleaned queue for Tue 9 AM ET (COO decisions after the bounce pause)

The send guard auto-paused sponsor email at 1:30 PM ET Dec 7 after 3 bounces: Hyperbrowser `founders@`, AgentsNet `partners@`, Couchbase `partners@` (a Google Group that rejects outside posts). Only Brandon resumes it; this change does not touch the pause.

- **Bounced addresses suppressed.** All three were added to the send guard's never-contact list on the Mac (`python3 -m sendguard suppress`, stored hashed in `~/.skillmaxx-guard/email/suppressed.txt`), so they and any follow-up to them are blocked as `suppressed_recipient`. Their PIPELINE.csv rows are now `Bounced`. `date_contacted` was left blank on purpose: the daily-cap rule reads bounce dates from that column, and filling it would cut Tuesday's cap from 30 to 20.
- **Monday leftovers moved here.** Hostinger, Mapbox, AI Hero, OpenAny and TinyFish were never sent on Monday. They were moved from `queue-2026-12-07/jobs.json` to the top of this `jobs.json`, each marked `"carry_over": 1..5`. `run_day.rank_jobs` now sends carry-over jobs first, in that order, before the usual named-then-role ordering. Subjects, bodies, purposes and approvals are unchanged.
- **Named-contact check.** Every queued address was checked for a published named person. One swap: MCPJam `founders@mcpjam.com` -> `matthew@mcpjam.com` (co-founder/CEO Matthew Wang, published with Marcelo Jimenez at https://opencoreventures.com/insights/postman-for-mcp-mcpjam-launches/; marcelo@ is also on https://www.mcpjam.com/blog/apps-sdk-everything). Greeting changed to "Hi Matthew,". No other queued company publishes a named person's email on its site, GitHub, docs or a press page. Notes: Marmicode's Younes Jaaidi lists `kitchen@` as his own contact on his GitHub profile, so it stays. TinyFish's CEO email appears only on a third-party funding directory (vcnewsdaily), not on a company or press page, so `info@` stays.
- **Free address check.** Syntax plus an MX lookup (dns.google) for all 21 queued addresses: all pass. No SMTP probing. Only Couchbase is a known Google Group (from its bounce notice); none of the queued domains shows a Google Groups MX.

**Tuesday Dec 8 order:** 5 carry-overs (Hostinger, Mapbox, AI Hero, OpenAny, TinyFish), then the 9 Tuesday first-touches, with the 7 follow-ups interleaved after every two new sends. 21 emails, under the 30/day cap. The Mac only sends once Brandon resumes the guard.

## Update Dec 7 ~5:15 PM ET: bounce dates recorded, Zenrows follow-up rolled to Wednesday

Correction to the previous update: the 3 bounced rows (Hyperbrowser, AgentsNet, Couchbase) now carry their real send date, `date_contacted` 2026-12-07, in PIPELINE.csv. The bounce-based cap reduction protects the domain, so it is honored. Tuesday's effective daily cap is **20** (20/day if any bounce landed in the previous 7 days).

Tuesday had 21 jobs in the interleaved order. The runner does not carry unsent jobs to the next day (each date loads only its own `queue-YYYY-MM-DD/`), so the 21st job, the **Zenrows follow-up** (`fu1`, new thread, `partnerships@zenrows.com`), was moved to `queue-2026-12-09/fu.json` with `"carry_over": 1`. Tuesday now has 20 jobs (14 first-touches + 6 follow-ups), exactly the cap. Order is unchanged.

## Update Dec 7 ~6:30 PM ET: founder-only hygiene (skill outreach-list-hygiene-and-bounce-recovery, section A)

Brandon (6:00 PM ET Dec 7): "make sure that the lists that we're using and the names that we're using reach founders ... really no guessing unless you're 99% sure or 100% sure".

Re-checked every Tuesday address. Kept or swapped only when the address belongs to a named founder/co-founder/CEO/owner and is published on the company's site, docs, GitHub (profile or commit), press kit/podcast notes or the person's own post. No verifier was used (no SMTP checks). Each kept row has a `hygiene` block with its source.

| Company | Before | After | Outcome | Source |
|---|---|---|---|---|
| AI Hero | team@aihero.dev | matt@totaltypescript.com | Swapped to founder Matt Pocock; greeting "Hi Matt,"; purpose outreach_first | https://www.mattpocock.com/faqs (business enquiries) |
| Superpowers | jesse@fsck.com | same | Kept: creator/owner Jesse Vincent | https://fsck.com |
| Postiz | nevo@gitroom.com | same | Kept: founder/CEO Nevo David | https://github.com/gitroomhq |
| Marmicode | kitchen@marmicode.io | younes@marmicode.io | Swapped to owner Younes Jaaidi | GitHub commit author email, https://github.com/marmicode/marmicode |
| Superdesign | dev@superdesign.dev | jason.zhou.design@gmail.com | Swapped to founder Jason Zhou; greeting "Hi Jason," | GitHub commit author email, https://github.com/superdesigndev/superdesign |
| MCPJam | matthew@mcpjam.com | same | Kept: co-founder/CEO Matthew Wang | OCV launch post |
| AgentOps (fu1) | adam@agentops.ai | same | Kept: co-founder | https://www.agentops.ai footer; his LinkedIn |
| Hostinger, Mapbox, OpenAny, TinyFish, Fireworks AI, Temporal, Lovable, Base44 | role/generic inboxes | dropped | No published founder email; role inbox not designated for sponsor requests | See `BRANDON-REACHOUT.md` |
| Sendbird, Arize AI, Teleport, Dify, Stack AI (fu1) | role inboxes | dropped | Follow-ups to role inboxes already emailed | See `BRANDON-REACHOUT.md` |

Tuesday now has 7 emails: 6 first-touches (AI Hero, Superpowers, Postiz, Marmicode, Superdesign, MCPJam) + 1 follow-up (AgentOps). Daily cap 20 through Dec 14.

## Update Dec 7 evening: founder refill after the COO sign-off (6:34 PM ET Dec 7)

The 15 leads dropped by founder-only hygiene were reworked under skill section A. 8 of them are back on Tuesday as **fresh first-touches to a named founder** (`outreach_first`, with a `hygiene` block naming the published source):

| Company | To | Founder | Source | Earlier contact |
|---|---|---|---|---|
| Lovable | anton.osika@gmail.com | Anton Osika, founder | his GitHub profile https://github.com/AntonOsika | none |
| Temporal | samar@temporal.io | Samar Abbas, co-founder/CTO | his GitHub profile https://github.com/samarabbas | none |
| TinyFish | shuhao@tinyfish.io | Shuhao Zhang, co-founder | his commits in tinyfish-io/agentql; profile bio | none |
| Sendbird | john@sendbird.com | John S. Kim, co-founder/CEO | podcast show notes (Customer Service Academy ep. 184) | partnerships@ Nov 27 (`prior_role_inbox`) |
| Arize AI | jason@arize.com | Jason Lopatecki, co-founder/CEO | his commits in Arize-ai/arize-skills | partnerships@ Nov 13 (`prior_role_inbox`) |
| Zenrows | ander@zenrows.com | Ander Rodriguez, co-founder | PyPI zenrows 1.4.0 author metadata; zenrows.com/about | partnerships@ Nov 23 (`prior_role_inbox`) |
| Dify | luyu@dify.ai | Luyu Zhang, founder/CEO | his commits in langgenius/dify | business@ Nov 23 (`prior_role_inbox`) |
| Stack AI | arosinol@stack-ai.com | Toni Rosinol, co-founder/CEO | his GitHub profile https://github.com/ToniRV | founders@ Nov 27 (`prior_role_inbox`) |

The four with an earlier role-inbox email are written as a first note to the founder, not a nudge. `run_day.py` gains a narrow exception: a dict job with `"prior_role_inbox": "<role address>"` may go out as a new first-touch even though the domain is in Sent, but only if the recipient is a different person-class address, was never emailed itself, and every earlier Sent message to that domain went to the named role address. Without that field the old domain-level "already in Sent" block is unchanged. Freemail recipients (gmail.com etc.) are now checked by exact address only, so one Gmail founder no longer blocks another.

Five new verified-founder leads were added: Confident AI (jeffreyip@), CrewAI (joaomdmoura@gmail), Mastra (calcsam@gmail), Runloop (wall@), Restate (till@).

**Tuesday Dec 8 total: 20** = 19 first-touches + 1 follow-up (AgentOps, adam@), exactly the 20/day cap. Follow-ups interleave after every two new sends. Morphik (adi@, first touch Nov 30) was considered as a second follow-up but left out: morphik.ai now presents Morphik as an AI back office for finance teams, so a sponsor pitch from a dev-tool directory no longer fits.

The other 7 dropped leads: Fireworks AI and Mapbox → `growth/outreach/FORM-QUEUE.md` (forms, not submitted); Hostinger, OpenAny, Base44, Teleport, Altimate AI → LinkedIn DM drafts in `growth/outreach/BRANDON-REACHOUT.md`.
