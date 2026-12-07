#!/bin/bash
# SkillMaxx sponsor email sender on Brandon's Mac (LaunchAgent com.gilventures.skillmaxx.outreach).
#
#   mac_outreach.sh status     read-only: job loaded?, checkout, sender of record, pauses, pacing, today's sends
#   mac_outreach.sh dry-run    guarded dry run: creds file + mode, checkout, read-only Zoho check, run_day --dry-run
#   mac_outreach.sh install    Brandon only: needs MAC_OUTREACH_CONFIRM=install; loads the LaunchAgent
#   mac_outreach.sh uninstall  unloads the LaunchAgent and removes its plist (keeps state, logs, checkout)
#   mac_outreach.sh run        what launchd runs: fast-forward the checkout, then run_day.py (ONE send at most)
#
# Box and Mac can't both send: run_day.py only sends when the committed growth/outreach/SENDER names this
# host ("mac" here), and it also holds while the box's committed guard status (growth/guard/status.json)
# says paused. Installing the job does NOT flip SENDER; that is a separate one-line PR on cutover day.
# Never prints credential contents. Never sets SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH.
set -u

LABEL="com.gilventures.skillmaxx.outreach"
REPO_URL="${MAC_OUTREACH_REPO_URL:-https://github.com/grandpajackai/skillmaxx.git}"
BASE="${MAC_OUTREACH_BASE:-$HOME/.local/share/skillmaxx}"
CHECKOUT="$BASE/outreach"                 # its own checkout; never the nightly's work/ tree
STATE="$BASE/outreach-state"              # results + status live here (outside the checkout)
BIN="$BASE/outreach-bin"                  # launchd runs a copy, so a git update can't change a running script
LOGS="$BASE/logs"
GUARD_STATE="${SKILLMAXX_GUARD_STATE:-$HOME/.skillmaxx-guard}"   # Mac's own PAUSED flag + pacing
CREDS="${ZOHO_CREDS:-$HOME/.skillmaxx-secrets/zoho_skillmaxx.json}"
PLIST="${MAC_OUTREACH_LAUNCHAGENTS:-$HOME/Library/LaunchAgents}/$LABEL.plist"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="$HERE/$LABEL.plist.template"
[ -f "$TEMPLATE" ] || TEMPLATE="$CHECKOUT/growth/outreach/$LABEL.plist.template"

export SKILLMAXX_OUTREACH_HOST=mac
export SKILLMAXX_GUARD_STATE="$GUARD_STATE"
export SKILLMAXX_OUTREACH_PACING="$GUARD_STATE/outreach_pacing.json"
export SKILLMAXX_OUTREACH_SENT_DIR="$STATE/sent"
export SKILLMAXX_GUARD_STATUS_OUT="$STATE/status.json"
export SKILLMAXX_OUTREACH_LOCK="$STATE/outreach.lock"
export ZOHO_CREDS="$CREDS"
export PYTHONDONTWRITEBYTECODE=1   # keep the checkout clean so fast-forward never fails
unset SKILLMAXX_PRODUCTION SKILLMAXX_ALLOW_PUSH

ts() { TZ=America/New_York date '+%Y-%m-%d %H:%M:%S %Z'; }
today() { TZ=America/New_York date '+%Y-%m-%d'; }
log() { mkdir -p "$LOGS"; echo "$(ts) $*" | tee -a "$LOGS/outreach-$(today).log"; }
die() { log "HOLD: $*"; exit "${2:-1}"; }
is_mac() { [ "$(uname -s)" = "Darwin" ] || [ "${MAC_OUTREACH_TEST:-}" = "1" ]; }

file_mode() { if [ "$(uname -s)" = "Darwin" ]; then stat -f '%Lp' "$1"; else stat -c '%a' "$1"; fi 2>/dev/null; }

