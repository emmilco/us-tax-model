# Lane light-times (wave 2026-12-15): keep the light tier's timings, measure it, propose scoping

Model claude-opus-5-5, class judgment, year 2026, jurisdiction us. Branch `light-times` from `next` = 5b974d92.
A record, not guidance. The section "Proposal" goes to the owner and is not guidance until approved.

## Done

- **Ledger of runs** (commit f1eab000). Every run of `tools/check_all_steps.sh`, any tier, passed or failed, appends one
  JSON line to `<git common dir>/check-times/runs.jsonl`, shared by every worktree of the clone and kept when a lane's
  worktree is archived. `python3 tools/check_times.py --ledger [--tier T] [--last N] [--summary]` lists the runs or
  gives each step's median and maximum (tools/README.md, after the paragraph on `.git/check-all-times`). The
  per-worktree files are unchanged. What `check_all.sh` knows of the run (tree, `--only`, preflight seconds, slot wait)
  reaches the steps script as a file (`--run-info`), not through the environment: the build and step caches key on
  the environment (see BUG-NEW-light-times-01 for what an exported variable costs).
- **BUG-NEW-light-times-01** (pending, not fixed): the step build never reuses the preflight's build, because
  `CHECK_ALL_PASSED_FILE`, exported between them, is in the build cache's key.
