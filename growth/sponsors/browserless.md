# Browserless: first paid SkillMaxx sponsor (delivery plan)

Prepared Tue Dec 15, 2026 by Grok Bot. Nothing here has been sent or posted. Brandon approved fixing everything for this booking ("do whatever you need to do to fix everything", relayed by the COO on Dec 15).

## Booking

| Field | Value |
|---|---|
| Sponsor | Browserless (browserless.io), contact Joel Griffith (CEO), form email joel@browserless.io |
| Slot | Newsletter sponsor, plan "once": one labeled block in one SkillMaxx Weekly issue |
| Price / payment | $19 one-time, Stripe checkout paid Sun Dec 13, 2026 (customer cus_VnqNIoZNwqBGIk) |
| Intake | smx_f19a80d722342b090fec2aaa (sponsor-assets, Dec 13 10:31 AM ET), category Cloud |
| Requested start | 2026-12-21 (Monday). The issue for that week is published on the site Sun Dec 20 by the nightly publisher, so "Dec 20/21 issue" = issue #8 |
| Founding seat | 1 of 10 (src/_data/sponsors.json founding.booked = 1, so /advertise/ shows "Founding seats left 9 of 10") |
| Extras | No free second week (dropped by the COO) |

Sponsor link used (corrected from the form's "skillmax" to "skillmaxx"):
https://www.browserless.io/?utm_source=skillmaxx&utm_medium=sponsorship&utm_campaign=skillmaxx_sponsorship_2026

Ad copy (as submitted): "Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands. Your agent gets in, and gets it done."

## 1. Newsletter slot (issue #8, Sun Dec 20 / Mon Dec 21)

- Staged in growth/newsletter/sponsor-slots.json (issue 8, week 2026-51, dates 2026-12-20 and 2026-12-21).
- growth/scripts/newsletter_auto.py runs inside testing/publish_nightly.sh on Sunday Dec 20 (Monday Dec 21 catch-up) and writes src/newsletter/issue-8.md. It now swaps the "This spot is open" sponsor line for the booked slot, so the issue footer reads:

  **Sponsor:** **Browserless.** Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands. Your agent gets in, and gets it done. [browserless.io](https://www.browserless.io/?utm_source=skillmaxx&utm_medium=sponsorship&utm_campaign=skillmaxx_sponsorship_2026)

- Checked: a dry run for Dec 20 renders that line; Dec 13, Dec 27 and Jan 3 do not pick up the slot.
- Issue #8 is not pre-written, because the generator never overwrites an existing issue and the week's numbers only exist on Dec 20.
- Email: Beehiiv sends stay held (only test subscribers). Nothing is sent from this plan.
- Check after publishing (Sun Dec 20 or Mon Dec 21): https://skillmaxx.gilventures.ai/newsletter/issue-8/ shows the labeled Browserless block with the corrected link.
- Fallback: if the generator refuses that week, growth/prep/prep.py writes src/newsletter/issue-8.draft.md with the open-spot line. Whoever finishes that draft must paste the block above.

## 2. Founding sponsor bonus: what /advertise/ and /media-kit/ promise

Both pages list the same three bonus items for the first 10 founding sponsors, "at no extra charge":

1. "A written install deep-dive of their tool across all five agents we test (Claude Code, Codex, Cursor, Grok Build, and Pi). If something breaks, the write-up includes any fixes or workarounds we find. We publish it on SkillMaxx. You can review it for factual accuracy first; the results stay honest. Money never changes a test result."
2. "One spotlight post on X, LinkedIn, and Bluesky."
3. "A Tested by SkillMaxx README badge that links to their listing."

The media kit also says: "Every sponsor gets a real monthly report", and /advertise/ says the subscriber count is "shared privately and in your monthly report once we have real numbers".

## 3. Delivery schedule

| Date (ET) | Item | Status / owner |
|---|---|---|
| Tue Dec 15 | Slot staged, seat count 9 of 10, pipeline set to Booked, Stripe customer email corrected | Done (PR #250) |
| Tue Dec 15 | Newsletter inventory booked 1, so /advertise/ shows Newsletter 3 of 4 issue slots open | Done (PR #251) |
| Tue Dec 15 | Browserless MCP added to the catalog (slug browserless); /skills/browserless/ goes live with the deploy | Done (PR #252), ahead of the Dec 16 proposal |
| Wed Dec 16 (morning) | First nightly results for Browserless MCP, from the run early Wed Dec 16 (about 2 AM ET) | Check testing/results/ |
| Thu Dec 17 | Draft the deep-dive from the Dec 16 and Dec 17 nightly results | Not started |
| Fri Dec 18 | Send Joel the deep-dive draft for factual review (page promise), after the third nightly result (Dec 18 morning). Sending is Brandon's thread; draft only here | Not sent |
| Fri Dec 18 | Spotlight post drafts to Brandon for OK (drafts below; not scheduled in Buffer or the Bluesky queue) | Drafted |
| Tue Dec 15 | Badge snippet ready for Joel (below). The listing /skills/browserless/ is live (PR #252 deployed) | Ready |
| Sun Dec 20 | Issue #8 published on the site with the Browserless slot (Mon Dec 21 catch-up) | Scheduled by the nightly publisher |
| Dec 27/28 | issue #9 bonus placement (complimentary) | Scheduled by the nightly publisher |
| By Mon Dec 21 | Deep-dive published on SkillMaxx at /blog/browserless-mcp-install-deep-dive/ (target), after Joel's factual review; three nightly runs (Dec 16, 17, 18) are in before then | Draft: browserless-deep-dive-draft.md |
| Tue Dec 22 | Spotlight posts on X, LinkedIn and Bluesky, after Brandon's OK and after the issue is live | Needs Brandon's OK |
| Thu Jan 21, 2027 | First monthly sponsor report to Joel | Planned |
| Sun Feb 21, 2027 | Second monthly report (one month after the first) | Planned |

## 4. Install deep-dive

**Update Tue Dec 15:** Browserless MCP was added to the catalog the same day (PR #252), slug browserless, name "Browserless MCP", type mcp-server, listing https://skillmaxx.gilventures.ai/skills/browserless/. Before that it was not in the dataset (latest run Dec 15: 1,076 of 1,243 installs passed across 464 add-ons).

- endpoint https://mcp.browserless.io/mcp, which needs a Browserless account (OAuth sign-in or API token)
- install lines from Browserless's client docs, OAuth path: Claude Code "claude mcp add --transport http browserless https://mcp.browserless.io/mcp"; Codex "codex mcp add browserless --url https://mcp.browserless.io/mcp"; Grok Build "grok mcp add --transport http browserless https://mcp.browserless.io/mcp"; Cursor mcp.json entry with the URL; Pi is not documented by Browserless and uses the remote HTTP pattern
- An unauthenticated MCP initialize request returned HTTP 401 on Dec 15, so expect "needs your key" or needs-auth results, as with the OAuth-only superagnt server.
- The nightly harness tests remote HTTP MCP servers in Claude Code, Codex and Cursor only. Grok Build and Pi are not tested for this type, so the deep-dive covers three agents with test results and says the other two are not tested for remote MCP servers. That is a gap against the "across all five agents" promise; closing it needs harness work.

Draft: browserless-deep-dive-draft.md. It has no results filled in yet.

## 5. Spotlight post drafts (DRAFTS ONLY, need Brandon's OK; not scheduled anywhere)

These avoid install-result claims about Browserless because none exist yet. If the deep-dive is published before Dec 22, add one line linking it.

### X
~~~
Browserless is a founding sponsor of SkillMaxx Weekly. Its labeled Sponsor card runs in this Sunday's issue (Dec 20), which goes out Monday Dec 21.

Browserless runs hosted headless browsers for automation and AI agents. Its own description: "Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands."

SkillMaxx install-tests agent skills, plugins and MCP servers every night in Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the results. Sponsored placements are always labeled, and money never changes a test result.

Read the issue Sunday: https://skillmaxx.gilventures.ai/newsletter/
~~~

### LinkedIn (SkillMaxx AI company page)
~~~
SkillMaxx Weekly has a founding sponsor: Browserless.

Browserless provides hosted headless browsers for automation and AI agents. Its sponsored card, labeled "Sponsor", appears in SkillMaxx Weekly issue #8, published on the site Sunday, Dec 20, for Monday, Dec 21. The copy Browserless supplied: "Bring your own agent and library, or run ours. Stealth, CAPTCHA, residential proxies, and authenticated profiles that persist and scale to thousands. Your agent gets in, and gets it done."

Some context on SkillMaxx: every night we install-test agent skills, plugins and MCP servers in five coding agents (Claude Code, Codex, Grok Build, Cursor and Pi) and publish what passes and what breaks.

How we handle sponsors: every paid placement is labeled, and sponsorship never changes a test result or ranking. Founding sponsors also get a written install deep-dive of their tool across the five agents, published with the results as they come out.

Issue #8: https://skillmaxx.gilventures.ai/newsletter/
How we test: https://skillmaxx.gilventures.ai/how-we-test/
~~~

### Bluesky
~~~
Browserless is a founding sponsor of SkillMaxx Weekly. Its labeled "Sponsor" card runs in issue #8, on the site Sun Dec 20 for Mon Dec 21.

SkillMaxx install-tests agent add-ons nightly in 5 coding agents. Paid placements never change a test result.

https://skillmaxx.gilventures.ai/newsletter/
~~~
(Within Bluesky's 300-character limit.)

## 6. "Tested by SkillMaxx" README badge

Badge image (live, HTTP 200): https://skillmaxx.gilventures.ai/assets/badges/tested-by-skillmaxx.svg

Markdown, pointing at his listing:
~~~
[![Tested by SkillMaxx](https://skillmaxx.gilventures.ai/assets/badges/tested-by-skillmaxx.svg)](https://skillmaxx.gilventures.ai/skills/browserless/)
~~~

HTML:
~~~
<a href="https://skillmaxx.gilventures.ai/skills/browserless/"><img src="https://skillmaxx.gilventures.ai/assets/badges/tested-by-skillmaxx.svg" alt="Tested by SkillMaxx"></a>
~~~

**Status Dec 15:** Browserless MCP is in the catalog (PR #252). Send the badge once https://skillmaxx.gilventures.ai/skills/browserless/ is confirmed live after the deploy. The badge links to "their listing". The /badge/ page says the badge "does not mean a tool passed in every agent".

## 7. Monthly report

- First report: **Thu Jan 21, 2027** (one month after the Dec 21 placement). Second: Sun Feb 21, 2027. Joel bought one issue, so later reports are optional unless he books again.
- Contents (real numbers only): confirmation of where the block ran, with the live issue URL and a screenshot; site pageviews for the issue page and /advertise/ from Cloudflare Web Analytics (the beacon is live on the site) for Dec 20 to Jan 20; clicks to browserless.io if Browserless shares its own UTM numbers (SkillMaxx cannot see outbound clicks); Beehiiv subscriber count and sends, stated plainly (email sends are held while the list is only test addresses); Browserless install results across the five agents if it has been added to the nightly runs; founding extras delivered (deep-dive URL, spotlight post links, badge).
- Production: there is no sponsor-report generator in the repo. Build it by hand from src/_data/reports.json, the issue page, and the Cloudflare dashboard. It could be templated later.

## 8. Flags

Internal notes only. Since Dec 15, none of this section may be copied into anything sent to Joel or shown to him (Brandon's wording rule, section 9).

1. **Email reach.** /advertise/ says the newsletter block runs in "SkillMaxx Weekly (email + the public archive page after send)". Beehiiv has only test subscribers and sends are held, so on Dec 21 the block will appear on the site archive page only, not in an email. Joel should be told plainly.
2. **Deep-dive coverage.** Browserless MCP is now in the catalog (PR #252), but remote HTTP MCP servers are only tested in Claude Code, Codex and Cursor, not Grok Build or Pi. Results start with the Dec 16 run.
3. **Badge link:** resolved once /skills/browserless/ is deployed (PR #252).
4. **Accuracy review** of the deep-dive by Joel is promised on the page; that means a message to Joel, which has not been sent.
5. **Newsletter inventory counter:** fixed in PR #251; inventory.newsletter.booked is 1 and /advertise/ shows Newsletter 3 of 4 issue slots open.
6. **Analytics wording.** /advertise/ says "Site analytics are live"; the Cloudflare beacon is on the live homepage, but nobody has confirmed dashboard access for pulling sponsor numbers.

## 9. Update Tue Dec 15 (later): design, phone, five-agent checks

**Wording rule (Brandon, Dec 15):** nothing that goes to Joel or that he can see mentions audience size, list size, reach or analytics caveats. Lead with the value delivered.

**Sponsor block design.** Booked slots now render as a premium card (.nlsponsor in src/assets/style.css): a "Sponsor · SkillMaxx Weekly partner" label, the sponsor name, his copy, and a lime "Visit browserless.io" button that uses the corrected link https://www.browserless.io/?utm_source=skillmaxx&utm_medium=sponsorship&utm_campaign=skillmaxx_sponsorship_2026. The issue pages also get a refreshed layout (larger headline, section dividers, cleaner tables). Issue #8 stays unpublished until Sun Dec 20.

**Share graphics for Joel** (labeled Sponsor, his copy): browserless-assets/browserless-sponsor-share-1200x675.png and browserless-assets/browserless-sponsor-share-1080x1080.png.

**Manual install checks, Grok Build and Pi (Tue Dec 15, box, keyless sandbox, fresh HOME):**
- Grok Build 1.0.77: "grok mcp add --transport http browserless https://mcp.browserless.io/mcp" added the server to ~/.grok/config.toml and "grok mcp list" showed it. "grok mcp doctor browserless" reported "server started", then "handshake failed ... Auth required", which is the server asking for a Browserless sign-in or token.
- Pi 1.5.0: "pi mcp add browserless --url https://mcp.browserless.io/mcp" added it, and "pi mcp list" reported "browserless: needs sign-in" with "sign in with: pi mcp login browserless". Pi 1.5.0 supports remote MCP servers and OAuth sign-in.
- Logs: browserless-assets/manual-checks/grok.txt and pi.txt.
- Result for the deep-dive: in both agents the Browserless server is added correctly and waits at the documented sign-in step. The walkthrough for readers: run the add command, then sign in to Browserless (Grok Build opens a browser on first use; Pi: pi mcp login browserless), or use an API token as Browserless documents.
- Claude Code, Codex and Cursor results come from the nightly starting Wed Dec 16.

## 10. Design revision Tue Dec 15 (COO review)

- Browserless logo: official mark SVG from https://www.browserless.io/favicon.svg, saved as src/assets/sponsors/browserless-mark.svg (fill set to the brand color) with the unmodified original at browserless-assets/browserless-logo-original.svg.
- Brand color #818CF8, sampled from the official logo https://www.browserless.io/browserless_logo.webp, used alongside SkillMaxx lime on the issue Sponsor card and both share graphics.
- Card and graphics now show "Sponsor" plus "Founding Sponsor #1".
- Issue #8 stays unpublished until Sun Dec 20.

## 11. Update Tue Dec 15, 3:12 PM ET: "Founding Sponsor" with no number
- Brandon's direction (emailed Joel 3:12 PM ET): drop "#1" everywhere Joel or the public can see it and use "Founding Sponsor" with no number.
- Changed the badge on the issue #8 and issue #9 sponsor slots to "Founding Sponsor", and replaced the share graphics in browserless-assets with the v2 exports (1200x675 and 1080x1080, copies in /workspace/joel-sponsor/previews/ as *-v2.png).
- Section 5 spotlight drafts reworded to "founding sponsor" and the "1,076 of 1,243 installs passed" line removed. Full spotlight set for Dec 22 to Dec 31: /workspace/joel-sponsor/spotlight-posts-dec22-31.md.
- Calls with Joel: happen on Brandon's own phone or WhatsApp. There is no step to ask Joel for his phone number.
- Promised to Joel: Browserless keeps being featured on our social channels through Dec 31, and his feature also runs in issue #9 on Dec 28 (complimentary slot booked).
