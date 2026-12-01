#!/usr/bin/env bash
# Self-test of the full tier's fail-fast and of --only (tools/check_all_steps.sh) and of the resume record
# (tools/green.sh, steps_missing): the real steps script runs in a temporary repository in which every other tool,
# node and npm are stubs. A short step that fails stops the long step still running in its wave, which is reported
# as skipped after the failure, while the run still fails; CHECK_ALL_FAILFAST=0 lets the long step finish; --only
# runs the named steps beside the compile and build stages and refuses a name that is not a step of the tier;
# the passed steps of a failed run are recorded, and steps_missing lists what a rerun must still pass.
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
eval "$(python3 -I "$here/tools/hermetic_env.py" --unset)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
repo="$tmp/repo"
mkdir -p "$repo/tools" "$repo/forms/2025" "$repo/forms/ny/2025" "$repo/lean" "$tmp/bin"
cp "$here/tools/check_all_steps.sh" "$here/tools/green.sh" "$here/tools/taxyear.py" "$here/tools/jurisdiction.py" "$repo/tools/"
export CALLS="$tmp/calls"
for path in $(grep -oE 'tools/[A-Za-z0-9_/.-]+\.(py|mjs|sh)' "$here/tools/check_all_steps.sh" | sort -u); do
  case "$path" in tools/check_all_steps.sh|tools/taxyear.py|tools/jurisdiction.py) continue ;; esac
  mkdir -p "$repo/$(dirname "$path")"
  case "$path" in
    *.py) printf 'import os, sys\nopen(os.environ["CALLS"], "a").write("%s " + " ".join(sys.argv[1:]) + "\\n")\n' "$path" > "$repo/$path" ;;
    *) printf '#!/usr/bin/env bash\necho "%s $*" >> "$CALLS"\n' "$path" > "$repo/$path"; chmod +x "$repo/$path" ;;
  esac
done
printf 'import sys\nprint("all")\n' > "$repo/tools/change_scope.py"
# node: "coverage" fails at once, "mutate" runs for a minute unless MUTATE_SECONDS says otherwise; the rest pass.
cat > "$tmp/bin/node" <<'STUB'
#!/usr/bin/env bash
echo "node $*" >> "$CALLS"
case "$2" in
  coverage) [ -z "${COVERAGE_PASSES:-}" ] && exit 1 ;;
  mutate) sleep "${MUTATE_SECONDS:-60}"; echo "mutate finished" >> "$CALLS" ;;
esac
exit 0
STUB
chmod +x "$tmp/bin/node"
for cmd in npm lake; do printf '#!/usr/bin/env bash\necho "%s $*" >> "$CALLS"\n' "$cmd" > "$tmp/bin/$cmd"; chmod +x "$tmp/bin/$cmd"; done
git -C "$repo" init -q
printf '{"adopted": [2025], "ny_adopted": [2025]}\n' > "$repo/years.json"

failures=0
fail() { echo "check-all fail-fast self-test: $1" >&2; failures=$((failures + 1)); }
has() { grep -qF -- "$2" "$1" || fail "expected in $1: $2"; }
lacks() { if grep -qF -- "$2" "$1"; then fail "not expected in $1: $2"; fi; }
steps() {  # steps ARGS...: the steps script; status in $rc, output in $tmp/out
  : > "$CALLS"; rc=0
  (cd "$repo" && PATH="$tmp/bin:$PATH" bash tools/check_all_steps.sh "$@") > "$tmp/out" 2>&1 || rc=$?
}

# Fail-fast: coverage fails at once; the minute-long mutate is stopped, and the run fails after the wave.
SECONDS=0
steps --tier full --year 2025
[ "$rc" = 1 ] || fail "the run did not fail (status $rc)"
[ "$SECONDS" -lt 40 ] || fail "the run waited for the long step ($SECONDS s)"
has "$tmp/out" "skipped after failure: mutate was stopped when coverage failed"
has "$tmp/out" "check-all: skipped after failure (not run to the end; the run is not green):"
has "$tmp/out" "check-all: failed: coverage"
lacks "$tmp/out" "check-all: failed: coverage mutate"
lacks "$CALLS" "mutate finished"
has "$CALLS" "node engine/dist/main.js mutate"

# CHECK_ALL_FAILFAST=0: the long step runs to its end.
: > "$tmp/x"
MUTATE_SECONDS=2 CHECK_ALL_FAILFAST=0 steps --tier full --year 2025
[ "$rc" = 1 ] || fail "the run without fail-fast did not fail"
has "$CALLS" "mutate finished"
lacks "$tmp/out" "skipped after failure"

# Without a failure nothing is stopped, however long the step runs, and the run passes.
COVERAGE_PASSES=1 MUTATE_SECONDS=3 steps --tier full --year 2025
[ "$rc" = 0 ] || { fail "the passing run failed"; sed 's/^/  /' "$tmp/out" >&2; }
has "$CALLS" "mutate finished"

# --only: the named step beside compile and build, nothing else; an unknown name is refused before any step.
steps --tier full --year 2025 --only coverage_tree
[ "$rc" = 0 ] || { fail "--only run failed"; sed 's/^/  /' "$tmp/out" >&2; }
has "$CALLS" "tools/coverage/tree.py --check --year 2025"
has "$CALLS" "npm run compile"
has "$CALLS" "node engine/dist/main.js build --year 2025"
lacks "$CALLS" "main.js coverage"; lacks "$CALLS" "main.js mutate"
steps --tier full --year 2025 --only coverage_tree,nosuchstep
[ "$rc" = 2 ] || fail "an unknown --only name was not refused (status $rc)"
has "$tmp/out" "--only nosuchstep: not a step of the full tier"
[ ! -s "$CALLS" ] || fail "steps ran although --only named an unknown step"

# The record: a failed run keeps the names of the steps that passed; steps_missing lists the rest.
rec="$tmp/rec"
printf 'key1\n' > "$rec"
CHECK_ALL_PASSED_FILE="$rec" steps --tier full --year 2025
grep -qx compile "$rec" || fail "compile not recorded"; grep -qx build "$rec" || fail "build not recorded"
grep -qx coverage "$rec" && fail "the failed step is recorded as passed"
missing="$(cd "$repo" && . tools/green.sh && steps_missing "$rec" key1 full --year 2025)"
echo "$missing" | grep -qx coverage || fail "steps_missing omits the failed step: $missing"
echo "$missing" | grep -qx evidence || fail "steps_missing omits a step of a wave that never ran: $missing"
echo "$missing" | grep -qx compile && fail "steps_missing lists a passed step"
other="$(cd "$repo" && . tools/green.sh && steps_missing "$rec" key2 full --year 2025)"
echo "$other" | grep -qx compile || fail "a record under another key did not list everything as missing"

if [ "$failures" -gt 0 ]; then echo "check-all fail-fast self-test: $failures failure(s)" >&2; exit 1; fi
echo "check-all fail-fast self-test: ok"
