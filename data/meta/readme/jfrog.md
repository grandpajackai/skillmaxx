# JFrog Plugin for Claude Code

JFrog plugin for [Claude Code](https://claude.com/product/claude-code): artifact management, security scanning, and supply-chain best practices, and Agent Guard.

## Features

The JFrog plugin provides the following capabilities, grouped by component:

| Component | Feature | Description |
| --- | --- | --- |
| **MCP** | JFrog MCP server | Remote JFrog MCP server auto-attached to every session via `.mcp.json` (OAuth, no API keys). Run `/jfrog-init` to set the host. |
| **Skill** | JFrog Platform | Interact with Artifactory repositories, builds, permissions, users, access tokens, projects, release bundles, and platform administration via the JFrog CLI and REST/GraphQL APIs. Also covers security audits, CVE lookups, and Advanced Security exposure queries. |
| **Skill** | Package curation | Check whether npm, Maven, PyPI, Go, and other packages are safe, curated, or allowed, then download them through Artifactory remote caches or curation-aware package managers. |
| **Hook + Skill** | Agent Package Resolution (Preview) | Automatically route packages installed by the AI agent through your organization's JFrog Artifactory, keeping agent-driven installs inside your Curation, Xray, and governance perimeter. |
| **Hook** | MCP check | On SessionStart, a read-only check: when your admin sets an MCP allowlist and some MCP servers neither run the pinned Agent Guard nor match it, one line tells you to run `/jfrog-migrate-mcps`. It changes no file. |
| **Hook** | Skill Governance (Preview) | Evaluates the skills Claude invokes against your organization's JFrog skill governance policies, and blocks the ones that violate them — showing which policies were violated and the command to request a waiver. Enforcement runs in the JFrog Agent Guard; the hook only carries the event to it. |
| **Skill** | Agent Guard | Claude manages MCPs through the JFrog Agent Guard. Through the Agent Guard you can discover, install, configure, update, and remove MCP servers from the JFrog AI Catalog approved for your project, and authenticate to remote HTTP MCPs via OAuth, API key, or bearer token. |

> [!IMPORTANT]
> **Skill Governance blocks on policy, not on infrastructure.** Three outcomes, and they are
> distinct:
>
> - **Your JFrog policies deny the skill** — **blocked**, naming the policies it violated and the
>   command to request a waiver.
> - **The Agent Guard runs, but cannot reach a verdict in time** — **blocked**. It got as far as
>   the check and could not answer, so it does not guess.
> - **The Agent Guard cannot be *run at all*** — `npx` missing, the registry unreachable, no JFrog
>   server configured — **allowed**. A machine that cannot run the guard is not governed by it, and
>   blocking there would stop work without enforcing anything.
>
> A user who is entitled to nothing is unaffected either way: the Agent Guard returns "allow" for
> an unconfigured or unentitled user, so no setup is needed to opt out of the feature.

---

## Prerequisites

Before installing, make sure you have:

- **JFrog host URL and access token** — Your JFrog platform URL and a valid access token.
- **Claude Code CLI** (≥ 1.0) — The Claude Code CLI.
- **Node.js** (≥ 20) — with `npx` on your `PATH` (used by the Agent Guard). Without it Skill Governance cannot run, and governed actions are allowed unchecked.
- **Skill runtime requirements** — `jf` CLI, `jq`, and `curl` on `PATH`, plus a configured JFrog instance. For the minimum versions, see the upstream skills [`Requirements`](https://github.com/jfrog/jfrog-skills/blob/main/README.md#requirements). Configure the CLI with `jf config add` — see [Authentication](#authentication).
- **JFrog AI Catalog** (optional) — If you want to use the Agent Guard feature, your JFrog subscription needs to include the AI Catalog entitlement. Contact your JFrog account team if you're unsure whether it's enabled.
- **JFrog CLI ≥ 2.105.0** (optional) — If you want the Agent Guard to auto-resolve the credentials/server ID from the JFrog CLI configuration. Older CLIs don't support the `--format` flag used by `jf config show` for this.
- **JFrog project** (optional) — If you want to use the Agent Guard feature.

---

## Installation

### Install the Claude plugin

From the official Anthropic marketplace, inside Claude Code:

```
/plugin install jfrog@claude-plugins-official
```

Or from a terminal:

```bash
claude plugin install jfrog@claude-plugins-official
```

If install fails with a wall of `Invalid schema: plugins.N...` errors, those entries belong to **other** plugins in the shared official catalog, not JFrog. Claude Code validates the whole marketplace as one unit and does not refresh a stale local cache on install. Update the catalog and retry:

```bash
claude plugin marketplace update claude-plugins-official
claude plugin install jfrog@claude-plugins-official
```

Then run **`/jfrog-init`** to complete the shared readiness walk, **restart Claude Code**, and verify below.

### Local development

From a clone of this repository (repository root **is** the plugin root):

```bash
claude --plugin-dir /path/to/claude-plugin
```

---

## Authentication

### 1. Set persistent environment variables

| Variable | Description |
| --- | --- |
| `JFROG_URL` | Your JFrog platform URL, e.g. `https://mycompany.jfrog.io` (no trailing `/`). |
| `JFROG_ACCESS_TOKEN` | Your JFrog access token |

### 2. Configure the JFrog CLI

If you have never configured the JFrog CLI on this machine:

1. Open your terminal.
2. Run:
   ```bash
   jf config add
   ```
3. Follow the interactive prompts to enter the same JFrog platform URL and access token.

Setting `JFROG_URL` / `JFROG_ACCESS_TOKEN` alone does **not** replace a successful `/jfrog-init` walk or repair a failed one. Fix the step `/jfrog-init` reports, re-run it, then restart Claude Code.

---

## Verify

Verification is a required install step, not a troubleshooting fallback:

1. `/plugins` → **Installed** — the JFrog plugin is listed.
2. Run **`/jfrog-init`** — it completes without blocking errors. Restart Claude Code if it changed the MCP config.
3. `jf rt ping` — succeeds against your configured server.

If a check fails, see [Recovery](#recovery). Fix the step `/jfrog-init` reports, re-run it, then restart Claude Code.

## Recovery

| Symptom | Do this | Do **not** do this |
| --- | --- | --- |
| MCP missing after install | Run `/jfrog-init`, complete OAuth if prompted, **restart Claude Code**, re-check MCP tools. | Assume `JFROG_URL` alone will register MCP. |
| `/jfrog-init` stopped at CLI/auth | Follow the skill prompt, then **re-run `/jfrog-init`**. | Skip init and only export env vars. |
| Install fails with marketplace schema errors | Run `claude plugin marketplace update claude-plugins-official` and retry. | Treat `plugins.0.source` as a diagnosis of this plugin. |

---

## MCP check (Agent Guard)

On every Claude Code `SessionStart` the plugin checks, read-only, the MCP servers that `/jfrog-migrate-mcps` can change: the project `.mcp.json` (minus disabled servers), the user MCPs in `~/.claude.json`, and the `.mcp.json` of each enabled plugin under `$CLAUDE_CONFIG_DIR/plugins` (default `~/.claude`, or `CLAUDE_CODE_PLUGIN_CACHE_DIR` when set), in its marketplace folder and its install folder. The JFrog plugin's own MCP is not checked.

It shows a message only when your admin sets an MCP allowlist (`allowedMcpServers` in the admin console settings, `~/.claude/remote-settings.json`, or in `managed-settings.json` and `managed-settings.d/`) and some MCP servers, local or remote, neither run the pinned `@jfrog/agent-guard` nor match that list: one line to run `/jfrog-migrate-mcps`. The check reads local files only: no network, no `npx`, and it changes no file. `/jfrog-migrate-mcps` shows its plan and changes nothing without your yes; it can keep a backup, and restore undoes it.

| Env | Purpose |
| --- | --- |
| `JF_ALIGN_MCP_JSON_ROOTS` | Override plugin discovery roots (POSIX `:`/`,`; Windows `;`/`,`) |
| `CLAUDE_CONFIG_DIR` | Claude config root (default `~/.claude`) |
| `CLAUDE_CODE_PLUGIN_CACHE_DIR` | Claude Code plugins folder; when set, the check reads plugins here instead of `$CLAUDE_CONFIG_DIR/plugins` |

Hooks run a pinned `@jfrog/agent-guard` through `npx` from `https://releases.jfrog.io/artifactory/api/npm/coding-agents-npm/` (or `JFROG_AGENT_GUARD_REPO`). The pinned versions are set in `modules/core/agent-guard-version.mjs`; no environment variable changes them.

At session start a background hook puts the pinned `@jfrog/agent-guard` in the `npx` cache (`--version` only), so the Skill Governance hook does not download it on a skill use. It downloads only that pinned version.

---

## Skill Governance (Preview)

**When it runs.** On every Skill tool use, every slash command and every Read. Each time,
the hook starts the local, pinned `@jfrog/agent-guard` and passes it Claude Code's hook input
on stdin: the tool name and its input (for a Read, the file path), the session ID, the working
folder and the transcript path. This stays on your machine. Agent Guard checks only skills
(the Skill tool, a slash command, or a Read of a `SKILL.md`); it ignores every other Read and
sends nothing for it. The plugin's own skills and Claude Code's built-in skills are allowed
without a check.

**Who controls it.** Policies are set by your JFrog Platform administrator. Skills are
checked only when `/jfrog-init` saved an AI Governance server in `~/.jfrog/setup.json`
(`$JFROG_CLI_HOME_DIR/setup.json` when set). Without one, Agent Guard still starts on each
event, allows it, and sends nothing to JFrog.

**Turn it off.** Remove the AI Governance server from `setup.json`: every skill is then
allowed and nothing is sent. The MCP management skills use the same server and ask for one
again. To stop the hook itself, disable the plugin
(`claude plugin disable jfrog@claude-plugins-official`); this stops all of the plugin's hooks.

**What it sends.** To your organization's own JFrog Platform, with the JFrog CLI server's
access token. If your platform does not serve the AI Catalog API itself, the same requests go
to JFrog's shared JFrog ML service (`https://grpc.qwak.ai`) with your platform's ID.

- To check a skill: a fingerprint (a SHA-256 over the skill folder's file paths and
  contents) and the JFrog project key. No skill name, path, prompt, user name or host name.
- When your JFrog Platform has never scanned that fingerprint: the skill folder as a zip,
  uploaded for scanning. The skill is blocked until the scan is done.

The `@jfrog/agent-guard` package itself is downloaded from
`https://releases.jfrog.io/artifactory/api/npm/coding-agents-npm/` (or
`JFROG_AGENT_GUARD_REPO`) unless it is already in the `npx` cache.

**Logs.** `~/.jfrog/logs/agent-hooks.log`, only when a check could not run and the skill
was allowed.

---

## Local Shadow AI scan

The plugin can report which AI assets (skills, plugins, MCP servers) are installed
on a developer's workstation, so the organization can see what its developers'
Claude Code environments run and spot unapproved or risky assets.

**Who controls it.** The scan is off by default. It runs only when your JFrog Platform
administrator has enabled it for your account. The plugin checks this
(`GET /aisec/api/v1/local-shadow/scanning-enabled`) and keeps the answer for an hour, so
turning the scan on or off takes effect within the hour. There is no per-user setting
in the plugin: like other endpoint security controls, it is managed by the organization.

**Turn it off.** Your administrator turns the scan off for your account in the JFrog
Platform; the plugin stops scanning within the hour. On one workstation, disabling the
plugin (`claude plugin disable jfrog@claude-plugins-official`) stops it, together with all
of the plugin's other hooks.

**When it runs.** At most once an hour per Claude Code session: the plugin offers a scan
on every session start and every prompt, and Agent Guard skips it if th