# Lane tool-rows (wave 2026-12-15b, lane C): T-373 and T-374

Model claude-opus-5-5, class judgment, year 2025, jurisdiction us. Worktree `.claude/worktrees/tool-rows`, branch
`tool-rows`, base `next` = 5b974d92. Code commit 4b7ece6f (light tier green, 550 s). No forms, tax law or paid calls.

## T-373: validateInputs builds its input table once per data object (BUG-NEW-lane-e-mutslow-01)

`engine/src/eval.ts`: a table per data object (WeakMap, as interview.ts and mutate.ts keep their indexes): each form's
input lines by key suffix, each form's child collections, the keys of forms outside any collection, and the
collections visited outside any entry, in visiting order. A call checks the rosters in the old order (same messages)
and looks each key up by its entry prefix (the key up to its last `]`) or in the fixed table. Where a key could split
two ways (a bracket in a fixed key or a line's suffix; none in the 2025 data) the old one-table walk is kept. Line types
are read from the line on every call. The cache assumes the data is not edited after its first evaluation; every edit
site found (mutants, planted self-test edits) edits a fresh copy first.

Measured (scripts in /tmp/toolrows-bench, not kept):

- Equivalence: the old function (copied from 5b974d92) and the new one give the same outcome, no error or the same
  message, on 32,450 input sets: the 3,245 federal and New York fixture cases and, for each, a value made a string, a
  negative number or a Bool, an unknown key, an unknown key before a bad value, a roster emptied, repeated, with a bad
  key, and extended with an unknown key; 27,753 of them rejected. 0 differ.
- Time, one process, interleaved, 4 fresh copies of the data x 3,245 cases: old 18.2 s, new 6.6 s (36%), load 110 to
  237 on 18 cores. Separate runs over 8 copies x 2,838 federal cases, validateInputs alone: 25.2 s and 37.4 s before
  (load 84 and 60), 8.6 s after (load 59 to 39); evaluate including it: 122 s and 172 s before, 71 s after, the same
  8,550,816 derivations. The machine was shared throughout; the interleaved figure is the fair one.
- Behaviour: the light tier on 4b7ece6f (fixtures, New York fixtures, engine cases, the interview checks unscoped since
  the engine changed) was green. Whole mutation run: see below.

## T-374: scoped direct mutation runs

`engine/src/mutation-scope.ts`; `mutate` takes `--whole` and `--base REF`; `tools/check_all_steps.sh` runs
`mutate --whole` (and `--ny`), so the full tier and the release are unchanged. How the scope is computed and its limits:
tools/README.md, "Scoped direct runs". Self-test: `mutate-arguments --self-test` (nine synthetic changes and the options).
`tools/tier_paths.py` lists the module's git listing and its ignored-path names.

Measured on one small change (the label of f8889.line6 reworded, uncommitted, base HEAD = 4b7ece6f), same tree, run one
after the other in a check slot, `MUTATE_PHASE_TIMES=1`:

- scoped (`mutate --base HEAD`): 1 changed line, 6 sites in scope, 18 mutants judged (5 killed by the checker, 13 by
  fixtures), 43 s wall, 116 s CPU, exit 0; load 34 at start, 26 at end. Most of the 43 s is fixed cost: loading, the
  baseline fixture check (every case evaluated once), each worker's case reads and the self-tests (the premise-digest
  self-test alone about 2 s).
- whole (`mutate --whole`): 10,660 mutants judged, 4,173 s wall, 21,209 s CPU, exit 0; load 26 at start, 7 at end.
  Phases: outcomes 596 s wall, the sampled check of the keyed arguments 3,528 s (85% of the wall), the rest fixed.
  Its report is byte-identical to the tracked reports/2025/mutation.md of the release (no data change since; the label
  is not in the report): the T-373 behaviour check on the whole mutation run.

So on this change the scoped run judged 0.17% of the mutants in 1% of the wall time and 0.5% of the CPU. One
observation on one change: a change with more lines, a fixture or a question-bank edit brings more mutants, and the
whole run's sampled check, which the scope cuts most, grows with the keyed arguments on the lines in scope.

Decisions: wording-only edits put their line in scope (the YAML is compared whole), which is conservative. A fixture
or question-bank change scopes to every line of the forms its changed lines name, not to the lines upstream of the
expectations. Engine, parameter, table, schema and interview-profile changes run whole. On `next`, `main` or a detached
HEAD a run without `--base` is whole. Relayed, not checked: plan C4's count of about 33 direct lane runs between
2026-11-17 and 11-30 (no ledger records the commands).

Left: the order-of-work paragraph at the top of TASKS.md still lists T-373 and T-374 (only the two rows were to be
changed in this lane).
