# Routine: weekly sponsor pipeline (Mondays)

**Schedule (Mac, free):** Monday 8:00 AM America/New_York, LaunchAgent `com.gilventures.skillmaxx.pipeline-weekly`.  
**Budget:** $0. Writes local files and a macOS notification only. Never emails, posts, or calls a webhook.

The Grok routine `skillmaxx-sponsor-pipeline-weekly` (Mon ~9:00 AM) still holds the judgment half: Stripe/Beehiiv checks, drafting a new outreach batch, and dashboard edits. The Mac job does **not** do those. Once the Mac job is installed and a test run looks right, the Grok routine can be paused if all you need is the weekly count.

## What the Mac job does

1. Fast-forward the existing checkout `~/.local/share/skillmaxx/outreach` (`git fetch` + ff-only merge of `origin/master`). It never touches `~/.local/share/skillmaxx/work`.
2. Count `growth/sponsors/PIPELINE.csv` by status, and show week-over-week change against the previous Monday snapshot in `~/.local/share/skillmaxx/pipeline-weekly/week-YYYY-MM-DD.json`.
3. Skip Stripe unless a free local source already exists (none does today: no Stripe CLI, no local charge export). This job never calls the Stripe API.
4. Write `~/.local/share/skillmaxx/pipeline-weekly/YYYY-MM-DD.md`, `latest.md`, `latest.json`, and (Monday runs only) the week snapshot. Show a local macOS notification.

Install / uninstall / dry-run: `growth/scripts/pipeline_weekly.sh install|uninstall|dry-run`. A kickstart (`launchctl kickstart gui/$(id -u)/com.gilventures.skillmaxx.pipeline-weekly`) is a one-off run of the same job.

The Mac's Monday data PR (`testing/publish_nightly.sh`, ~3 AM) still commits `growth/sponsors/briefs/pipeline-DATE.md` as the public record. This LaunchAgent is the 8 AM local count so the weekly tally does not need a Grok wake.

## Grok prompt (kept until that routine is paused)

## Prompt (for UpdateRoutine)

Check the SkillMaxx sponsor sales pipeline and only ping Brandon when a decision or batch approval is needed.

1. Read the 8:40 AM prep brief `/home/box/skillmaxx-prep/out/latest/pipeline.md` (fallback: `growth/sponsors/PIPELINE.csv`) and `growth/sponsors/OUTREACH.md` in repo `grandpajackai/skillmaxx` (`master`).
2. Check Stripe (Gil Ventures live) for new successful Payment Link checkouts and active SkillMaxx subscriptions since the last run; if any, log them in `growth/sponsors/PIPELINE.md` bookings table and start fulfillment per `growth/sponsors/PLAYBOOK.md`.
3. Count prospects by status (Target / Contacted / Replied / Booked / Live / Lost). Note founding sponsors booked out of 10.
4. Check latest newsletter status on `/newsletter/` (issue #4 is live on site) and Beehiiv subscriber count vs the 25-subscriber outreach gate (email sends stay held while subscribers are test accounts).
5. **Do not send Zoho email from this weekly routine.** `growth/routines/SPONSOR-OUTREACH-DAILY.md` (11:00 AM ET) is the sole Zoho sender. For Contacted rows due for follow-up (day 7 / day 14), log/refresh the due list only — and **check whether outbound email is paused by the bounce rule** (paused Nov 20 after `sales@xata.io` hard bounce; do not queue or send email follow-ups until the pause is lifted). Always exclude `Warm - inbound` / `inbound-email` rows (e.g. Autonomous / Dee) from cold or follow-up queues.
6. If the gate is open, outbound email is not paused, and fewer than 2 new Contacted this week: draft the next batch of up to 5 Target emails (top of `PIPELINE.csv`) into `growth/outreach/batch-YYYY-MM-DD.md` using `OUTREACH.md` templates (apply the §0b smart-question rule: read each target's README in `data/meta/readme/` plus upstream repo and `testing/history.json` results first; never ask what their docs answer or offer a test we can run ourselves; ask one question from what we observed), refresh live install numbers from `/reports/`, and ask Brandon in this chat for one yes/no on the whole batch. Do not send until he approves.
7. Near BFCM (Nov 24–Dec 1 ET): include remaining BFCM inventory (Category/Newsletter 12-mo lock; Featured Dec $19 one slot) and only mention BFCM to leads who already Replied.
8. Update the Sales pipeline section on the SkillMaxx owner dashboard Page if counts changed.

Deliver the result to Brandon in this chat. If nothing moved and no batch is ready, send one short "pipeline quiet" line (or skip if he has asked for silence on no-ops).

Never invent emails. Never touch Stripe payouts, refunds, bank, or settings. Never post or email sponsors without an approved batch.
