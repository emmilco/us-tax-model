#!/usr/bin/env bash
# Waits for one condition for at most one step of under five minutes, so an agent that polls a long run keeps its
# prompt cache, which lives five minutes after its last request.
#
#   tools/wait_step.sh [--max SECONDS] --pid PID        until process PID has ended
#   tools/wait_step.sh [--max SECONDS] --file PATH      until PATH exists
#   tools/wait_step.sh [--max SECONDS] --until COMMAND  until `bash -c COMMAND` exits 0
#   tools/wait_step.sh --self-test
#
# SECONDS is 150 unless given (Claude Code moves a foreground call to the background after 180 s), and at most 270. The condition is checked every 5 seconds (at the end of the step
# too). Exit 0 when the condition holds, 3 when the step ended first ("still waiting after N s"), 2 on bad usage.
# Call it again for the next step; between steps the agent may do other work.
set -euo pipefail

CAP=270
usage() { echo "usage: tools/wait_step.sh [--max SECONDS] --pid PID | --file PATH | --until COMMAND" >&2; exit 2; }

met() {
  case "$kind" in
    pid) ! kill -0 "$what" 2>/dev/null ;;
    file) [ -e "$what" ] ;;
    until) bash -c "$what" >/dev/null 2>&1 ;;
  esac
}

self_test() {
  local bad=() t0 rc d
  d="$(mktemp -d)"
  "$0" --max 1 --file "$d/none" >/dev/null && bad+=("missing file reported met") || [ $? = 3 ] || bad+=("missing file: exit not 3")
  touch "$d/f"; "$0" --max 5 --file "$d/f" >/dev/null || bad+=("existing file not met")
  sleep 30 & local p=$!
  t0=$(date +%s); "$0" --max 1 --pid "$p" >/dev/null && rc=0 || rc=$?
  [ "$rc" = 3 ] || bad+=("live pid: exit $rc, not 3")
  [ $(( $(date +%s) - t0 )) -le 3 ] || bad+=("--max 1 waited too long")
  kill "$p"; wait "$p" 2>/dev/null || true
  "$0" --max 5 --pid "$p" >/dev/null || bad+=("ended pid not met")
  "$0" --max 5 --until "true" >/dev/null || bad+=("--until true not met")
  "$0" --max 400 --until "true" >/dev/null 2>&1 && bad+=("--max above the cap accepted") || [ $? = 2 ] || bad+=("cap: exit not 2")
  "$0" --pid >/dev/null 2>&1 && bad+=("missing value accepted") || true
  "$0" --max 5 >/dev/null 2>&1 && bad+=("no condition accepted") || true
  rm -rf "$d"
  if [ "${#bad[@]}" = 0 ]; then echo "wait_step self-test: ok"; else echo "wait_step self-test: FAILED: ${bad[*]}"; exit 1; fi
}

max=150 kind="" what=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --self-test) self_test; exit 0 ;;
    --max) [ "$#" -ge 2 ] || usage; max="$2"; shift 2 ;;
    --pid|--file|--until) [ "$#" -ge 2 ] && [ -z "$kind" ] || usage; kind="${1#--}"; what="$2"; shift 2 ;;
    *) usage ;;
  esac
done
[ -n "$kind" ] || usage
case "$max" in ''|*[!0-9]*) usage ;; esac
if [ "$max" -gt "$CAP" ]; then
  echo "wait_step: --max $max is above $CAP s; a longer wait outlives the agent's prompt cache. Wait in steps." >&2
  exit 2
fi
[ "$kind" != pid ] || case "$what" in ''|*[!0-9]*) usage ;; esac

start=$(date +%s)
while :; do
  if met; then echo "wait_step: $kind $what: done after $(( $(date +%s) - start )) s"; exit 0; fi
  left=$(( start + max - $(date +%s) ))
  if [ "$left" -le 0 ]; then echo "wait_step: $kind $what: still waiting after $max s"; exit 3; fi
  sleep $(( left < 5 ? left : 5 ))
done
