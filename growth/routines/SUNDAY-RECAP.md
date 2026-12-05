# Routine: Sunday recap

**Schedule (Mac, free):** Sunday 6:00 PM America/New_York, LaunchAgent `com.gilventures.skillmaxx.sunday-recap`.  
**Budget:** $0. Writes local files and a macOS notification only. Never emails, posts, or calls a webhook.

The Grok routine `skillmaxx-sunday-recap` (same 6:00 PM slot) did the judgment half: wins/misses wording, the owner-dashboard edit, optional newsletter polish, and anything sent. Those steps are not part of the Mac job. Once the Mac job is installed and a test run looks right, that Grok routine can be paused.

## What the Mac job does

1. Fast-forward the existing checkout `~/.local/share/skillmaxx/outreach` (`git fetch` + ff-only merge of `origin/master`). It never touches `~/.local/share/skillmaxx/work`.
2. Run `growth/prep/prep.py recap` (no LLM, no sends): week scorecard, nightly trend, agent ranking, pipeline counts, emails logged sent, merged PRs if `gh` is logged in, Bluesky follower count, blog/newsletter file list. If this week's newsletter issue is not in the repo yet, it also writes a fallback `newsletter-draft.md` (unsent, unpublished).
3. Write `~/.local/share/skillmaxx/recap/YYYY-MM-DD.md` plus `latest.md` and `latest.json`.
4. Show a local macOS notification with the latest pass count.

Install / uninstall / dry-run: `growth/scripts/sunday_recap.sh install|uninstall|dry-run`. A kickstart (`launchctl kickstart gui/$(id -u)/com.gilventures.skillmaxx.sunday-recap`) is a one-off run of the same job.

The Mac's Sunday data PR (`testing/publish_nightly.sh`, ~3 AM) still commits `growth/weekly/recap-prep-DATE.md` as the public record. This LaunchAgent is the 6 PM local copy so the recap does not need a Grok wake.

## Grok prompt (kept for history; do not re-enable without Brandon)

The saved `skillmaxx-sunday-recap` prompt (Sun 6:00 PM ET) read the prep brief (`growth/weekly/recap-prep-DATE.md` or `/home/box/skillmaxx-prep/out/latest/recap.md`) and then: write wins/misses in plain English, update the SkillMaxx owner dashboard, optionally polish the already-published newsletter issue (email send stays held), and skip Stripe / Beehiiv / X analytics when those connectors were the only source. It never posted or sent without a separate yes.
