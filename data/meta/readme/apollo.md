# Apollo.io MCP Server

> The official Apollo.io Model Context Protocol server for prospecting, lead enrichment, sales intelligence, and outreach workflows.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![MCP Registry](https://img.shields.io/badge/MCP%20Registry-io.github.apolloio%2Fapollo--mcp-6E56CF.svg)](https://registry.modelcontextprotocol.io/)
[![Version](https://img.shields.io/badge/version-0.1.2-informational.svg)](server.json)

**Provider:** Official, first-party server built and maintained by [Apollo.io](https://www.apollo.io/).

Bring Apollo.io prospecting, enrichment, and outreach directly into your favorite MCP-compatible AI application — GitHub Copilot, Visual Studio Code, Cursor, Claude Code, Claude Desktop, Claude Cowork, Gemini CLI, Antigravity CLI, and Codex CLI.

- **Apollo.io:** <https://www.apollo.io/>
- **Model Context Protocol:** <https://modelcontextprotocol.io/>
- **License:** [MIT](LICENSE)

---

## Table of Contents

- [Overview](#overview)
- [Key Capabilities](#key-capabilities)
- [Prerequisites](#prerequisites)
- [Install in Visual Studio Code and GitHub Copilot](#install-in-visual-studio-code-and-github-copilot)
- [Install in Cursor](#install-in-cursor)
- [Install in Claude Code](#install-in-claude-code)
- [Install in Claude Desktop or Claude Cowork](#install-in-claude-desktop-or-claude-cowork)
- [Install in Gemini CLI](#install-in-gemini-cli)
- [Install in Antigravity CLI](#install-in-antigravity-cli)
- [Install in Codex CLI](#install-in-codex-cli)
- [Generic MCP Client Configuration](#generic-mcp-client-configuration)
- [Authentication and Authorization](#authentication-and-authorization)
- [Usage Examples](#usage-examples)
- [Available Tools and Capabilities](#available-tools-and-capabilities)
- [Model Recommendations](#model-recommendations)
- [Safety and Responsible Usage](#safety-and-responsible-usage)
- [Privacy and Data Handling](#privacy-and-data-handling)
- [Troubleshooting](#troubleshooting)
- [Official MCP Registry](#official-mcp-registry)
- [Development and Contribution](#development-and-contribution)
- [Versioning and Releases](#versioning-and-releases)
- [Security](#security)
- [Support](#support)
- [Credits](#credits)
- [License](#license)

---

## Overview

The Apollo.io MCP server exposes Apollo.io's go-to-market data and workflows through the [Model Context Protocol](https://modelcontextprotocol.io/), so MCP-compatible AI applications can prospect for people and companies, enrich contacts, query sales analytics, and load leads into outreach sequences using natural language.

- **Hosted and maintained by Apollo.io.** The server runs remotely — there is nothing to build, host, or run locally.
- **Transport:** Streamable HTTP.
- **Endpoint:**

  ```text
  https://mcp.apollo.io/mcp
  ```

- **Authentication:** Handled through Apollo.io OAuth. You sign in with your Apollo.io account and authorize access from your MCP client; the server then acts with your Apollo.io permissions. See [Authentication and Authorization](#authentication-and-authorization).

This repository also ships an optional Apollo plugin for Claude Code and Cowork that bundles ready-made workflow skills (`/apollo:*` commands) on top of the same MCP server.

---

## Key Capabilities

The following capabilities are confirmed by the server tools and skills in this repository:

- **People prospecting** — search Apollo's people database by title, seniority, location, and company attributes.
- **Company prospecting** — search organizations by industry, size, location, and keywords.
- **Contact and account enrichment** — match and enrich people and organizations, individually or in bulk.
- **Outreach sequence workflows** — find sequences, and add or remove/stop contacts in a sequence.
- **Sales analytics** — query email, call, meeting, task, opportunity, sequence, and conversation-intelligence metrics and return formatted breakdowns.
- **Contact management** — create Apollo contacts as part of enrichment and sequence-loading workflows.

> The remote server may expose additional tools beyond those exercised by the bundled skills. The list above reflects what is confirmed in this repository. See [Available Tools and Capabilities](#available-tools-and-capabilities).

---

## Prerequisites

- **An Apollo.io account.** Sign in at <https://www.apollo.io/>.
- **Apollo.io permissions and credits.** Actions run with your account's permissions, and some actions consume Apollo credits (for example, enrichment). See [Safety and Responsible Usage](#safety-and-responsible-usage). For plan, credit, and permission details, see the [Apollo documentation](https://docs.apollo.io).

- **An MCP-compatible client** that supports the Streamable HTTP transport, such as:
  - GitHub Copilot in Visual Studio Code
  - Cursor
  - Claude Code
  - Claude Desktop / Claude Cowork
  - Gemini CLI
  - Antigravity CLI
  - Codex CLI
  - Other MCP clients (see [Generic MCP Client Configuration](#generic-mcp-client-configuration))
- **No local runtime required.** The server is remote and hosted by Apollo.io — you do **not** need Node.js, Docker, or a local installation to use it. (The optional Claude Code / Cowork plugin installs workflow skills locally through your client's plugin system, but the MCP server itself remains remote.)

---

## Install in Visual Studio Code and GitHub Copilot

The Apollo.io MCP server is listed in the [GitHub MCP Registry](https://github.com/mcp/apolloio/apollo-mcp). Install it from there, or add it manually with one of the options below.

### Option A — workspace configuration file

Create a `.vscode/mcp.json` file in your workspace:

```json
{
  "servers": {
    "apollo": {
      "type": "http",
      "url": "https://mcp.apollo.io/mcp"
    }
  }
}
```

### Option B — command palette

1. Open the Command Palette (`Cmd/Ctrl + Shift + P`).
2. Run **MCP: Add Server**.
3. Choose the HTTP (Streamable HTTP) server type when prompted.
4. Enter the URL `https://mcp.apollo.io/mcp` and name the server `apollo`.

### Expected authentication and first run

1. Add the MCP server using either option above.
2. Start or enable the `apollo` server.
3. Complete Apollo.io authentication in the browser window that opens.
4. Approve the requested access for your Apollo.io workspace.
5. Open Copilot Chat in **Agent** mode.
6. Confirm that the Apollo tools are listed and available to the agent.

> For the current terminology and behavior, see the VS Code documentation on MCP servers: <https://code.visualstudio.com/docs/copilot/chat/mcp-servers>.

---

## Install in Cursor

Cursor runs agents in two places, and each one has its own Apollo setup and sign-in:

- **Local agents** run on your machine. Options A and B set up Apollo for local agents only.
- **Cloud agents** run on Cursor's servers. This includes cloud agents you start from the Cursor app. They do not read `~/.cursor/mcp.json`, so they don't see a server added with Option A or B. To use Apollo in cloud agents, install the marketplace plugin (Option C).

### Option A — configuration file

Add the remote Streamable HTTP endpoint to your Cursor MCP configuration (for example, `~/.cursor/mcp.json`, or the project-level `.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "apollo": {
      "type": "http",
      "url": "https://mcp.apollo.io/mcp"
    }
  }
}
```

Then:

1. Open Cursor settings and confirm the `apollo` server is listed under MCP.
2. Authenticate with your Apollo.io account when prompted.
3. Approve the requested access, then use Apollo tools from the agent.

### Option B — one-click install link

Open this link in a browser on a machine with Cursor installed. It opens Cursor and adds the `apollo` server to your Cursor MCP configuration:

**[Install Apollo MCP in Cursor](https://cursor.com/en/install-mcp?name=apollo&config=eyJ1cmwiOiJodHRwczovL21jcC5hcG9sbG8uaW8vbWNwIn0=)**

The link carries only the server URL (`https://mcp.apollo.io/mcp`, base64-encoded). Authenticate with Apollo.io when prompted.

### Option C — Cursor marketplace plugin

Apollo is listed in the Cursor marketplace: <https://cursor.com/marketplace/apollo-io>. The plugin manifest (`.cursor-plugin/plugin.json`) points at the same remote endpoint (`.mcp.json`) and ships the workflow skills from `skills/`: `prospect`, `enrich-lead`, `sequence-load`, `analytics` and `gtm-strategist`. In Cursor, the first four appear in the **Agent Decides** section, so the agent can use them on its own, and you can also run them with `/prospect`, `/enrich-lead`, and so on. `gtm-strategist` runs only when you type `/gtm-strategist`.

---

## Install in Claude Code

You can connect the server in either of two ways.

### Option A — add the remote MCP server directly

```bash
claude mcp add --transport http apollo https://mcp.apollo.io/mcp
```

Then run `/mcp` inside Claude Code, select **apollo**, and authenticate.

### Option B — install the Apollo plugin (adds `/apollo:*` workflow skills)

1. Add this plugin's marketplace:

   ```text
   /plugin marketplace add apolloio/apollo-mcp-plugin
   ```

2. Install the plugin:

   ```text
   /plugin install apollo@apollo-plugin-marketplace
   ```

3. Restart Claude Code so the MCP server starts correctly.

The plugin automatically configures the Apollo MCP server — no manual config files. After installing, authenticate with `/mcp` and run `/apollo:*` commands (see [Available Tools and Capabilities](#available-tools-and-capabilities)).

---

## Install in Claude Desktop or Claude Cowork

Claude Desktop and Claude Cowork are separate from Claude Code (the CLI). Use the steps below for the desktop-based clients.

### Cowork (one-click)

Click to install in a single step:

**[Install in Cowork](https://claude.ai/desktop/customize/plugins/new?marketplace=apolloio/apollo-mcp-plugin&plugin=apollo)**

Then restart Cowork so the MCP server starts correctly.

### Claude Desktop

Add the Apollo connector from your Claude settings, then authenticate:

1. Open **Settings** and connect the Apollo.io connector (Apollo appears as a remote MCP server).
2. Complete Apollo.io authentication in your browser.
3. Approve the requested access.
4. Confirm Apollo tools are available in a new chat.

> Exact menu labels and navigation vary by Claude Desktop version. See Anthropic's documentation for the current steps to add a remote MCP connector.

---

## Install in Gemini CLI

Install this repository as a Gemini CLI extension:

```bash
gemini extensions install https://github.com/apolloio/apollo-mcp-plugin
```

Then:

1. Start Gemini CLI and run `/mcp auth apollo`.
2. Complete Apollo.io authentication in the browser window that opens, and approve the requested access.
3. Run `/mcp` to confirm the `apollo` server is connected and its tools are listed.

The extension is defined by `gemini-extension.json` and connects to the remote endpoint `https://mcp.apollo.io/mcp`, so no local package needs to run.

---

## Install in Antigravity CLI

Install this repository as an Antigravity plugin:

```bash
agy plugin install https://github.com/apolloio/apollo-mcp-plugin
```

Then:

1. Start Antigravity CLI and run `/plugin`.
2. Expand **apollo** under **Installed** and choose **Sign in**.
3. Complete Apollo.io authentication in the browser window that opens, and approve the requested access.

The plugin is defined by `.antigravity-plugin/plugin.json` and `mcp_config.json`, which point at the same remote endpoint.

---

## Install in Codex CLI

Codex CLI connects to remote MCP servers over Streamable HTTP and signs in with OAuth. Add the Apollo server to `~/.codex/config.toml` (or to `.codex/config.toml` inside a trusted project):

```toml
[mcp_servers.apollo]
url = "https://mcp.apollo.io/mcp"
```

Then sign in with your Apollo.io account:

```bash
codex mcp login apollo
```

A browser window opens for Apollo.io authentication. Approve the requested access, return to Codex, and the Apollo tools are available in the next turn. To confirm the server