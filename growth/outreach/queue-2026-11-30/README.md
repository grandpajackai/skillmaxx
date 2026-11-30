# Queue for Mon 2026-11-30

**Send guard (2026-11-30, before 9 AM ET):** the shared send guard now holds every cold email to a shared inbox. The 8 `sales@` / `info@` / `hello@` rows (Decagon, Synthflow, Tavus, Pulumi, Runloop, Restate, Nhost, Payload CMS) moved to `needs-named-contact.json`. `jobs.json` keeps the 2 named contacts (AgentOps, Morphik). `run_day.py` now sends **one email per run** and refuses inside 20 minutes of the last send, so the routine has to wake about every 30 minutes. If a shared-inbox row should still go out, it needs Brandon's words as an `approved_oneoff`.

Rolled here after the 2026-11-25, 2026-11-26 (Thanksgiving), and 2026-11-27 runs were interrupted mid-batch. **Do not send until Monday.** `fu.json` is empty on purpose — Monday's runner should get a curated follow-up list, not an automatic dump of every stale due date.

## First touches (`jobs.json`)

- **3 leftovers** from the 2026-11-25 queue that were never sent: Decagon, Synthflow, Tavus.
- **7 fresh first touches** researched 2026-11-27. Each address is published on the company's own site (sales@pulumi.com and sales@runloop.ai on homepages, info@restate.dev /contact, hello@nhost.io, info@payloadcms.com /contact, adam@agentops.ai and adi@morphik.ai on their sites); none guessed.

Before each send, run Zoho find <domain> across Inbox/Spam/Sent. Sender: `growth/outreach/run_day.py --date 2026-11-30`. Daily cap is **20** (Deepnote bounced 2026-11-24, still inside the 7-day window).

## Follow-ups to curate Monday (not auto-loaded)

- **FU1 due Nov 30** (Nov 23 first touches): InstantDB, Blacksmith, SerpApi, Typesense, Cerebras, Dify, Flowise, Fern, Diffbot, Oxylabs, Scrapfly, Zenrows, Patronus AI, Strapi, Lightning AI, Voyage AI, Cognee, Bruno.
- **Final due Nov 30** (Nov 23 FU1s): Chroma, Letta, Agno, Kilo Code, Socket, Infisical, Scalekit, Knock.
- **Final due Nov 30** (Nov 16 pitches): Zuplo, Teleport; RevenueCat FU1/final sequence also lands Nov 30.
- **Finals skipped on the holiday / interrupted runs, now late:** Speakeasy and Brave Search API (due Nov 25); Arize, Helicone, LangWatch, Weaviate, Turso, MotherDuck, Checkly, Warp, Coder, Deepgram (due Nov 26). **n8n** also due as a final, but the Nov 13 partners auto-reply is not a human reply — hold until Brandon decides.
- **FU1 skipped Nov 26:** Mintlify, Yaw Labs, Sourcery.
- **Do not follow up** at hello@ably.com (unmanaged inbox auto-reply Nov 27). Deepnote hello@ bounced (wrong address).

Nov 24 first touches have FU1 due Dec 1; Nov 25–27 first touches are later (Dec 2–4).

**Role inboxes (2026-11-30, ~10:30 AM ET):** Brandon OK'd partnerships@ / collaborations@ (and partners@, sponsorships@, sponsors@, collab@ ...) for sponsor pitches, ranked after named contacts. info@, hello@, sales@, support@, team@ and no-reply stay blocked. None of the 8 held rows uses an allowed role inbox, so `needs-named-contact.json` keeps all 8 (re-ranked, with a `row_status` per company); `jobs.json` is unchanged.
