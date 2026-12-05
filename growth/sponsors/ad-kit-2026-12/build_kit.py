import json,glob,collections,csv,sys,io
sys.path.insert(0,__import__('os').path.dirname(__file__))
from pitches_source import P,FOOT
R=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'../../..'))
OUT=R+'/growth/sponsors/ad-kit-2026-12'
files=sorted(glob.glob(R+'/testing/results/*.json'))
last=json.load(open(files[-1]))
by=collections.OrderedDict()
names={'claude_code':'Claude Code','codex':'Codex','grok_build':'Grok Build','cursor':'Cursor','pi':'Pi'}
for a in names: by[a]=[0,0]
for r in last['results']:
    by[r['agent']][1]+=1; by[r['agent']][0]+= r['status']=='pass'
tot=len(last['results']); ps=sum(v[0] for v in by.values())
cat=len(json.load(open(R+'/data/skills.json'))['items'])
nums=dict(
 catalog=dict(value=cat,source="data/skills.json items (repo master e28dd8e); /reports/2026-12-04/ says 464 add-ons",asof="2026-12-04 (repo at 7:29 PM ET)"),
 nightly=dict(run_at=last['run_at'],file="testing/results/2026-12-04.json",installs=tot,passed=ps,addons=len({r['slug'] for r in last['results']}),by_agent={names[a]:{'passed':v[0],'attempts':v[1]} for a,v in by.items()},report="https://skillmaxx.gilventures.ai/reports/2026-12-04/",recorded_runs=len(files)),
 beehiiv=dict(total=5,test=5,real=0,source="Beehiiv list_subscriptions, publication pub_5c2d14be-2fac-4704-9dcd-b3d21a0e8a9c, all 5 match the hashed test list in testing/beehiiv_test_subscribers.json",asof="2026-12-04 7:35 PM ET",emailed_issues=0),
 x=dict(handle="@SkillMaxxAI",followers=1,following=20,posts=119,source="X API users/by/username (public_metrics)",asof="2026-12-04 7:33 PM ET",url="https://x.com/SkillMaxxAI"),
 bluesky=dict(handle="skillmaxx.bsky.social",followers=19,following=54,posts=131,source="public.api.bsky.app app.bsky.actor.getProfile",asof="2026-12-04 7:32 PM ET",url="https://bsky.app/profile/skillmaxx.bsky.social"),
 linkedin=dict(value=None,note="Not verified: no LinkedIn connector or browser on this run, and the SkillMaxx AI page URL is not recorded in the repo."),
 traffic=dict(source="Cloudflare Web Analytics (RUM beacon, live since 2026-11-16), GraphQL rumPageloadEventsAdaptiveGroups, account skillmaxx@gilventures.ai",window="2026-11-17 to 2026-12-04 (UTC dates)",page_loads_range=[980,1110],visits_range=[920,1080],sample_interval=10,top_countries_sampled={"CN":470,"US":340,"CH":60,"BR":30},top_pages_sampled={"/":130,"/submit/":60,"/reports/":20},peak_day="2026-12-02 (300 page loads, sampled)",asof="2026-12-04 7:31 PM ET",note="Sampled 1-in-10 by Cloudflare, so repeated queries return different totals; treat as a range. Nearly half of sampled loads come from China with no referrer, which looks like crawler traffic."),
)
json.dump(nums,open(OUT+'/numbers.json','w'),indent=1)

agent_rows="\n".join(f"| {names[a]} | {v[0]} | {v[1]} | {round(100*v[0]/v[1])}% |" for a,v in by.items())
mk=f"""# SkillMaxx media kit (Dec 2026, real numbers only)

Status: internal draft for Brandon. Built 2026-12-04 evening ET. Every number below has a source and an as-of time. Nothing here is estimated; where a number is sampled or unverifiable, it says so.

## The pitch in one breath
SkillMaxx is a free directory that **install-tests** agent skills, plugins and MCP servers every night at about 2 AM ET in throwaway sandboxes with no API keys, across **5 coding agents: Claude Code, Codex, Grok Build, Cursor and Pi**, and publishes the result with logs, failures included. Readers are developers deciding what to install in their coding agent, at the moment they pick a tool. Money never changes a test result or a ranking; every paid slot is labeled.

The audience is small and new (launched Oct 2026). That is the honest reason for founding prices. Lead with the niche and the method, not reach.

## Numbers
| Metric | Value | As of | Source |
|---|---|---|---|
| Add-ons in the directory | {cat} | Dec 4, 2026 | `data/skills.json` (repo master), matches the Dec 4 report |
| Installs attempted, last nightly run | {tot:,} | Dec 4, 2026, 2:00 AM ET run | `testing/results/2026-12-04.json`, https://skillmaxx.gilventures.ai/reports/2026-12-04/ |
| Installs passed, last nightly run | {ps:,} ({round(100*ps/tot)}%) | same | same |
| Recorded nightly runs | {len(files)} (since Oct 16) | Dec 4, 2026 | `testing/results/*.json` |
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
{agent_rows}
| **All** | **{ps:,}** | **{tot:,}** | **{round(100*ps/tot)}%** |

Not every add-on can be installed in every agent, so attempts differ by agent.

## Who reads it and why it matters to a sponsor
- Developers who already use a coding agent and are choosing a skill, plugin or MCP server to add. They arrive on a specific add-on page or a "works in <agent>" page.
- One listing reaches people on all 5 agents, not one ecosystem.
- The method is the trust signal: real CLI installs every night, a retry for failures, "broken" only after two bad nights, and missing-API-key failures counted apart. https://skillmaxx.gilventures.ai/how-we-test/

## What we will not claim
No invented stats, testimonials, logos or "as seen in". No subscriber or follower numbers beyond the table. No traffic numbers in public copy until they are unsampled or clearly labeled.

## Stale copy found (not changed in this PR)
- `growth/SPONSORS.md` still says 424 entries and 902 tests (now {cat} and {tot:,}).
- `/advertise/` and `/media-kit/` still show the BFCM "Featured $19 for December" line after the Nov 27–30 window. The live site numbers themselves are build-time and correct.
- `/advertise/` and `/media-kit/` say "analytics are being set up"; the Cloudflare beacon has been live since Nov 16. Suggest changing to "traffic shared privately with booked sponsors".
"""
open(OUT+'/MEDIA-KIT.md','w').write(mk)

