# Queue for Wed 2026-12-09

Fourteen first-touch emails from Brandon's Dec 7 approval to send the held emails ("Yes to sending the held emails, we should never hold, we need frequency and volume."). No follow-ups (`fu.json` is empty). `run_day.py` loads this folder when `--date` is 2026-12-09. The Mac LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master`, then sends at most one email per run with a random 20–60 minute gap, weekdays 9 AM–5 PM ET. Daily cap is 30 (no bounce in the last 7 days as of Dec 7), and 14 first-touches fit the window at that gap. The runner appends the opt-out line and the Gil Ventures LLC postal footer at send time (`lib.append_footer`) and de-duplicates if they are already in the draft. Nothing is sent from the box.

Each letter is the approved held draft (bonus line from PR #213 included). Subjects have no price. Person inboxes go first, then allowed role inboxes (`partners@` / `partnerships@`) as `outreach_first`. Generic inboxes go last as `approved_oneoff` with Brandon's Dec 7 approval text, because the existing send-guard rule blocks generic inboxes for `outreach_first` and allows them for `approved_oneoff`. The send guard was not edited.

## First touches (`jobs.json`) — 14

| Company | To | Inbox class | Purpose | Source batch |
|---|---|---|---|---|
| Hyperbrowser | founders@hyperbrowser.ai | person | outreach_first | ad-kit-2026-12 |
| Neo4j | partners@neo4j.com | role | outreach_first | held-batch-2026-12-07 |
| AgentsNet | partners@agentsnet.ai | role | outreach_first | held-batch-2026-12-07 |
| Couchbase | partners@couchbase.com | role | outreach_first | held-batch-2026-12-07 |
| Factory | partners@factory.com | role | outreach_first | held-batch-2026-12-07 |
| Hostinger | partnerships@hostingermedia.com | role | outreach_first | ad-kit-2026-12 |
| Mapbox | partnerships@mapbox.com | role | outreach_first | ad-kit-2026-12 |
| AI Hero | team@aihero.dev | generic | approved_oneoff | ad-kit-2026-12 |
| OpenAny | team@openany.si | generic | approved_oneoff | ad-kit-2026-12 |
| TinyFish | info@tinyfish.ai | generic | approved_oneoff | ad-kit-2026-12 |
| Altimate AI | hello@altimate.ai | generic | approved_oneoff | ad-kit-2026-12 |
| Metorial | hey@metorial.com | generic | approved_oneoff | ad-kit-2026-12 |
| Linkup | contact@linkup.so | generic | approved_oneoff | ad-kit-2026-12 |
| Ref | hello@ref.tools | generic | approved_oneoff | ad-kit-2026-12 |

Linkup's kit subject originally contained `$19` and would have tripped `product_code_subject`; the queued subject is "search for agents, in front of people picking agent tools". Base44's greeting was changed from "Hi Base44 affiliate team" (digits trip `bad_greeting_name`) to "Hi Base team".

## Not queued here (and why)

- **Tuesday's 9 person first-touches** are in `queue-2026-12-08/jobs.json`.
- **The 7 Dec 8 follow-ups** stay on Tuesday.
- **Morphik (`adi@morphik.ai`):** already first-touched 2026-11-30 11:05 ET (`purposes.jsonl` never_twice / later "already in Sent"). Not re-queued.
- **Cerbos:** partner-programme form, submit by hand only. Ready text: `growth/sponsors/held-batch-2026-12-07/README.md` section 8. Not queued, not submitted from the box.
- **Toolsmith** and any `guild.marketing` address: skipped by standing rule (none were in this held set).
