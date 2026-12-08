# ActiveCampaign Agent Plugin

Bring your ActiveCampaign marketing automation, CRM, and email marketing into your AI agent. This plugin adds ActiveCampaign domain expertise, guided workflows, intelligent reporting, and safe write operations on top of ActiveCampaign's MCP server, so your agent can analyze your account, plan your marketing, and make changes for you, all in plain conversation.

**Packaged in the open [Agent Plugins](https://agent-plugins.org/) format.** It installs as a plugin in Claude Code, Claude Co-Work, Cursor, and Grok Bot, and ChatGPT has its own listing. The skills and MCP connection are portable to any other client that supports [Agent Skills](https://agentskills.io/) and MCP, including Codex. See [Setup](#setup) and [Compatibility](#compatibility).

---

## Table of Contents

- [What's in the Plugin](#whats-in-the-plugin)
- [Compatibility](#compatibility)
- [What the Plugin Can and Can't Do](#what-the-plugin-can-and-cant-do)
- [Setup](#setup)
- [How It Works](#how-it-works)
- [Examples](#examples)
- [Data Handling & Privacy](#data-handling--privacy)
- [Known Limitations](#known-limitations)
- [Support](#support)
- [Maintaining](#maintaining)

---

## What's in the Plugin

### Skills (used automatically)

Skills activate on their own when Claude detects relevant context, so you don't need to invoke them. Just describe what you want.

| Skill | Helps with | What it does |
|-------|------------|--------------|
| **Reporting Analyst** | Performance questions, metrics, revenue, goals, ecommerce, reports, dashboard widgets | Answers from your report data: a campaign's sends, opens, clicks, bounces, unsubscribes and attributed revenue, who opened, didn't open, unsubscribed or bounced, split-test variations, the emails inside an automation, SMS broadcast and automation SMS results, contact growth and automation goal rates, and rankings over any date range. Also reads revenue and conversions, how your business goals are tracking against their targets, store orders, abandoned carts, repeat customers and top products, and what one contact converted on; it never creates or changes a goal or conversion. Creates a dashboard widget after your yes (each one runs a billable design pass). Read-only otherwise; recaps go to Weekly Digest and bounce causes to Deliverability Advisor |
| **Forms** | Signup forms, embed code, why a form isn't working | Reads your forms: what each does on submit, its thank-you or redirect, opt-in and blocked-domain settings, sign-up counts, and the embed code. Read-only: it can't create or change a form |
| **Segments** | "How many contacts...", who visited the site, why a contact is in a segment | Counts and samples contacts by list, tag, status, site visits, opens, clicks and events, checks a segment you describe in plain words, and explains why a contact is or is not in a saved segment. A segment built here is a 24-hour preview that is never saved; saving, editing and deleting are done in the segment builder |
| **Campaign Strategist** | Campaign planning, email content, targeting, sending | Plans the campaign from your account data, then generates it from a prompt or web page, imports an email you already have, edits or copies past sends, undoes changes, and sends or schedules after you confirm the summary |
| **Automation Builder** | Workflow design, triggers, drip sequences, why an automation isn't working | Designs automations, checks what your account can build, drafts them for review or builds and saves them, and edits existing ones. Finds why an automation sends nothing or a contact is stuck by reading its start, steps and the contact's run, and enrolls a contact or ends their run after your yes (ending keeps the history). It can't turn an automation on or off, which is done in ActiveCampaign; opens and clicks for automation emails go to Reporting Analyst |
| **Contact Operations** | Find one contact, its tags, lists and notes, deleted contacts, failed imports, exclusions | Finds one contact and reads its record, tags, list subscriptions and notes; looks in the archive of deleted contacts; explains why an import had errors and which exclusions block an address. After your yes it tags a contact, adds one to a list or unsubscribes it, updates it, adds a note, and imports contacts you supply; it also manages lists and custom fields. It does not count contacts or build sets by criteria (Segments), never loops over a large set (Data Operations, or ActiveCampaign's bulk actions), and can't remove a tag, merge contacts or restore a deleted one |
| **Deals & CRM** | Pipelines, deals, tasks, companies, custom objects | Builds and operates your CRM: creates pipelines, stages, and deals, moves deals, reassigns owners, adds contacts and notes to deals, creates tasks and companies, models custom objects, all with preview-and-confirm. It can't complete or edit an existing task |
| **Deliverability Advisor** | Why bounces, spam placement or unsubscribes are high, why one contact bounced, domain authentication, warming up a new domain | Reads the number first, then the cause: bounce codes for a campaign or one contact, the From domain's DKIM and authentication checks, and the pattern in bounces, complaints and unsubscribes. Sizes a domain warm-up from your own recent send volumes. Read-only; it can't see inbox placement or sender reputation, and it hands changes to Contact Operations for one contact and to Data Operations for a set |
| **Weekly Digest** | "My Monday digest", "how did we do this week", period recaps | Read-only summary across campaigns, automations, contacts, and deals; also runs by `/activecampaign:weekly-digest` |
| **Brand Kit** | Brand kit, brand voice, account-wide instructions | Reads your kits, their tone and competitors, and the account's custom instruction; creates a kit from a website, or saves the one account-wide instruction, after your yes. It doesn't write emails, and it can't edit or delete a kit or change the instruction |
| **Connect and Capabilities** | "What can you do?", "why can't you do X?", a connection that fails | Says what your connection can read and change and where to do the rest in ActiveCampaign, checks which account you are connected to, and walks through the connector URL and sign-in; read-only, and never asks for an API key or password |

### Report skills (you trigger)

These four skills run only when you type their name; a matching question does not start them. They produce read-only reports, and each takes an optional argument such as a list, campaign, or pipeline name.

| Skill | What it produces |
|-------|-----------------|
| `/activecampaign:campaign-report` | Performance report for your recent campaigns |
| `/activecampaign:automation-audit` | Automation health read: entry/completion counts, likely drop-off, stale workflows |
| `/activecampaign:audience-health` | Contact database health: active, bounced and recently unsubscribed contacts, list sizes, engagement, data quality |
| `/activecampaign:deal-pipeline-review` | Pipeline structure, deals by stage, top deals by value, likely stuck deals |

### Agents (multi-step tasks)

| Agent | What it does |
|-------|-------------|
| **Marketing Planner** | Creates 30/60/90-day marketing plans grounded in your account data. Read-only: it produces the plan, it doesn't execute. |
| **Data Operations** | Tags or moves a set of contacts chosen by criteria (everyone who opened a campaign, everyone in a saved segment) and migrates contacts between lists, with safety previews and automation-trigger warnings. One contact and imports go to Contact Operations. |

---

## Compatibility

This repository follows the [Agent Plugins specification v1.0.0](https://agent-plugins.org/), an open, vendor-neutral format for packaging agent extensions.

| Component | Used by | Notes |
|-----------|---------|-------|
| `plugin.json`, `mcp.json` | Any [Agent Plugins](https://agent-plugins.org/) client | The manifest and the portable MCP config. `mcp.json` points at ActiveCampaign's shared MCP endpoint (`https://mcp.app-us1.com/http`); OAuth links the connection to your account on first use |
| `skills/` | Every client | Portable [Agent Skills](https://agentskills.io/): Claude, Cursor, Codex, and others |
| `agents/` | Claude Code, Claude Co-Work, Cursor | Subagents aren't part of the portable standard yet |
| `.claude-plugin/`, `.mcp.json` | Claude Code, Claude Co-Work | Claude's plugin manifest and MCP config, which asks for your account-specific MCP Server URL at install time |
| `.cursor-plugin/` | Cursor, Grok Bot | Cursor's plugin manifest; it points at the portable `mcp.json` |
| `openai/` | ChatGPT | The listing details and per-skill settings used to build the ChatGPT package. ChatGPT installs from its own plugin directory, not from this repo |

Clients that support Agent Skills but not the full plugin format can add the skills and the MCP server by hand (see [Setup](#setup)).

---

## What the Plugin Can and Can't Do

### Can read
Contacts and their tags, list subscriptions and notes, deleted contacts, import history and failed rows, exclusions, custom fields, campaigns and their performance reports, email activities, automations, lists, deals, pipelines, stages, deal activities, deal notes, tasks, companies, custom objects, groups, and (for admins) your sending domain's DKIM and DMARC status.

Also brand kits, their voice and tone and competitors, the account branding, and the account's custom instruction.

Also signup forms: their actions, thank-you or redirect, opt-in and blocked-domain settings, sign-up counts, public link and embed code.

Also contact counts by list, tag, status, site visits, opens, clicks and tracked events, a sample of the contacts behind a count, saved segments with their conditions and last counts, and why one contact is or is not in a segment.

### Can change (with a preview and your explicit yes)
- **Contacts & data:** create/update contacts, create and apply tags, list membership, custom fields and values, bulk import contacts.
- **CRM / deals:** create and update deals, deal and company notes, deal custom field values, bulk owner reassignment, contacts on a deal, create/update pipelines and stages, move deals between stages, create tasks and task reminders, create companies and link contacts to them, create custom objects.
- **Automations:** draft an automation for review, build and save one from a description, edit an existing one, and enroll or remove contacts.
- **Campaigns:** generate a campaign from a prompt or web page (brand is applied automatically), import an email you already have, edit copy or design, copy a past campaign with changes, undo a change, set the audience, and send now or schedule a one-time or A/B campaign. Sending always shows you a summary first and waits for your yes.
- **Brand:** create a brand kit from your website, or save the one custom instruction every user on the account follows.

Every change follows a **read, preview, confirm, execute, verify** flow, and nothing changes in your account until you say yes.

### Can't do
- **Send RSS, recurring, or date-based campaigns**, verify a sender domain, or lift contact limits. Those stay in ActiveCampaign.
- **Compute automation or deal aggregates** (automation-wide completion rate, win rate, average deal value, totals). Reports show the records and counts; use ActiveCampaign's native reporting for those roll-ups. Campaign rates and rankings, and per-goal automation rates, are available.
- **Edit or delete a brand kit**, change which kit is the default, or edit the custom instruction. Those stay in ActiveCampaign.
- **Complete, edit, or delete an existing task**, edit or delete a company, or delete a deal, pipeline, stage, or note. Creating tasks and companies works; these changes stay in ActiveCampaign.
- **See inbox placement.** The Deliverability Advisor checks authentication and campaign metrics, not where mail lands.
- **Create or change a form**, copy