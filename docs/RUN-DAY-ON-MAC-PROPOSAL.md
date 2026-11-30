# Proposal: run the daily sponsor emails on Brandon's Mac (no Grok)

Status (2026-11-30, ~11 AM ET): **script and LaunchAgent template merged, NOT installed.** Brandon OK'd building it (via COO, 10:04 AM ET) on the condition that every step is proven with evidence. Nothing is loaded on the Mac and no credentials were copied. See "Built" at the end for the exact pieces, the cutover and the rollback.

**Why.** Today `growth/outreach/run_day.py` runs inside a Grok routine on the box. That costs Grok credits on every wake, and the Nov 25-27 restarts happened because the agent executor died mid-run. After the send-guard change, each run sends at most one email and exits, so the job is a good fit for a plain scheduler with no AI in the loop.

**What runs where.**
- *Mac:* a new LaunchAgent `com.gilventures.skillmaxx.outreach` runs `run_day.py --date today` every 30 minutes, 9:00 AM-4:30 PM ET, Monday-Friday. It runs from its own clean checkout of `origin/master`, under `~/.local/share/skillmaxx/outreach` (not the nightly's work tree). Each wake sends one email or none, then exits. The script itself still refuses anything outside 9-5 ET weekdays, inside 20 minutes of the last send, or over the daily cap (20 while a bounce is under 7 days old).
- *Box / Grok:* still picks and researches the queue (`queue-YYYY-MM-DD/jobs.json`, `fu.json`), reads replies, and updates `PIPELINE.csv`. It stops sending email.

**Secrets on the Mac (names only).** `zoho_skillmaxx.json`, which holds the Zoho client_id, client_secret and refresh_token. It lives in `~/.skillmaxx-secrets/` with mode 600 and is pointed to by `ZOHO_CREDS`. Also `ZOHO_ACCOUNT_ID`, which is not secret. The postal address is already committed in `growth/outreach/config.env`. No other keys are needed: no Buffer, Bluesky, Beehiiv or webhook values.

**Safety net.** Every email goes through the send guard inside `zoho_mail.send()`:
- It checks the purpose, a person's inbox (never info@ or hello@), the opt-out line, the exact postal address, the 20-minute floor, the caps, and never sending twice.
- It holds everything if `~/.skillmaxx-guard/email/PAUSED` exists.

At the end of every run, the read-only auditor re-reads the Zoho Sent folder and bounces. It pauses all sending by itself if anything broke the rules, or if 3 bounces land within 24 hours. Only Brandon resumes. The Mac's hourly nightly watchdog already copies the guard status into HQ, and on the Mac that status is local, so it no longer has to go through git. The daily self-test would add the new LaunchAgent to its "must be loaded on weekdays" list.

**Logging and results.** Each run writes `growth/outreach/sent/DATE-email-results.json` and `growth/guard/status.json` in the outreach checkout and appends one line to `~/.local/share/skillmaxx/logs/outreach-DATE.log`. After the 4:30 PM run, the job commits those two files on a branch and opens a small data-only PR, the same way the nightly publish already does. The box CEO routine then reads them to update `PIPELINE.csv` and STATUS.md. A Telegram line goes out only when the guard stops sending.

**What Brandon does once.**
1. OK the plan.
2. Copy `zoho_skillmaxx.json` into `~/.skillmaxx-secrets/` on the Mac with mode 600, using a file copy, not chat.
3. Run `growth/outreach/mac_outreach.sh install`. That script is still to be written and reviewed in a PR. It loads the LaunchAgent and prints the schedule.
4. Tell the CEO bot to stop the Grok outreach routine.

**Risks.**
- If the Mac is asleep or offline, nothing gets sent. That fails safe, and the watchdog alerts when no run happens on a weekday.
- Two senders at once (box and Mac) could double-send, because their pacing files live on different machines. The Grok sending routine has to be switched off the same day the Mac goes live. As a backstop, the Mac job also reads today's results file from origin and refuses to send within 20 minutes of a box send.
- If the Zoho refresh token expires, sending fails closed and the failure shows in HQ.
- The credentials would then sit on a second machine.

**Rollback.** Run `mac_outreach.sh uninstall` (or `launchctl bootout gui/$UID/com.gilventures.skillmaxx.outreach`), delete the Mac copy of `zoho_skillmaxx.json`, and turn the Grok routine `skillmaxx-daily-sponsor-outreach` back on at the 30-minute weekday cadence. No data migration is needed; the queue and results files stay where they are.


## Built (2026-11-30)

- `growth/outreach/mac_outreach.sh` with `status` (read-only), `dry-run` (creds file present + mode 600, fast-forward its own checkout, one read-only Zoho Sent listing, `run_day.py --dry-run`, ends with `DRY RUN PASS`), `install` (Brandon only, needs `MAC_OUTREACH_CONFIRM=install`; runs the dry run first, copies the script to `~/.local/share/skillmaxx/outreach-bin/`, renders the plist, `plutil -lint`, `launchctl bootstrap gui/$UID`), `uninstall` (bootout + remove plist; keeps state, logs, checkout) and `run` (what launchd calls).
- `growth/outreach/com.gilventures.skillmaxx.outreach.plist.template`: 80 `StartCalendarInterval` slots (Mon-Fri, 9:00 ... 4:30 PM, every 30 min, Mac local time = ET), `RunAtLoad` false, logs to `~/.local/share/skillmaxx/logs/outreach-launchd.log`. No secrets in the plist.
- Mac layout: checkout `~/.local/share/skillmaxx/outreach` (fast-forward only, fails closed); results + status `~/.local/share/skillmaxx/outreach-state/` (outside the checkout); Mac pause flag + pacing `~/.skillmaxx-guard/email/PAUSED`, `~/.skillmaxx-guard/outreach_pacing.json`; per-day log `~/.local/share/skillmaxx/logs/outreach-DATE.log`; creds `~/.skillmaxx-secrets/zoho_skillmaxx.json` (mode 600, existence/mode checked only).

**Box and Mac can't both send.** One committed file, `growth/outreach/SENDER`, names the only machine allowed to send (`box` today). `run_day.py` on any host refuses unless SENDER names that host, and holds when SENDER is missing. The Mac additionally holds while the box's committed guard status (`growth/guard/status.json`) says paused, so a box pause stops both; the Mac's own auditor pauses the Mac via its own PAUSED flag. On the Mac, today's committed box results are folded in (marked `from_repo`), so the daily cap, the never-twice check and the 20-minute floor count box sends from the same day.

**Cutover (all on one day, in this order):** Brandon copies the creds file (mode 600) → `mac_outreach.sh install` → `launchctl print` shows the job → `mac_outreach.sh dry-run` prints `DRY RUN PASS` → the box guard is resumed by Brandon and its committed status shows not paused → a one-line PR sets `growth/outreach/SENDER` to `mac` → the Grok routine `skillmaxx-daily-sponsor-outreach` is paused → first Mac send shows in the log, the Mac results file and Zoho Sent.

**Rollback:** `bash ~/.local/share/skillmaxx/outreach-bin/mac_outreach.sh uninstall` (or `launchctl bootout gui/$(id -u)/com.gilventures.skillmaxx.outreach` and delete the plist) → PR setting `growth/outreach/SENDER` back to `box` → copy the Mac's `outreach-state/sent/DATE-email-results.json` rows into the repo results file so the box doesn't re-send → resume the Grok routine → optionally delete the Mac creds file. Until SENDER says `mac`, an installed Mac job only logs `hold: sender of record is 'box'` and sends nothing.
