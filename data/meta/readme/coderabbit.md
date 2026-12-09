# CodeRabbit Skills and Plugins

[![Standalone release](https://img.shields.io/badge/standalone-1.2.2-blue)](https://github.com/coderabbitai/skills/releases/tag/v1.2.2)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agents](https://img.shields.io/badge/works_with-35%2B_agents-brightgreen)](#supported-agents)

The canonical home for CodeRabbit's agent-native skills and plugin packaging.
Use it to install AI-powered code review into 35+ coding agents, Gemini CLI,
Antigravity CLI, Claude Code, Cursor, and other supported agent environments.

CodeRabbit detects bugs, security issues, and quality risks before you merge.

## Quickstart

**Antigravity 1.4.3 candidate:** [install the local source candidate](#antigravity-cli-plugin),
then ask **“Set up CodeRabbit”** to connect remote tools and
check local review readiness with the native `coderabbit-config` skill.
Authenticate the hosted connection through Antigravity's CodeRabbit account
settings, then ask **“Check my CodeRabbit connection and selected organization.”**
See the [Antigravity setup guide](.antigravity-plugin/README.md).

**Claude source package (1.4.1):** run `/coderabbit-config` for the same two
readiness checks. See the [Claude MCP setup guide](docs/mcp.md). For a published
marketplace copy, follow its [integration guide](https://docs.coderabbit.ai/cli/claude-code-integration).

Both packages connect remote tools through MCP and use the standalone
CodeRabbit CLI for local reviews. **MCP and CLI sign-ins are separate.** Reuse
an existing CLI installation and login, then ask **“Review my uncommitted
changes. Review only; do not edit.”** Antigravity, Claude and Codex show local
findings in chat. On a local host with a compatible CLI, ask **“Set up inline
CodeRabbit review cards.”** Setup can register the CLI as a local stdio server.
In a session that confirms Apps for this connection, the agent passes only the
finished review's card ID to the local presenter. There is no automatic review hook;
local reviews do not reserve MCP reviews or pass review handoffs through shell
commands. A hosted connector alone cannot collect local files.

The Antigravity connection is in `mcp_config.json`; Claude's is in its own
manifest. Other host packages retain their documented workflows. See
[distribution status](DISTRIBUTION_CHANNELS.md) for publication: source
availability and matching version numbers do not establish marketplace parity.

**EU accounts:** change the CodeRabbit MCP server URL from `https://mcp.coderabbit.ai/` to `https://mcp.eu.coderabbit.ai/` in your host's MCP settings. For a source-installed package, edit `mcpServers.coderabbit.url` in `.claude-plugin/plugin.json` (Claude) or `mcpServers.coderabbit.serverUrl` in `mcp_config.json` (Antigravity). Reconnect through the host's browser sign-in; US connections do not transfer to EU. Local CLI login remains separate: `coderabbit auth login --region eu`.

**Released CLI integration:** install the CodeRabbit CLI via the [CLI docs](https://docs.coderabbit.ai/cli),
then tell your agent: **“Review my code.”** If sign-in is needed, the agent
hands off the CLI's browser login to you.

## Installation

The standalone integration paths below remain available. Native MCP package
availability follows each host's release and marketplace process.

### 1. Install the CodeRabbit CLI

Use the [CLI docs](https://docs.coderabbit.ai/cli) for the primary install path.
They cover Homebrew, the install script, and CLI usage.

### 2. Install the agent integration

Choose the path that matches your coding agent.

#### Skills installer

For agents that support portable `SKILL.md` files, use the
[skills docs](https://docs.coderabbit.ai/cli/skills).

```bash
npx skills add coderabbitai/skills
```

Installation options for the skills installer:

| Flag           | Purpose                                          |
| -------------- | ------------------------------------------------ |
| `-g, --global` | Install to user directory instead of project     |
| `-a, --agent`  | Target specific agents (for example `claude-code`) |
| `-s, --skill`  | Install particular skills by name                |
| `--all`        | Install all skills to all agents without prompts |

#### OpenCode V2 skills and MCP

The [OpenCode source candidate](docs/opencode.md) loads the four shared skills
directly from this repository's HTTP catalog and connects the hosted MCP through
OpenCode's native OAuth. Choose the US or EU configuration in that guide.
The `main` catalog URL becomes available after the source change is merged;
this is not an OpenCode marketplace listing.

#### Kiro hosted MCP

Add CodeRabbit's hosted connection to Kiro, then complete its browser sign-in:

[![Add CodeRabbit to Kiro (US)](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=CodeRabbit&config=%7B%22url%22%3A%22https%3A%2F%2Fmcp.coderabbit.ai%2F%22%2C%22oauthScopes%22%3A%5B%22connection%22%2C%22account%3Aread%22%2C%22usage%3Aread%22%2C%22pull_requests%3Aread%22%2C%22review%22%2C%22repositories%3Aread%22%2C%22security%3Aread%22%2C%22security%3Awrite%22%2C%22automations%3Awrite%22%2C%22knowledge%3Awrite%22%5D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D) · [![Add CodeRabbit to Kiro (EU)](https://kiro.dev/images/add-to-kiro.svg)](https://kiro.dev/launch/mcp/add?name=CodeRabbit%20EU&config=%7B%22url%22%3A%22https%3A%2F%2Fmcp.eu.coderabbit.ai%2F%22%2C%22oauthScopes%22%3A%5B%22connection%22%2C%22account%3Aread%22%2C%22usage%3Aread%22%2C%22pull_requests%3Aread%22%2C%22review%22%2C%22repositories%3Aread%22%2C%22security%3Aread%22%2C%22security%3Awrite%22%2C%22automations%3Awrite%22%2C%22knowledge%3Awrite%22%5D%2C%22disabled%22%3Afalse%2C%22autoApprove%22%3A%5B%5D%7D)

These links request the same OAuth scopes as the canonical Claude plugin,
including the required `connection` scope. Choose the US or EU endpoint for
your organization and review the requested permissions before connecting.
The scopes permit actions that may consume usage; no tools are auto-approved.
This setup targets Kiro IDE and CLI; Web, Mobile, Crew and MCP Apps rendering
are not qualified by this configuration.

The hosted connection uses your connected repository data. Install the shared
skills using the skills installer above; local CLI reviews require separate CLI
installation and authentication. See the [MCP guide](docs/mcp.md),
[Privacy Policy](https://www.coderabbit.ai/privacy-policy), and
[support](mailto:support@coderabbit.ai).

#### Claude Plugin

In Claude Code, install the plugin from the official marketplace:

```text
/plugin marketplace update
/plugin install coderabbit@claude-plugins-official
```

CodeRabbit is also listed in the Claude directory. Add it from
**Customize > Plugins > Discover** in
claude.ai or the Claude desktop app, and it will sync to Claude Code sessions
where you're signed in with the same claude.ai account. If you install from
both places, Claude Code loads the marketplace copy.

For the MCP candidate from this source, use `/coderabbit-config` and the
[MCP setup guide](docs/mcp.md). Published marketplace copies may still use the
[Claude Code integration guide](https://docs.coderabbit.ai/cli/claude-code-integration).

#### Qoder Plugin

The [Qoder source package](docs/qoder.md) uses `.qoder-plugin/plugin.json`
alongside the other host manifests. It loads the same four skills and agents
and declares the hosted CodeRabbit MCP connection. Install a local checkout
with Qoder CLI, or import a ZIP in Qoder Desktop using that guide.

This source candidate does not publish or update the existing Qoder marketplace
listing. Marketplace updates must use that listing's authorized publisher flow.

#### Cursor Plugin

This repository now includes Cursor marketplace metadata in
[`/.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json).

After publication, Cursor marketplace installs use:

```text
/add-plugin coderabbit
```

For the current recommended setup, see the
[Cursor integration guide](https://docs.coderabbit.ai/cli/cursor-integration).

#### Gemini CLI Extension

Gemini CLI users can install the native extension from the published
[standalone `v1.2.2` tag](https://github.com/coderabbitai/skills/releases/tag/v1.2.2):

```bash
gemini extensions install https://github.com/coderabbitai/skills --ref v1.2.2
gemini extensions list
```

For this published tag, use `/skills list`, then ask “Use code-review to review
my changes.” It retains the earlier names and command wrappers.

To test this source candidate, install from a local checkout of this branch:

```bash
gemini extensions uninstall coderabbit
gemini extensions install /absolute/path/to/skills
```

The repository-root [`gemini-extension.json`](gemini-extension.json) packages
the four portable skills and four matching delegates in the source candidate.
Gemini discovers the extension's `skills/` and `agents/` directories natively;
there are no packaged command wrappers. Use `/skills list` to inspect the skills,
then ask for a task or name a skill, for example “Use coderabbit-review to review
my changes.” See [Gemini skill activation](https://geminicli.com/docs/cli/skills/).
This native extension is separate from the generic skills-installer path above.

#### Antigravity CLI Plugin

Install the published plugin from **Customizations > Marketplace > CodeRabbit**
in Antigravity, or use `agy plugin install coderabbit` in the CLI.
To test the source candidate directly from this repository:

```bash
agy plugin install /absolute/path/to/skills
agy plugin list
```

The source candidate includes hosted MCP with native OAuth discovery through
[`mcp_config.json`](mcp_config.json), four shared skills and four matching agents.
Ask “Set up CodeRabbit” to use `coderabbit-config` and
check connection and review readiness. Local reviews
still require the separately installed and authenticated CodeRabbit CLI.
See the [Antigravity setup guide](.antigravity-plugin/README.md).
Google's weekly crawler publishes versioned updates from `main`; source
readiness does not establish the version currently served by the Marketplace.

#### Codex App

Codex users can install the official CodeRabbit plugin by following the
[Codex app integration guide](https://docs.coderabbit.ai/cli/codex-integration#codex-app).

Native Codex metadata in [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json)
loads the shared skills. To use Deep Scan findings in the source plugin,
[connect CodeRabbit MCP in Codex](docs/mcp.md#coderabbit-secure).
Marketplace publication is a separate step.

For an at-a-glance inventory of active and repo-packaged distribution paths, see
[DISTRIBUTION_CHANNELS.md](DISTRIBUTION_CHANNELS.md).

## What Lives Here

| Path | Purpose |
| --- | --- |
| `skills/` | Portable CodeRabbit skills for agents that support `SKILL.md`. |
| `.claude-plugin/` | Native Claude manifest with its remote MCP connection; no review hook. |
| `agents/` | Four thin delegates using their matching canonical skills: Review, Autofix, Config and Secure. |
| `.cursor-plugin/` | Cursor marketplace metadata. |
| `.codex-plugin/` | Codex metadata referencing the shared skills. |
| `gemini-extension.json` | Gemini CLI extension manifest. |
| `plugin.json` | Antigravity CLI plugin manifest. |
| `mcp_config.json` | Antigravity's hosted MCP connection with native OAuth discovery. |
| `.antigravity-plugin/README.md` | Antigravity Marketplace overview and setup guidance. |
| `skills/coderabbit-config/` | Connection, local readiness, presenter setup, and repository configuration. |
| `assets/` | Shared marketplace and brand assets. |
| `DISTRIBUTION_CHANNELS.md` | Maintainer inventory of live, packaged, and in-development channels. |

## Usage

Once installed, just ask your agent:

```text
Review my code
Check for security issues
What's wrong with my changes?
Run a code review
Review my PR
Review the directory at ../my-service
```

For standalone installs, the agent will automatically:

1. Check i