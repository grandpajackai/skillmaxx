# Box Agent Skills

Agent Skills help AI assistants work with Box: find and organize content, run workflows for legal, financial services, and life sciences teams, and build or troubleshoot Box integrations. Each skill provides instructions for a specific kind of task, from client intake to SDK development and bulk operations.

The skills follow the [Agent Skills format](https://agentskills.io/) and can be installed individually or through a platform plugin. Installing instructions does not connect your assistant to Box; authorize Box access separately when your task needs it.

## Available Skills

### General skills

Everyday work with your Box content, for any team.

| Skill | When to use it |
|---|---|
| [`configure`](skills/configure/SKILL.md) | Get a plain-language quickstart: what you can do, a look at your Box, and requests built from your own content. |
| [`ask-box`](skills/ask-box/SKILL.md) | Get cited answers from the right files, hub, or folder. |
| [`catch-me-up`](skills/catch-me-up/SKILL.md) | Get a brief on what changed in a folder, hub, or project. |
| [`compare-documents`](skills/compare-documents/SKILL.md) | Compare documents or versions of a file with cited differences. |
| [`folder-to-table`](skills/folder-to-table/SKILL.md) | Turn a folder of documents into a table of fields, optionally saved as Box metadata. |
| [`share-safely`](skills/share-safely/SKILL.md) | Share with least privilege after checking classification and current access, or audit who has access. |
| [`tidy-folder`](skills/tidy-folder/SKILL.md) | Classify and file a messy folder in one approved plan. |
| [`deadline-tracker`](skills/deadline-tracker/SKILL.md) | Track contract renewals, SOP reviews, loan covenants, fund obligations, and grant closeout on a ranked board. |
| [`completeness-check`](skills/completeness-check/SKILL.md) | Check a folder against a required-documents checklist, such as KYC, a loan file, or a trial master file. |
| [`policy-gap-check`](skills/policy-gap-check/SKILL.md) | Compare a new requirement against a policy or SOP library and list cited gaps. |
| [`proposal-evaluation`](skills/proposal-evaluation/SKILL.md) | Score vendor or grant proposals on a weighted, cited scorecard. |
| [`records-request`](skills/records-request/SKILL.md) | Collect records for a records or FOIA-style request, with an index and redaction-review flags. |
| [`box-brand-kit`](skills/box-brand-kit/SKILL.md) | Apply Box colors, type, and voice when other skills build a rendered page. |

### Industry skills

Workflows for legal, financial services, and life sciences teams.

| Skill | When to use it |
|---|---|
| [`contract-review`](skills/contract-review/SKILL.md) | Compare a contract with your template or playbook for a cited variance report and metadata, or review outside counsel guidelines. |
| [`legal-intake`](skills/legal-intake/SKILL.md) | Check an intake submission against your firm's checklist, extract matter facts, list names to screen, and draft the engagement letter. |
| [`deal-room`](skills/deal-room/SKILL.md) | Build and run an M&A data room: structure, scoped access, sharing audit, and cited due diligence. |
| [`fs-credit-memo`](skills/fs-credit-memo/SKILL.md) | Draft a cited, independently checked credit memo from the borrower's documents. |
| [`fs-client-review-prep`](skills/fs-client-review-prep/SKILL.md) | Prepare a cited wealth client-review briefing: signed limits against statements, estate changes, fees, and open items. |
| [`fs-underwriting-submission-review`](skills/fs-underwriting-submission-review/SKILL.md) | Review one insurance submission: loss history, document checklist, consistency checks, and broker follow-ups. |
| [`fs-claim-snapshot`](skills/fs-claim-snapshot/SKILL.md) | Summarize one insurance claim: key facts, timeline, document checklist, and open questions. |
| [`lifesci-cra-monitoring`](skills/lifesci-cra-monitoring/SKILL.md) | Prepare a CRA site visit from the site folder, with a draft report and follow-up letter. |
| [`lifesci-startup-edl-review`](skills/lifesci-startup-edl-review/SKILL.md) | Check site documents against the study's essential documents list before initiation. |
| [`lifesci-site-feasibility`](skills/lifesci-site-feasibility/SKILL.md) | Score site feasibility questionnaires against the protocol. |
| [`lifesci-gxp-qc-review`](skills/lifesci-gxp-qc-review/SKILL.md) | QC review a draft GxP document against its reference sources. |

General and industry skills are self-contained and use your Box MCP connection. Teams supply the checklists, templates, playbooks, and review criteria; attorneys and other qualified reviewers make legal, risk, and compliance determinations.

### Developer skills

Set up Box access and build or review Box integrations.

| Skill | When to use it |
|---|---|
| [`box-cli`](skills/box-cli/SKILL.md) | Run Box CLI commands, automate shell workflows, and manage bulk operations and recovery. |
| [`box-mcp`](skills/box-mcp/SKILL.md) | Connect an assistant to Box's hosted MCP server, discover available tools, and complete Box content operations. |
| [`box-sdk-development`](skills/box-sdk-development/SKILL.md) | Build or debug application code using official Box SDKs, with guidance for Python and TypeScript/Node. |
| [`box-integration-best-practices`](skills/box-integration-best-practices/SKILL.md) | Review or improve Box integrations for efficient API calls, resumable bulk work, and rate-limit handling. |

For application code, use `box-sdk-development`; for command-line work, use `box-cli`; for operations through a Box MCP connection, use `box-mcp`. Pair integration work with `box-integration-best-practices` when efficiency, bulk processing, or throttling matters.

## Installation

### Install individual skills

Choose skills interactively:

```bash
npx skills add box/skills
```

To install a specific skill, use its name from the catalog:

```bash
npx skills add box/skills --skill box-sdk-development
```

If your client renders pages, also install `box-brand-kit` so the general and industry skills can style them:

```bash
npx skills add box/skills --skill box-brand-kit
```

### Migrate from the generic Box skill

Replace an existing `box` skill install with the skills that match your work. For routine Box content and Hub operations, use `box-mcp` and the [Box MCP tool reference](https://docs.box.com/en/box-mcp/tools). For integrations with [webhooks](https://developer.box.com/guides/webhooks) or [events](https://developer.box.com/guides/events), use `box-sdk-development`. Use `box-cli` for command-line work and `box-integration-best-practices` to review integrations.

### Migrate from the legal workflow skills

Replace `box-legal-workflows-intake` with `legal-intake`, `box-legal-workflows-contract` with `contract-review` (and `deadline-tracker` for renewals and expirations), and `box-legal-workflows-ma` with `deal-room`. The shared `box-legal-workflows` skill is no longer needed.

Browse the [Box skills listing](https://skills.sh/box/skills) for installation options.

### Install a platform plugin

This repository also includes plugin configuration for supported platforms. Use the platform notes below, and follow the [Box MCP supported-platform guides](https://docs.box.com/en/box-mcp/supported-ai-platforms) to connect and authorize Box access. Some repository notes describe plugin metadata rather than a complete installation flow.

| Platform | Repository notes |
|---|---|
| Codex | [Codex notes](.codex-plugin/README.md) |
| Cursor | [Cursor installation and setup](.cursor-plugin/README.md) |
| Claude Code | [Claude Code plugin metadata](.claude-plugin/README.md) |
| Gemini | [Gemini plugin metadata](.gemini-plugin/README.md) |
| Kiro | [Install as a Kiro Power](#kiro-power) |

For Box connection instructions for other clients, including Claude Cowork, see the supported-platform guides above.

The root `plugin.json` and `mcp.json` follow the [Agent Plugins specification](https://agent-plugins.org/specification). The MCP configuration declares `https://mcp.box.com`; your client manages authentication. Store credentials in your client's settings, outside this repository.

### Kiro Power

In Kiro, open the Powers panel and install the Box Power. If it is not shown in the catalog, select **Add Custom Power** → **Import power from GitHub** and enter `https://github.com/box/skills`.

Kiro is not listed in the [Box MCP supported-platform guides](https://docs.box.com/en/box-mcp/supported-ai-platforms). For a custom connection, follow the [Box MCP setup guide](https://developer.box.com/guides/box-mcp/setup) and your Kiro client's MCP configuration instructions. Confirm that the client supports the required authentication flow. Installing the Power and authorizing a Box connection are separate steps.

## Prerequisites

Requirements depend on the task:

| Task | Requirements |
|---|---|
| Install skills with `npx` | Node.js/npm and an agent that supports Agent Skills. |
| Work with Box through MCP | An authorized Box MCP connection. Available tools depend on admin settings, scopes, permissions, and product entitlements. |
| Run Box CLI operations | The [Box CLI](https://developer.box.com/guides/cli/) installed and authenticated for the intended Box user. |
| Develop SDK application code | The appropriate official Box SDK and runtime. Live API calls also need configured Box authentication. |
| Run general and industry skills | An authorized Box MCP connection and, for industry skills, the team's relevant checklist, template, playbook, or criteria. Engagement letter generation also needs a registered Doc Gen template. When Box AI is off, skills ask before reading file text directly; they hand changes back when write tools are off. |
| Use direct REST as an approved fallback | A valid Box access token with the required access. |

## Usage

Your agent uses installed skills when their descriptions match the task. You can name a skill explicitly when you want a particular workflow. Try these prompts, replacing folder references and firm materials with your own:

| Skill | Example prompt |
|---|---|
| `configure` | “Get started with Box.” |
| `ask-box` | “What does the Acme MSA say about termination?” |
| `catch-me-up` | “What's changed in the Q4 planning hub since Monday?” |
| `compare-documents` | “What changed between v2 and v3 of the MSA?” |
| `folder-to-table` | “Pull vendor, term, value, and renewal date from every contract in this folder.” |
| `share-safely` | “Who has access to the Q3 board pack?” |
| `tidy-folder` | “File these uploads into the right project folders.” |
| `deadline-tracker` | “What renews in the next 90 days?” |
| `completeness-check` | “Is the Northwind KYC file complete?” |
| `policy-gap-check` | “Check our SOPs against the revised Annex 11.” |
| `proposal-evaluation` | “Score these five RFP responses.” |
| `records-request` | “Collect everything on the Elm Street project from January to June 2025.” |
| `contract-review` | “Compare this NDA with our approved template and produce a cited variance report for attorney review.” |
| `legal-intake` | “Check this intake folder against our required-document checklist and summarize missing items for attorney review.” |
| `deal-room` | “Set up an M&A data room using our folder template and access matrix.” |
| `fs-credit-memo` | “Draft the annual review memo for the borrower in this folder.” |
| `fs-client-review-prep` | “Prepare me for my client review on Thursday.” |
| `fs-underwriting-submission-review` | “Review the Contoso submission. Are the loss runs current?” |
| `fs-claim-snapshot` | “Bring me up to speed on claim 2026-04417.” |
| `lifesci-cra-monitoring` | “Prep me for my visit to Site 100.” |
| `lifesci-startup-edl-review` | “Is site 007 ready for initiation?” |
| `lifesci-site-feasibility` | “Score these feasibility questionnaires against the protocol.” |
| `lifesci-gxp-qc-review` | “QC review this protocol against its source documents.” |
| `box-cli` | “Use the