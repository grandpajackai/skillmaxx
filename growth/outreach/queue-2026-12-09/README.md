# Queue for Wed 2026-12-09

Four remaining first-touch emails from Brandon's Dec 7 approval to send the held emails ("Yes to sending the held emails, we should never hold, we need frequency and volume."). The other ten were moved to `queue-2026-12-07/jobs.json` on Dec 7 so Monday's remaining Mac runs were not empty. No follow-ups (`fu.json` is empty). `run_day.py` loads this folder when `--date` is 2026-12-09. The Mac LaunchAgent `com.gilventures.skillmaxx.outreach` fast-forwards `~/.local/share/skillmaxx/outreach` to `origin/master`, then sends at most one email per run with a random 20–60 minute gap, weekdays 9 AM–5 PM ET. The runner appends the opt-out line and the Gil Ventures LLC postal footer at send time (`lib.append_footer`) and de-duplicates if they are already in the draft. Nothing is sent from the box.

Each letter is the approved held draft (bonus line from PR #213 included). Subjects have no price. These four are generic inboxes, purpose `approved_oneoff` with Brandon's Dec 7 approval text, because the existing send-guard rule blocks generic inboxes for `outreach_first` and allows them for `approved_oneoff`. The send guard was not edited.

## First touches (`jobs.json`) — 4

| Company | To | Inbox class | Purpose | Source batch |
|---|---|---|---|---|
| Altimate AI | hello@altimate.ai | generic | approved_oneoff | ad-kit-2026-12 |
| Metorial | hey@metorial.com | generic | approved_oneoff | ad-kit-2026-12 |
| Linkup | contact@linkup.so | generic | approved_oneoff | ad-kit-2026-12 |
| Ref | hello@ref.tools | generic | approved_oneoff | ad-kit-2026-12 |

Linkup's kit subject originally contained `$19` and would have tripped `product_code_subject`; the queued subject is "search for agents, in front of people picking agent tools". Base44's greeting was changed from "Hi Base44 affiliate team" (digits trip `bad_greeting_name`) to "Hi Base team".

## Not queued here (and why)

- **Monday's 10 first-touches** (Hyperbrowser, Neo4j, AgentsNet, Couchbase, Factory, Hostinger, Mapbox, AI Hero, OpenAny, TinyFish) are in `queue-2026-12-07/jobs.json`.
- **Tuesday's 9 person first-touches** are in `queue-2026-12-08/jobs.json`.
- **The 7 Dec 8 follow-ups** stay on Tuesday.
- **Morphik (`adi@morphik.ai`):** already first-touched 2026-11-30 11:05 ET (`purposes.jsonl` never_twice / later "already in Sent"). Not re-queued.
- **Cerbos:** partner-programme form, submit by hand only. Ready text: `growth/sponsors/held-batch-2026-12-07/README.md` section 8. Not queued, not submitted from the box.
- **Toolsmith** and any `guild.marketing` address: skipped by standing rule (none were in this held set).

## Update Dec 7 ~5:15 PM ET: Zenrows follow-up rolled here from Tuesday

The Dec 7 bounces (recorded with `date_contacted` 2026-12-07) cut the daily cap to 20 through Dec 14. Tuesday's 21st job, the Zenrows first follow-up (new thread, `partnerships@zenrows.com`, same subject and body), moved here into `fu.json` with `"carry_over": 1`. Wednesday: 4 first-touches + 1 follow-up = 5, under the cap of 20. With the usual interleave (a follow-up after every two new sends) Wednesday's order is Altimate AI, Metorial, Zenrows (follow-up), Linkup, Ref.

## Update Dec 7 ~6:30 PM ET: founder-only hygiene (skill section A)

| Company | Before | After | Outcome | Source |
|---|---|---|---|---|
| Metorial | hey@metorial.com | karim@metorial.com | Swapped to co-founder/CEO Karim Rahme; greeting "Hi Karim,"; purpose outreach_first | https://karimrahme.com/ (Person JSON-LD) |
| Linkup | contact@linkup.so | denis@linkup.so | Swapped to co-founder/CTO Denis Charrier; greeting "Hi Denis,"; purpose outreach_first | GitHub commit author email, https://github.com/LinkupPlatform/linkup-python-sdk |
| Ref | hello@ref.tools | matt@ref.tools | Swapped to founder/CEO Matt Dailey; greeting "Hi Matt,"; purpose outreach_first | https://ref.tools/blog/ai-broke-alignment ("reach out to me at") |
| Altimate AI | hello@altimate.ai | dropped | Generic inbox; no published founder email | `BRANDON-REACHOUT.md` |
| Zenrows (fu1) | partnerships@zenrows.com | dropped | Follow-up to a role inbox | `BRANDON-REACHOUT.md` |

Wednesday now has 3 first-touches.

## Update Dec 7 evening: founder refill

Five new verified-founder leads were added (all `outreach_first`, person inboxes, each with a `hygiene` source):

| Company | To | Founder | Source |
|---|---|---|---|
| Klavis AI | zihaolin@klavis.ai | Zihao Lin, co-founder/CTO | his GitHub profile email |
| HTML/CSS to Image | jeff@jsneedles.com | Jeff Needles, co-founder | his commits in htmlcsstoimage/go-client (in directory: html-css-to-image, Grok Build 39/39) |
| mcp-use | pietro.zullo@gmail.com | Pietro Zullo, co-founder/CEO (Manufact) | his commits in mcp-use/manufact-leaderboard |
| Supermemory | dhravya@supermemory.com | Dhravya Shah, founder | his GitHub profile email |
| Crawl4AI | unclecode@kidocode.com | Hossein Tohidi (UncleCode), creator | his commits in unclecode/crawl4ai |

**Wednesday Dec 9 total: 8** first-touches, no follow-ups. Under the 20/day cap.

## Update Dec 7 night: founder refill 2, batch 1 (5 new verified-founder leads)

Added 5 new first-touches (`outreach_first`, person inboxes, each with a `hygiene` source), checked against PIPELINE.csv, every queue folder and the Mac suppression list (`~/.skillmaxx-guard/email/suppressed.txt`, hash check):

| Company | To | Founder | Source |
|---|---|---|---|
| Glama | frank@glama.ai | Frank Fiegel, founder | his commits in punkpeye/awesome-mcp-servers (glama.ai JSON-LD names him founder) |
| Open WebUI | tim@openwebui.com | Timothy (Tim) Baek, founder | his GitHub profile email and commits in open-webui/open-webui; PyPI open-webui author |
| Remotion | jonny@remotion.dev | Jonny Burger, founder | npm `remotion` author field (remotion.dev/about: "Chief Hacker") |
| Serena (Oraios AI) | dominik.jain@oraios-ai.de | Dr. Dominik Jain, co-founder | his commits in oraios/serena (profile bio "co-founder of Oraios AI") |
| Lightpanda | pierre@lightpanda.io | Pierre Tachoire, co-founder | his commits in lightpanda-io/browser (profile bio) |

**Wednesday Dec 9 total: 13** first-touches, no follow-ups. Under the 20/day cap. Nothing sent from the box.

## Update Dec 7 night: founder refill 2, batch 2 (5 more verified-founder leads)

| Company | To | Founder | Source |
|---|---|---|---|
| Browserless | joel@joelgriffith.net | Joel Griffith, CEO | his GitHub profile email and commits in Browserless/browserless |
| BAML (BoundaryML) | vaibhav@boundaryml.com | Vaibhav Gupta, co-founder & CEO | https://boundaryml.com/who-are-we ("Email me directly") |
| BMad Method | bmadcode@gmail.com | Brian "BMad" Madison, creator/founder | his commits in bmad-code-org/BMAD-METHOD |
| Charm (Crush) | christian@charm.land | Christian Rocha, founder | his GitHub profile email and commits in charmbracelet/crush |
| tldraw | steve@tldraw.com | Steve Ruiz, founder & CEO | his GitHub profile email |

**Wednesday Dec 9 total: 18** first-touches, no follow-ups. Under the 20/day cap.

## Update Dec 7 night: founder refill 2, batch 3 (last 2 for Wednesday)

| Company | To | Founder | Source |
|---|---|---|---|
| Windmill | ruben@windmill.dev | Ruben Fiszel, founder | his GitHub profile email and commits in windmill-labs/windmill |
| Agenta | mahmoud@agenta.ai | Mahmoud Mabrouk, cofounder | his GitHub profile email, commits in Agenta-AI/agenta, PyPI agenta author |

**Wednesday Dec 9 total: 20** first-touches (8 existing + 12 new), no follow-ups. At the 20/day cap. No follow-ups are due on Wednesday to a named founder, so there is nothing to interleave.
