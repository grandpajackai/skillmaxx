# Sponsor outreach templates + weekly cadence

**Status:** outreach started 2026-10-27 (Brandon approved start today; newsletter still first-sends Nov 3).  
**Gate (updated 2026-10-27):** Brandon OK'd outbound now. Ramp cold email ~10/day week 1 (verified public addresses only — never guess). Contact forms can go faster. Still log every send in PIPELINE.csv; follow-ups day 7 / day 14 then stop.  
**Audience honesty (say this every time):** SkillMaxx launched Oct 2026. Traffic and the list are tiny. Founding prices exist because of that. We share real numbers every month, even when they're small.  
**Pacing & replies (updated 2026-11-25):**
- **Email pacing:** never send in a burst. Spread the day's cold emails at *random* intervals (20–60 minutes apart, jittered) between **9:00 AM and 5:00 PM** America/New_York, weekdays. An 8-hour window at that gap is roughly 12–20 sends, which is fine. Daily cap follows the ramp (~10/day week 1 → ~20/day week 2 → max 30/day) **unless any bounce landed in the previous 7 days**, in which case the cap is **20/day**. A steady every-5-minutes cadence is **not** used.
- **CAN-SPAM:** every cold pitch and follow-up must end with a one-line opt-out (`Not interested? Reply "no thanks" and I won't email again.`) plus a physical postal address read from `SKILLMAXX_POSTAL_ADDRESS` in `growth/outreach/config.env`. The sender (`growth/outreach/run_day.py` and `growth/scripts/zoho_mail.py send()`) **refuses to send any email** while that value is unset. Opt-out replies are marked `opted-out` in PIPELINE.csv (do-not-contact); no further mail.
- **Contact forms:** no fixed cap beyond the 15–30/day target; still one per company, honest, logged.
- **Every reply gets a quick, personal response** (same day, same thread with In-Reply-To/References): thank them by name, mention something specific about their product, answer only inside the approved sponsor model (send the matching advertise-page payment link if interested). Discounts/custom terms → draft only and report to Brandon.
- **Decliners:** warm note, zero pitch/pressure, door open for later as the audience grows; light invite to follow the journey on X (@SkillMaxxAI) or Bluesky (skillmaxx.bsky.social) and say we'll follow back, plus the one-line newsletter invite from `growth/outreach/SUBSCRIBE_PS.md` (never on unsubscribes/opt-outs). Set status `declined-warm`, next_follow_up ≈ +90 days, no day-7/14 follow-ups.
- **Inbound threads (do not email from daily outreach):** status `Warm - inbound` or `contact_route` `inbound-email` (the prospect wrote to us). Never add these addresses to the weekday cold or follow-up queue. Only send a personal in-thread reply when there is a real reason (promised mention, they asked a question, or a dated next_follow_up). Autonomous (Dee, dee@autonomous.ai) is in this bucket as of 2026-11-20.
- **Inbox check:** read the skillmaxx@gilventures.ai inbox at least twice a day (~noon and ~5 PM ET) and before each send batch; report every reply to Brandon.

**Source of prospects:** [PIPELINE.csv](PIPELINE.csv). Stages: Target → Contacted → Replied → Booked → Live → Renewed / Lost.

Approved model (2026-10-27): prices unchanged; founding price locked **6 months** for the first **10** sponsors; **Featured is month-to-month (no long lock)**; custom deals via contact us; BFCM Nov 27–30 (Cat/NL 12-mo lock; Featured $19 for December, 1 slot).

---

## 0. Person-lead verification rule (MANDATORY for every LinkedIn/person lead, added 2026-11-01)

Why: Quentin Le Gland (Hugging Face) was marked "confirmed" from a search-index LinkedIn snippet + The Org, but he left in May 2026. Search-index and data-broker copies of LinkedIn (incl. "Present" dates in snippets), The Org, RocketReach, ZoomInfo, Apollo and Crunchbase lag by months and **never count as evidence**.

A contact is **VERIFIED** only if ALL are true:
1. **>=2 independent sources** (different publishers; two LinkedIn items = one source) explicitly show the person at the company in that role/team.
2. **>=1 of them is dated within the last 90 days** of the send date (record the date).
3. The sources show them there **now** (live company team/author/event page, or dated activity as the company, e.g. talk, blog post, paper affiliation, webinar, press release, their own X/Bluesky/GitHub/site saying "at <company>").
4. **No evidence of a newer role elsewhere** (search "<name> joined", "<name> new role", and "<name>" + current year).

Best sources, in order: company team/about/author/office-hours pages; company blog, press, webinar or event pages dated <=90 days; conference speaker pages (e.g. ODSC, KubeCon) <=90 days; paper affiliations (arXiv); the person's own site/X/Bluesky/GitHub bio; the public LinkedIn profile via a live WebFetch of linkedin.com/in/<slug> (only if it renders; check the top job and "Present").
Otherwise mark **UNVERIFIED** and say why (e.g. "newest source 177 days old", "LinkedIn-only"). Record every source URL + date in the lead file. Re-verify if a lead is >30 days old at send time. Final gate: Brandon glances at the top job in the app (company + "Present", nothing newer above it) before sending; any mismatch = don't send.

