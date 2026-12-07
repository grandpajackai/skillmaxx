# Weekly listings + SEO/AEO job (spec, written 2026-12-07)

**Why:** before this, listings were one-off pushes (Oct 25, Nov 16, Nov 23, Dec 7) and the check routine ended Nov 23. Nothing recurring watched PRs, discovered new lists, or checked SEO/AEO. The nightly Mac job only rebuilds the site (and, since this change, pings IndexNow).

**Source of truth:** `growth/listings/TRACKER.csv` (one row per place, status, last check, maintainer feedback, next action).

## Two halves

### A. Free half: runs on the Mac, no Grok credits (Wednesday 10:00 AM ET, weekday, outside family days)
Wrapper (to be added as a LaunchAgent `com.gilventures.skillmaxx.listings-weekly`, same pattern as pipeline-weekly: fresh clone of origin/master, run, open a data-only PR from a `data/listings-*` branch, wait for the build check, squash-merge). Python stdlib only.

1. `python3 growth/listings/check_listings.py --write`: unauthenticated GitHub API read of every `open` PR row. Records merged / closed-by-maintainer / new human comment or review. Prints `CHANGES: n`.
2. SEO/AEO health probe (to add as `growth/listings/seo_probe.py`, about 60 lines): fetch `/robots.txt` (must still allow GPTBot, ClaudeBot, PerplexityBot, Google-Extended, OAI-SearchBot), `/sitemap.xml` (URL count within 5% of the add-on count + pages; every `lastmod` parses), `/llms.txt`, `/feed.xml`, the IndexNow key file (`/<key>.txt` equals its name), the IndexNow state file age (`$STATE/indexnow-sent.json` modified within 3 days), plus 20 random sitemap URLs for HTTP 200, one canonical, one title under 70 chars, one meta description, valid JSON-LD.
3. Discovery shortlist (free heuristic, no LLM): `gh search repos` for `awesome` plus mcp / agent skills / claude code / cursor / codex / vibe coding with stars >= 150 and pushed in the last 90 days, minus any repo already in TRACKER.csv. Keep those whose README links at least one known sibling directory (skills.sh, skillsmp, mcp.so, smithery, claudemarketplaces, pulsemcp). Write the top 10 to `growth/listings/weekly/shortlist-YYYY-MM-DD.md` with the matching README line, stars, last push, merges in the last 60 days, and open-PR count (skip lists with zero merges in 60 days, they are dead).
4. Write `growth/listings/weekly/report-YYYY-MM-DD.md` (state changes, SEO probe results, shortlist) and commit with TRACKER.csv.
5. Send nothing and post nothing. If `CHANGES > 0` or the SEO probe fails, drop a one-line note in the Telegram requests file the Mac already uses for the CEO agent, so Grok only wakes when there is something to do.

Cost: $0, about 2 minutes of Mac time, about 30 GitHub API calls.

### B. Judgment half: needs Grok writing, runs on the box (Wednesday afternoon, only when A left work)
Why Grok: reading each list's CONTRIBUTING and README, choosing the section, writing a one-line entry that obeys that list's format, and replying to maintainers are judgment calls. The Mac cannot do it either, because external PRs must come from `skillmaxxai` and only the box holds that login (`GH_CONFIG_DIR=/home/box/.gh-skillmaxxai`). Expected cost: one short run a week, about 5 minutes, and nothing when the shortlist is empty and there is no feedback.

1. For every row A flagged `NEW FEEDBACK`: make the requested change on the PR branch (own fork only, never force-push after a review has started) and answer once, politely. For `closed-by-maintainer`, record the reason in TRACKER.csv and never resubmit to that list.
2. From the shortlist, submit at most **3 new PRs a week**, one entry per list, from `skillmaxxai`, with the disclosure line "Disclosure: I run SkillMaxx (GitHub account skillmaxxai)". Space PRs at least 20 minutes apart. Use a branch named `skillmaxx-<repo>` and look up the fork by parent (forks of same-named repos get a `-1` suffix: pushing to the wrong fork overwrote a branch on Dec 7).
3. Skip any list that bans directories, self-promotion, AI-assisted PRs, or requires stars we do not have (the repo has 0 stars; thresholds like 40+ or 512+ are a no).
4. Update TRACKER.csv and add one STATUS.md line; PR to master like any change.

## Brandon-only (cannot be automated, listed every week while still `needs-browser`)
Web-form directories need a browser: FutureTools, Insidr.ai, SaaSHub, mcp.so, mcpservers.org, DevHunt, Uneed, Peerlist, Microlaunch, AlternativeTo, OpenAlternative, Indie Hackers, AI Agents Directory, AI Agent Store, Claude Marketplaces, AgentSkillsHub, AI Agents Listing, HeyClaude, daily.dev; Product Hunt and Show HN stay Brandon's. Free tier only, paste kit in `growth/seo/DIRECTORY-SUBMISSIONS.md`.

## Guardrails
Never post on X, Reddit or LinkedIn. Never email from the box. No spend. External PRs and issues only from `skillmaxxai`, never `grandpajackai`. Max 3 PRs a week and 1 per list ever. No force-push.
