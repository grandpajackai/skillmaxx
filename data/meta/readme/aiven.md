# Aiven AI Plugins

The Aiven plugin for AI coding agents: Claude Code, Cursor, ChatGPT, Codex and Antigravity. Deploy managed PostgreSQL, Kafka, OpenSearch, ClickHouse and other databases, streaming and apps from your agent. Free tier available, up and running in minutes.

## What's included

- **The Aiven MCP server** (`https://mcp.aiven.live/mcp`), which lets the agent create and manage services, query PostgreSQL, work with Kafka topics and deploy apps. See the [Aiven MCP docs](https://aiven.io/docs/tools/mcp-server.md).
- **Agent skills** in [`skills/`](skills/), which teach the agent how to use Aiven well:
  - `aiven-getting-started`: gets the agent to a working Aiven service, with or without an Aiven account.
  - `aiven-postgresql`: creates, connects, migrates and queries Aiven for PostgreSQL, and takes it to production.

## What the agent can do in your Aiven account

The Aiven MCP server acts with the permissions of the Aiven account you sign in with. Besides reading your projects, services, logs and metrics, its tools can:

- **Create and change services, which can cost money.** `aiven_service_create` and `aiven_service_update` create services and change their plan, cloud, configuration and power state. Paid plans are billed to the project's billing group.
- **Delete.** `aiven_kafka_topic_delete`, `aiven_kafka_connect_delete_connector`, `aiven_service_integration_delete` and `aiven_pg_bouncer_delete` delete those resources. `aiven_pg_write` runs SQL write statements, including `DELETE`.
- **Send data.** `aiven_kafka_topic_message_produce` sends messages to a Kafka topic. The service integration and Kafka Connect tools can send data to other services, including systems outside Aiven. `aiven_send_feedback` sends feedback text to Aiven together with your Aiven account email.
- **Publish.** `aiven_application_create` and `aiven_application_redeploy` build and deploy an application from a Git repository.
- **Change access.** `aiven_service_update` can change a service's network settings, such as its IP allowlist and public access. `aiven_vcs_integration_initialize` starts connecting a GitHub account to Aiven.

To give the agent read tools only, use `https://mcp.aiven.live/mcp?read_only=true` as the server URL. The full tool list is in the [Aiven MCP docs](https://aiven.io/docs/tools/mcp-server.md).

The `aiven-getting-started` skill can also create a temporary PostgreSQL project for someone who has no Aiven account. For that, the agent calls `https://api.aiven.io` over HTTPS and sends the email address of the person who will claim the project. It stores the connection details in a local `.env` file.

## Install

### Claude Code

1. Install the plugin from Anthropic's official marketplace, which Claude Code includes:
   ```
   /plugin install aiven@claude-plugins-official
   ```
   Or run `/plugin`, search for "aiven", and select it.
2. Run `/mcp`, select **aiven**, and sign in to Aiven in your browser.
3. Ask the agent to help you get started with Aiven.

The official listing updates after each release. To follow this repository directly instead, add it as a marketplace with `/plugin marketplace add aiven/aiven-ai-plugins` and install `aiven@aiven-ai-plugins`.

### Cursor

Until the plugin is listed in the Cursor Marketplace, copy it into Cursor's local plugins folder:

```bash
git clone https://github.com/aiven/aiven-ai-plugins
mkdir -p ~/.cursor/plugins/local
rsync -a --exclude .git --exclude tools aiven-ai-plugins/ ~/.cursor/plugins/local/aiven/
```

Cursor doesn't load a symlink to a folder elsewhere on disk, so copy the files. Run **Developer: Reload Window**, open **Customize**, select **Aiven** and sign in to the **aiven** MCP server. Then ask the agent to help you get started with Aiven.

### ChatGPT and Codex

ChatGPT and Codex share one plugin directory. Until the plugin is listed there, add it from GitHub with the Codex CLI:

```bash
codex plugin marketplace add aiven/aiven-ai-plugins
codex plugin add aiven@aiven
```

The marketplace also shows up as a source in the Plugins Directory in Codex and in Work mode in the ChatGPT desktop app. Sign in to Aiven when prompted, then ask the agent to help you get started with Aiven.

### Antigravity

Until the plugin is listed in the Antigravity Marketplace, install it from GitHub:

```bash
agy plugin install https://github.com/aiven/aiven-ai-plugins
```

Sign in to Aiven in the browser when prompted, then ask the agent to help you get started with Aiven.

### Other agents

Install the skills on their own with the [skills CLI](https://skills.sh), which supports most agents that read Agent Skills. Follow its install instructions and add the `aiven/aiven-ai-plugins` repository.

To add only the MCP server, follow the setup steps for your client in the [Aiven MCP docs](https://aiven.io/docs/tools/mcp-server.md).

## Update

- **Claude Code:** `/plugin marketplace update aiven-ai-plugins`, then update the plugin from `/plugin`.
- **Cursor:** pull the repository and run the same `rsync` command again, then reload the window.
- **Skills installed with the skills CLI:** use its update command, described at [skills.sh](https://skills.sh).
- **Other clients:** reinstall with the same command you used to install.

## Local development

### Claude Code

```bash
git clone https://github.com/aiven/aiven-ai-plugins
claude --plugin-dir ./aiven-ai-plugins
```

### Antigravity

```bash
git clone https://github.com/aiven/aiven-ai-plugins
agy plugin validate ./aiven-ai-plugins   # must report 0 errors
agy plugin install ./aiven-ai-plugins
agy plugin list                          # aiven should be installed and enabled
```

Antigravity reads `.antigravity-plugin/plugin.json` and `mcp_config.json`, and ignores the other hosts' files. With `--strict`, expect warnings about those files (such as `.mcp.json`).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and [AGENTS.md](AGENTS.md) for how the repository is organized and the rules for writing skills. Run `npm ci` and `npm run validate` in the `tools/` folder before opening a pull request.

