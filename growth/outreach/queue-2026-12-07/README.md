# Queue for Mon 2026-12-07

One in-thread pricing reply to Kinde, approved by Brandon (his words, via COO at 7:21 AM ET Dec 5): he approved SkillMaxx fully managing the Kinde conversation and sending this reply in the weekday 9 AM–5 PM ET window. That reply went out at 9:00 AM ET today. After that, later Monday runs logged `queue empty` because the held first-touch batch from PR #215 had been queued only for Dec 8 and Dec 9.

Ten of the fourteen Wednesday first-touches were therefore moved here so the remaining Monday Mac runs (11:30 AM–5:00 PM ET) have work. Subjects, bodies, purposes, and footers are unchanged. `fu.json` stays empty. Named and role-inbox jobs go first, then three approved_oneoff generics. The other four first-touches stay in `queue-2026-12-09/`.

`run_day.py` loads this folder when `--date` (default: today) is 2026-12-07. The LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master` at the start of each run, then sends at most one email. The runner appends the opt-out line and Gil Ventures LLC postal footer at send time (`lib.append_footer`) and de-duplicates if they are already in the draft. Nothing is sent from the box. The send guard was not edited.

## Thread reply (`replies.json`) — 1

| Company | To | Purpose | Thread | Why this purpose |
|---|---|---|---|---|
| Kinde | andre@kinde.com | `outreach_final` | Reply to the latest Sent message to this address (expected: Dec 1 follow-up, messageId `1796137025817155000`, subject `Re: auth setup is where our agent installs stall`) | The Dec 1 first follow-up already used `outreach_followup` plus this Re: subject. The send guard's `never_twice` key is recipient + purpose + subject, so a second `outreach_followup` would be held as `duplicate_send`. `outreach_final` allows quoted text and does not collide. |

Body: `kinde-pricing-reply.txt`. It answers Andre Selton's Nov 19 question (CPM, CPC, and geographic split) with published founding rates only, recommends Featured ($29/mo) with the live Stripe checkout, and quotes his question so the message stays in-thread.

Kinde is on the `run_day.py` BLOCK list (`kinde.com`, with WorkOS and Liveblocks) because they already replied, and PIPELINE status is Replied. A generic `fu.json` row would be skipped three ways: BLOCK, "inbound from domain", and `should_skip_followup`. `replies.json` is the narrow exception: it may continue an existing Sent thread to this exact address, still honors opt-outs, and still will not send a first touch or generic `fu1` to kinde.com.

The previously scheduled Dec 8 generic final is deferred. If Andre does not reply to this message, any later touch should be queued separately.

## First touches (`jobs.json`) — 10

Moved from `queue-2026-12-09/` on Dec 7 after Monday's remaining runs were empty. Person and allowed role inboxes go as `outreach_first`. The three generics go last as `approved_oneoff` with Brandon's Dec 7 approval text. Each letter is the already-approved held draft (bonus line from PR #213 included).

| Company | To | Inbox class | Purpose | Source batch |
|---|---|---|---|---|
| Hyperbrowser | founders@hyperbrowser.ai | person | outreach_first | ad-kit-2026-12 |
| Neo4j | partners@neo4j.com | role | outreach_first | held-batch-2026-12-07 |
| AgentsNet | partners@agentsnet.ai | role | outreach_first | held-batch-2026-12-07 |
| Couchbase | partners@couchbase.com | role | outreach_first | held-batch-2026-12-07 |
| Factory | partners@factory.com | role | outreach_first | held-batch-2026-12-07 |
| Hostinger | partnerships@hostingermedia.com | role | outreach_first | ad-kit-2026-12 |
| Mapbox | partnerships@mapbox.com | role | outreach_first | ad-kit-2026-12 |
| AI Hero | team@aihero.dev | generic | approved_oneoff | ad-kit-2026-12 |
| OpenAny | team@openany.si | generic | approved_oneoff | ad-kit-2026-12 |
| TinyFish | info@tinyfish.ai | generic | approved_oneoff | ad-kit-2026-12 |

The Mac sends at most one email per half-hour run, so about 12 of these can still go out today after 11:30 AM ET (Kinde already used the 9:00 slot). That pace cannot reach the daily cap of 30.

## Held out of this queue

- The other four Wednesday first-touches (Altimate AI, Metorial, Linkup, Ref) stay in `queue-2026-12-09/jobs.json`.
- No generic first follow-ups. Overdue `fu1` rows from earlier weeks stay in their original queue folders or in `needs-named-contact.json`; they are not re-listed here. The seven Dec 8 follow-ups stay on Tuesday.
- WorkOS and Liveblocks remain blocklisted with no `replies.json` entry.
- n8n's last follow-up is still held for Brandon.

## Update Dec 7 ~5:10 PM ET

Hyperbrowser, AgentsNet and Couchbase were sent and bounced (1:30 PM ET guard pause). All three are now on the send guard's never-contact list and marked `Bounced` in PIPELINE.csv. The 5 unsent leftovers (Hostinger, Mapbox, AI Hero, OpenAny, TinyFish) were moved to the top of `queue-2026-12-08/jobs.json` (`carry_over` 1–5). This folder now lists only the 5 Monday first-touches that went out.