creds_ok() {   # existence and mode only; never reads the contents
  [ -f "$CREDS" ] || { echo "credentials file missing ($CREDS)"; return 1; }
  local m; m="$(file_mode "$CREDS")"
  [ "$m" = "600" ] || { echo "credentials file mode is $m, must be 600"; return 1; }
  echo "credentials file present, mode 600"
}

update_checkout() {
  if [ ! -d "$CHECKOUT/.git" ]; then
    mkdir -p "$(dirname "$CHECKOUT")"
    git clone -q --branch master "$REPO_URL" "$CHECKOUT" || return 1
  fi
  git -C "$CHECKOUT" fetch -q origin master || return 1
  git -C "$CHECKOUT" checkout -q master 2>/dev/null || return 1
  git -C "$CHECKOUT" merge -q --ff-only origin/master || return 1   # never rewrites; fails closed if diverged
}

sender() { head -n1 "$CHECKOUT/growth/outreach/SENDER" 2>/dev/null | tr -d '[:space:]'; }

cmd_render_plist() {   # prints the plist for this HOME (used by install and the tests)
  sed "s#__HOME__#$HOME#g" "$TEMPLATE"
}

cmd_status() {
  echo "== SkillMaxx Mac outreach status ($(ts))"
  echo "mac timezone: $(readlink /etc/localtime 2>/dev/null | sed 's#.*zoneinfo/##')"
  if [ -f "$PLIST" ]; then echo "plist: $PLIST"; else echo "plist: not installed"; fi
  if is_mac && command -v launchctl >/dev/null; then
    if launchctl print "gui/$(id -u)/$LABEL" >/tmp/smx_outreach_lp.$$ 2>&1; then
      echo "launchctl: LOADED"; grep -E '^\s*(state|runs|last exit code|path) =' /tmp/smx_outreach_lp.$$ | sed 's/^/  /'
    else echo "launchctl: not loaded"; fi
    rm -f /tmp/smx_outreach_lp.$$
  fi
  if [ -d "$CHECKOUT/.git" ]; then
    echo "checkout: $CHECKOUT @ $(git -C "$CHECKOUT" log -1 --format='%h %cd' --date=iso 2>/dev/null)"
    echo "sender of record (growth/outreach/SENDER): $(sender || true)"
    python3 - "$CHECKOUT/growth/guard/status.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
    print(f"box guard (committed): state={d.get('state')} paused={d.get('paused')} updated={d.get('updated_et')}")
except Exception as e:
    print(f"box guard (committed): unreadable ({type(e).__name__})")
PY
  else echo "checkout: missing ($CHECKOUT)"; fi
  echo "creds: $(creds_ok)"
  if [ -f "$GUARD_STATE/email/PAUSED" ]; then echo "mac guard: PAUSED (CEO agent recovers under section B; see recovery.json)"; else echo "mac guard: not paused"; fi
  python3 - "$GUARD_STATE/outreach_pacing.json" "$STATE/sent/$(today)-email-results.json" <<'PY'
import json, sys
try:
    p = json.load(open(sys.argv[1])); print(f"pacing: last_attempt={p.get('last_attempt_at')} last_sent={p.get('last_sent_at')} next_not_before={p.get('next_not_before')}")
except Exception:
    print("pacing: no pacing file yet")
try:
    r = json.load(open(sys.argv[2]))
    mine = [x for x in r.get("sent", []) if not x.get("from_repo")]
    print(f"today: {len(mine)} sent by the Mac; last run: {(r.get('runs') or [{}])[-1].get('result')}")
    for x in mine[-3:]:
        print(f"  {x.get('sent_at')} {x.get('company')} HTTP {x.get('http')} zoho {x.get('zoho_messageId')}")
except Exception:
    print("today: no Mac results file yet")
PY
  [ -f "$LOGS/outreach-$(today).log" ] && { echo "log (last 5):"; tail -n 5 "$LOGS/outreach-$(today).log" | sed 's/^/  /'; }
  return 0
}

