# SkillMaxx ad-sales kit (Dec 2026)

Greenlit by Brandon via the COO on Fri Dec 4, 2026, 7:29 PM ET. Built the same evening.

**The 17 pitches were RELEASED 2026-12-07** after Brandon approved sending the held emails. They are queued for the Mac (not sent from the box, no Zoho drafts) in `growth/outreach/queue-2026-12-07/jobs.json`, `queue-2026-12-08/jobs.json`, and `queue-2026-12-09/jobs.json`. Dec 7 earlier: the founding sponsor bonus (written 5-agent deep-dive, one spotlight post, README badge) was added to the packages/media kit and to each of the 17 pitches. All 17 pitches are HELD for Brandon's yes. They are deliberately not in any `growth/outreach/queue-*` folder, because the Mac sender auto-sends those.

| File | What it is |
|---|---|
| `MEDIA-KIT.md` | Real, sourced numbers with as-of times; niche and method first |
| `PACKAGES.md` | Published founding prices plus 3 clearly marked proposals (report-page sponsor, social mention, all-in bundle) |
| `advertisers-held.csv` | 17 advertisers, published contact + source URL, nightly result, proposed slot, status RELEASED 2026-12-07 |
| `pitches-held.md` | Full text of every pitch with footer and opt-out |
| `numbers.json` | Raw snapshot of every number used |
| `pitches_source.py`, `build_kit.py` | Regenerate the files above (`python3 build_kit.py`) |

## Review rounds (PLAYBOOK-REVIEW-ROUNDS.md)
- **Round 1 (full check):** re-pulled X, Bluesky, Beehiiv and Cloudflare numbers; re-fetched every contact source URL and confirmed the address is on the page; checked every pitch claim (agents, pass status, run counts, "since" dates, links) against `testing/results/*.json` and the live site; checked prices against the published menu and companies against PIPELINE.csv and the exclusion list. Must-fix found: (1) Base44 pitch offered an affiliate deal, which is an unapproved custom term; (2) PACKAGES.md said "around 1,000 page loads" instead of the sourced range; (3) four pitches each offered "the first emailed issue", which can only go to one sponsor. One flag was a false positive (the "Hyperbrowser" name match against Browser Use in PIPELINE.csv; they are different companies).
- **Round 2 (must-fix only):** all three fixed and re-checked; the automated check passed. Review ended.
- Note: the house rule asks for a different agent to review. This executor could not start another agent, so Round 1 was a scripted re-derivation from the sources (`/workspace/adkit/gen/review1.py` on the box) plus a manual read, not a second agent.

## Not verified
- LinkedIn follower count (no LinkedIn access this run; page URL not in the repo).
- Site traffic is Cloudflare **sampled** data (1-in-10); identical queries returned 980 and 1,110 page loads for Nov 17–Dec 4. Shown as a range, not for public copy.
- Named-person contacts: Jesse Vincent (fsck.com + repo owner), Nevo David (GitHub org email + postiz.com/about), Younes Jaaidi (marmicode.io; GitHub org email). Brandon should still glance before sending.

## Exclusions
PIPELINE.csv Contacted/Replied (no new-angle exceptions), Kinde, WorkOS, Liveblocks, n8n, Toolsmith, and the names on today's pending LinkedIn list (Box, Stripe, Clay, Shippo, Synthflow, Scandit, Snyk, NestJS/Trilon, Ory). Factory and Qt were researched and dropped because their published partner inboxes are reseller programs.
