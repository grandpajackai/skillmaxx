#!/bin/bash
# Installer for the Monday SkillMaxx pipeline-count LaunchAgent (com.gilventures.skillmaxx.pipeline-weekly, 8 AM ET).
#   pipeline_weekly.sh render-plist   print the plist for this HOME
#   pipeline_weekly.sh install        copy the runner to pipeline-weekly-bin, write + load the plist
#   pipeline_weekly.sh uninstall      unload and remove the plist and the bin copy (keeps reports)
#   pipeline_weekly.sh dry-run        print today's count, write nothing
#   pipeline_weekly.sh run            what launchd runs: fast-forward the outreach checkout, write the count, notify
# Writes files and a local notification only. Never emails, posts, calls a webhook, or deletes.
# Never sets SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH. Never touches ~/.local/share/skillmaxx/work.
set -u
LABEL="com.gilventures.skillmaxx.pipeline-weekly"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="${PIPELINE_WEEKLY_BASE:-$HOME/.local/share/skillmaxx}"
BIN="$BASE/pipeline-weekly-bin"
CHECKOUT="${PIPELINE_WEEKLY_CHECKOUT:-$BASE/outreach}"
PLIST="${PIPELINE_WEEKLY_LAUNCHAGENTS:-$HOME/Library/LaunchAgents}/$LABEL.plist"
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
  local py="$BIN/pipeline_weekly.py"
  [ -f "$py" ] || py="$HERE/pipeline_weekly.py"
  python3 "$py" --checkout "$CHECKOUT" --out-dir "$BASE/pipeline-weekly" "$@"
}

case "${1:-}" in
  render-plist) sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" ;;
  dry-run)
    [ -f "$CHECKOUT/growth/sponsors/PIPELINE.csv" ] || { echo "checkout with PIPELINE.csv required"; exit 1; }
    run_py --dry-run ;;
  install)
    is_mac || { echo "install is Mac only"; exit 1; }
    mkdir -p "$BIN" "$BASE/logs" "$BASE/pipeline-weekly" "$(dirname "$PLIST")"
    cp "$HERE/pipeline_weekly.py" "$BIN/pipeline_weekly.py"
    cp "$HERE/pipeline_weekly.sh" "$BIN/pipeline_weekly.sh"
    cp "$HERE/$LABEL.plist.template" "$BIN/$LABEL.plist.template"
    chmod 755 "$BIN/pipeline_weekly.sh"
    sed "s#__HOME__#$HOME#g" "$HERE/$LABEL.plist.template" > "$PLIST"
    plutil -lint "$PLIST" || exit 1
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" || exit 1
    echo "installed $LABEL: Mondays 8:00 AM Mac time (America/New_York), files + notification only"
    launchctl print "gui/$(id -u)/$LABEL" | grep -E '^\s*(state|path|runs) =' ;;
  uninstall)
    is_mac || { echo "uninstall is Mac only"; exit 1; }
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && echo "unloaded $LABEL" || echo "$LABEL was not loaded"
    rm -f "$PLIST" "$BIN/pipeline_weekly.py" "$BIN/pipeline_weekly.sh" "$BIN/$LABEL.plist.template"
    echo "removed plist; reports kept in $BASE/pipeline-weekly" ;;
  run)
    if [ "${PIPELINE_WEEKLY_SKIP_FETCH:-}" != "1" ]; then
      update_checkout || { echo "could not update $CHECKOUT from origin/master (fast-forward only)"; exit 1; }
    fi
    run_py --notify ;;
  *) echo "usage: $0 {render-plist|install|uninstall|dry-run|run}"; exit 2 ;;
esac
