#!/usr/bin/env bash
# Runs the preflight (tools/preflight.sh: regenerates the derived files the steps compare, then the fast bookkeeping
# checks; a failure stops the run before it starts; CHECK_ALL_PREFLIGHT=done skips it), then the suite
# (tools/check_all_steps.sh, passing on its arguments, e.g. --tier full or --year N) and, when it passes, writes the
# tested tree's hash to the tier's marker and list of green trees (tools/green.sh) for
# tools/hooks/pre-commit and pre-push. The tier is light unless --tier says otherwise.
# It refuses to start while a variable that changes what a step checks (tools/green.sh,
# SIZING_ENV: PROPERTY_RUNS and the like) is set.
# A run is green only if nothing outside the suite's own outputs (reports/,
# rendered/, and the figure blocks its last wave writes: tools/doc_figures.py --blocks-changed) changed while it
# ran; an edit made mid-run gets no marker. A run
# for a year other than the default (--year N) is checked but never marked
# green: a commit must have passed on the default year. At most
# CHECK_ALL_MAX_RUNS runs, in any worktree and either script, execute at once (unset: two, and more
# while the machine's measured load and memory leave room for one); the others wait their turn
# (tools/check_slot.py). A green full run made in release mode
# (CHECK_ALL_RELEASE=1 with ENGINE_CACHE=verify) in the snapshot worktree of tools/check_all_bg.sh, where
# nothing else writes during the run, also adds its tree to the release list, which lets tools/release.sh tag
# that tree without running the suite again. Start such a run with
# `CHECK_ALL_RELEASE=1 ENGINE_CACHE=verify tools/check_all_bg.sh --wait --tier full`.
# `--only STEP[,STEP...]` (or `--only @remaining`: every step not yet recorded as passed) reruns those steps, with the
# compile and build stages, on a tree whose failed run of the same tier and year is recorded, and writes the green marker
# only when every step of the tier has then passed on that exact tree (exit 3 when the named steps pass and others have
# not); on another tree it is a diagnosis and never marks. It never adds to the release list.
# On the branch next, or in the main worktree on the branch main, it first folds the finished agent-run rows into
# research/costs/agent_runs.jsonl (tools/agent_runs_fold.py), so they are part of the tree it tests and
# the commit that follows; AGENT_RUNS_FOLD=0 skips the fold (tools/release.sh sets it).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
. tools/green.sh

orig=("$@")
tier=light
only=""
rest=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --only) only="${2:-}"; shift; [ "$#" -gt 0 ] && shift ;;
    --only=*) only="${1#--only=}"; shift ;;
    --tier) tier="${2:-}"; shift; [ "$#" -gt 0 ] && shift ;;
    --tier=*) tier="${1#--tier=}"; shift ;;
    *) rest+=("$1"); shift ;;
  esac
done
set -- ${rest[@]+"${rest[@]}"}
marker="$(marker_of "$tier")" || exit 2
refuse_sizing_env || exit 2

# The preflight's seconds and the time the run asked for a slot go to the ledger of runs (tools/check_times.py --record).
if [ -z "${CHECK_ALL_SLOT:-}" ] && [ "${CHECK_ALL_PREFLIGHT:-}" != done ]; then
  pre_t0=$(date +%s)
  tools/preflight.sh --tier "$tier" "$@" || exit 1
  export CHECK_ALL_PREFLIGHT=done CHECK_ALL_PREFLIGHT_S=$(( $(date +%s) - pre_t0 ))
fi

# At most CHECK_ALL_MAX_RUNS runs execute at once on the machine (tools/check_slot.py): wait for a
# slot, then run again from the top holding it. A run started by check_all_bg.sh already holds one.
if [ -z "${CHECK_ALL_SLOT:-}" ]; then
  CHECK_ALL_SLOT_T0=$(date +%s)
  export CHECK_ALL_SLOT_T0
  exec python3 tools/check_slot.py --tier "$tier" -- "$0" ${orig[@]+"${orig[@]}"}
fi

