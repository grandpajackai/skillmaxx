# Queue for 2026-12-30

Queued by the weekly sponsor pipeline run on Mon Dec 28 2026. Mac sender only, weekdays 9 AM-5 PM ET, send guard on. Nothing sent from the box.

This reschedules the unsent Dec 21 weekly queues from PR #269, which is still open and never reached origin/master. The Mac sender reads origin/master only, so those Dec 22, 23, 24 and 28 folders never ran. The old dated folders are removed on this branch and their unsent jobs are moved here.

The Mac send guard is not paused (recovered Fri Dec 25 4:15 PM ET). recovery.json still says needs_reverify and needs_coo_signoff. This run re-verified the remaining queue on Dec 28: every first touch is a published named-owner address (or a published owner address with no separate personal name), every fu1 has an outreach_first in purposes.jsonl and no later follow-up, AgentOps final has fu1 already sent, all domains have MX, and none are suppressed. COO sign-off is still outstanding, so do not merge this onto master until the COO signs off.

First touches (0): none
Follow-ups (11): Atomic Agents <kenny@eigenwise.io>, agent-postbox (Aethelgard Systems) <marco@aethelgard-systems.de>, ClaimIDX <ahmitdarrow@gmail.com>, Meilisearch <clement@meilisearch.com>, SurrealDB <tobie@surrealdb.com>, VoltAgent <omeraplak@gmail.com>, Sim <walif6@gmail.com>, OpenCode <d@ironbay.co>, Dokploy <siumauricio@icloud.com>, LocalAI <mudler@localai.io>, Logseq <tiensonqin@gmail.com>
Final follow-up (1): AgentOps <adam@agentops.ai>

Daily total 12, cap 30. No price in any subject. Founding-sponsor bonus line and CAN-SPAM footer are in the first-touch bodies.
