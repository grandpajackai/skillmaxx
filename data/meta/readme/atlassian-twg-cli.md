# Atlassian Teamwork Graph CLI

A skills-only plugin repository with thin adapters for coding agents that support repository plugins, extensions, or skills.

## Install

The CLI installer reports to Atlassian where installation started and how each step went. For example, it can report that a download started from your coding agent on macOS and succeeded, or that a checksum check failed (`checksum_failed`). Reports include the CLI version and, when available, a hashed machine identifier. To disable these analytics, run `export DO_NOT_TRACK=1` (Bash) or `$env:DO_NOT_TRACK = "1"` (PowerShell) in the same terminal before running the installer.

### Claude Code

```text
/plugin marketplace add atlassian-labs/twg-plugins
/plugin install atlassian-twg-cli@atlassian-twg-cli
```

### Codex

```bash
codex plugin marketplace add atlassian-labs/twg-plugins
codex plugin add twg@twg
```

### GitHub Copilot CLI

```bash
copilot plugin marketplace add atlassian-labs/twg-plugins
copilot plugin install atlassian-twg-cli@atlassian-twg-cli
```

### Gemini CLI

```bash
gemini extensions install https://github.com/atlassian-labs/twg-plugins
```

### Antigravity

Install `Atlassian Teamwork Graph CLI` from the Antigravity Marketplace in **Customizations → Plugins**, or with the Antigravity CLI:

```bash
agy plugin install https://github.com/atlassian-labs/twg-plugins
```

### Devin CLI

```bash
devin plugins install atlassian-labs/twg-plugins
```

### Pi

```bash
pi install git:github.com/atlassian-labs/twg-plugins
```

### OpenCode

Add the npm plugin to `opencode.json`, then restart OpenCode:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": [
    "@atlassian/opencode-twg"
  ]
}
```

### Grok Build

In Grok Build, enter `/plugin` or `/marketplace` to open the plugin browser, select `atlassian-twg-cli`, and press `i` to install.

### Hermes Agent

```bash
hermes plugins install atlassian-labs/twg-plugins --enable
```

Cursor and Qoder can ingest their repository manifests directly. Other skill-capable agents can load `skills/twg-setup/SKILL.md` without a host adapter.

## Setup

Install the plugin for your coding agent, then run `/twg-setup` to install or verify TWG CLI and sign in. In OpenCode, ask naturally to set up or repair TWG; the `twg_setup` tool supplies the same generated guidance.

The package contains no CLI binary, runtime wrapper, or credentials. The installed `twg` CLI owns execution and authentication.

Using a coding agent in the browser? Install the Atlassian Rovo MCP plugin instead.

Learn more: https://developer.atlassian.com/cloud/twg-cli/
