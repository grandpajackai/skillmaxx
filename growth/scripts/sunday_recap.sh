#!/bin/bash
# Installer for the Sunday SkillMaxx recap LaunchAgent (com.gilventures.skillmaxx.sunday-recap, 6 PM ET).
#   sunday_recap.sh render-plist   print the plist for this HOME
#   sunday_recap.sh install        copy the runner to recap-bin, write + load the plist
#   sunday_recap.sh uninstall      unload and remove the plist and the bin copy (keeps reports)
#   sunday_recap.sh dry-run        run prep.py recap, print it, write nothing
#   sunday_recap.sh run            what launchd runs: fast-forward the outreach checkout, write the recap, notify
# Writes files and a local notification only. Never emails, posts, calls a webhook, or deletes.
# Never sets SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH. Never touches ~/.local/share/skillmaxx/work.
set -u
LABEL="com.gilventures.skillmaxx.sunday-recap"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${SUNDAY_RECAP_BASE:-$HOME/.local/share/skillmaxx}"
BIN="$BASE/recap-bin"
CHECKOUT="${SUNDAY_RECAP_CHECKOUT:-$BASE/outreach}"
PLIST="${SUNDAY_RECAP_LAUNCHAGENTS:-$HOME/Library/LaunchAgents}/$LABEL.plist"
REPO_URL="${SUNDAY_RECAP_REPO_URL:-https://github.com/grandpajackai/skillmaxx.git}"
unset SKILLMAXX_PRODUCTION SKILLMAXX_ALLOW_PUSH
export PYTHONDONTWRITEBYTECODE=1

is_mac() { [ "$(uname -s)" = "Darwin" ]; }

update_checkout() {
  case "$(cd "$CHECKOUT" 2>/dev/null && pwd -P)" in
    */.local/share/skillmaxx/work|*/.local/share/skillmaxx/work/*)
      echo "refusing to use the nightly work/ tree ($CHECKOUT)"; return 1 ;;
  esac
  if [ ! -d "$CHECKOUT/.git" ]; then
    echo "checkout missing ($CHECKOUT); the outreach job should have created it"
    return 1
  fi
  git -C "$CHECKOUT" fetch -q origin master || return 1
  git -C "$CHECKOUT" checkout -q master 2>/dev/null || return 1
  git -C "$CHECKOUT" merge -q --ff-only origin/master || return 1
}

run_py() {
  local py="$BIN/sunday_recap.py"
  [ -f "$py" ] || py="$HERE/sunday_recap.py"
  python3 "$py" --checkout "$CHECKOUT" --out-dir "$BASE/recap" "$@"
}

case "${1:-}" in
  render-plist) sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" ;;
  dry-run)
    [ -d "$CHECKOUT/.git" ] || CHECKOUT="${SUNDAY_RECAP_CHECKOUT:-}"
    [ -n "${CHECKOUT:-}" ] && [ -f "$CHECKOUT/growth/prep/prep.py" ] || { echo "checkout with prep.py required"; exit 1; }
    run_py --dry-run ${SUNDAY_RECAP_OFFLINE:+--offline} ;;
  install)
    is_mac || { echo "install is Mac only"; exit 1; }
    mkdir -p "$BIN" "$BASE/logs" "$BASE/recap" "$(dirname "$PLIST")"
    cp "$HERE/sunday_recap.py" "$BIN/sunday_recap.py"
    cp "$HERE/sunday_recap.sh" "$BIN/sunday_recap.sh"
    cp "$HERE/$LABEL.plist.template" "$BIN/$LABEL.plist.template"
    chmod 755 "$BIN/sunday_recap.sh"
    sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" > "$PLIST"
    plutil -lint "$PLIST" || exit 1
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" || exit 1
    echo "installed $LABEL: Sundays 6:00 PM Mac time (America/New_York), files + notification only"
    launchctl print "gui/$(id -u)/$LABEL" | grep -E '^\s*(state|path|runs) =' ;;
  uninstall)
    is_mac || { echo "uninstall is Mac only"; exit 1; }
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && echo "unloaded $LABEL" || echo "$LABEL was not loaded"
    rm -f "$PLIST" "$BIN/sunday_recap.py" "$BIN/sunday_recap.sh" "$BIN/$LABEL.plist.template"
    echo "removed plist; reports kept in $BASE/recap" ;;
  run)
    if [ "${SUNDAY_RECAP_SKIP_FETCH:-}" != "1" ]; then
      update_checkout || { echo "could not update $CHECKOUT from origin/master (fast-forward only)"; exit 1; }
    fi
    run_py --notify ${SUNDAY_RECAP_OFFLINE:+--offline} ;;
  *) echo "usage: $0 {render-plist|install|uninstall|dry-run|run}"; exit 2 ;;
esac
