#!/bin/bash
# Installer for the daily SkillMaxx intake digest LaunchAgent (com.gilventures.skillmaxx.intake-digest, 8 AM ET).
#   intake_digest.sh render-plist   print the plist for this HOME
#   intake_digest.sh install        copy intake_digest.py to intake-digest-bin, write + load the plist
#   intake_digest.sh uninstall      unload and remove the plist and the bin copy (keeps reports)
#   intake_digest.sh dry-run        today's summary on screen, writes nothing
# Never sends email, never deletes intake records, never prints the read token.
set -u
LABEL="com.gilventures.skillmaxx.intake-digest"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${INTAKE_DIGEST_BASE:-$HOME/.local/share/skillmaxx}"
BIN="$BASE/intake-digest-bin"
PLIST="${INTAKE_DIGEST_LAUNCHAGENTS:-$HOME/Library/LaunchAgents}/$LABEL.plist"
ENVF="${INTAKE_DIGEST_ENV:-$HOME/.skillmaxx-secrets/intake.env}"
case "${1:-}" in
  render-plist) sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" ;;
  dry-run) exec python3 "$HERE/intake_digest.py" --dry-run --env "$ENVF" ;;
  install)
    [ "$(uname -s)" = Darwin ] || { echo "install is Mac only"; exit 1; }
    [ -f "$ENVF" ] || { echo "intake read token file missing ($ENVF)"; exit 1; }
    [ "$(stat -f '%Lp' "$ENVF")" = 600 ] || { echo "$ENVF must be mode 600"; exit 1; }
    mkdir -p "$BIN" "$BASE/logs" "$(dirname "$PLIST")"
    cp "$HERE/intake_digest.py" "$BIN/intake_digest.py"
    sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" > "$PLIST"
    plutil -lint "$PLIST" || exit 1
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" || exit 1
    echo "installed $LABEL: daily 8:00 AM Mac time (America/New_York), read-only"
    launchctl print "gui/$(id -u)/$LABEL" | grep -E '^\s*(state|path|runs) =' ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && echo "unloaded $LABEL" || echo "$LABEL was not loaded"
    rm -f "$PLIST" "$BIN/intake_digest.py"; echo "removed plist; reports kept in $BASE/intake-digest" ;;
  *) echo "usage: $0 {render-plist|install|uninstall|dry-run}"; exit 2 ;;
esac
