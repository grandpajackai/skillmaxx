# SkillMaxx send guard

Everything SkillMaxx sends by email or posts publicly goes through the shared send guard
(standard: grandpajackai/launch-kit `docs/SEND-GUARD-STANDARD.md`; brief: `docs/SEND-GUARD-ROLLOUT.md`,
"Brief for SkillMaxx CEO"). Free, local, stdlib only, no AI at runtime. The guard never sends or posts.

| Part | Where |
|---|---|
| Shared code | `growth/sendguard/`, vendored from launch-kit `sendguard/` (main, v1.0.0). Local patches: `recipient_kind` allowed role inboxes (2026-11-30); `QUOTE_RE` also matches Zoho's `---- On ... wrote ----` reply separator (2026-12-31). Re-vendor carefully. |
| Threaded email replies | `zoho_mail.reply()` POSTs `/messages` as a new message (no `action=reply`). Zoho's reply action appends the quoted thread after the pre-send check; the documented Send Email API has no In-Reply-To field. The guard therefore checks the body Zoho will send. Threading uses the Re: subject. |
| SkillMaxx wiring | `growth/guardlib.py` (email gate, social gate, combined status) |
| Email rules | `growth/guard/sendguard.json` (kind email). Postal address injected at runtime from `growth/outreach/config.env` and matched exactly |
| Social rules | `growth/guard/social.json` (kind post). Channels: `bluesky`, `buffer:x`, `buffer:linkedin` only |
| Gate, email | `growth/scripts/zoho_mail.py` `send()` / `reply()`: `purpose` is required; the raw Zoho POST refuses unless the gate called it |
| Gate, Bluesky | `growth/social/bluesky_post.py` `post_item()` and `growth/bluesky/bsky_api.py` `Client.create_post()` (posts and replies) |
| Gate, Buffer X/LinkedIn | `growth/scripts/social_guard.py check` before every Buffer `create_post`, `record` after it |
| Gate, weekly enqueue | `growth/scripts/buffer_weekly.py` `enqueue()` checks each Bluesky text at its due time |
| Auditor (read-only) | end of every `growth/outreach/run_day.py` run: `sendguard.tick` reads the Zoho Sent folder and Inbox/Spam bounces (from `audit_from_et`, 2026-11-30) |
| Pause switch | `~/.skillmaxx-guard/email/PAUSED` and `~/.skillmaxx-guard/social/PAUSED` (box: `/home/box/.skillmaxx-guard/`) |
| Mistakes lists | `growth/guard/corpus.json` (email, 41 bad / 10 good), `growth/guard/corpus.social.json` (posts, 12 / 4). Real cases stay in `*.local.json` (gitignored) |
| Self-test | daily inside the run_day tick (box), and daily on the Mac via `growth/scripts/send_guard_mac.py` (also checks `com.gilventures.skillmaxx.nightly` is loaded) |
| HQ status | `growth/guard/status.json` (counts only, written every run_day run, committed by the outreach routine). The Mac nightly's hourly watchdog writes `~/.local/share/skillmaxx/send-guard.json` and every `run_day.py` run on the Mac (queue-empty and outside-window runs too) rewrites it from the LIVE guard files (`send_guard_mac.py --live-guard-state`), so a cleared or new pause shows on HQ within one run, never from an old status.json |
| Tests | `python3 growth/guard/test_guard.py` (no network; fake Zoho HTTP layer and clock) |

## Purposes

`outreach_first`, `outreach_followup`, `outreach_final` (quoted text allowed), `auto_reply` (needs
`--intent interested|question` and `--inbound-file`), `approved_oneoff` (needs `--approval "Brandon's words"`;
the only purpose allowed to a shared inbox or with `--cc`). Every purpose still needs the opt-out line and the
exact postal address.

## Shared inboxes

The standard counts `info@ hello@ sales@ team@ support@ partnerships@ partners@ marketing@ press@ media@ ...`
and every `noreply`-style address as "not a person". `run_day.py` drops them from the queue and records
`needs named contact` in the day's results file; `lib.select_published_contact()` no longer returns them.
**Allowed role inboxes (Brandon, 2026-11-30):** `rules.allowed_role_local_parts` in `sendguard.json` lets sponsor role inboxes through (partnerships, partners, collaborations, collab, sponsorships, sponsors and singulars). `run_day.py` sends them after named contacts (`rank_jobs`), and `lib.select_published_contact()` only picks one when no named person is published. A no-reply tag anywhere in the local part (`partners+noreply@`) counts as automated. This needed a small local patch to the vendored `sendguard/rules.py` (`recipient_kind(..., allowed_roles)` returns `role`; `check_recipient` reads the new key); without the key the behaviour is identical to launch-kit v1.0.0. Upstream it to launch-kit.

## Pacing fix (Nov 25-27 incident)

`run_day.py` used to sleep 20-60 minutes between sends inside one long process. The agent executor died
mid-sleep on Nov 25, 26 and 27, and each restart sent at once, so Nov 27 sends went out 5-9 minutes apart.
Now each run sends **at most one** email and exits; the last send time is persisted
(`~/.skillmaxx-guard/outreach_pacing.json`, written *before* the API call, plus `sent_at` in the results files);
a run refuses inside 15 minutes of the last send or before the random 15-25 minute gap picked at that send
(a 90-second slack covers send duration and launchd jitter);
`/tmp/skillmaxx_outreach.lock` holds a flock plus `{"pid", "started_et", "host"}` and a lock older than 20
minutes is reported as STALE (exit 3). The guard's own `min_minutes_between_sends: 15` is a second floor.
The bounce/complaint auto-pause is unchanged: the read-only auditor trips the pause switch on a rule
violation, or on 3 bounces or 3 send/post errors in 24 hours (`auditor.bounce_spike` / `error_spike`).
Bounce pauses: the SkillMaxx CEO agent recovers under outreach-list-hygiene-and-bounce-recovery section B (see sendguard/recovery.py); Brandon only when recovery flags "needs Brandon".

## Commands (from `growth/`)

```bash
python3 -m sendguard status --project .                     # email guard state (counts only)
python3 -m sendguard corpus --project .                     # replay the email mistakes list
python3 -m sendguard pause  --project . --reason "checking copy"
python3 -m sendguard resume --project . --approval "Brandon: resume sponsor email, 11/30 9:10 AM"
python3 -m sendguard suppress someone@example.com --declined --project .
python3 scripts/social_guard.py check --channel buffer:x --text-file post.txt --queued 4
```

Bounce pauses are recovered by the SkillMaxx CEO agent under outreach-list-hygiene-and-bounce-recovery section B (re-verify + COO sign-off); Brandon only when recovery flags "needs Brandon". The approval text is logged. Clearing an alert never resumes.