# Kept for the ledger of runs and taken out of the environment, which the build and step caches key on.
preflight_s="${CHECK_ALL_PREFLIGHT_S:-}"; slot_t0="${CHECK_ALL_SLOT_T0:-}"
unset CHECK_ALL_PREFLIGHT_S CHECK_ALL_SLOT_T0
rm -f "$marker"
timeout 300 python3 tools/worktree_gc.py check || true  # listed, not failed: a release fails on it (release.sh)
year_of() { python3 -I -c 'import sys; sys.path.insert(0, "tools"); import taxyear; print(taxyear.Y)' "$@"; }
year="$(year_of "$@")"
default_year="$(year_of)"
if [ "${AGENT_RUNS_FOLD:-1}" != 0 ]; then python3 tools/agent_runs_fold.py --if-main || exit 1; fi
before="$(worktree_tree)"
# The names of the steps this run passes, one per line under the header "<tree> <year>", are kept for the tier
# (check_all_steps.sh appends each wave's). A rerun of named steps (--only) on the same tree completes the record
# below; on any other tree it is a diagnosis only and leaves the record alone.
rec="$(git rev-parse --git-path "check-all-steps-$tier")"
resume=0
if [ -n "$only" ]; then
  if [ -s "$rec" ] && [ "$(head -n 1 "$rec")" = "$before $year" ]; then
    resume=1
  else
    echo "check-all: no recorded $tier run of this exact tree and year (a run that failed with the tree unchanged leaves one):" \
         "the rerun of $only is a diagnosis, whatever it finds" >&2
    rec="$(mktemp)"
    echo "$before $year" > "$rec"
  fi
  if [ "$only" = @remaining ]; then
    only="$(steps_missing "$rec" "$before $year" "$tier" "$@" | paste -sd, -)"
    [ -n "$only" ] || only=compile
  fi
else
  echo "$before $year" > "$rec"
fi
export CHECK_ALL_PASSED_FILE="$rec"
# What the ledger of runs records about the run beyond its steps (tools/check_times.py --record), passed in a file, not
# the environment, which the build and step caches key on.
run_info="$(mktemp)"
printf 'tree=%s\nonly=%s\npreflight_s=%s\nslot_t0=%s\n' "$before" "$only" "$preflight_s" "$slot_t0" > "$run_info"
steps_rc=0
tools/check_all_steps.sh --tier "$tier" ${only:+--only "$only"} --run-info "$run_info" "$@" || steps_rc=$?
rm -f "$run_info"
[ "$steps_rc" = 0 ] || exit "$steps_rc"
after="$(worktree_tree)"

outside="$(git diff-tree -r --name-only "$before" "$after" | grep -vE '^(reports|rendered)/' || true)"
if [ -n "$outside" ]; then
  # The figure blocks the last wave writes (tools/doc_figures.py) are the run's own output when only they changed.
  own="$(python3 tools/doc_figures.py --blocks-changed "$before")"
  outside="$(echo "$outside" | grep -vxF -f <(echo "$own"; echo /dev/null) || true)"
fi
if [ -n "$outside" ]; then
  echo "check-all passed, but these files changed during the run; no green marker written:" >&2
  echo "$outside" | sed 's/^/  /' >&2
  exit 1
fi
if [ "$year" != "$default_year" ]; then
  echo "check-all passed for $year; no green marker written (only a run on the default year, $default_year, is marked green)"
  exit 0
fi
if [ -n "$only" ]; then
  missing="$(steps_missing "$rec" "$before $year" "$tier" "$@" | paste -sd' ' -)"
  if [ "$resume" != 1 ] || [ -n "$missing" ]; then
    if [ "$resume" != 1 ]; then why="this rerun is a diagnosis"; else why="not yet passed on this tree: $missing"; fi
    echo "check-all: the steps named passed; the tree is not marked green: $why" >&2
    exit 3
  fi
fi
echo "$after" > "$marker"
record_green "$after" "$tier"
echo "check-all green ($tier tier): tree $after"
bg_worktree="$(cd "$(git rev-parse --git-common-dir)" && pwd)/check-all-worktree"
if [ -z "$only" ] && [ "$tier" = full ] && release_mode && [ "$(pwd -P)" = "$(cd "$bg_worktree" 2>/dev/null && pwd -P)" ]; then
  record_green "$after" release
  echo "check-all green in release mode: tree $after (tools/release.sh tags it without another run)"
fi
