# DRAFT: Browserless MCP install deep-dive (not published)

Status: draft outline, Dec 15, 2026. Not for publishing until Browserless is in the catalog and has nightly results. Target publish: on or before Mon Dec 21, 2026, at /blog/browserless-mcp-install-deep-dive/, after Joel Griffith reviews it for factual accuracy (promised on /advertise/).

Planned page title: "Browserless MCP in Claude Code, Codex, Cursor, Grok Build and Pi: install results"

## Why this exists
Browserless is SkillMaxx's first founding sponsor (newsletter issue of Dec 20/21, 2026). Founding sponsors get a written install deep-dive across all five agents. Sponsorship does not change results.

## What we tested
- Browserless hosted MCP server at https://mcp.browserless.io/mcp (docs: https://docs.browserless.io/mcp/browserless-mcp-server/setup). Needs a Browserless account via OAuth or an API token.
- As of Dec 15, 2026, Browserless is not in the SkillMaxx catalog, so there are no results yet. Proposed catalog entry: growth/sponsors/browserless.md, section 4.
- Method: same nightly sandbox as every listing (fresh HOME, no credentials), install plus connection check per agent. See /how-we-test/.

## Results by agent
| Agent | Install command | Result | Notes / log excerpt |
|---|---|---|---|
| Claude Code | claude mcp add --transport http browserless https://mcp.browserless.io/mcp | pending | |
| Codex | pending (confirm from docs) | pending | |
| Cursor | pending (confirm from docs) | pending | |
| Grok Build | pending (confirm from docs) | pending | |
| Pi | pending (confirm from docs) | pending | |

Night-by-night table once there are at least 3 runs.

## If it needs sign-in
Explain which agents stop at authentication, and the documented workaround (OAuth sign-in or Authorization: Bearer token header). Only describe what the logs and docs show.

## What it means for readers
Fill in from results only.
