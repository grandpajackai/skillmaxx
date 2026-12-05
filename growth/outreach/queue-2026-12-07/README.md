# Queue for Mon 2026-12-07

One in-thread pricing reply to Kinde, approved by Brandon (his words, via COO at 7:21 AM ET Dec 5): he approved SkillMaxx fully managing the Kinde conversation and sending this reply in the weekday 9 AM–5 PM ET window. Nothing else is queued. `jobs.json` and `fu.json` are empty so the Mac job does not send a generic first touch or `fu1` nudge.

`run_day.py` loads this folder when `--date` (default: today) is 2026-12-07. The LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master` at the start of each run, then sends at most one email. The runner appends the opt-out line and Gil Ventures LLC postal footer at send time (`lib.append_footer`).

## Thread reply (`replies.json`) — 1

| Company | To | Purpose | Thread | Why this purpose |
|---|---|---|---|---|
| Kinde | andre@kinde.com | `outreach_final` | Reply to the latest Sent message to this address (expected: Dec 1 follow-up, messageId `1796137025817155000`, subject `Re: auth setup is where our agent installs stall`) | The Dec 1 first follow-up already used `outreach_followup` plus this Re: subject. The send guard's `never_twice` key is recipient + purpose + subject, so a second `outreach_followup` would be held as `duplicate_send`. `outreach_final` allows quoted text and does not collide. |

Body: `kinde-pricing-reply.txt`. It answers Andre Selton's Nov 19 question (CPM, CPC, and geographic split) with published founding rates only, recommends Featured ($29/mo) with the live Stripe checkout, and quotes his question so the message stays in-thread.

Kinde is on the `run_day.py` BLOCK list (`kinde.com`, with WorkOS and Liveblocks) because they already replied, and PIPELINE status is Replied. A generic `fu.json` row would be skipped three ways: BLOCK, "inbound from domain", and `should_skip_followup`. `replies.json` is the narrow exception: it may continue an existing Sent thread to this exact address, still honors opt-outs, and still will not send a first touch or generic `fu1` to kinde.com.

The previously scheduled Dec 8 generic final is deferred. If Andre does not reply to this message, any later touch should be queued separately.

## Held out of this queue

- No first touches.
- No generic first follow-ups. Overdue `fu1` rows from earlier weeks stay in their original queue folders or in `needs-named-contact.json`; they are not re-listed here.
- WorkOS and Liveblocks remain blocklisted with no `replies.json` entry.
- n8n's last follow-up is still held for Brandon.
