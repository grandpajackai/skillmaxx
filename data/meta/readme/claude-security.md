# Claude Security Plugin for Claude Code

Put a team of agents to work as security researchers on your codebase: map the architecture, hunt across every component, and independently verify every finding before it reaches the report. Then, if you want, turn the confirmed findings into suggested fixes delivered as targeted patch files you review and apply when you choose.

This is the in-your-session version of [Claude Security](https://claude.com/product/claude-security), Anthropic’s hosted product for vulnerability detection and patching. It runs inside your Claude Code session, or from your shell with the `claude-security` command.

## Recommended models

We recommend Claude Opus 5.5 or Fable 5.2 for best performance. Pick a model using Claude Code's `/model` command.

In Opus 5.5 or Fable 5.2, portions of a scan may occasionally be downgraded to Opus 4.8. The rest of the scan will complete on your chosen model. Please share feedback with `/feedback` so we can keep improving our cybersecurity safeguards.

## Where it runs

A scan or a fix that you start in your Claude Code session runs under your permissions. There the plugin reads the repository you have open the same way you would, and a scan adds no isolation of its own: the directory's `.git/config` and its `.claude/` settings and hooks apply.

That makes it a natural fit for code you control — your own repositories, where the question is which bugs are in the code rather than whether the code is trying something. Scan only code that you own or have permission to test. If you are scanning a repository that you do not trust, sandbox the whole session first ([trust model](SECURITY.md#trust-model)), or, on Linux (not WSL 2), use [the plugin's sandbox](#running-in-a-sandbox).

The plugin pre-approves only file reads and its own questions. Claude Code's own permission rules decide on each other call that Claude makes:

- **In auto mode** Claude Code asks once whether to allow the workflow, the first time. After that its check judges each script call and workflow start. File writes in your project pass, as in any auto mode session.
- **In Manual mode** Claude Code asks you about most calls, many times in one scan. If you pick "Yes, and don't ask again", read the rule that Claude Code offers before you accept it: it can be wider than this plugin's scripts. For a write it holds until the session ends, and covers your own source files too.

If a call of your session is refused, that step does not run. The plugin's instructions have Claude tell you what is missing, for example the report, or the cleaning of credential values from it. A refused call of one of a scan's agents may go unreported.

In Claude Code 2.1.271 or newer, the scan's agents start without your `CLAUDE.md` and `AGENTS.md` files; your own session still loads them. To scan without the repository's Claude Code configuration, start Claude Code with `--setting-sources user` (with the plugin installed at user scope).

A `Read` deny rule [does not keep a file from every shell command](https://code.claude.com/docs/en/permissions#what-read-and-edit-rules-cover) that a scan runs, so keep secrets out of the whole repository and its git history.

## Installation

Install from the official Anthropic marketplace, then reload plugins in the same session:

    /plugin install claude-security@claude-plugins-official
    /reload-plugins

If Claude Code reports that the marketplace is not found, run `/plugin marketplace add anthropics/claude-plugins-official` first, then retry.

## Updating

Claude Code [updates plugins by itself](https://code.claude.com/docs/en/plugins/loading#when-auto-update-runs) from a marketplace that has auto-update on. To update the plugin yourself, run these in your shell, not in a Claude Code session:

    claude plugin marketplace update claude-plugins-official
    claude plugin update claude-security@claude-plugins-official

The new version loads in your next session. `claude plugin list` shows the installed version.

## Getting started

Run `/claude-security` for the menu. It offers four jobs:

| Job | What it scans |
| --- | --- |
| **Scan codebase** | The whole repository, or a scoped part of it |
| **Scan changes** | This branch's committed diff, a pull request's diff (with its branch checked out), or the commit you have checked out |
| **Vulnerability Triage** | A list of findings that you already have |
| **Suggest patches** | A report's findings, turned into patch files |

You can skip the menu. Type the job after the command (`/claude-security scan my branch at high`) or ask in plain words ("run a Claude Security scan on the whole repo at medium"). A scan asks you once to confirm its time and token cost, unless your request already accepts it.

In your session, a scan reports each stage as it starts, with the detail available by running `/workflows`, then assembles the report when the agents are done.

If a scan stops before its report, type `/claude-security continue the scan` in the same session, with the checkout and the scan's `CLAUDE-SECURITY-<timestamp>/` directory unchanged; open a closed session again with `claude --resume` first. The scan goes on from the answers of the agents that had finished, though it may run many of them again. A scan that failed after safeguards stopped an agent does not continue.

## Watch a scan in Claude Code

In Claude Code 2.1.292 and newer, the plugin's [mod](https://code.claude.com/docs/en/plugins/mods/overview) shows a live map of the code in the terminal while a scan runs: in a pane, or in a band above the prompt where the terminal is narrow. Press ctrl+x, then x, to close the pane, and again to hide the band. Type `/claude-security-view` to bring it back. To turn the view off, type `/plugin configure claude-security` and change **Live scan view**.

## Scan from your shell

The `claude-security` command starts Claude Code inside [the plugin's sandbox](#running-in-a-sandbox), runs a scan, and writes the same report. It ships with the plugin: run `<plugin>/claude-security` in the repository (on Windows, `python -IS <plugin>\scripts\cli.py`), where `<plugin>` is the `installPath` that `claude plugin list --json` shows. An update moves that folder, so to type just `claude-security`, as below, run it once with `--install`, or type `/claude-security:install-cli` in Claude Code.

    claude-security --provider <provider>            # scan the codebase
    claude-security --provider <provider> --changes  # scan this branch's changes
    claude-security --provider <provider> --tui      # watch the scan in your terminal

`--provider` says where your code goes: `anthropic`, `bedrock`, `vertex` or `foundry`, with `--model-base-url` for another host. It is required, except with `--no-sandbox`, where Claude Code chooses. `claude-security --help` lists the options. The command's sandbox needs Linux 5.19 or newer and a user other than root; on Ubuntu 24.04 and newer, add `--sudo`. The command does not run on macOS. On Windows, it stops unless you leave out `--provider` and add `--no-sandbox`. It signs in with your Claude Code login, your provider's variables, `gcloud` or `--credential-command`. If `claude` is a link into a package in your home folder, add `--allow-read` with the folder that holds the package and `node`.

`--tui` needs Node.js 18 or newer. [TUI.md](TUI.md) explains the screen and the keys.

## Choosing scope and scan effort

Two things shape a scan: **scope**, how much of the tree it looks at, and **scan effort**, how much work it does there. Say what you want if you know; if you don't, the plugin works it out with you rather than making you guess.

It reads the repository before it asks — how large the tree is, which directories hold real code, what branch you are on, whether there is a diff to scan — so the choice you are offered is concrete.

From there the scan sizes itself to the target. A narrow scope gets a pass proportionate to it, verified to the same standard: a thorough scan covers more ground, but every finding a quick scan does report has cleared the same verification bar. A large repository is scanned with attention on the code an attacker can reach, treating tests, fixtures and generated code as background rather than targets, plus a dedicated secrets pass that still checks fixtures for real committed keys. Unless you point the scan at it, a codebase scan is told to ignore vendored and installed third-party code, such as `node_modules` or a virtual environment: to read there only to understand your own code, and to report no finding there. A scan of changes still reviews a change to such code.

| Scan effort | What a codebase scan runs |
| --- | --- |
| `low` | One researcher for the whole target. |
| `medium` | The scan picks up to 48 components past 10,000 files, and fewer in a smaller target, with one researcher each. A further pass looks at files outside them. |
| `high` | Up to twice as many components (48 at most), a second researcher on each, and another pass across the boundaries between components. |

- Scan a git clone with its full history: at `medium` and `high`, researchers can also follow up past security fixes in the git log.
- To find more, choose `high`, scan a second time, or do both.
- A later codebase scan checks the last verified report's findings again, where it can match them to unchanged code. So most findings do not drop out only because the new scan missed them. The report's Coverage section normally says how many were checked again.

Scan effort is separate from your session's `/effort`.

A scan of changes is a security review of the diff. It reports only flaws the change takes part in and leaves the rest to a scan of the codebase. For a feature-sized change, choose `high` scan effort.

For a stronger review, type `/claude-security scan my branch --change-scan-effort high`. More researchers read the change, and it costs several times as much as `high` scan effort. The report then also lists flaws older than the change. Everything else on this page describes scans without this option.

## Context for one scan

A scan can first read what you know about your system, such as who can reach it: your notes, and up to 10 files from the folder that you scan. Name them in your request ("scan this repository, and read docs/arch.md first"), or give them when Claude asks. To have Claude offer the same files whenever it asks, keep them in a `.claude-security/` folder at the top of that folder. [`/claude-security:threat-model`](#threat-model) drafts such a file, `.claude-security/threat-model.md`. The agent that reads them is told to leave out statements that a part is out of scope, or that a risk is accepted. A wrong statement can hide a flaw, so give only files that you trust and that are current.

## What a scan gives you

Every scan writes its results into a timestamped `CLAUDE-SECURITY-<timestamp>/` directory in the folder where you started Claude Code, or, from the `claude-security` command, in the folder it scanned or the one that `--output` names:

- **`CLAUDE-SECURITY-RESULTS.md`** — the human-readable report: each finding with its impact, exploit scenario, preconditions, severity (CRITICAL, HIGH, MEDIUM or LOW, assigned from exploitability and impact along the lines of the [CVSS v4.0](https://www.first.org/cvss/v4-0/specification-document) qualitative scale), confidence, and a recommendation. Findings that the scan judges to be one flaw are shown as one, with the others listed under "Also reached at".
- **`CLAUDE-SECURITY-RESULTS.jsonl`** — the same findings in machine-readable form, one JSON object per line. Each record carries a `claudeSecurityPluginFindingId`, designed to stay the same from scan to scan so tooling can tell a known finding from a new one. The SARIF log carries the same id. Neither this file nor the SARIF log quotes the source line of a hard-coded credential finding, since that line is the credential; file, line and symbol locate it.
- **`CLAUDE