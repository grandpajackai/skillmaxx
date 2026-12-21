# agents

AI agent tooling for data engineering workflows. Includes an [MCP server](./astro-airflow-mcp/) for Airflow, setup for the hosted [Astro MCP](#astro-mcp), a [CLI tool (`af`)](./astro-airflow-mcp/README.md#airflow-cli-tool) for interacting with Airflow from your terminal, and [skills](#skills) that extend AI coding agents with specialized capabilities for working with Airflow and data warehouses. Works with [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Cursor](https://cursor.com), and other agentic coding tools.

Built by [Astronomer](https://www.astronomer.io/). [Apache 2.0 licensed](https://github.com/astronomer/agents/blob/main/LICENSE) and compatible with open-source Apache Airflow.

## Table of Contents

<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->

- [Installation](#installation)
  - [Quick Start](#quick-start)
  - [Compatibility](#compatibility)
  - [Claude Code](#claude-code)
  - [Cursor](#cursor)
  - [Other MCP Clients](#other-mcp-clients)
  - [Astro MCP](#astro-mcp)
- [Features](#features)
  - [MCP Servers](#mcp-servers)
  - [Skills](#skills)
- [Why Astro?](#why-astro)
  - [User Journeys](#user-journeys)
  - [Airflow CLI (`af`)](#airflow-cli-af)
- [Configuration](#configuration)
  - [Warehouse Connections](#warehouse-connections)
  - [Airflow](#airflow)
- [Usage](#usage)
  - [Getting Started](#getting-started)
- [Development](#development)
  - [Local Development Setup](#local-development-setup)
  - [Adding Skills](#adding-skills)
- [Troubleshooting](#troubleshooting)
  - [Common Issues](#common-issues)
- [Contributing](#contributing)
- [Roadmap](#roadmap)
- [License](#license)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

## Installation

### Quick Start

```bash
npx skills add astronomer/agents --skill '*'
```

This installs all Astronomer skills into your project via [skills.sh](https://skills.sh). You'll be prompted to select which agents to install to. To also select skills individually, omit the `--skill` flag.

> [!IMPORTANT]
> **Claude Code users:** We recommend using the plugin instead (see [Claude Code](#claude-code) section below) for better integration with hooks and the bundled Astro MCP.

### Compatibility

**Skills:** Works with [25+ AI coding agents](https://github.com/vercel-labs/add-skill?tab=readme-ov-file#available-agents) including Claude Code, Cursor, VS Code (GitHub Copilot), Windsurf, Cline, and more.

**MCP Server:** Works with any [MCP-compatible client](https://modelcontextprotocol.io/clients) including Claude Desktop, VS Code, and others.

> [!NOTE]
> **Open-source Airflow users:** The MCP server works with any Airflow 2.x/3.x REST API. Set `AIRFLOW_API_URL` to your self-hosted instance. Skills are tool-agnostic and work with any Airflow deployment.

### Claude Code

```bash
# Add the marketplace and install the plugin
claude plugin marketplace add astronomer/agents
claude plugin install astronomer-data@astronomer

# Upgrading from the old plugin name? Uninstall first:
# claude plugin uninstall data@astronomer && claude plugin marketplace update && claude plugin install astronomer-data@astronomer
```

The plugin bundles the hosted [Astro MCP](#astro-mcp). Claude Code lists it in `/mcp` as `plugin:astronomer-data:astro`, needing authentication, and it adds no tools until you sign in there. If you don't use Astro, leave it signed out or turn it off in `/mcp`; the skills use the `af` CLI for Airflow either way. Data warehouse queries are handled by the `analyzing-data` skill using a background Jupyter kernel.

The Airflow MCP is optional. To add it (any Airflow 2.x/3.x REST API, runs locally via uvx):

```bash
claude mcp add airflow -- uvx astro-airflow-mcp --transport stdio
```

### Cursor

Cursor supports both MCP servers and skills.

**MCP Servers** (optional) - Click to install:

<a href="https://cursor.com/en-US/install-mcp?name=airflow&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyJhc3Ryby1haXJmbG93LW1jcCIsIi0tdHJhbnNwb3J0Iiwic3RkaW8iXX0"><img src="https://cursor.com/deeplink/mcp-install-dark.svg" alt="Add Airflow MCP to Cursor" height="32"></a>

For Airflow on Astro, see [Astro MCP](#astro-mcp).

**Skills** - Install to your project:

```bash
npx skills add astronomer/agents --skill '*' -a cursor
```

This installs skills to `.cursor/skills/` in your project.

<details>
<summary>Manual MCP configuration</summary>

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "airflow": {
      "command": "uvx",
      "args": ["astro-airflow-mcp", "--transport", "stdio"]
    }
  }
}
```

</details>

<details>
<summary>Enable hooks (session management)</summary>

Create `.cursor/hooks.json` in your project:

```json
{
  "version": 1,
  "hooks": {
    "stop": [
      {
        "command": "uv run $CURSOR_PROJECT_DIR/.cursor/skills/analyzing-data/scripts/cli.py stop",
        "timeout": 10
      }
    ]
  }
}
```

**What these hooks do:**
- `stop`: Cleans up kernel when session ends

</details>

### Other MCP Clients

For any MCP-compatible client (Claude Desktop, VS Code, etc.):

```bash
# Airflow MCP
uvx astro-airflow-mcp --transport stdio

# With remote Airflow
AIRFLOW_API_URL=https://your-airflow.example.com \
AIRFLOW_USERNAME=admin \
AIRFLOW_PASSWORD=admin \
uvx astro-airflow-mcp --transport stdio
```

### Astro MCP

The Astro MCP is a hosted MCP server for [Astro](https://www.astronomer.io/product/). It reads your Astro organization: workspaces, deployments, clusters, deploy history and deployment logs. It also works with each deployment's Airflow: it reads DAGs, runs, task logs and the rest of the Airflow REST API, and can trigger, clear and delete runs and pause DAGs, with your Astro role's permissions. It can start an AI root-cause investigation of a failed run. It can't change Astro itself, such as deployment settings or environment variables, and it can't read or change Airflow connections, variables or config.

**When to use which:** use the Astro MCP when your Airflow runs on Astro. You sign in once and can reach every deployment you have access to, without creating per-deployment API tokens. Use the [Airflow MCP](#other-mcp-clients) or `af` for local or self-hosted Airflow. The skills use the Astro MCP when it's connected and fall back to `af` and the `astro` CLI when it isn't.

> [!NOTE]
> The Astro MCP is a Labs endpoint: `https://api.astronomer.io/labs/v1/astro/mcp`. If you belong to more than one Astro organization, add `?organizationId=<your-org-id>` to the URL.

**Claude Code:** the [`astronomer-data` plugin](#claude-code) already includes it. Run `/mcp`, select `plugin:astronomer-data:astro` and sign in to Astro.

Without the plugin, add it yourself and then sign in the same way. Do the same if you need an `organizationId` URL, and turn off the plugin's copy in `/mcp` so only one Astro MCP is connected:

```bash
claude mcp add --transport http astro https://api.astronomer.io/labs/v1/astro/mcp
```

**Cursor** - Click to install:

<a href="https://cursor.com/en-US/install-mcp?name=astro&config=eyJ1cmwiOiJodHRwczovL2FwaS5hc3Ryb25vbWVyLmlvL2xhYnMvdjEvYXN0cm8vbWNwIn0"><img src="https://cursor.com/deeplink/mcp-install-dark.svg" alt="Add Astro MCP to Cursor" height="32"></a>

<details>
<summary>Manual MCP configuration</summary>

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "astro": {
      "url": "https://api.astronomer.io/labs/v1/astro/mcp"
    }
  }
}
```

</details>

**Other MCP clients:** any client that supports remote (streamable HTTP) MCP servers with OAuth can connect to `https://api.astronomer.io/labs/v1/astro/mcp`. You'll be asked to sign in to Astro on first use.

## Features

The `astronomer-data` plugin packages skills, hooks and the hosted Astro MCP into a single installable package. The Airflow MCP is installed separately (see [Installation](#installation)).

### MCP Servers

| Server | Description |
|--------|-------------|
| **[Airflow](https://github.com/astronomer/agents/tree/main/astro-airflow-mcp)** (optional install) | Full Airflow REST API integration via [astro-airflow-mcp](https://github.com/astronomer/agents/tree/main/astro-airflow-mcp): DAG management, triggering, task logs, system health |
| **[Astro](#astro-mcp)** (bundled with the Claude Code plugin) | Hosted access to Astro: workspaces, deployments, deploys, deployment logs, and each deployment's Airflow (DAGs, runs, task logs, REST API reads and writes), plus AI root-cause investigations of failed runs |

### Skills

#### Data Discovery & Analysis

| Skill | Description |
|-------|-------------|
| [warehouse-init](./skills/warehouse-init/) | Initialize schema discovery - generates `.astro/warehouse.md` for instant lookups |
| [analyzing-data](./skills/analyzing-data/) | SQL-based analysis to answer business questions (uses background Jupyter kernel) |
| [checking-freshness](./skills/checking-freshness/) | Check how current your data is |
| [profiling-tables](./skills/profiling-tables/) | Comprehensive table profiling and quality assessment |

#### Data Lineage

| Skill | Description |
|-------|-------------|
| [tracing-downstream-lineage](./skills/tracing-downstream-lineage/) | Analyze what breaks if you change something |
| [tracing-upstream-lineage](./skills/tracing-upstream-lineage/) | Trace where data comes from |
| [annotating-task-lineage](./skills/annotating-task-lineage/) | Add manual lineage to tasks using inlets/outlets |
| [creating-openlineage-extractors](./skills/creating-openlineage-extractors/) | Build custom OpenLineage extractors for operators |

#### DAG Development

| Skill | Description |
|-------|-------------|
| [airflow](./skills/airflow/) | Main entrypoint - routes to specialized Airflow skills |
| [setting-up-astro-project](./skills/setting-up-astro-project/) (Astro) | Initialize and configure new Astro/Airflow projects |
| [managing-astro-local-env](./skills/managing-astro-local-env/) (Astro) | Manage local Airflow environment (start, stop, logs, troubleshoot) |
| [authoring-dags](./skills/authoring-dags/) | Create and validate Airflow DAGs with best practices |
| [blueprint](./skills/blueprint/) | Compose DAGs from YAML using reusable templates with Pydantic validation ([airflow-blueprint](https://github.com/astronomer/blueprint)) |
| [testing-dags](./skills/testing-dags/) | Test and debug Airflow DAGs locally |
| [debugging-dags](./skills/debugging-dags/) | Deep failure diagnosis and root cause analysis |
| [deploying-airflow](./skills/deploying-airflow/) | Deploy Airflow DAGs and projects (Astro, Docker Compose, Kubernetes) |
| [airflow-hitl](./skills/airflow-hitl/) | Human-in-the-loop workflows: approval gates, form input, branching (Airflow 3.1+) |

#### dbt Integration

| Skill | Description |
|-------|-------------|
| [cosmos-dbt-core](./skills/cosmos-dbt-core/) | Run dbt Core projects as Airflow DAGs using [Astronomer Cosmos](https://github.com/astronomer/astronomer-cosmos) |
| [cosmos-dbt-fusion](./skills/cosmos-dbt-fusion/) | Run dbt Fusion projects with Cosmos (Snowflake/Databricks only) |

#### Migration

| Skill | Description |
|-------|-------------|
| [migrating-airflow-2-to-3](./skills/migrating-airflow-2-to-3/) | Migrate DAGs from Airflow 2.x to 3.x |

## Why Astro?

Astro is Astronomer's managed Airflow platform. It's optional, but a good fit if you want managed deployments, built-in alerting, and centralized observability across environments. If you run open-source Airflow, everything in this repo still applies—you'll just configure your own Airflow URL and infrastructure.

### User Journeys

#### Data Analysis Flow

```mermaid
flowchart LR
    init["/astronomer-data:warehouse-init"] --> analyzing["/astronomer-data:analyzing-data"]
    analyzing --> profiling["/astronomer-data:profiling-tables"]
    analyzing --> freshness["/astronomer-data:checking-freshness"]
```

1. **Initialize** (`/astronomer-data:warehouse-init`) 