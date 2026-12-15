# StackHawk Agent Skills

Your agent writes the code. Nothing checks if it's exploitable.

StackHawk agent skills fix that. Install once and your coding agent can configure security scans, run them against your live app, parse the findings, and fix what it found — all in the same session.

## Try It Free
14 days free, no card required. [auth.stackhawk.com/wingman](https://auth.stackhawk.com/wingman)


**Your AI coding agent is also your security team.**

StackHawk agent skills teach your AI coding agent to find security vulnerabilities as you build, report your security posture across applications, and help you fix what it finds — all without leaving your workflow. No context switching, no tickets to another team. Your agent scans, reports, and remediates.

Works with **Claude Code**, **Codex**, **Gemini CLI**, **GitHub Copilot**, **OpenCode**, **Cursor**, and anywhere the [Agent Skills standard](https://agentskills.io) is supported.

---

## Four Skills, One Security Workflow

### [hawkscan](./plugins/hawkscan/) — Scan & Fix

Embeds [HawkScan](https://www.stackhawk.com) DAST scanning directly into your coding loop. Your agent configures the scanner, runs it against your live app, parses the findings, and generates prioritized fix tasks — then re-scans to confirm the fix worked.

```
Code changes → Configure HawkScan → Run scan → Parse findings → Fix → Re-scan
```

**Use it when:** you're building features, finishing a PR, or setting up security testing for a new project.

### [stackhawk-api](./plugins/api/) — Report & Analyze

Queries the StackHawk platform API to give you a picture of your security posture across all your applications. Your agent authenticates, pulls findings data, and presents actionable summaries.

```
Question → Authenticate → Query API → Present Results → Suggest Next Actions
```

**Use it when:** you want to know what needs attention, what changed since the last scan, or which apps are falling behind.

### [hawkscan-ci](./plugins/hawkscan-ci/) — Wire It Into CI

Once HawkScan works locally, this skill graduates it into your CI/CD pipeline. It detects your CI provider, prompts for trigger and blocking behavior, and writes or patches the workflow file. Provider-agnostic — works with GitHub Actions, GitLab, Jenkins, CircleCI, and more.

```
Local scan works → Detect CI provider → Plan integration → Set secret (CI store or external manager) → Write workflow → Verify and report
```

**Use it when:** you have `stackhawk.yml` working locally and want every PR or scheduled build to scan automatically.

### [stackhawk-data-seed](./plugins/stackhawk-data-seed/) — Seed Scan Data

Drives the `hawk perch seed` flow to generate checked-in seed artifacts — SQL scripts, HTTP fixtures, gRPC stubs, and a credentials handoff file — so HawkScan has real data to reach non-trivial application paths.

```
Analyze repo → Design seed manifest → Generate artifacts → Finalize and hand off to hawkscan
```

**Use it when:** your scan is hitting dead ends because endpoints require specific request data or auth state to reach.

---

## Quick Start

### 1. Get your API key

Sign up or log in at [app.stackhawk.com](https://app.stackhawk.com), go to **Settings → API Keys**, and create a key.

```bash
export HAWK_API_KEY=hawk.xxxxxxxxxxxx.xxxxxxxxxxxx
```

### 2. Install for your platform

Install released builds from [`stackhawk/agent-skills-marketplace`](https://github.com/stackhawk/agent-skills-marketplace). Every release of this repository syncs there with its version stamped in, and one marketplace commit pins one tested release for every agent. This repository (`stackhawk/agent-skills`) is the source: an install from it tracks unreleased `main` and shows the development version (`0.0.0-dev`, or no version at all). Use it only to try a change before it ships ([Development builds](#development-builds-from-this-repository)).

#### Claude Code

```
/plugin marketplace add stackhawk/agent-skills-marketplace
/plugin install wingman@stackhawk      # installs hawkscan + api + data-seed + optimize
```

Advanced — install individually instead:

```
# /plugin install hawkscan@stackhawk
# /plugin install stackhawk-api@stackhawk
# /plugin install hawkscan-ci@stackhawk
# /plugin install stackhawk-data-seed@stackhawk
# /plugin install stackhawk-optimize@stackhawk
```

#### Codex

```
/plugin marketplace add stackhawk/agent-skills-marketplace
/plugin install hawkscan@stackhawk
/plugin install stackhawk-api@stackhawk
/plugin install hawkscan-ci@stackhawk
/plugin install stackhawk-data-seed@stackhawk
/plugin install stackhawk-optimize@stackhawk
```

Or use `/plugin install wingman@stackhawk` to get hawkscan, stackhawk-api, stackhawk-data-seed, and stackhawk-optimize in one install.

#### Gemini CLI

The marketplace has no Gemini extension, so Gemini CLI installs from this repository:

```bash
gemini extensions install https://github.com/stackhawk/agent-skills
```

#### GitHub Copilot

```
copilot plugin marketplace add stackhawk/agent-skills-marketplace
copilot plugin install wingman@stackhawk
```

`wingman` bundles the four default skills (`hawkscan`, `stackhawk-api`,
`stackhawk-data-seed`, `stackhawk-optimize`). Copilot has no plugin-dependency
mechanism, so wingman ships these as bundled copies rather than resolving them.

To add `hawkscan-ci` on top of an existing `wingman` install (it is not a
wingman dependency, but is separately installable):

```
copilot plugin install hawkscan-ci@stackhawk
```

To install skills individually **instead of** `wingman` (do not run this after
installing `wingman` — it duplicates the four skills you already have):

```
copilot plugin install hawkscan@stackhawk
copilot plugin install stackhawk-api@stackhawk
copilot plugin install hawkscan-ci@stackhawk
copilot plugin install stackhawk-data-seed@stackhawk
copilot plugin install stackhawk-optimize@stackhawk
```

Plugins install to `~/.copilot/installed-plugins/stackhawk/<plugin>/`. Confirm
they appear under **GitHub Copilot → Configure Skills** in VS Code.

Skill names differ between the two install paths above. The `wingman` bundle
namespaces its copies, so they list as `hawkscan`, `stackhawk-api`,
`stackhawk-data-seed`, and `stackhawk-optimize`. A per-plugin install reads the
source skill instead, so `stackhawk-api` and `stackhawk-optimize` list as `api`
and `optimize`. Renaming the source skills would change their invocation names
on every platform, so it is deferred to a separate major release.

#### OpenCode

For the released skills, use the [skills CLI](#skills-cli-npx), which supports OpenCode. To
copy the development build instead: skills are auto-discovered from `.opencode/skills/`.
Clone and copy (`-L` dereferences the repo's internal skill symlinks so the copies work
standalone):

```bash
git clone https://github.com/stackhawk/agent-skills.git
mkdir -p .opencode/skills
cp -rL agent-skills/.opencode/skills/* .opencode/skills/

# Global install (all projects):
mkdir -p ~/.config/opencode/skills
cp -rL agent-skills/.opencode/skills/* ~/.config/opencode/skills/
```

Installs `hawkscan`, `stackhawk-api`, `hawkscan-ci`, `stackhawk-data-seed`, and `stackhawk-optimize`.

#### Cursor

```bash
# macOS / Linux
git clone https://github.com/stackhawk/agent-skills-marketplace.git /tmp/stackhawk-skills
bash /tmp/stackhawk-skills/install/install.sh --platform cursor --target ~
rm -rf /tmp/stackhawk-skills
```

```powershell
# Windows
git clone https://github.com/stackhawk/agent-skills-marketplace.git "$env:TEMP\stackhawk-skills"
& "$env:TEMP\stackhawk-skills\install\install.ps1" -Platform cursor
Remove-Item -Recurse -Force "$env:TEMP\stackhawk-skills"
```

This installs the released StackHawk skills (five) into `~/.cursor/skills/` and the stop hook into `~/.cursor/`, for every project. It writes no rules, and it removes legacy StackHawk rules from `~/.cursor/rules/` only; delete retired generated rules (the names in `install/cursor-legacy-rules.txt`) inside a project's `.cursor/rules/` by hand. On Windows, Cursor needs bash (for example Git for Windows) to run the stop hook. To update, run the same commands again: they replace the StackHawk skills and stop hook in `~/.cursor/` and remove legacy StackHawk rules from `~/.cursor/rules/`.

If you made an older project install (a `.cursor/` folder in a project) or turned on a StackHawk Cursor plugin, remove it first: delete the skill folders `hawkscan`, `api`, `hawkscan-ci`, `stackhawk-data-seed` and `optimize` in `.cursor/skills/`, the rules `stackhawk.mdc`, `stackhawk-config.mdc` and the retired generated rules named in the marketplace `install/cursor-legacy-rules.txt` in `.cursor/rules/`, and `.cursor/hooks/stackhawk-stop.sh` with its `stop` entry in `.cursor/hooks.json`, or turn the plugin off.

#### skills CLI (npx)

Works with any agent the [`skills` CLI](https://github.com/vercel-labs/skills) supports. One command installs the current GA release for every agent it detects:

```bash
npx skills add stackhawk/agent-skills-marketplace --all
```

Add `-g` to install globally (every project) instead of into the current one. To move to the next release later (the CLI re-fetches the marketplace repo and re-copies changed skills; this update path is expected from the CLI source and is checked after each release):

```bash
npx skills update
```

Skill names are the namespaced ones: `hawkscan`, `stackhawk-api`, `hawkscan-ci`, `stackhawk-data-seed`, and `stackhawk-optimize`. Install from `stackhawk/agent-skills-marketplace`, not this repo — the marketplace carries the released skills, while this repo's `main` is unreleased work.

**Skills only, no hooks.** The `skills` CLI installs `SKILL.md` and `references/` for each skill. It does not install the hawkscan plugin's hooks, so the automatic scan after a code change does not fire. Claude Code, Codex, and Copilot users who want the hooks should install the plugin instead — the slash commands above, or the scriptable form:

```bash
# Claude Code (no global install needed)
npx @anthropic-ai/claude-code plugin marketplace add stackhawk/agent-skills-marketplace
npx @anthropic-ai/claude-code plugin install wingman@stackhawk

# Codex
codex plugin marketplace add stackhawk/agent-skills-marketplace
codex plugin add hawkscan@stackhawk

# GitHub Copilot
copilot plugin marketplace add stackhawk/agent-skills-marketplace
copilot plugin install wingman@stackhawk
```

#### Development builds from this repository

This repository is also a Claude Code, Codex and Cursor marketplace. Its installs track unreleased `main`: use them to test a change before it ships, not for everyday use.

```bash
# Claude Code (and Codex): the source catalogs
/plugin marketplace add stackhawk/agent-skills
/plugin install wingman@stackhawk

# Cursor: a project install, or one plugin folder in the CLI
git clone https://github.com/stackhawk/agent-skills.git
bash agent-skills/scripts/install.sh --platform cursor --target .     # Windows: .\agent-skills\scripts\install.ps1 -Platform cursor -Target .
cursor-agent --plugin-dir agent-skills/cursor-plugins/wingman
```

The Claude and Codex catalogs list `plugins/hawkscan` and `plugins/wingman`, which carry no Cursor file. Only the Cursor catalog (`.cursor-plugin/marketplace.json`) lists `cursor-plugins/hawkscan` and `cursor-plugins/wingman`, the Cursor-only plugins with their own copies of the skills, the router rule and the stop hook. The Cursor app and the Cursor CLI import Claude Code plugins, so a Claude Code install gives Cursor its skills, no rule, and hooks that do nothing in Cursor. Every other plugin serves both catalogs from its `plugins/<name>` folder.

### 3. Try it

```
> "Scan my API for security vulnerabilities"

> "What's my security posture across all apps?"
```

---

## What You Can Do

### Scanning Workflows (hawkscan skill)

| Say this... | Your agent will... |
|-------------|---------------|
| "Set up HawkScan for my Express API" | Generate a `stackhawk.yml` config based on your stack |
| "Scan my app