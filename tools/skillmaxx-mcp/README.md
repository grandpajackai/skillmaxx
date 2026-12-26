# SkillMaxx MCP server

Zero-auth, read-only [MCP](https://modelcontextprotocol.io/) server that lets Claude Code, Cursor, OpenAI Codex and Grok Build query SkillMaxx nightly install-test results over stdio.

No API key. Node.js 18+ and built-in modules only.

Setup guide: [https://skillmaxx.gilventures.ai/mcp/](https://skillmaxx.gilventures.ai/mcp/)

## Run

```bash
git clone https://github.com/grandpajackai/skillmaxx.git
node skillmaxx/tools/skillmaxx-mcp/index.mjs
```

The process speaks MCP JSON-RPC 2.0 on stdin/stdout (`initialize`, `notifications/initialized`, `tools/list`, `tools/call`, `ping`). Logs go to stderr.

## Environment

| Variable | Default | Purpose |
|---|---|---|
| `SKILLMAXX_API_BASE` | `https://skillmaxx.gilventures.ai` | Origin for `/api/summary.json`, `/api/skills.json`, `/api/agents.json` (and `/index.json` for install commands). Point this at a local fixture server for offline tests. |

Responses are cached in memory for 5 minutes.

## Tools

| Tool | What it returns |
|---|---|
| `check_skill` | One add-on by slug or name: nightly status in all 5 harnesses, install commands, SkillMaxx URL. Auth-gated results are labeled `Requires API key / OAuth`. |
| `search_verified_skills` | Filter the catalog by query, agent (`claude-code`, `codex`, `cursor`, `grok-build`, `pi`), status (`pass`, `needs_key`) or category. |
| `compare_agents` | Live nightly pass-rate leaderboard across the 5 harnesses. |
| `get_nightly_summary` | Latest report date, tested / passed / auth-gated / failed counts, and the report URL. |

`needs_key` is auth-gated. It is never reported as Failed.

## Client setup

Replace `/absolute/path/to/skillmaxx` with the clone path.

**Claude Code**

```bash
claude mcp add skillmaxx -- node /absolute/path/to/skillmaxx/tools/skillmaxx-mcp/index.mjs
```

**Cursor** (`~/.cursor/mcp.json` or `.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "skillmaxx": {
      "command": "node",
      "args": ["/absolute/path/to/skillmaxx/tools/skillmaxx-mcp/index.mjs"]
    }
  }
}
```

**OpenAI Codex** (`~/.codex/config.toml`)

```toml
[mcp_servers.skillmaxx]
command = "node"
args = ["/absolute/path/to/skillmaxx/tools/skillmaxx-mcp/index.mjs"]
```

**Grok Build**

```bash
grok mcp add skillmaxx -- node /absolute/path/to/skillmaxx/tools/skillmaxx-mcp/index.mjs
```

## Tests

```bash
node tools/skillmaxx-mcp/test.mjs
```

The test file starts a local HTTP server with fixtures in `fixtures/`, spins up the stdio server, and checks `initialize`, `tools/list`, and all 4 `tools/call` responses.

## Data

- Summary: https://skillmaxx.gilventures.ai/api/summary.json
- Catalog: https://skillmaxx.gilventures.ai/api/skills.json
- Agents: https://skillmaxx.gilventures.ai/api/agents.json
- Docs: https://skillmaxx.gilventures.ai/api/

A pass means the add-on installed and loaded in a clean sandbox. SkillMaxx does not exercise every feature. Sponsorship never changes a status.
