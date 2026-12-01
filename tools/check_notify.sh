#!/usr/bin/env bash
# Runs check-all in this worktree and leaves a record when it ends, optionally committing on green, so an agent
# starts the check in the background and does other work or ends its turn instead of waiting on it.
#
#   tools/check_notify.sh [--commit MSGFILE] [check_all.sh arguments]   run tools/check_all.sh (light unless --tier),
#                                                                        then write the record; with --commit, on
#                                                                        green, `git add -A` and `git commit -F MSGFILE`
#   tools/check_notify.sh --status            this worktree's latest record, or the running check's pid and log
#   tools/check_notify.sh --wait [--max S]    one wait step (tools/wait_step.sh; 170 s, at most 270 s) on the running check;
#                                             exit 0 with the record when it has ended, 3 while it still runs
#   tools/check_notify.sh --self-test
#
# The record lives in this worktree's git dir (`git rev-parse --git-path check-notify`): `log` (the run's output),
# `pid` (while it runs) and, when it ends, `status`: status (green or failed), exit, tier, tree (the tested tree, on
# green), seconds, commit (the new commit, `none`, or `refused: <why>`), finished and log. The commit is made only
# when the working tree is still the tested tree, and it passes through tools/hooks/pre-commit as any commit does.
# The record's lines and, on failure, the log's last 30 lines are also printed at the end, so the notification of a
# background command carries them. One run at a time per worktree.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

