# Queue for 2026-12-28

Queued by the weekly sponsor pipeline run on Mon Dec 28 2026. Mac sender only, weekdays 9 AM-5 PM ET, send guard on. Nothing sent from the box.

This reschedules the unsent Dec 21 weekly queues from PR #269, which is still open and never reached origin/master. The Mac sender reads origin/master only, so those Dec 22, 23, 24 and 28 folders never ran. The old dated folders are removed on this branch and their unsent jobs are moved here.

The Mac send guard is not paused (recovered Fri Dec 25 4:15 PM ET). recovery.json still says needs_reverify and needs_coo_signoff. This run re-verified the remaining queue on Dec 28: every first touch is a published named-owner address (or a published owner address with no separate personal name), every fu1 has an outreach_first in purposes.jsonl and no later follow-up, AgentOps final has fu1 already sent, all domains have MX, and none are suppressed. COO sign-off is still outstanding, so do not merge this onto master until the COO signs off.

First touches (13): assistant-ui <simon@assistant-ui.com>, Excalidraw <maielo.mv@gmail.com>, Circleback <alihaghani96@gmail.com>, GoVisit (inHotel) <jan@inhotel.io>, IronBee DevTools <serkanozal86@gmail.com>, cyanheads MCP servers <casey@caseyjhand.com>, mcpvault (bitbonsai) <gh@bitbonsai.com>, weather-mcp <dangahagan@gmail.com>, next-ai-draw-io <jdy.toh@gmail.com>, notion-mcp-server (awkoy) <y.boikodevelop@gmail.com>, Rate API MCP (Vilgar) <vigmkrtchyan@gmail.com>, MySQL MCP (Ben Borla) <benborla@icloud.com>, comfyui-mcp (Arthur Longbottom) <art.longbottom.jr@gmail.com>
Follow-ups (16): Neo4j <partners@neo4j.com>, Factory <partners@factory.com>, Morphik <adi@morphik.ai>, AI Hero <matt@totaltypescript.com>, Superpowers <jesse@fsck.com>, Postiz <nevo@gitroom.com>, Marmicode <younes@marmicode.io>, MCPJam <matthew@mcpjam.com>, Temporal <samar@temporal.io>, TinyFish <shuhao@tinyfish.io>, Sendbird <john@sendbird.com>, Arize AI <jason@arize.com>, Zenrows <ander@zenrows.com>, Dify <luyu@dify.ai>, Stack AI <arosinol@stack-ai.com>, Confident AI <jeffreyip@confident-ai.com>
Final follow-up (0): none

Daily total 12, cap 30. No price in any subject. Founding-sponsor bonus line and CAN-SPAM footer are in the first-touch bodies.