## 1. Cold email (LinkedIn-level context, plain)

**From:** skillmaxx@gilventures.ai  
**To:** a published address only (never invent or guess a name or address). Prefer a named partnerships or sponsorships contact when the brand publishes one on its own site — a `partnerships@` / `sponsors@` address, or a named marketing / DevRel person listed as the partner contact. Use `hello@` / `info@` / `sales@` / `contact@` only when no better published address exists. Record the source URL in the queue and in PIPELINE.csv notes. Helper: `select_published_contact` in `growth/outreach/lib.py`.
**Length:** ≤150 words

**Subject options (pick one):**
- we install your {tool} every night (it {behaves|shows up a lot})
- a $19 test in front of people picking agent tools
- founding sponsor of our {category} page?

```
Hi {first_name or team},

I'm Brandon. I run SkillMaxx — a free directory that install-tests agent skills, plugins and MCP servers every night across Claude Code, Codex, Grok Build, Cursor and Pi, and publishes what installed (with logs): https://skillmaxx.gilventures.ai/reports/latest/

{One sentence why them: e.g. "Your {MCP/plugin} is already in the directory / is what people install first for {search|scraping|docs}."}

Honest ask: would you take a founding {slot} at ${price}/{unit}? Rate locked 6 months for the first 10 sponsors{; Featured is month-to-month}. Placements are always labeled Sponsored. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

We're brand new and the audience is still small — that's why it's cheap, and you'd get a monthly report with real numbers even when they're tiny.

Even a one-line "not now" or "test this config instead" helps.

Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

P.S. If you'd like the weekly install results yourself, the SkillMaxx newsletter is free: https://skillmaxx.gilventures.ai/newsletter/
Not interested? Reply "no thanks" and I won't email again.
{approved postal address from growth/outreach/config.env}
```

**Slot cheat sheet for the blank:**
| Slot | Price line |
|---|---|
| Newsletter | $19 for 1 issue (or $59/mo for 4) |
| Featured | $29 for 1 month / $25/mo (month-to-month, no long lock) |
| Category | $15 for 1 month / $13/mo |
| Bundle | $49 for 1 month = 1 NL issue + Featured + Category (worth $63) |

---

## 2. X / LinkedIn DM (after a real reply or useful comment — never cold spam)

```
Hey {name} — I run SkillMaxx (nightly install tests for agent skills/MCP across 5 coding agents). {One specific thing about their tool from our tests or their post}.

Tiny ask when you have a sec: we're opening founding sponsor slots ($15–$29/mo, labeled, honest numbers). Happy to send the one-pager: skillmaxx.gilventures.ai/advertise/

If sponsorship isn't useful, what's one setup of yours we should be testing that we aren't?
```

Rules: only after you've publicly engaged their content once; no pitch in the first reply ever; one DM, then stop unless they answer.

---

## 3. Follow-ups (2 steps, then stop)

Before every follow-up, check **both** the mailbox (Inbox + Spam + Sent) **and** `PIPELINE.csv` status. Skip if the row is `Bounced`, `opted-out` / `do-not-contact`, `declined` / `declined-warm`, `Replied`, `Lost`, or `Warm - inbound`. A mailbox that looks quiet is not enough.


### Follow-up 1 — 7 days later
**Subject:** Re: {original subject}

```
Hi again — one nudge, then I'll leave you alone.

Since my last note we published this week's install scorecard: {link to /reports/week/YYYY-WW/}.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If sponsoring isn't a fit, a one-line "not now" is genuinely helpful, and so is "test this instead".

Brandon

P.S. If you'd like the weekly install results yourself, the SkillMaxx newsletter is free: https://skillmaxx.gilventures.ai/newsletter/
Not interested? Reply "no thanks" and I won't email again.
{approved postal address from growth/outreach/config.env}
```

### Follow-up 2 — 14 days after first email (final)
**Subject:** Re: {original subject}

```
Last note from me on this.

Founding slots (first 10, 6-month rate lock) are still open; Featured stays month-to-month. Menu: https://skillmaxx.gilventures.ai/advertise/

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If timing is wrong, I'll check back after we cross a real audience milestone rather than pinging again.

Thanks either way,
Brandon

P.S. If you'd like the weekly install results yourself, the SkillMaxx newsletter is free: https://skillmaxx.gilventures.ai/newsletter/
Not interested? Reply "no thanks" and I won't email again.
{approved postal address from growth/outreach/config.env}
```

After follow-up 2: set status **Lost** (or **Nurture** with next_touch = after 500 subs / BFCM week), no more outbound until a milestone.

---

## 4. Weekly cadence (autonomous; no daily work for Brandon)

**Routine intent:** every Monday ~9:00 AM America/New_York, run the sponsor pipeline check and message Brandon **only** when something needs a decision, a reply arrived, or a problem. Daily sends (email + forms) run autonomously under the ramp; still no invented addresses.