dir="$(git rev-parse --git-path check-notify)"
mkdir -p "$dir"
case "$dir" in /*) ;; *) dir="$(pwd)/$dir" ;; esac

running() { [ -f "$dir/pid" ] && kill -0 "$(cat "$dir/pid")" 2>/dev/null; }
show() {
  if running; then echo "running: pid $(cat "$dir/pid"), log $dir/log"; return 3; fi
  if [ -f "$dir/status" ]; then cat "$dir/status"; return 0; fi
  echo "no check recorded in this worktree"; return 0
}

self_test() {
  local d m bad=() out
  unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR
  d="$(mktemp -d)"; m="$(mktemp)"
  git -C "$d" init -q && git -C "$d" commit -q --allow-empty -m init
  mkdir -p "$d/tools" && cp "$0" tools/wait_step.sh tools/green.sh "$d/tools/"
  # A stand-in check-all: green on the tree when ok exists, failing otherwise.
  cat > "$d/tools/check_all.sh" <<'EOF'
#!/usr/bin/env bash
. tools/green.sh
[ ! -f slow ] || sleep 3
[ -f ok ] || { echo "step x failed"; exit 1; }
echo "check-all green (light tier): tree $(worktree_tree)"
EOF
  chmod +x "$d/tools/"*.sh
  echo msg > "$m"
  out="$(cd "$d" && tools/check_notify.sh --commit "$m" 2>&1)" && bad+=("failing check exited 0") || true
  (cd "$d" && grep -q '^status=failed' "$(git rev-parse --git-path check-notify)/status") || bad+=("failed record: $out")
  echo "$out" | grep -q "step x failed" || bad+=("failure tail not printed")
  touch "$d/ok"
  out="$(cd "$d" && tools/check_notify.sh --commit "$m" 2>&1)" || bad+=("green check exited non-zero: $out")
  echo "$out" | grep -q '^status=green' || bad+=("green record: $out")
  [ "$(git -C "$d" log -1 --format=%s)" = msg ] || bad+=("no commit on green")
  [ -z "$(git -C "$d" status --porcelain)" ] || bad+=("commit left changes")
  out="$(cd "$d" && tools/check_notify.sh --wait --max 1)" || bad+=("--wait after the end exited non-zero")
  echo "$out" | grep -q '^commit=[0-9a-f]' || bad+=("--wait record: $out")
  (cd "$d" && tools/check_notify.sh --wait --max 300 >/dev/null 2>&1) && bad+=("--max above the cap accepted") || true
  touch "$d/slow"; echo slow > "$d/.git/info/exclude"
  (cd "$d" && tools/check_notify.sh >/dev/null 2>&1 &)
  sleep 1
  (cd "$d" && tools/check_notify.sh --wait --max 1 >/dev/null) && bad+=("--wait on a running check exited 0") || [ $? = 3 ] || bad+=("--wait running: exit not 3")
  (cd "$d" && tools/check_notify.sh >/dev/null 2>&1) && bad+=("second run in the worktree started") || true
  out="$(cd "$d" && tools/check_notify.sh --wait --max 10)" || bad+=("--wait to the end exited non-zero: $out")
  echo "$out" | grep -q '^status=green' || bad+=("record after --wait: $out")
  rm -rf "$d" "$m"
  if [ "${#bad[@]}" = 0 ]; then echo "check_notify self-test: ok"; else echo "check_notify self-test: FAILED: ${bad[*]}"; exit 1; fi
}

case "${1:-}" in
  --self-test) self_test; exit 0 ;;
  --status) show; exit $? ;;
  --wait)
    shift
    max=170
    if [ "${1:-}" = --max ]; then max="${2:-}"; shift 2 || true; fi
    case "$max" in ''|*[!0-9]*) echo "check_notify: --max takes whole seconds" >&2; exit 2 ;; esac
    [ "$max" -le 270 ] || { echo "check_notify: --max is at most 270 s; wait in steps" >&2; exit 2; }
    if running; then
      rc=0; tools/wait_step.sh --max "$max" --pid "$(cat "$dir/pid")" >/dev/null || rc=$?
      [ "$rc" = 0 ] || { [ "$rc" = 3 ] && echo "running: pid $(cat "$dir/pid"), log $dir/log"; exit "$rc"; }
    fi
    show; exit $? ;;
esac

msg=""
if [ "${1:-}" = --commit ]; then
  msg="${2:-}"; shift 2 || true
  [ -f "$msg" ] || { echo "check_notify: --commit needs a message file" >&2; exit 2; }
  case "$msg" in /*) ;; *) msg="$(pwd)/$msg" ;; esac
fi
if running; then echo "check_notify: a check already runs in this worktree (pid $(cat "$dir/pid"))" >&2; exit 2; fi
tier=light
for ((i = 1; i <= $#; i++)); do
  [ "${!i}" = --tier ] && { j=$((i + 1)); tier="${!j:-light}"; }
  case "${!i}" in --tier=*) tier="${!i#--tier=}" ;; esac
done

rm -f "$dir/status"
echo $$ > "$dir/pid"
trap 'rm -f "$dir/pid"' EXIT
start=$(date +%s)
rc=0
tools/check_all.sh "$@" > "$dir/log" 2>&1 || rc=$?
tree="$(sed -n 's/^check-all green ([a-z]* tier): tree \([0-9a-f]*\)$/\1/p' "$dir/log" | tail -n 1)"
status=failed
[ "$rc" = 0 ] && [ -n "$tree" ] && status=green
commit=none
if [ "$status" = green ] && [ -n "$msg" ]; then
  . tools/green.sh
  if [ "$(worktree_tree)" != "$tree" ]; then
    commit="refused: the working tree changed after the tested tree $tree"
  elif { git add -A && git commit -F "$msg"; } >> "$dir/log" 2>&1; then
    commit="$(git rev-parse HEAD)"
  else
    commit="refused: git commit failed (see the log)"
  fi
fi
{
  echo "status=$status"
  echo "exit=$rc"
  echo "tier=$tier"
  echo "tree=$tree"
  echo "seconds=$(( $(date +%s) - start ))"
  echo "commit=$commit"
  echo "finished=$(date '+%Y-%m-%d %H:%M:%S')"
  echo "log=$dir/log"
} > "$dir/status.tmp"
mv "$dir/status.tmp" "$dir/status"
cat "$dir/status"
if [ "$status" != green ]; then echo "--- last 30 lines of the log:"; tail -n 30 "$dir/log"; fi
[ "$status" = green ] || exit "$(( rc == 0 ? 1 : rc ))"
case "$commit" in refused:*) exit 1 ;; esac
exit 0
