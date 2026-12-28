# SkillMaxx outreach decisions log

One entry per pause, cleanup or restart of sponsor email. Newest at the bottom.

## 2026-12-07 — bounce pause, cleanup, restart approval

- **1:30 PM ET — pause.** The Mac send guard auto-paused sponsor email after 3 bounces in 24h: Hyperbrowser `founders@` (5.1.1 no such user), AgentsNet `partners@` (5.1.3 no such user), Couchbase `partners@` (Google Group rejecting outside posts). Six emails had gone out that day (Kinde reply + 5 first-touches).
- **Afternoon — COO decisions.** Suppress the 3 bounced addresses (done on the Mac with `sendguard suppress`, hashed list; PIPELINE.csv `Bounced`). Prefer named contacts. PR #223 cleaned the queue and moved Monday's 5 unsent first-touches to the front of Tuesday. PR #224 recorded the bounce date 2026-12-07 so the bounce cap applies: **20/day through Dec 14**. The Zenrows follow-up (21st job) rolled to Wednesday.
- **6:00 PM ET — Brandon's go-ahead (his words, relayed and verified by the parent):** "Yes, start up the emails as soon as possible. but also make sure that the lists that we're using and the names that we're using reach founders. and really no guessing unless you're 99% sure or 100% sure... we should be able to also catch this, fix this, and restart it on our own."
- **Evening — founder-only re-check (skill `outreach-list-hygiene-and-bounce-recovery`, section A).** Tuesday: 7 kept (6 first-touches to named founders + AgentOps follow-up to co-founder Adam). Wednesday: 3 kept (Metorial, Linkup, Ref, all swapped to published founder addresses). 15 dropped to `growth/outreach/BRANDON-REACHOUT.md` with their published form/LinkedIn routes. Swaps: AI Hero -> matt@totaltypescript (Matt's FAQ), Marmicode -> younes@ (GitHub commits), Superdesign -> jason.zhou.design@gmail (GitHub commits), Metorial -> karim@ (his own site), Linkup -> denis@ (GitHub commits), Ref -> matt@ (his blog post).
- **Restart.** Brandon's 6:00 PM words approve restarting. The guard is resumed with its own `sendguard resume` command after the re-checked queues are merged. Nothing sends before 9 AM ET Tuesday.
- **Recovery without Brandon (section B).** The guard now classifies bounces, auto-suppresses hard-bounced addresses, writes a pause file saying the SkillMaxx CEO agent recovers it under section B, flags re-verify + COO sign-off, and says "needs Brandon" only for blocks/spam, a 24h bounce rate >= 5%, a second pause within 7 days, or money/new account.
- **6:34 PM ET — COO sign-off: approved 6:34 PM ET Dec 7** (backed by Brandon's 6:00 PM go-ahead). The restart stands.
- **Evening follow-up — rework the 15 dropped leads + refill toward 20/day.** Founder email found, fresh first-touch queued Tue Dec 8: Lovable -> anton.osika@gmail (his GitHub profile), Temporal -> samar@ (his GitHub profile), TinyFish -> shuhao@ (his commits in tinyfish-io/agentql), Sendbird -> john@ (podcast show notes), Arize AI -> jason@ (his commits in Arize-ai/arize-skills), Zenrows -> ander@ (PyPI zenrows 1.4.0 author metadata), Dify -> luyu@ (his commits in langgenius/dify), Stack AI -> arosinol@ (his GitHub profile). The four already emailed at a role inbox (Sendbird, Arize AI, Dify, Stack AI) get a first note to the founder, not a nudge; `run_day.py` allows that only with `"prior_role_inbox"`. Partner/contact form on the company's own site: Fireworks AI, Mapbox -> `growth/outreach/FORM-QUEUE.md` (not submitted). LinkedIn DM drafts for Brandon: Hostinger, OpenAny, Base44, Teleport, Altimate AI -> `growth/outreach/BRANDON-REACHOUT.md`. New verified-founder leads added: Confident AI, CrewAI, Mastra, Runloop, Restate (Tue); Klavis AI, HTML/CSS to Image, mcp-use, Supermemory, Crawl4AI (Wed); AnythingLLM, Ollama, Unsloth (Thu). Totals incl. follow-ups: Tue 20, Wed 8, Thu 3.

## 2026-12-14 - re-queue of unsent backlog, free-mail guard fix

- The Dec 10 9:15 AM ET pause was a false positive (Dec 12 auditor fix); it left 19 of 20 Dec 10 jobs plus 7 earlier gmail-address jobs unsent. Gmail/iCloud founders (CrewAI, Mastra, AnythingLLM, Ollama, Unsloth...) were also skipped as 'inbound from domain' because any gmail.com sender tripped the domain check. run_day.py now matches free-mail domains by exact address.
- 26 jobs re-queued: Dec 14 (8), Dec 15 (9), Dec 16 (9), all outreach_first to named founders with hygiene sources. No new bounces since Dec 7. Cap unchanged (ramp cap 30).


## 2026-12-21 - guard pause found by weekly pipeline run

- 9:00 AM ET Mon Dec 21 the Mac send guard paused: auditor flagged message 1797659383277155300, "Welcome aboard, Founding Sponsor" to joel@joelgriffith.net, sent Sat Dec 19 12:49 AM ET outside the queue. Problems: duplicate_send, missing_opt_out_line, missing_postal_address, outside_window. Not a bounce (0 in 24h). Same pattern as the Dec 15 pause (Browserless welcome emails outside the queue).
- Logseq first touch sent 9:00:15 AM ET before the pause. 4 restart jobs unsent.
- pauses_7d = 2, so recovery.json says needs Brandon. Guard left paused; no resume by this run.
- Fix to prevent repeats: manual sponsor/welcome emails from skillmaxx@ need the opt-out line and postal footer, and should go out inside 9 AM-5 PM ET weekdays, or the auditor should treat sponsor-fulfillment mail as a separate purpose.

## 2026-12-28 - weekly pipeline re-verify of the unsent Dec 21 queues

- PR #269 stayed open, so the Dec 22-28 queues never reached the Mac checkout on origin/master. Mac results for Dec 22-28 say queue empty, except Logseq first touch on Dec 21 9:00 AM ET.
- Guard recovered Dec 25 4:15 PM ET and is not paused on Dec 28. recovery.json (updated Dec 25) still has needs_reverify=true and needs_coo_signoff=true. 0 bounces in the latest window. pauses_7d recorded as 1.
- Re-verify (section A): 10 unsent first touches remain published owner addresses, not in purposes.jsonl. 57 fu1 addresses each have outreach_first and no follow-up. AgentOps final has outreach_first and fu1. MX present on every queued domain. Suppression list unchanged (Dec 7 hard bounces only).
- Rescheduled onto Dec 28-30, plus 3 new verified owner first touches. Queue should stay off master until COO sign-off.
