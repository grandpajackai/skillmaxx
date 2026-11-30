#!/bin/bash
# Runs the hourly Mac nightly (com.gilventures.skillmaxx.nightly) from a fresh, auto-updating checkout of
# master, so newer master scripts (e.g. the PR #178 send-guard status copy) run without moving the trial
# checkout. Everything else the nightly does is unchanged:
#   - SKILLMAXX_PRIMARY stays the old checkout (it owns the disposable work/ worktree, local.env,
#     node_modules and .venv); the work/ tree is only touched by local_nightly.sh exactly as before.
#   - Same label, same schedule, same log paths, same WorkingDirectory: install edits only the
#     ProgramArguments and adds SKILLMAXX_PRIMARY to the existing plist (a backup is kept).
#
#   nightly_launcher.sh run          what launchd runs: fast-forward the scripts checkout (best effort),
#                                    then exec mac_nightly.sh local --launchd from it
#   nightly_launcher.sh install      SKILLMAXX_NIGHTLY_MOVE=yes; Mac only; backs up and repoints the plist
#   nightly_launcher.sh rollback     restores the newest backup plist and reloads it
#   nightly_launcher.sh sync-once    runs only the send-guard status copy once (no tests, no alerts)
#   nightly_launcher.sh status       read-only
# Never sets SKILLMAXX_PRODUCTION or SKILLMAXX_ALLOW_PUSH. Never sends email or posts.
set -u
LABEL=com.gilventures.skillmaxx.nightly
STATE=${SKILLMAXX_STATE:-$HOME/.local/share/skillmaxx}
SRC=${SKILLMAXX_NIGHTLY_SRC:-$STATE/nightly-src}
BIN=$STATE/nightly-bin
BACKUP=$STATE/backup
REPO_URL=${SKILLMAXX_NIGHTLY_REPO_URL:-https://github.com/grandpajackai/skillmaxx.git}
PLIST=${SKILLMAXX_LAUNCHAGENTS:-$HOME/Library/LaunchAgents}/$LABEL.plist
export PYTHONDONTWRITEBYTECODE=1
unset SKILLMAXX_PRODUCTION SKILLMAXX_ALLOW_PUSH
py=python3; [ -x /opt/homebrew/bin/python3 ] && py=/opt/homebrew/bin/python3
is_mac() { [ "$(uname -s)" = Darwin ] || [ "${SKILLMAXX_LAUNCHER_TEST:-}" = 1 ]; }
say() { echo "nightly launcher: $*"; }

update_src() {
  if [ ! -d "$SRC/.git" ]; then
    mkdir -p "$(dirname "$SRC")"
    git clone -q --branch master "$REPO_URL" "$SRC" || return 1
  fi
  GIT_TERMINAL_PROMPT=0 git -C "$SRC" fetch -q origin "+refs/heads/master:refs/remotes/origin/master" || return 1
  git -C "$SRC" checkout -q master 2>/dev/null || return 1
  git -C "$SRC" merge -q --ff-only origin/master || return 1
}

primary_from_plist() {   # the checkout the current plist runs (old layout) or already points at (new layout)
  "$py" - "$PLIST" <<'PY'
import plistlib, sys, os
try:
    d = plistlib.load(open(sys.argv[1], "rb"))
except Exception:
    sys.exit(1)
env = d.get("EnvironmentVariables") or {}
if env.get("SKILLMAXX_PRIMARY"):
    print(env["SKILLMAXX_PRIMARY"]); sys.exit(0)
for a in d.get("ProgramArguments") or []:
    if a.endswith("/testing/mac_nightly.sh"):
        print(os.path.dirname(os.path.dirname(a))); sys.exit(0)
sys.exit(1)
PY
}

cmd_run() {
  [ -n "${SKILLMAXX_PRIMARY:-}" ] || { say "SKILLMAXX_PRIMARY is not set; refusing"; exit 2; }
  if update_src; then say "scripts checkout at $(git -C "$SRC" log -1 --format=%h) (origin/master)"
  else say "could not fast-forward $SRC; running the scripts already there"; fi
  [ -f "$SRC/testing/mac_nightly.sh" ] || { say "no scripts checkout at $SRC"; exit 2; }
  [ "$#" -gt 0 ] || set -- --launchd
  exec /bin/bash "$SRC/testing/mac_nightly.sh" local "$@"
}

render_plist() {   # $1 = existing plist, $2 = primary; prints the repointed plist
  "$py" - "$1" "$2" "$BIN/nightly_launcher.sh" <<'PY'
import plistlib, sys
src, primary, launcher = sys.argv[1:]
d = plistlib.load(open(src, "rb"))
args = d.get("ProgramArguments") or []
extra = [a for a in args[2:] if a not in ("local",)] if args[1:2] and args[1].endswith("mac_nightly.sh") else args[3:]
d["ProgramArguments"] = ["/bin/bash", launcher, "run"] + (extra or ["--launchd"])
env = dict(d.get("EnvironmentVariables") or {})
env["SKILLMAXX_PRIMARY"] = primary
for k in ("SKILLMAXX_PRODUCTION", "SKILLMAXX_ALLOW_PUSH"):
    env.pop(k, None)
d["EnvironmentVariables"] = env
sys.stdout.buffer.write(plistlib.dumps(d))
PY
}

cmd_install() {
  is_mac || { say "install is Mac only"; exit 2; }
  [ "${SKILLMAXX_NIGHTLY_MOVE:-}" = yes ] || { say "install needs SKILLMAXX_NIGHTLY_MOVE=yes"; exit 2; }
  [ -f "$PLIST" ] || { say "no existing $PLIST to repoint"; exit 1; }
  primary=$(primary_from_plist) || { say "could not read the current checkout from $PLIST"; exit 1; }
  [ -d "$primary/.git" ] || [ -f "$primary/.git" ] || { say "current checkout $primary is not a git checkout"; exit 1; }
  update_src || { say "could not clone/fast-forward $SRC from origin/master"; exit 1; }
  mkdir -p "$BIN" "$BACKUP"
  stamp=$(date +%Y%m%d-%H%M%S)
  cp -p "$PLIST" "$BACKUP/$LABEL.plist.$stamp" || { say "backup failed"; exit 1; }
  say "backup: $BACKUP/$LABEL.plist.$stamp"
  cp "$SRC/testing/nightly_launcher.sh" "$BIN/nightly_launcher.sh" && chmod 755 "$BIN/nightly_launcher.sh"
  render_plist "$PLIST" "$primary" > "$PLIST.new" || { rm -f "$PLIST.new"; say "render failed"; exit 1; }
  if command -v plutil >/dev/null; then plutil -lint "$PLIST.new" >/dev/null || { rm -f "$PLIST.new"; say "new plist failed plutil -lint"; exit 1; }; fi
  mv "$PLIST.new" "$PLIST"
  if command -v launchctl >/dev/null && [ "$(uname -s)" = Darwin ]; then
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" || { say "bootstrap failed; rolling back"; cmd_rollback; exit 1; }
  fi
  say "repointed $LABEL: scripts from $SRC (master $(git -C "$SRC" log -1 --format=%h)), primary $primary"
}

cmd_rollback() {
  is_mac || { say "rollback is Mac only"; exit 2; }
  last=$(ls -1t "$BACKUP/$LABEL.plist."* 2>/dev/null | head -n1)
  [ -n "$last" ] || { say "no backup plist in $BACKUP"; exit 1; }
  cp -p "$last" "$PLIST"
  if [ "$(uname -s)" = Darwin ]; then
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" || { say "bootstrap of the restored plist failed"; exit 1; }
  fi
  say "restored $last"
}

cmd_sync_once() {
  primary=${SKILLMAXX_PRIMARY:-$(primary_from_plist)} || { say "no primary checkout"; exit 1; }
  SKILLMAXX_PRIMARY="$primary" bash "$SRC/testing/local_nightly.sh" --send-guard-sync-only
}

cmd_status() {
  echo "plist: $PLIST"
  primary_from_plist >/dev/null 2>&1 && echo "primary checkout: $(primary_from_plist)"
  "$py" -c 'import plistlib,sys; d=plistlib.load(open(sys.argv[1],"rb")); print("program:", " ".join(d.get("ProgramArguments") or []))' "$PLIST" 2>/dev/null
  [ -d "$SRC/.git" ] && echo "scripts checkout: $SRC @ $(git -C "$SRC" log -1 --format='%h %cd' --date=iso)"
  ls -1t "$BACKUP/$LABEL.plist."* 2>/dev/null | head -n1 | sed 's/^/newest backup: /'
  if [ "$(uname -s)" = Darwin ]; then
    launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null | grep -E '^\s*(state|path|runs|last exit code) =' || echo "launchctl: not loaded"
  fi
  return 0
}

case "${1:-}" in
  run) shift; cmd_run "$@" ;;
  install) cmd_install ;;
  rollback) cmd_rollback ;;
  sync-once) cmd_sync_once ;;
  status) cmd_status ;;
  *) echo "usage: $0 {run|install|rollback|sync-once|status}"; exit 2 ;;
esac
