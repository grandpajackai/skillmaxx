# Weekly catalog job (inside the Mac nightly), added 2026-12-07

**What:** `testing/weekly.py` runs at the end of `testing/local_nightly.sh` (the `com.gilventures.skillmaxx.nightly` job), after tonight's tests and the nightly data publish, under the same lock. No LaunchAgent was added or edited. It does not touch the nightly worktree (`$STATE/work`); it works in its own clone, `$STATE/weekly/repo`.

**Stages (each is built with Eleventy and must pass `review/check_built_site.py` before it is committed; a failing stage is rolled back and the others still publish):**
1. `refresh` (`testing/weekly_refresh.py`): re-fetches the Claude Code, Grok Build and Codex marketplace manifests (`mp.json`, `grok_mp.json`, `codex_mp.json`); updates a listed add-on's description (only if it was never hand edited) and version; corrects marketplace-derived install commands; looks up the latest npm / PyPI version behind npx / uvx MCP servers; sets `data/skills.json` `generated`, which is the "Data checked against official docs on ..." date on every page. It never adds or removes items; marketplace additions, upstream removals/renames and deprecated npm packages go to `growth/catalog/refresh-DATE.md` for a human.
2. `meta`: stars, last-updated, READMEs and logos. Copies tonight's nightly `fetch_meta.py` output read-only from `$STATE/work/data/meta` when it is under 36 hours old, otherwise runs `fetch_meta.py` itself.

**Publishing:** one `data/weekly-DATE-HHMM` branch, PR, wait for the required `build` check, squash-merge, using the Mac's existing `gh` login, the same method as `testing/publish_nightly.sh`. Never pushes master, never force-pushes, no SKILLMAXX_PRODUCTION / SKILLMAXX_ALLOW_PUSH. Allowed paths only: `mp.json`, `grok_mp.json`, `codex_mp.json`, `data/`, `src/assets/logos/`, `growth/catalog/`, `testing/smoke/`.

**When:** the first run, then the Monday 02:00 ET run (Sunday night) if the last success was 5+ days ago, or any night 8+ days after the last success. Two failed attempts pause it for 6 days. Skipped (and due again next night) when the nightly is still running at 04:30 ET. `SKILLMAXX_WEEKLY=0` or `SKILLMAXX_AUTO_PUBLISH=0` in `testing/local.env` turns it off.

**Non-fatal:** it is called with `|| echo`, always exits 0, and has its own time budget (45 min total, 15 min grace on an alarm that kills child processes). A failure never changes the nightly's result or blocks the nightly publish (which already finished).

**State / logs:** `$STATE/weekly-state.json` (last success, failures), `$STATE/weekly-status.json` (per-stage result, PR), the run log `$STATE/logs/run-DATE.log`.

**Tests:** `python3 -m unittest testing.test_weekly` (offline, about 6 seconds).