cmd_dry_run() {
  is_mac || die "not a Mac"
  local c; c="$(creds_ok)" || die "$c"
  log "creds: $c"
  update_checkout || die "could not update $CHECKOUT from origin/master (fast-forward only)"
  log "checkout: $(git -C "$CHECKOUT" log -1 --format=%h) (origin/master)"
  mkdir -p "$STATE/sent" "$GUARD_STATE"
  ( cd "$CHECKOUT/growth/scripts" && python3 -c '
import zoho_mail as z
n = len(z.list_folder("Sent", limit=1) or [])
print(f"zoho read-only check: OK ({n} message listed)")' ) 2>&1 | tail -n 1 | tee -a "$LOGS/outreach-$(today).log" | grep -q "^zoho read-only check: OK" \
    || die "Zoho read-only check failed (token or account)"
  ( cd "$CHECKOUT" && python3 growth/outreach/run_day.py --dry-run ) 2>&1 | tee -a "$LOGS/outreach-$(today).log"
  [ "${PIPESTATUS[0]}" = "0" ] || die "run_day --dry-run failed"
  log "DRY RUN PASS (no email sent). Sender of record: $(sender)."
}

cmd_run() {
  is_mac || die "not a Mac"
  local c; c="$(creds_ok)" || die "$c"
  update_checkout || die "could not update $CHECKOUT from origin/master (fast-forward only)"
  [ "$(sender)" = "mac" ] || { log "hold: sender of record is '$(sender)', not mac (no email)"; exit 0; }
  mkdir -p "$STATE/sent" "$GUARD_STATE"
  log "run start @ $(git -C "$CHECKOUT" log -1 --format=%h)"
  ( cd "$CHECKOUT" && python3 growth/outreach/run_day.py ) >>"$LOGS/outreach-$(today).log" 2>&1
  local rc=$?
  log "run end rc=$rc: $(grep '"run"' "$LOGS/outreach-$(today).log" | tail -n1)"
  exit $rc
}

cmd_install() {
  is_mac || die "install is Mac only"
  [ "${MAC_OUTREACH_CONFIRM:-}" = "install" ] || die "install needs MAC_OUTREACH_CONFIRM=install (Brandon only)"
  cmd_dry_run || exit 1
  mkdir -p "$BIN" "$LOGS" "$(dirname "$PLIST")"
  cp "$CHECKOUT/growth/outreach/mac_outreach.sh" "$BIN/mac_outreach.sh"
  cp "$CHECKOUT/growth/outreach/$LABEL.plist.template" "$BIN/$LABEL.plist.template"
  chmod 755 "$BIN/mac_outreach.sh"
  TEMPLATE="$BIN/$LABEL.plist.template" cmd_render_plist >"$PLIST"
  plutil -lint "$PLIST" || die "plist failed plutil -lint"
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$PLIST" || die "launchctl bootstrap failed"
  log "installed $LABEL (every 15 min, 9:00 AM-4:45 PM ET weekdays). It sends only after SENDER is flipped to mac."
  launchctl print "gui/$(id -u)/$LABEL" | grep -E '^\s*(state|path|runs) ='
}

cmd_uninstall() {
  is_mac || die "uninstall is Mac only"
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && log "unloaded $LABEL" || log "$LABEL was not loaded"
  rm -f "$PLIST" "$BIN/mac_outreach.sh" "$BIN/$LABEL.plist.template"
  log "removed plist. Kept $STATE, $LOGS and $CHECKOUT. Flip growth/outreach/SENDER back to box before the Grok routine resumes."
}

case "${1:-}" in
  status) cmd_status ;;
  dry-run) cmd_dry_run ;;
  run) cmd_run ;;
  install) cmd_install ;;
  uninstall) cmd_uninstall ;;
  render-plist) cmd_render_plist ;;
  *) echo "usage: $0 {status|dry-run|install|uninstall|run}"; exit 2 ;;
esac
