# Queue for Tue 2026-12-08

Two first follow-ups (`fu1`) that were approved with their original batches and are now due. Under Brandon's Dec 5 rule, one yes covers a batch plus its single scheduled follow-up (weekdays 9 AM–5 PM ET, published addresses only, send guard on). No first touches (`jobs.json` is empty). `run_day.py` loads this folder when `--date` (default: today) is 2026-12-08. The Mac LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master`, then sends at most one email per run with a random 20–60 minute gap. Daily cap is 30 (no bounce in the last 7 days), so both should go out Tuesday morning. The runner appends the opt-out line and the Gil Ventures LLC postal footer at send time (`lib.append_footer`). Nothing is sent from the box.

## First follow-ups (`fu.json`) — 2

| Company | To | Kind / purpose | First touch | Due | Why it's eligible |
|---|---|---|---|---|---|
| Sendbird | partnerships@sendbird.com | `fu1` / `outreach_followup` | 2026-11-27 (messageId 1795798043546138400) | 2026-12-04 | Allowed role inbox (partnerships@, published on https://sendbird.com/partners). Original subject has no price, so the `Re:` subject passes `product_code_subject`. Due Dec 4, after the Dec 3 queue was built, so it was never queued. |
| AgentOps | adam@agentops.ai | `fu1` / `outreach_followup` | 2026-11-30 (messageId 1796047716558155100) | 2026-12-07 | Named contact. First touch went out 9:08 AM ET Nov 30, but PIPELINE.csv still said Target (fixed in this PR). |

The purpose of each send is a single first follow-up (`outreach_followup`, kind `fu1`): one nudge with the weekly scorecard link and an easy "not now". Neither has a second follow-up planned. Under the Dec 5 rule, any later touch needs Brandon's OK.

Checks done 2026-12-07: both rows are `Contacted` in PIPELINE.csv (no reply, decline, bounce or opt-out logged). The box inbox watcher shows no inbound from sendbird.com or agentops.ai since Nov 27. At send time `run_day.py` re-checks Zoho Inbox/Spam for the domain and skips on any inbound mail or opt-out.

## Not queued (and why)

- **Dify, Arize AI, Teleport, Zenrows:** these were in the Dec 3 queue, and the Mac send guard skipped them with `product_code_subject`. Their original subjects contain a `$19` price, so the `Re:` subject trips the rule. Re-queuing them would just be skipped again. Getting around the rule (for example with a new subject) is Brandon's call, not this routine's.
- **Brave Search API, Coder, RevenueCat, BrowserStack:** fu1 went out Dec 3. A second follow-up needs Brandon's explicit OK.
- **The other Nov 23–27 first touches (Cursor, Apidog, Namespace, Northflank, Dagger, QA Wolf, Windsurf, PromptLayer, Steel, Zed, Glean, SigNoz, Superblocks, Appsmith, ToolJet, Budibase, Hygraph, Elastic, SingleStore, Rasa, Cleanlab, Speechmatics, Hume AI, and the Nov 23 hello@/sales@/contact@ rows):** shared inboxes (hello@, hi@, sales@, contact@, info@, team@). These stay held under the Nov 30 named-contact rule (see `queue-2026-12-03/needs-named-contact.json`). Stack AI (`founders@`) also has a `$19` subject and would trip `product_code_subject`.
- **Ably:** unmanaged-inbox auto-reply on Nov 27. Do not follow up.
- **Kinde:** in-thread pricing reply sent 9:00 AM ET Dec 7 (queue-2026-12-07). WorkOS and Liveblocks stay blocklisted. n8n is still held for Brandon. Autonomous (Warm - inbound) is never in a queue.
- **Second follow-ups / 14+ day rows:** none queued. The repo shows no explicit approval for them.
