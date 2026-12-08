# Aiven AI Plugins

A plugin for Claude, Cursor, and Antigravity to easily manage services at Aiven -  
Deploy managed PostgreSQL, Kafka, OpenSearch, ClickHouse, and other databases, streaming, and apps. Free tier available, up and running in minutes.

## Install

### Claude Code

1. Add the marketplace (needed until official):
   ```
   /plugin marketplace add aiven/aiven-ai-plugins
   ```
2. Run `/plugins`, search for "aiven", and select it to install.
3. Ask the agent to help you get started with Aiven — it will guide you through authentication and setup.

### Cursor

Until the plugin is official, see [Local development](#cursor-1) below.

### Antigravity

Until the plugin is listed in the Antigravity Marketplace, install it from GitHub:

```bash
agy plugin install https://github.com/aiven/aiven-ai-plugins
```

Sign in to Aiven in the browser when prompted, then ask the agent to help you get started with Aiven.

## Local development

### Claude Code

```bash
git clone https://github.com/aiven/aiven-ai-plugins
claude --plugin-dir ./aiven-ai-plugins
```

### Cursor

```bash
git clone https://github.com/aiven/aiven-ai-plugins
```

Open the directory in Cursor — it will automatically detect the `.cursor-plugin/` directory and load the Aiven MCP server.

1. Go to **Plugins** and verify the aiven plugin appears as **Imported**:

   ![Aiven plugin imported in Cursor](assets/cursor-plugin-install.png)

2. Go to **Settings → Tools & MCP** and enable the **aiven** Plugin MCP Server:

   ![Enable aiven MCP server in Cursor](assets/cursor-plugin-enable.png)

### Antigravity

```bash
git clone https://github.com/aiven/aiven-ai-plugins
agy plugin validate ./aiven-ai-plugins   # must report 0 errors
agy plugin install ./aiven-ai-plugins
agy plugin list                          # aiven should be installed and enabled
```

Antigravity reads `.antigravity-plugin/plugin.json` and `mcp_config.json`, and ignores the Claude and Cursor files. With `--strict`, expect warnings about those files (such as `.mcp.json`).
