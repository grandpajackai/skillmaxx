# SkillMaxx media kit (Dec 2026, real numbers only)

Status: internal draft for Brandon. Built 2026-12-04 evening ET. Every number below has a source and an as-of time. Nothing here is estimated; where a number is sampled or unverifiable, it says so.

## The pitch in one breath
SkillMaxx is a free directory that **install-tests** agent skills, plugins and MCP servers every night at about 2 AM ET in throwaway sandboxes with no API keys, across **5 coding agents: Claude Code, Codex, Grok Build, Cursor and Pi**, and publishes the result with logs, failures included. Readers are developers deciding what to install in their coding agent, at the moment they pick a tool. Money never changes a test result or a ranking; every paid slot is labeled.

The audience is small and new (launched Oct 2026). That is the honest reason for founding prices. Lead with the niche and the method, not reach.

## Numbers
| Metric | Value | As of | Source |
|---|---|---|---|
| Add-ons in the directory | 464 | Dec 4, 2026 | `data/skills.json` (repo master), matches the Dec 4 report |
| Installs attempted, last nightly run | 1,243 | Dec 4, 2026, 2:00 AM ET run | `testing/results/2026-12-04.json`, https://skillmaxx.gilventures.ai/reports/2026-12-04/ |
| Installs passed, last nightly run | 1,066 (86%) | same | same |
| Recorded nightly runs | 36 (since Oct 16) | Dec 4, 2026 | `testing/results/*.json` |
| Real newsletter subscribers | 0 (5 on the list, all 5 are Brandon's test addresses) | Dec 4, 2026, 7:35 PM ET | Beehiiv API, publication pub_5c2d14be…, test list `testing/beehiiv_test_subscribers.json` |
| Newsletter issues emailed | 0 (5 issues published on the site archive) | Dec 4, 2026 | Beehiiv; https://skillmaxx.gilventures.ai/newsletter/ |
| X followers (@SkillMaxxAI) | 1 | Dec 4, 2026, 7:33 PM ET | X API public_metrics |
| Bluesky followers (skillmaxx.bsky.social) | 19 | Dec 4, 2026, 7:32 PM ET | public.api.bsky.app getProfile |
| LinkedIn followers (SkillMaxx AI page) | not verified | — | no LinkedIn access this run; page URL not in repo |
| Site page loads, Nov 17–Dec 4 | 980–1,110 (Cloudflare sampled data; see note) | Dec 4, 2026, 7:31 PM ET | Cloudflare Web Analytics GraphQL (beacon live since Nov 16) |

**Traffic note:** Cloudflare samples this site's Web Analytics 1-in-10, so two identical queries returned 980 and 1,110 page loads for the same window. In the sampled breakdown, China is 470 and the US 340, mostly with no referrer, and the top pages are `/` and `/submit/`. A large share looks like crawlers. Recommendation: do **not** quote traffic in pitches yet; share it privately with booked sponsors as a range, with this caveat.

## Last night by agent (Dec 4, 2026, 2:00 AM ET run)
| Agent | Passed | Attempts | Pass rate |
|---|---|---|---|
| Claude Code | 376 | 408 | 92% |
| Codex | 127 | 156 | 81% |
| Grok Build | 383 | 417 | 92% |
| Cursor | 64 | 91 | 70% |
| Pi | 116 | 171 | 68% |
| **All** | **1,066** | **1,243** | **86%** |

Not every add-on can be installed in every agent, so attempts differ by agent.

## Who reads it and why it matters to a sponsor
- Developers who already use a coding agent and are choosing a skill, plugin or MCP server to add. They arrive on a specific add-on page or a "works in <agent>" page.
- One listing reaches people on all 5 agents, not one ecosystem.
- The method is the trust signal: real CLI installs every night, a retry for failures, "broken" only after two bad nights, and missing-API-key failures counted apart. https://skillmaxx.gilventures.ai/how-we-test/

## What we will not claim
No invented stats, testimonials, logos or "as seen in". No subscriber or follower numbers beyond the table. No traffic numbers in public copy until they are unsampled or clearly labeled.

## Stale copy found (not changed in this PR)
- `growth/SPONSORS.md` still says 424 entries and 902 tests (now 464 and 1,243).
- `/advertise/` and `/media-kit/` still show the BFCM "Featured $19 for December" line after the Nov 27–30 window. The live site numbers themselves are build-time and correct.
- `/advertise/` and `/media-kit/` say "analytics are being set up"; the Cloudflare beacon has been live since Nov 16. Suggest changing to "traffic shared privately with booked sponsors".

## Founding sponsor bonus (first 10)

The first 10 founding sponsors get this on top of the slot they book, at no extra charge:

1. A written install deep-dive of their tool across all five agents we test (Claude Code, Codex, Cursor, Grok Build, and Pi). If something breaks, the write-up includes any fixes or workarounds we find. We publish it on SkillMaxx. They can review it for factual accuracy first; the results stay honest. Money never changes a test result.
2. One spotlight post on X, LinkedIn, and Bluesky.
3. A "Tested by SkillMaxx" README badge that links to their listing. See `/badge/`.

Prices are unchanged. Newsletter, Category, and the Founding bundle still lock the founding rate for 6 months; Featured stays month-to-month. Do not promise custom marketing, content-for-hire, or agency work.

