# Queue for Thu 2026-12-03

Brandon approved (via COO, 4:12 PM ET Dec 2) restarting SkillMaxx sponsor email from the Mac after the Dec 1 quoted_text pause. This folder is the first Mac send queue. `run_day.py` loads it when `--date` (default: today) is 2026-12-03. The LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master` at the start of each run, then sends at most one email.

No new first touches in `jobs.json`. `fu.json` is the overdue first follow-ups that can actually go out: a person's inbox or an allowed role inbox (`partners@` / `partnerships@`), not blocklisted, not replied/declined/unsubscribed, and with only the original pitch in Zoho Sent (no follow-up sent yet). Daily cap on Dec 3 is 30 (no bounce in the last 7 days); the job's 30-minute weekday cadence allows about 16 sends, so this list of 8 should finish on Thursday.

The runner appends the opt-out line and Gil Ventures LLC postal footer at send time (`lib.append_footer`).

## First follow-ups (`fu.json`) — 8, oldest due first

Checked against PIPELINE.csv and a read-only Zoho Sent/Inbox/Spam scan on 2026-12-02.

| Company | To | Pitch | Due | Sent in thread |
|---|---|---|---|---|
| Brave Search API | api-sales@brave.com | 2026-11-11 | 2026-11-18 | 1 |
| Arize AI | partnerships@arize.com | 2026-11-13 | 2026-11-19 | 1 |
| Coder | ask@coder.com | 2026-11-13 | 2026-11-19 | 1 |
| RevenueCat | partnerships@revenuecat.com | 2026-11-16 | 2026-11-23 | 1 |
| Teleport | partnerships@goteleport.com | 2026-11-16 | 2026-11-23 | 1 |
| Dify | business@dify.ai | 2026-11-23 | 2026-11-30 | 1 |
| Zenrows | partnerships@zenrows.com | 2026-11-23 | 2026-11-30 | 1 |
| BrowserStack | partners@browserstack.com | 2026-11-24 | 2026-12-01 | 1 |

BrowserStack is the only Nov 24 first touch with an allowed role inbox. The other Nov 24 pitches (and the Nov 25–26 leftovers due Dec 2–3) went to hello@/sales@/hi@/contact@ and are in `needs-named-contact.json`.

## Held out of `fu.json` (do not auto-send)

- **Kinde** (`andre@kinde.com`): first follow-up already sent 9:57 AM ET Dec 1 (`messageId` 1796137025817155000). Final is due Dec 8 and is handled by the kinde-follow-up-check routine, which queues it for the Mac. Also on the `run_day.py` BLOCK list (`kinde.com`, `workos.com`, `liveblocks.io`).
- **WorkOS, Liveblocks**: PIPELINE status Replied; also blocklisted.
- **n8n** (`partners@n8n.io`): FU1/final still held for Brandon. The Nov 13 partners auto-reply is not a human reply, but it is inbound from the domain, so `run_day.py` would skip it anyway.
- **Oct 27 / Oct 29 role-inbox threads** (Apify, Axiom, Composio, Exa, Firecrawl, Mem0, Parallel AI, Semgrep, Skyvern, Zapier): already have three Sent messages (pitch + two follow-ups). Sequence is complete even though some `next_follow_up` dates were not cleared. Zapier also has Zapbot auto-acks in Inbox.
- **Form / contact-page leads** (Resend, Clerk, Sanity, Netlify, and other `contact_route` form rows): not email threads; daily outreach does not email them.
- **Autonomous** (Dee): Warm - inbound; never part of the daily queue.
- **Older hello@/sales@/info@ follow-ups** due before Dec 3 (Nimble, Mintlify, Sourcery, the Nov 13 generic finals, etc.): same named-contact hold as `needs-named-contact.json`. Not listed row-by-row there so the file stays focused on the Nov 24–26 batch called out for this restart.

Deepnote (`hello@deepnote.com`) bounced 2026-11-24 and is not queued.