**Each Monday run does:**
1. Read `growth/sponsors/PIPELINE.csv` + Stripe (paid checkouts / active subs).
2. Count stages: Target / Contacted / Replied / Booked / Live / Lost.
3. Check Beehiiv subscriber count vs the 25-sub gate; note whether issue #2 has been sent.
4. Advance follow-ups that are due (draft only — never send). Mark Contacted rows that hit day 7 / day 14.
5. Advance the next Target rows: send verified-email cold notes (ramp) and queue contact-form submissions; archive copies under `growth/outreach/sent/`.
6. If any Stripe payment arrived: log in PIPELINE.md bookings table, start PLAYBOOK fulfillment, ping Brandon.
7. Refresh the Sales pipeline section on the owner dashboard Page.
8. **Delivery:** Brandon in this chat. If nothing moved and no batch is ready: one short "pipeline quiet" line, or silence if the standing rule prefers no noise.

**BFCM overlay (Nov 24–Dec 1):** Monday runs in that window also remind Brandon which BFCM slots remain (Cat/NL 12-mo; Featured Dec $19 one slot) and whether any warm Replied leads should get the BFCM heads-up (only people who already replied — never cold BFCM blasts).

**Brandon's only recurring job:** reply yes/no to the weekly batch card when one appears. No daily tasks.

Runbook file for the routine: [../routines/SPONSOR-PIPELINE-WEEKLY.md](../routines/SPONSOR-PIPELINE-WEEKLY.md).

---

## 5. Inbound improvements on /advertise/ (PROPOSED — not shipped)

Do not build until Brandon says yes. Keep $0 and honest.

1. **Audience stats line (honest):** under the media kit / What you get, one line pulled from build-time data only, e.g. "Directory: {N} add-ons · last night {pass}/{judgeable} installs clean · newsletter: just starting (we'll publish the subscriber count here once it's not embarrassing)." Never invent traffic.
2. **"Sponsors from" proof slot:** empty state until first Live booking — then logos of founding sponsors with link to their site. Same component later powers the Founding Sponsor credit.
3. **Inventory counter:** "Featured: 1 of 1 open this month · Newsletter: next open Tuesday · Category: {open} of ~30 pages." Sold-out → "Join waitlist" (FormSubmit, slot preselected) — already sketched in SCALING.md.
4. **Public booking calendar (later):** dated week/month slots once demand exists; not needed at 0 bookings.
5. **BFCM note:** already date-gated on the page (#50). No extra promo chrome.

---

## 6. First outreach batch (SENT 2026-10-27 — day-1 email)

Propose when gate opens. Top of PIPELINE.csv:

| # | Company | Slot | Route |
|---|---|---|---|
| 1 | Exa | Category: Search $15/mo | https://exa.ai/partners |
| 2 | Firecrawl | Bundle $49 | affiliates / partner program |
| 3 | Upstash / Context7 | Featured $29/mo | https://context7.com/contact |
| 4 | Tavily | Newsletter $19 | https://www.tavily.com/partnerships |
| 5 | Composio | Category: Integrations | https://composio.dev/partnerships |
| 6 | Browser Use | Featured | sales page or X @browser_use after engagement |
| 7 | Neon | Category: Databases | https://neon.com/contact-sales |
| 8 | CodeRabbit | Featured | https://www.coderabbit.ai/contact-us |

Personalized drafts already exist for 1–5 in `growth/outreach/01`–`05` (refresh numbers from latest `/reports/` before send; Featured copy must say **month-to-month**, not 6-month lock).


### Day-1 email sent (2026-10-27 ET)
From `skillmaxx@gilventures.ai` via Zoho SMTP. SPF + DKIM `zmail._domainkey` verified before send. Plain text, no tracking. Archive: [sent/2026-10-27-batch1.json](../outreach/sent/2026-10-27-batch1.json).

| Company | To | Source |
|---|---|---|
| Exa | partnerships@exa.ai | https://exa.ai/partners |
| Firecrawl | partnerships@firecrawl.dev | https://www.firecrawl.dev/firecrawl-for-platforms/partner-program |
| Upstash / Context7 | context7@upstash.com | https://context7.com/contact |
| Composio | partnerships@composio.dev | https://composio.dev/partnerships |
| Browser Use | sales@browser-use.com | https://browser-use.com/enterprise |
| CodeRabbit | hello@coderabbit.ai | CodeRabbit KB (Marketing & Partnerships) |
| Apify | partners@apify.com | https://apify.com/partners/join |
| Axiom | partners@axiom.co | https://axiom.co/partner-program |
| Semgrep | partnerships@semgrep.com | https://docs.semgrep.dev/licensing |
| Parallel AI | partnerships@parallel.ai | https://docs.parallel.ai/resources/faqs |

Form queue (not submitted in this PR): [sent/2026-10-27-form-targets.md](../outreach/sent/2026-10-27-form-targets.md).

## §0b Smart-question rule (all platforms, since 2026-11-01)
Before drafting any DM, connection note, email or reply: read the target's README/docs and our test results.
- Never ask something their own docs already answer (e.g. "is Cursor support coming?" when the README says it works in Cursor).
- Never offer to test something we could just test ourselves; test it first, then share the result.
- Ask one specific question drawn from what we observed (a gap, a manual step, a failing agent, a pending official listing).