- **BUG-NEW-light-times-02** (pending, not fixed): `tools/change_scope.py` ignores all of `tools/`, but the interview
  checks read `tools/interview_rules_baseline.json` and `tools/spouse_phrase_baseline.json`; a change to only those
  skips the checks that read them (found by reading the step cache's probes; not observed failing).
- **TASKS.md T-376**: the proposal below, owner decision pending.

## Measured

Four light runs in this worktree, 2026-12-15, all on the light tier as it stands (no step changed). Source: the ledger
(`python3 tools/check_times.py --ledger`) and each run's check_notify record and preflight lines. Load is the one-minute
load average at the steps' start on 18 cores; the machine was shared with two other lanes' checks throughout, so every
number is inflated and the absolute values are weak evidence; the ratios between steps of one run are better.

| run | change (vs HEAD) | load | check_notify s | preflight s | slot wait s | steps s | build | wave1 | wave2 | scope |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 | tools only (this lane's first draft), cold worktree | 59 | (failed) | 701 (build 618) | - | 534 to the failure | 405 | 77+ | - | none |
| R2 | tools only (commit f1eab000) | 40 | 782 | 36 (build current) | 123 | 621 | 341 | 77 | 201 | none |
| (a) | 2026 staging only: 5b974d92 against its parent, reversed (185 paths: sources/2026 143, changes/2026 34, research/ty2026 4, docs 2, TASKS, tools/sources) | 26 | 955 | 436 (interview-coverage --write 420) | 2 | 517 | 0 | 82 | 433 | all |
| (c) | one 2025 form: a comment line in forms/2025/interest.yaml | 21 | about 1,860 (stopped) | 267 (build 251) | - | 1,590 when stopped | 305 | 61 | 1,205 or more | interest |

Slowest steps (seconds; a stage lasts as long as its slowest step):
- R2: build 341, test_fixtures 201, bookkeeping_self_tests 77 (its siblings_self_test 77), siblings_check 72,
  ny_test_fixtures 49, refusal_reach 49, renamed_ids 30; all others 20 or less.
- (a): interview_coverage 432, tick_groups 377, test_fixtures 335, bookkeeping_self_tests 82, refusal_reach 74,
  siblings_check 73, ny_test_fixtures 64, renamed_ids 24.
- (c): build 305, test_fixtures 342, interview_rules (scoped to interest) 1,205 or more (this lane stopped it at 10:19 to keep within its budget; the run is in the ledger as failed), interview_coverage 150, refusal_reach 77,
  ny_test_fixtures 66, bookkeeping_self_tests 61, tick_groups 53, siblings_check 52.

What the numbers show (observations, n=1 per kind, under load):
- The ty26r run's 1,119 s is consistent with (a): for a 2026-staging change about 850 of 955 s went to the interview
  checks (preflight interview-coverage --write 420, then the step interview_coverage 432 and tick_groups 377) and the
  fixtures, none of which read any path that change touches (below). The cause is `tools/change_scope.py`: `changes/`
  is not in its ignored list, so `changes/2026/*` makes the scope `all`.
- The step build ran again after the preflight's build in (c) (251 s, then 305 s), and the step interview_coverage
  ran again after the preflight's `--write` in (a) (420 s, then 432 s): BUG-NEW-light-times-01. R2's 341 s step build
  is not that bug alone: the cache record it could have reused was written by R1 under this lane's first-draft
  environment variables. In (a), with nothing the build reads changed, the step build was a cache hit (0 s), as
  designed.
- A cold worktree pays the build in full (R1: 618 s at load 59): the build cache is per worktree and its records hold
  absolute paths (`engine/src/build-cache.ts`, context and probes), so a lane's first check never reuses `next`'s.
- `siblings --self-test` ends with `check(docs, ids)` on the real inventory (tools/siblings.py, end of self_test), the
  same work as the step siblings_check in the same wave: the two longest steps of wave1 (77 and 72 s in R2) are one
  check run twice.
- In (c) the light tier's interview_rules, scoped to the one form touched (`--forms interest`), ran 20 minutes and had
  not finished; the full tier's unscoped interview_rules has a median of 1,948 s over 11 full runs since 2026-11-20
  (check-all-bg run records). For a form change, the scoped interview_rules, not the build, is the long pole, and
  scoping by form appears to save little of it. Unexplained here.
- test_fixtures evaluates 2,838 federal cases, each in its own `node main.js eval` process that loads canonical/
  (engine/src/fixtures.ts testFixtures); 200 to 340 s.

What the slow steps read (from the build cache's and step cache's records of these runs, which list every file a
traced run read, and from the code where no record exists):
- build (and so canonical/2025): forms/2025, forms/ny/2025, params/2025.yaml, params/ny, tables/2025, tables/ny/2025,
  interview/2025 (4 files), interview/ny, fixtures/2025, fixtures/ny, ambiguities/2025.yaml, ambiguities/ny,
  carryover/2025.yaml, schema/data.schema.json, sources/2025/manifest.json, sources/ny/2025/manifest.json, years.json,
  engine/dist, node_modules (579 probes). Nothing under changes/, research/, docs, tools/, reviews/ or
  sources/2026.
- interview-coverage: canonical/2025, engine/dist, one file of forms/2025, interview/2025 (29 files), schema,
  reports/2025 (its own report), tools/interview_rules_baseline.json, years.json, node_modules. tick-groups:
  canonical/2025, tools/interview_rules_baseline.json, years.json, node_modules. No engine/src file names `changes/` or
  `research/` (grep).
- test_fixtures, ny_test_fixtures: fixtures/<year> (cases), canonical, engine/dist, node_modules (code; no stored
  record: tools/README.md says test-fixtures starts python and is never reused, but a grep of testFixtures and
  loadCases found no python child; unverified either way). refusal_reach: the same plus
  tools/check_refusal_reach.mjs and tools/refusal_reach_exceptions.json.
- bookkeeping_self_tests: the bookkeeping tools' code and, through the siblings and claims self-tests, the live
  inventory, bug_pending/ and git history.

## Proposal

For the owner; not built. Ordered by saving per risk. Savings are from the runs above (one per kind, under load).

**A. Not scoping: remove work that is done twice (no check weakened).**
1. Fix BUG-NEW-light-times-01 (one name added to `IGNORED_ENV`, or pass the file as an argument). Then a change that
   the preflight builds for is built once, and a scope-`all` run's interview_coverage reuses the preflight's `--write`.
   Expected: (c) about 305 s, (a) about 432 s (wave2 then bounded by tick_groups 377). Sound: the reuse is the read-traced
   cache's, which already exists. Never skips a step that would read a changed file.
2. Drop the `check(docs, ids)` call at the end of `siblings --self-test` (keep the step siblings_check, which every
   tier that runs the self-test also runs: light, docs, full). Expected: wave1 from 61 to 82 s down to its next step,
   renamed_ids (24 to 45 s): about 40 s on every run. Risk: none to coverage, provided siblings_check stays in each tier
   that runs bookkeeping_self_tests (it does today; the proposal should add an assertion of that to step_output or
   tier_paths so it cannot drift).

**B. Scoping by changed paths, following the interview checks' precedent (`tools/change_scope.py`).**
3. Interview checks: classify `changes/<year+1>/` and `changes/ny/<year+1>/` as not read (like `research/` and
   `sources/`), and fix BUG-NEW-light-times-02 in the same change (the two baselines under tools/ as read). What the
   checks prove: the built interview's walks, tick groups and wording. Paths that can change them: the build's inputs,
   interview/<year>, engine/, node_modules, schema, years.json, the two baselines. Expected for a 2026-staging change
   ((a)): the preflight's interview-coverage 420 s and the step's 432 and 377 s go; that run falls from 955 s to about
   the wave1 time plus the fixtures (about 300 to 420 s). Risk: an engine command that one day reads changes/ (a
   year-change preview inside the interview) would be skipped wrongly; guard it with a self-test case that fails when
   any engine/src file names `changes/`, as tier_paths scans readers of the docs paths.
4. Canonical-derived steps (test_fixtures, ny_test_fixtures, refusal_reach; also engine_cases, mutate_arguments and
   ny_mutate_arguments, each under 20 s): they prove the engine's values on the fixtures and the refusal reach of the
   built interview. Preferred mechanism: put test-fixtures and refusal-reach under the step cache (read-traced, as the
   interview checks are), which skips them exactly when nothing they read changed; first check whether test-fixtures
   really starts a python child (README) and, if so, remove or trace it. Fallback, a path rule: skip when the change
   touches none of the build inputs listed above, fixtures/, engine/, node_modules, package*.json, years.json and the
   step's own tools files. Expected: tools-only and 2026-staging changes lose wave2's 200 to 340 s (wave2 then about
   15 s, filer_coverage). Risk of the path rule: a read missed from the hand list (the f09d00dc shape: light green,
   full red); the step cache has no such list, which is why it is preferred.
5. Close the f09d00dc gap while scoping: the light tier runs no test of the `code` self-test group, so f09d00dc and
   f21b1e32 recorded light green while four tests of `test_review_tools.py` failed after `transcribe.py` changed. Run in
   the light tier the code-group self-tests whose own tool files the change touches (`tools/self_tests.py` would map
   each test to its files: the command's script and the modules under the same directory it imports). This adds time
   only when those files change (review_tools: median 280 s in 15 full runs since 2026-11-20); it is a scoped addition,
   not a skip.

**Never skip** (each under 10 s, or reading exactly what the frequent changes touch): compile; build (the cache decides);
check_bug_inventory, bug_status, check_agent_runs, check_docs_conventions, raw_evidence, hermetic_env, doc_figures;
year_changes, ny_year_changes, label_year and unread_params (they read changes/<year+1> and research/ty<year+1>, the
2026 paths); bookkeeping_self_tests (several of its tests read live bookkeeping); renamed_ids and ny_renamed_ids (they
read code under engine/src, ui, tools and lean and the fixtures, so nearly any change reaches them; 16 to 45 s).

**Expected per kind of change** (all of A and B; from the runs above, so under load):
- tools only (R2 shape, build cache warm): about 315 s of steps now (build 0 in steady state, wave1 77, wave2 201) to
  about 50 s (wave1 after A2, wave2 about 15), plus preflight and slot wait.
- 2026 staging ((a)): 955 s to about 100 s (preflight about 15, wave1 about 45, wave2 about 15).
- one 2025 form ((c)): about 1,860 s or more (stopped) to about the preflight build plus wave1 plus the scoped interview
  checks and the fixtures (A1 alone saves about 305 s; B3 and B4 save nothing here, as they should). The remaining cost
  is the scoped interview_rules (1,205 s or more); item 6 below.
6. Find why interview_rules `--forms <one form>` costs about what the unscoped run does (1,205 s or more against a
   1,948 s median), before any further scoping of it: the walks it keeps for one form, and whether the step cache could
   reuse the walks of forms the change does not touch. Measurement first; no rule proposed.
- A lane's first check also pays a cold build (R1: 618 s); sharing build-cache records across worktrees (relative
  paths in the records) would remove it. Not scoping; noted for a later lane.

## Left, and unsure

- No step was scoped or changed; the proposal waits for the owner (T-376).
- One run per kind, on a loaded machine: the savings are estimates. The ledger now keeps every run, so after a few
  days of lanes `python3 tools/check_times.py --ledger --tier light --summary` gives medians to replace them.
- (c) ran while this lane wrote bug_pending/light-times-02.md in the worktree, so check-all refused it a green marker
  (files changed during the run); its step times stand.
- test_fixtures's one process per case (2,838 federal cases) is a likely large saving by itself (evaluate in the
  worker pool in one process); not measured.
- (c)'s tree also held bug_pending/light-times-02.md, written while it ran; immaterial to its times.
- Unsure: whether test-fixtures starts a python child (README says so; a grep did not find one).
