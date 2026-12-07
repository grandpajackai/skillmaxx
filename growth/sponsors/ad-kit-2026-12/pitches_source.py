# Source of truth for the held pitches. Every claim cites data checked in REVIEW.md.
FOOT = """Brandon
SkillMaxx · https://skillmaxx.gilventures.ai/advertise/

Not interested? Reply "no thanks" and I won't email again.
Gil Ventures LLC, 66 W Flagler St #900, Miami, FL 33130"""

P = [
dict(n=1, company="Superpowers (Jesse Vincent)", contact_name="Jesse Vincent", email="jesse@fsck.com",
 src="https://fsck.com", src2="https://github.com/obra/superpowers (repo owner obra; pushed 2026-11-28)",
 kind="named (personal site)", catalog="superpowers", result="pass in all 4 agents tested on Dec 4 (Claude Code, Codex, Grok Build, Pi); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Newsletter sponsor, $19 for 1 issue", flags="",
 subject="Superpowers went 36 for 36 in our nightly install tests",
 body="""Hi Jesse,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs.

Superpowers is a bit of a show-off: last night it installed clean in all 4 agents we test it in, and it has passed in every tested agent in all 36 nightly runs we've recorded since Oct 16. https://skillmaxx.gilventures.ai/skills/superpowers/

Honest ask: would you take a sponsor line in one of our newsletter's first emailed issues (one sponsor per issue), at the founding price of $19? It's one labeled block, about 50 words and a link. We're small and early, so it's cheap, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Even a "not now" helps."""),
dict(n=2, company="AI Hero (Matt Pocock)", contact_name="AI Hero team", email="team@aihero.dev",
 src="https://www.aihero.dev/", src2="", kind="published team inbox",
 catalog="mattpocock-skills", result="pass in all 3 agents tested on Dec 4 (Claude Code, Grok Build, Pi); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Newsletter sponsor, $19 for 1 issue (or $59/mo for 4)", flags="",
 subject="Matt's skills pass every night (we checked 36 times)",
 body="""Hi AI Hero team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents and publishes what installed, with logs.

Matt's skills plugin installed clean in Claude Code, Grok Build and Pi last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/mattpocock-skills/

Our readers are developers deciding what to install in their coding agent, which sounds a lot like the people who buy AI Hero courses. Would you take a sponsor line in one of our newsletter's first emailed issues (one sponsor per issue) at the founding price of $19 (or $59/mo for 4 issues)? Labeled, about 50 words and one link. We're early and small, hence the price.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Is that useful, or noise?"""),
dict(n=3, company="Marmicode (Younes Jaaidi)", contact_name="Marmicode", email="kitchen@marmicode.io",
 src="https://github.com/marmicode", src2="", kind="published org inbox (GitHub org profile)",
 catalog="angular-testing", result="pass in all 5 agents on Dec 4; passed in all 5 in each of its 18 nightly runs since Nov 17",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Warm: we promised Younes nightly results in a Bluesky reply on Nov 16 (growth/bluesky/PENDING-REPLIES.md). Pitch delivers that promise first.",
 subject="angular-testing: 18 nights, 5 agents, zero failures",
 body="""Hi Younes,

Brandon from SkillMaxx here. Back in November we promised you nightly results for your angular-testing skill, so here they are: it installed clean in all 5 agents we test (Claude Code, Codex, Grok Build, Cursor, Pi) in every one of its 18 nightly runs since Nov 17. Not many skills manage that. https://skillmaxx.gilventures.ai/skills/angular-testing/

One small ask while I'm here: if you run Angular testing workshops or courses, would a founding sponsor line in one of our newsletter's first emailed issues be worth $19 to you? It's labeled, about 50 words and a link, and it reaches developers choosing tools for their coding agents. We're early, so the list is small and the price is too.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Either way, the nightly results stay free and public."""),
dict(n=4, company="Postiz (Nevo David)", contact_name="Nevo David", email="nevo@gitroom.com",
 src="https://github.com/gitroomhq", src2="https://github.com/gitroomhq/postiz-app (homepage postiz.com; pushed 2026-12-04)",
 kind="named (GitHub org profile email)", catalog="postiz", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Category sponsor, $15 for 1 month", flags="Prior touch: LinkedIn connection note to Nevo drafted 2026-11-09 (SALES-NAV-LEADS.csv). Email is a new channel and a sponsor angle.",
 subject="Postiz has passed 36 nights in a row",
 body="""Hi Nevo,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

The Postiz plugin installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/postiz/

Would you take a founding Category sponsor slot for $15 for a month? It's your logo and link on one category page, one sponsor per category, always labeled Sponsored. We're small and new, hence the price, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

What would make a slot like this worth it to you?"""),
dict(n=5, company="Superdesign", contact_name="Superdesign team", email="dev@superdesign.dev",
 src="https://chromewebstore.google.com/detail/superdesign/obpjaonipoaomjnokbimppohbpjibflm", src2="", kind="published developer email (Chrome Web Store listing)",
 catalog="superdesign", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Category sponsor (Design), $15 for 1 month", flags="Prior touch: LinkedIn note to Jason Zhou drafted 2026-11-13 (SALES-NAV-LEADS.csv). Address is the Chrome Web Store developer email, not a sales inbox.",
 subject="founding sponsor of our Design page?",
 body="""Hi Superdesign team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

Superdesign installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/superdesign/

Would you be the founding sponsor of our Design page for $15 for a month? Your logo and link at the top, one sponsor per category, labeled Sponsored. https://skillmaxx.gilventures.ai/best/design/

We're new and the audience is small, which is exactly why it's $15. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If design isn't the right page, tell me which one is."""),
dict(n=6, company="Lovable", contact_name="Lovable creators team", email="creators@lovable.dev",
 src="https://lovable.dev/partners", src2="", kind="published creator-partnerships inbox",
 catalog="lovable", result="pass in all 3 agents tested on Dec 4 (Claude Code, Codex, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Founding bundle, $49 for 1 month", flags="Big brand; creators@ is for creators making content about Lovable, which fits newsletter + social placements.",
 subject="we install Lovable every night (it behaves)",
 body="""Hi Lovable creators team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across Claude Code, Codex, Grok Build, Cursor and Pi.

The Lovable plugin installed clean in Claude Code, Codex and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/lovable/

Honest ask: would you try our founding bundle for $49? One newsletter sponsor line, the homepage Featured card and a category page for a month, all labeled Sponsored. We're small and early, which is why it's priced like a lunch, and every sponsor gets a monthly report with real numbers.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Too small for you right now? A one-line "come back later" is fine."""),
dict(n=7, company="Base44", contact_name="Base44 affiliate team", email="affiliates@base44.com",
 src="https://base44.com/hire-a-partner", src2="", kind="published affiliate-team inbox",
 catalog="base44", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Newsletter sponsor, $19 for 1 issue", flags="",
 subject="Base44 passes our nightly install tests (36 for 36)",
 body="""Hi Base44 affiliate team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

The Base44 plugin installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/base44/

Would a founding newsletter sponsor slot be worth $19 to you? One labeled line, about 50 words and your link, in front of developers picking tools for their coding agents. We're new and small, so it's cheap, and sponsors get a monthly report with real numbers, even tiny ones.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Is that useful, or noise?"""),
dict(n=8, company="Hostinger", contact_name="Hostinger partnerships team", email="partnerships@hostingermedia.com",
 src="https://www.hostinger.com/legal/affiliate-program-agreement", src2="", kind="published partnerships inbox (for influencers/creators)",
 catalog="hostinger", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Category sponsor (Deployment), $15 for 1 month", flags="Hostinger's affiliate FAQ asks for 1,000+ traffic for affiliates; we are below that, so this is a flat-fee ask, not an affiliate application.",
 subject="founding sponsor of our Deployment page?",
 body="""Hi Hostinger partnerships team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

Your Hostinger plugin installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/hostinger/

Would you be the founding sponsor of our Deployment page for $15 for a month? Logo and link at the top, one sponsor per category, labeled Sponsored. https://skillmaxx.gilventures.ai/best/deployment/

Full honesty: we're two months old and the audience is small, which is why it's $15. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Is this the right inbox, or should I write to someone else?"""),
dict(n=9, company="OpenAny", contact_name="OpenAny team", email="team@openany.si",
 src="https://openany.si", src2="", kind="published team inbox",
 catalog="openany", result="pass in all 3 agents tested on Dec 4 (Claude Code, Codex, Cursor); passed in both nightly runs since it was listed on Dec 3",
 slot="Featured slot, $29 for 1 month", flags="Listed on Dec 3 from their own submission, so only 2 nights of data (meets the 2-night rule in VOICE.md).",
 subject="OpenAny's first two nights on SkillMaxx: clean",
 body="""Hi OpenAny team,

I'm Brandon from SkillMaxx. You submitted OpenAny to our directory and it went live on Dec 3. Its first two nightly install tests came back clean: Claude Code, Codex and Cursor all connected. https://skillmaxx.gilventures.ai/skills/openany/

Since you're early too: would you take the homepage Featured slot for $29 for a month? It's the one Sponsored card in the Featured row plus top of your category, month-to-month, always labeled. The audience is small and new, and we say so, which is why it's $29.

Money never changes a test result, so if a night goes red, the page will say so. Happy to help fix it if it does.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge."""),
dict(n=10, company="TinyFish", contact_name="TinyFish team", email="info@tinyfish.ai",
 src="https://github.com/tinyfish-io", src2="", kind="shared inbox (info@, GitHub org profile)",
 catalog="tinyfish", result="pass in Grok Build on Dec 4 (the only agent we can test it in); passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Shared info@ inbox: the send guard holds shared-inbox cold email unless Brandon approves a one-off. Prior LinkedIn note to Simantak Dabhade drafted 2026-11-20 (SALES-NAV-LEADS.csv).",
 subject="TinyFish passes in Grok Build every night",
 body="""Hi TinyFish team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

The TinyFish plugin installed clean in Grok Build last night, and it has passed in all 36 nightly runs we've recorded since Oct 16. Grok Build is the only agent we can test it in today; if there's a Claude Code or Codex install path we're missing, send it and we'll add it. https://skillmaxx.gilventures.ai/skills/tinyfish/

Would a founding newsletter sponsor line be worth $19 to you? Labeled, about 50 words and one link, in front of developers choosing agent tools. We're early and small, hence the price.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Useful, or noise?"""),
dict(n=11, company="Altimate AI", contact_name="Altimate team", email="hello@altimate.ai",
 src="https://altimate.ai", src2="", kind="shared inbox (hello@)",
 catalog="altimate-code", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Category sponsor (Database), $15 for 1 month", flags="Shared hello@ inbox: send guard holds it unless Brandon approves a one-off. Today's LinkedIn pick for Altimate's CEO failed the 90-day recency check, so no named contact.",
 subject="founding sponsor of our Database page?",
 body="""Hi Altimate team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

Altimate Code installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/altimate-code/

Would you be the founding sponsor of our Database page for $15 for a month? Logo and link at the top, one sponsor per category, labeled Sponsored. https://skillmaxx.gilventures.ai/best/database/

We're new and small, hence $15, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If there's a better person for this, a forward would be much appreciated."""),
dict(n=12, company="Mapbox", contact_name="Mapbox partnerships team", email="partnerships@mapbox.com",
 src="https://aws.amazon.com/marketplace/pp/prodview-qlidkel5i74jo", src2="", kind="published partnerships inbox (Mapbox's own AWS Marketplace listing)",
 catalog="mapbox", result="pass in both agents tested on Dec 4 (Claude Code, Grok Build); all tested agents passed in each of the 36 recorded nightly runs since Oct 16",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Address is published by Mapbox on its AWS Marketplace listing (for pricing/private offers), not on mapbox.com. Lower confidence route.",
 subject="we install the Mapbox plugin every night",
 body="""Hi Mapbox partnerships team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests agent skills, plugins and MCP servers every night across 5 coding agents.

The Mapbox plugin installed clean in Claude Code and Grok Build last night, and it has passed in every agent we test it in across all 36 nightly runs since Oct 16. https://skillmaxx.gilventures.ai/skills/mapbox/

Small, honest ask: would your developer marketing team try one founding newsletter sponsor line for $19? About 50 words and a link, labeled, in front of developers wiring tools into their coding agents. We're early and the list is small, so treat it as a cheap experiment.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If this belongs with someone else, a pointer would be great."""),
dict(n=13, company="MCPJam", contact_name="MCPJam founders", email="founders@mcpjam.com",
 src="https://www.mcpjam.com/", src2="", kind="published founders inbox",
 catalog="", result="not in our catalog (MCP testing tool)",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Not in catalog, so no nightly result to cite. We noted MCPJam Conformance in newsletter issue 3 notes.",
 subject="two teams that test MCP servers for fun",
 body="""Hi MCPJam founders,

I'm Brandon. I run SkillMaxx, which install-tests 464 agent skills, plugins and MCP servers every night in 5 coding agents and publishes the logs. Last night: 1,066 of 1,243 installs passed. https://skillmaxx.gilventures.ai/reports/latest/

You test whether MCP servers behave; we test whether they install. Our readers are the people who'd use both.

Would you take a sponsor line in one of our newsletter's first emailed issues (one sponsor per issue) at the founding price of $19? Labeled, about 50 words and a link. We're early and small, so it's cheap, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

Also happy to just compare notes on which servers break where."""),
dict(n=14, company="Metorial", contact_name="Metorial team", email="hey@metorial.com",
 src="https://metorial.com", src2="", kind="published contact inbox (listed as customer support)",
 catalog="", result="not in our catalog (MCP platform)",
 slot="Category sponsor (MCP Servers), $15 for 1 month", flags="Not in catalog. hey@ is listed as the customer-support contact in metorial.com structured data.",
 subject="founding sponsor of our MCP Servers page?",
 body="""Hi Metorial team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests 464 agent skills, plugins and MCP servers every night across Claude Code, Codex, Grok Build, Cursor and Pi. Last night 1,066 of 1,243 installs passed, and we publish the failures too. https://skillmaxx.gilventures.ai/reports/latest/

Our MCP Servers page is where developers compare servers that actually install. Would you be its founding sponsor for $15 for a month? Logo and link at the top, one sponsor per category, labeled Sponsored. https://skillmaxx.gilventures.ai/best/mcp-servers/

We're early and the audience is small, hence the price.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

If this should go to someone else, a forward would be lovely."""),
dict(n=15, company="Linkup", contact_name="Linkup team", email="contact@linkup.so",
 src="https://www.linkup.so/contact", src2="", kind="published contact inbox",
 catalog="", result="not in our catalog (web search API for agents)",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Not in catalog. contact@ is a general inbox.",
 subject="a $19 test in front of people picking agent tools",
 body="""Hi Linkup team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests 464 agent skills, plugins and MCP servers every night across 5 coding agents. You sell a web search API for AI, and our readers are the people wiring tools into AI agents. https://skillmaxx.gilventures.ai/reports/latest/

Would you take a founding sponsor line in our newsletter for $19? About 50 words and a link, labeled Sponsor. We're early and small, which is why it's $19, and every sponsor gets a monthly report with real numbers.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge.

And if you have an MCP server you'd like us to test nightly, send the install command."""),
dict(n=16, company="Hyperbrowser", contact_name="Hyperbrowser founders", email="founders@hyperbrowser.ai",
 src="https://www.ycombinator.com/companies/hyperbrowser", src2="", kind="published founders inbox (YC company/launch pages)",
 catalog="", result="not in our catalog (hyperbrowser-mcp not yet tested)",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Not in catalog. YC launch posts also publish named founder emails; I used the founders@ inbox to avoid an unverified person lead.",
 subject="want hyperbrowser-mcp in our nightly install tests?",
 body="""Hi Hyperbrowser team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests 464 agent skills, plugins and MCP servers every night across Claude Code, Codex, Grok Build, Cursor and Pi, and publishes the logs. https://skillmaxx.gilventures.ai/reports/latest/

hyperbrowser-mcp isn't in our tests yet. Happy to add it for free; just confirm the install command you'd want people to use.

Separately, an honest ask: would you take a founding sponsor line in our newsletter for $19? Labeled, about 50 words and a link, in front of developers picking agent tools. We're early and small, hence the price. Money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge."""),
dict(n=17, company="Ref", contact_name="Ref team", email="hello@ref.tools",
 src="https://docs.ref.tools/usage/enterprise", src2="https://github.com/ref-tools", kind="shared inbox (hello@)",
 catalog="", result="not in our catalog (docs MCP server)",
 slot="Newsletter sponsor, $19 for 1 issue", flags="Shared hello@ inbox: send guard holds it unless Brandon approves a one-off. Not in catalog.",
 subject="want the Ref MCP server in our nightly install tests?",
 body="""Hi Ref team,

I'm Brandon. I run SkillMaxx, a free directory that install-tests 464 agent skills, plugins and MCP servers every night across 5 coding agents and publishes what installed. https://skillmaxx.gilventures.ai/reports/latest/

Ref isn't in our nightly tests yet. Happy to add it for free if you confirm the install command.

And one honest ask: would a founding newsletter sponsor line be worth $19 to you? Labeled, about 50 words and a link. We're early and small, hence the price, and money never changes a test result.

Founding sponsors (the first 10) also get a written install deep-dive across all five agents — you can fact-check it; the results stay honest — plus one spotlight post on X, LinkedIn and Bluesky, and a Tested by SkillMaxx README badge."""),
]