pk="""# SkillMaxx sponsor packages (founding rates)

Status: internal draft for Brandon. Published prices are unchanged. Rows marked **PROPOSAL** are new and need Brandon's yes before they go on the site or into Stripe. No Stripe products or links were created.

Reference point: the existing $19 Stripe checkout (newsletter, 1 issue). Founding prices are locked 6 months for the first 10 sponsors; Featured is month-to-month.

| Package | What you get | Pay once | Subscribe | Status |
|---|---|---|---|---|
| Newsletter sponsor | One labeled block (about 50 words + 1 link) in SkillMaxx Weekly, plus the permanent archive page | $19 for 1 issue | $59/mo for 4 issues | Published (Stripe live) |
| Featured listing | The one Sponsored card in the homepage Featured row + top of category | $29 for 1 month | $25/mo | Published (Stripe live) |
| Category sponsor | Logo + link on one category page, 1 sponsor per category | $15 for 1 month | $13/mo | Published (Stripe live) |
| Founding bundle | 1 newsletter issue + Featured + Category for a month, plus a Founding Sponsor credit (worth $63) | $49 for 1 month | $42/mo | Published (Stripe live) |
| Report-page sponsor | One labeled sponsor line on every nightly report page (`/reports/<date>/` and `/reports/latest/`) for a month, 1 slot | $19 for 1 month | $17/mo | **PROPOSAL** (needs a template slot + Stripe link) |
| Social mention | One labeled sponsored post on X, Bluesky and LinkedIn (Brandon posts X and LinkedIn himself) | $9 per post set | — | **PROPOSAL** |
| All-in founding bundle | Founding bundle + Report-page sponsor + 1 social post set (worth $91) | $69 for 1 month | $59/mo | **PROPOSAL** |

## Newsletter launch rate (PROPOSAL)
No issue has been emailed yet and the list has 0 real subscribers (5 test addresses). The $19 price already is the launch rate. Proposal: until the list reaches 100 real subscribers, sell newsletter slots as "pay after it sends" (send the Stripe link once the issue is out), so nobody pays for an issue that has not gone out. Requires no Stripe change.

## Why these prices
- The audience is tiny (0 real subscribers, 1 X follower, 19 Bluesky followers, 980–1,110 sampled page loads in 18 days per Cloudflare, much of it likely crawlers). Prices stay at lunch money so a sponsor is buying an early, labeled spot and a monthly report, not reach.
- Social is priced lowest because the follower counts are the smallest number we have.
- Report pages are the most on-topic page for tool makers (the nightly results), so the proposal matches the newsletter's $19.

## Proposed Stripe items (text only, not created)
- Report-page sponsor: one-time $19; monthly $17.
- Social mention: one-time $9.
- All-in founding bundle: one-time $69; monthly $59.
"""
open(OUT+'/PACKAGES.md','w').write(pk)

with open(OUT+'/advertisers-held.csv','w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['n','company','contact','email','contact_type','contact_source','contact_source_2','catalog_slug','nightly_result_dec4','proposed_slot','subject','status','flags'])
    for p in P:
        w.writerow([p['n'],p['company'],p['contact_name'],p['email'],p['kind'],p['src'],p['src2'],p['catalog'],p['result'],p['slot'],p['subject'],'HELD - awaiting Brandon yes',p['flags']])

md=["# Held sponsor pitches (Dec 2026 ad-sales kit)\n","**Status: HELD. Nothing sent.** From: skillmaxx@gilventures.ai only, after Brandon says yes. Not queued in any `growth/outreach/queue-*` folder and no Zoho drafts. Shared inboxes (info@, hello@) are also held by the send guard unless Brandon approves a one-off.\n",
"Excluded on purpose: everyone in `PIPELINE.csv` marked Contacted or Replied (Exa, Firecrawl, Composio, Notion, Kilo Code and the rest), plus Kinde, WorkOS, Liveblocks (live threads), n8n (pending Brandon), Toolsmith, and today's pending LinkedIn names (Box, Stripe, Clay, Shippo, Synthflow, Scandit, Snyk, NestJS/Trilon, Ory). No new-angle exceptions were used.\n"]
for p in P:
    md.append(f"\n## {p['n']}. {p['company']}\n")
    md.append(f"- **To:** {p['email']} ({p['kind']})\n- **Contact source:** {p['src']}"+(f" · {p['src2']}" if p['src2'] else "")+"\n")
    md.append(f"- **Nightly result:** {p['result']}\n- **Proposed slot:** {p['slot']}\n- **Status:** HELD, awaiting Brandon's yes\n")
    if p['flags']: md.append(f"- **Note:** {p['flags']}\n")
    md.append(f"\n**Subject:** {p['subject']}\n\n```\n{p['body']}\n\n{FOOT}\n```\n")
open(OUT+'/pitches-held.md','w').write("".join(md))
print(ps,tot,cat,len(P))
