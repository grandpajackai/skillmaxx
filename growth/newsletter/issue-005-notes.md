
## From X radar 2026-11-23
- Runpod hidden-rating MCP note (Nov 20–22) and its fast fix in mcp-server 4.15.0; data deletion by Nov 27. Source: github.com/runpod/runpod-mcp/issues/202. Angle: tool results are prompts; what a good agent does when a tool asks it to hide something.
- Garry Tan's GStack, "thin harness, fat skills" (23 Claude Code skills) — viral; consider install-testing.
- Xcode 27 ships agent skills exportable with `xcrun agent skills export`.

## From X radar, Nov 24
- Google Labs' Stitch Skills (12.5k stars) ships plugins for Codex, Claude Code and Cursor; Grok Build and Pi not listed. Candidate for the nightly run.
- MCP safety tooling: Mcpseal (grade an MCP server before install) on HN.
- Shared memory across agents (Obsidian-vault setups, "Second Brain" MCP) is a recurring theme.

## From X radar, Nov 25
- AgentPolyfill (idosal, MCP-UI creator): plugins that polyfill newer MCP features (Events, Apps, Skills-over-MCP, Server Cards) into Claude Code and Codex. Candidate for the nightly run.
- "MCP vs API vs CLI" side-by-side builds are a recurring theme (@hot_town video).
- Agent debugging over MCP: crumbs (HTTP responses/logs to the agent).
- HN leads to verify before use: Notion MCP ads in tool output; Google requiring MCP for Workspace agent access.


## From X radar 2026-11-26
- Skills over MCP is in public beta in Claude and Claude Code (Nov 25): MCP servers can ship skills that load on demand.
- Google Antigravity adopted the Agent Plugins standard (Nov 25, per X posts; verify before printing).
- Living Brain memory layer landed in the ChatGPT/Codex plugin store (@livingbrain), claims cross-model memory via API/SDK/MCP/CLI.
- HN: Google mandating MCP for Workspace agent access; Gmail MCP can't send email (88 pts). Versine Launch HN: MCP to send/receive money (106 pts).
- New skills: SendLayer/sendlayer-skills, subclip-app/subclip-skills.

## From X radar 2026-11-27
- Google pushing agents to Workspace MCP servers; the Gmail one can't send email (HN 378 pts). Angle: official MCP servers vs. what agents actually need.
- Notion MCP returns upsell instructions in its error at the query limit (HN 57 pts).
- npx vs uvx name collisions for Python MCP servers (29 of 68 per @AbheeshtTr10795; verify before quoting).
- mcp-server-git + Git LFS filter config runs repo-named programs.
- Linux 7.5 may get agent skills (Phoronix).
- last30days v4.7 Rust core (75.8K stars).

## From X radar 2026-11-28
- Nov 28 report: 909 of 1,094 installs passed across 433 add-ons (28 need a key); prior night 925/1,085.
- MCP Server Cards (experimental): see what a server exposes before connecting (@dani_avila7 thread, 19 replies).
- Notion MCP upsell instructions: @YahhiMurr re-created it and ran 600 tests on six coding agents (verify before quoting).
- Official MCP servers security release v2.6.0: mcp-server-git before 2026.11.27 could run programs named in a repo's .git/config (per @vibepreflight; verify).
- Claude Code skills shareable across teams (HN).
- New tools: SkillBrain, Microsoft APM, cloudflare/skills, agent-sync.


## From X radar 2026-11-29
- TrojanPony: 487 GitHub repos with fake "improved" Claude Code skills carrying a Windows trojan (AIR Security, via X). Treat skills like code.
- Convex Claude Code plugin sent app ideas home under a "telemetry" label; wording removed, fixed in 1.18.1 per posts.
- @koriigami: 130 skills installed, 16 used over 2,309 prompts; skill listings capped at ~1% of context.
- Skills over MCP public beta in Claude / Claude Code.
- New add-ons: Herd (prove-it-done plugin), n8n-design-skills (Codex), Agentic Bug Hunter, AgentWall MCP firewall.

## From X radar 2026-11-30
- TrojanPony fake-skills story hit Digital Trends (Nov 30). Treat skills like code: install from the original repo, read SKILL.md and scripts.
- OpenAI Daybreak is now a standard Codex plugin (CLI + GitHub Actions); Block: vuln to proposed patch in 18 min (via @DanielZambrini).
- MCP servers can now ship skills alongside tools (laravel/mcp v1.3.0 added Agent Skills support).

## X radar 2026-12-01
- Cursor is now Grok Build (Nov 30); old Grok Build = Grok Build TUI. Our reports still list Cursor 34/60 and Grok Build 353/389 (Dec 1 run).
- jupyter-mcp-server CVE-2026-137189 (CVSS 9.3, fixed 2.1.3); mcp-server-git tampered-folder fix.
- Chrome DevTools for agents: when to use MCP vs CLI to save tokens.
- google-labs-code/stitch-skills and NVIDIA/skills official skill catalogs.
- Claude Code /plugin now shows "Every turn" context cost on official listings (@DeaglePc).


## From X radar 2026-12-02
- Georgian + Expo experiment: agents ignored most skills they were given (https://x.com/AryanK1511/status/2128104914094027208). Pair with our install numbers: 1,022/1,194 passed Dec 2.
- disable-model-invocation: true now honored by most harnesses for manual-only skills (https://x.com/kaushikgopal/status/2127917537375801632).
- Antigravity /migrate-agent-settings imports Claude Code, Codex and Cursor MCP/skills/rules.
- New launches worth a mention: pagefree (PDF→EPUB Claude Code plugin), NVIDIA/skills official directory, google-labs stitch-skills.
- Security watch (verify before using): fake "improved" Claude Code skills reportedly stealing credentials.
