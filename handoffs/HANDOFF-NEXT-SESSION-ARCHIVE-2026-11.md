# Archived continuation entries (moved from HANDOFF-NEXT-SESSION.md, 2026-11-03)

Historical; the current entry is the top of `HANDOFF-NEXT-SESSION.md`. Entries are newest first.

# 2026-11-30: released `r2026.11.30.1`, the 2026-11-25 wave (backlog clearance; tracked review evidence; superseded by the entry above where they differ)

**State (2026-11-30).** The release `r2026.11.30.1` is `next`'s tip at the time of release, on `main` and `next`
(`git describe --tags --match 'r*'`). It holds the 2026-11-25 wave, integrated on `next` in three steps and released by
the commit after them: `b30437d9` (batch w2a: lanes infra, claimsfix, tools, docs, ty26c), `01295ef1` (batch w2b: lanes
corpus, lows-af, lows-gr, lows-sz, lows-ny), `ff52a518` (lane iorder: interview order, keyed generated returns, gated
inputs, year-guarded baselines, its mutation reports and the T-276 sweep), then the release commit (agent-run fold, the
release's reviews ruled, three medium wording defects fixed, release-prep findings, this bookkeeping). Each commit's
message lists its lanes, merge resolutions and reviews. Open bugs: 43, every one with a `TASKS.md` row
(`reports/bug_status.md`), none of medium or high severity confirmed by a ruling; the release allowed none.

**Raw review evidence is tracked.** The raw model requests, replies and metadata the review records name live under
`reviews/raw/` (tools/README.md, "Raw review evidence and the scratch folders"); every review tool writes its receipt
there, and the light step `raw_evidence` fails on a record naming a raw file the tree does not hold. `.transcription/`
and `.classm/` are scratch, but for the cost ledger. A fresh clone of the published `main`, with `npm install` and no
local data, runs every light-tier check green (checked after w2a, after w2b and on the released `main`).
`worktree_data.py clone` copies only what checks read; engine intermediates are deleted after each run.

**Claims.** Lanes commit as they go on their own branches; the `inputs` claim is held only on the integration path
(`next`, `integrate*`), and a lane commit is refused only for a new input id another live branch defines differently
(`CLAUDE.md`, "How a wave of lanes runs"). This wave's lanes still ran staged-only; the next wave's lanes commit.

**The release's reviews** (claude-opus-5-5, $46.29 in the cost ledger): class M of person, whole form ($31.86; 10
disagreements, all the model summing W-2 box 1 where `person.wages` is boxes 3 and 7, ruled model error); the sampled
reviews the gate required: completeness of 14 federal forms and `ny_it201` (63 claims), 43 screen and 35 false-no samples
federal and New York ($13.90); five units again after the fixes below ($0.53). Adjudicated by five Opus agents and the
release agent under RUBRIC2. Three medium defects found and fixed in wording: BUG-1498 (New York line 68 asked only
whether the filer or spouse paid tuition), BUG-1508 (a home owner's boat, camper or mobile-home loan interest, which no
Form 1098 shows), BUG-1518 (a nonbusiness bad debt left off the sales roster). BUG-1500 (New York late payment) was
proposed medium and filed low by the release agent: line 75 holds only estimated and extension payments. 21 lows filed
open (BUG-1499 to BUG-1521 less the three fixed) and given to T-367; BUG-1522 records that BUG-1458 is fixed.

**The efficiency list (owner, 2026-11-30), from the next wave on:** smaller lanes (context size drives the cache reads);
a planning scout that checks every row and bug against the tree before lanes launch; no paid review whose outcome is
mechanical, exempted in the rule (T-369); line-scoped class M (T-370); integrators commit before long waits and keep a
state file; one review round per form per lane. Measured since 2026-11-24 before this release: 783 paid review calls,
$245.00 (class M $103); 46 agent runs.

**Readings decided under the owner's delegation of 2026-11-24** (each registered with its alternative and how to reverse
it): `amb.2025.household_carer_relative_home` (BUG-1436, wording only; `ambiguities/2025.yaml`),
`amb.ny.2025.foreign_no_w2` (BUG-0424: foreign earned income without a Form W-2 refuses; `ambiguities/ny/2025.yaml`),
and the 2026 operations for Schedule 1 line 14's moving expenses (C-PRI-11: `scope.armed_forces` also asks about the
intelligence community, so a Yes reaches the moving refusal, rather than a separate intelligence-community screen;
`changes/2026/scope.moving.yaml`).

**Waiting on the owner:** T-326; whether refusal reach stays in the light tier; the Roth path's own-compensation test
(BUG-1416); T-355; T-354; T-312; T-305. **Waiting on the IRS:** the final 2026 documents (T-011, T-322, T-328; the
archive refresh of 2026-11-30 brought the final Schedule B and Form 4137, and reposted drafts of i8995 and i6251).

**Records to know:** the wave's coordinator record (`queue.md`, with the efficiency list), lane message files and the
release state file are in the main checkout's `.claude/wave-2026-11-25/` (untracked). Its lane worktrees are archived.

# 2026-11-25: released `r2026.11.25.1`, the 2026-11-24 wave (the owner's order of 2026-11-23 worked through; superseded by the entry above where they differ)

**State (2026-11-25).** The release `r2026.11.25.1` is `next`'s tip at the time of release, on `main` and `next`
(`git describe --tags --match 'r*'`). It holds the 2026-11-24 wave, integrated on `next` in five commits and released
by the commits after them: `29baf383` (batch 1: tool and
process fixes, light-tier guards, hermetic self-tests, lints), `1944d1b9` (batch 2a: itemized, rentals, capital and
business bug lanes), `6b3a9a03` (batch 2b: people, HSA, screens, New York and K-1 bug lanes, and the 2026 lane ty26),
`fb4ab2f7` (batch 3: tool fixes, wording lows and missed refusals, people fixes, 2026 operations), `b236b273` (the final
lane: fx-final, two interview-order fixes, the 55 year-drifting helper ids), then the release commits (the agent-run fold,
the release's sampled reviews ruled, full-tier findings fixed and ruled, this bookkeeping). Each commit's message lists its lanes,
merge resolutions and reviews. Open bugs went from 118 at the wave's start to 31, every one with a `TASKS.md` row
(`reports/bug_status.md`); 12 of the 31 are lows the release's sampled reviews found (BUG-1453 to BUG-1464, T-357).
No open bug of medium or high severity is confirmed by a ruling, and the release allowed none.

**The release's reviews.** Due form reviews (render of dependent, f8863, person and ny_it201; transcription of scope;
class M of f5695) and the sampled reviews the release gate requires (federal and New York completeness, screens,
false-no) ran on `claude-opus-5-5` and were adjudicated by Opus agents under RUBRIC2; the K-1 forms' claims are out of
scope while `scope.k1` refuses (T-352). The full-tier source checks needed rulings for the wave's new consumer pairs and
limit sentences, and six citation locators were corrected (retirement's exception quotes now cite p590b).

**Coordinator decisions under the owner's grant** (recorded in `.claude/wave-2026-11-24/queue.md` in the main
checkout, untracked, and in the commit messages): BUG-1161 and BUG-1164 as notices, BUG-0932 a notice, BUG-1144 one help
sentence; BUG-1089 refuses a registered domestic partner of California, Nevada or Washington not filing jointly;
BUG-0762 refuses rather than adding a spouse-AGI input; BUG-1212 not a defect (the New York itemize answer is the
filer's election); BUG-0713 and BUG-1149 stay open as frozen coverage (T-356); BUG-0842 and BUG-0885 became the
preconditions of T-355; refusal reach moved into the light tier (owner to confirm); no release-mode full run per batch.

**Readings decided under the owner's delegation of 2026-11-24** (each in the register with its alternative and how to
reverse it): `amb.2025.asset_business_pct`, `amb.2025.f5695_door_ranking`, `amb.2025.carloan_rebate`,
`amb.2025.vehicle_two_businesses`, `amb.2025.f1116_carry_no_schedule_b`, `amb.2025.rental_not_qbi`,
`amb.2025.rental_prerental_costs`, `amb.2025.rental_points_on_1098_loan`, `amb.2025.line4a_several`,
`amb.2025.aoc_form8862_case`, `amb.2025.pfml_benefits_contributions`, `amb.2025.state_medical_leave_benefits`,
`amb.2025.ftc_foreign_payee_statement`, `amb.2025.carloan_insurance`, `amb.2025.k1p_llc_member`,
`amb.2025.k1p_prior_with_activity`, `amb.2025.f7203_prorata_places` (`ambiguities/2025.yaml`); `amb.ny.2025.whole_dollars`,
`amb.ny.2025.small_business_scope`, `amb.ny.2025.withholding_forms` (`ambiguities/ny/2025.yaml`);
`amb.2026.carloan_heir_original_use` (`changes/2026/carloan.s1a.yaml`).

**Still blocked on the IRS:** the final 2026 documents (i1040gi, i4562, p946, p463, p970, i8995a, i1040sd, p501, p560
and the other drafts; T-011, T-322, T-328). The 2026 rehearsal builds cleanly with the unpublished documents stood in
(T-317).

**For the owner:** T-326 (the 2026 preparation decisions taken on the owner's behalf); whether refusal reach stays in
the light tier (moved there in batch 1; the owner's commit-guard rule of 2026-11-22 had listed it as release-only); the
Roth path's change (BUG-1416: a joint-return Roth contributor is now tested against the person's own compensation,
`person.ira_own_comp_over`, instead of the Kay Bailey Hutchison test, which refused every such contributor with
compensation under $14,000); T-355 (what must be done before the K-1 forms are wired). The owner's grant of 2026-11-22,
extended through this release, has now been used; whether it continues is the owner's call.

**Records to know:** the wave's coordinator record and every lane's message and state file are in the main checkout's
`.claude/wave-2026-11-24/` (untracked). Its worktrees are archived.

# 2026-11-24: released `r2026.11.24.1`; next release prioritizes process and tool fixes, then open bugs, then 2026 (superseded by the entry above where they differ)

**State (2026-11-24).** Release `r2026.11.24.1` is `main` = `d63d282a`, pushed with its tag; `next` is `main` plus this
commit. The release holds every lane of the 2026-11-22/23 wave (the entry below lists its integration commits) and the
release preparation after it: T-353 (`7466debd`, the 67 year-drifting ids and the two s2 add-back helpers renamed),
`f2377cc2` and `2bbcb319` (year changes apply again, review debt cleared, full-tier findings), `4c8ebd83` (sampled
reviews ruled, BUG-1202 fixed), `d63d282a` (mutation lanes A to H, the defaults fill of `scope.trade_act_repaid` and
`scope.remic` into the no-default fixture files, the engine differential repaired). It was tagged on a release-mode
full run green on tree `4a9ff814`; no open bug was allowed. Every linked worktree is archived; only `main` and `next`
remain as branches (the others are local `archive/*` tags).

**Autonomy (owner, 2026-11-24).** Through the next release (the one after `r2026.11.24.1`), the owner's grant of
2026-11-22 stands: operate autonomously and treat any course of action the coordinator would recommend as approved.
Decisions taken under it are recorded where the work is (briefs, commit messages, bug entries, ambiguity entries) and
reported to the owner. Still referred to the owner: choices between readings of the tax law that change amounts
(ambiguity entries marked for the owner), releasing with `--allow-open-bugs`, any `--no-verify`, pushing anything other
than a release, and any change to this grant. How the work is run: `CLAUDE.md`, "How a wave of lanes runs".

**Owner direction (2026-11-23) for the next release.** In order: (1) process and tool fixes, first those that cut
development time and cost; (2) all open bugs; (3) 2026 and model work. Coverage expansion is frozen until all three are
done; fixes inside existing coverage count as bugs. The ranked work is at the top of `TASKS.md`; its source is the bug
characterization in the main checkout, `.claude/scouts-2026-11-23/bug-characterization.md` (untracked): 212 defects
and 107 closures since `r2026.11.16.1`, 63 defects open at the time, and 25 candidate new instances not yet confirmed.

**Owner decisions of 2026-11-23** are in the entry below (EIC, HSA split, charity band).

**Records to know:** the 68 agent-run rows of 2026-11-22/23 that sat uncommitted in the main checkout's
`research/costs/agent_runs.jsonl` are in `<git common dir>/agent-runs/pending.jsonl` (copy of the file before the move:
`.claude/wave-2026-11-22/agent-runs-backup/`); they reach the ledger at the next fold. BUG-1114 is closed by BUG-1225
(fixed by BUG-1182). Several items the entry below lists as open were done in the release preparation (the year-change
operations, the pinned mutation arguments, the review debt, BUG-1214's reaches); check each against `reports/bug_status.md`
before relying on the list.

# 2026-11-23: the 2026-11-22/23 wave integrated on `next` (superseded by the entry above where they differ)

**State (2026-11-23).** `main` = `870cc146` (round F); last release `r2026.11.16.1`; nothing of this wave is released.
`next` holds every lane of the wave, oldest first: `9a2b3e9c` (release gating: next/main split, light commit tier,
preflight), `f4d8ea31` (batches 1 and 2: rollover tools T-339 to T-346, 2026 parameters and finals refresh, closures,
wording and round F fixes; BUG-0998 to BUG-1118), `ed6c46ea` (five lanes: speed, rb, left, wk1, wk2; BUG-1119 to
BUG-1128), `25e48ec0` (six lanes: ty26-ops, hh, adlow, fx-seqbi, fx-eduhsa, fx-capital; BUG-1129 to BUG-1172),
`8175c23d` (three lanes: advfix-land with the retirement findings, fx-ny with nyfix, fx-itemized; BUG-1173 to
BUG-1224), then the commit holding this entry (the `worktree_data.py carry-back --keep-main` option, ledger-fix
`3bb2046c`, and this entry). Each integration commit's message lists its lanes, merge resolutions and review debt.
The wave's worktrees are archived (`tools/worktree_gc.py archive`); their review data is carried back to the main
checkout.

**Owner decisions (2026-11-23).** EIC self-only age (`amb.2025.eic_self_only_age`): the Pub. 596 reading. EIC head of
household with a nonresident spouse (`amb.2025.eic_hoh_nonresident_spouse`): the Pub. 596 reading, unchanged. HSA split
(`amb.2025.hsa_split_spouse_eligible`): only the shared family months are split, as built in fx-eduhsa. Charity band
(BUG-1204): kept as built; refuse past the 60% and 30% legal limits, below them `sa.charity_limited` decides.

**Open work from `.claude/wave-2026-11-22/after-int-queue.md`**, each checked against this tree on 2026-11-23:
- W2 guard (offer `scope.nol` only after a business or disaster route): not built; `scope.nol` has no `gated_by`.
- W4 guard (re-ask when a non-land rental has an empty building list): no such check found in `forms/2025/rental.yaml`
  (searched, not walked).
- BUG-0993 (rental building basis prompt) and its `rprop.credit` help draft (`leftovers-check.md`): open.
- `samples.confirmed_bugs()` counting an id inside a "no defect" class (queue item 6), and `core.hooksPath` pointing at
  the main checkout's hooks (item 19; commits use `git -c core.hooksPath=tools/hooks commit`): neither is in
  `BUG_INVENTORY.md`; not filed.
- Agent-run rows of the wave (item 11): not in `research/costs/agent_runs.jsonl` on `next`. 53 rows of 2026-11-22/23
  sit uncommitted in the main checkout's working copy of that file; they reach `next` by a fold or a copy there.
- BUG-0764 (AMT line 7 over-refusal at $0 taxable income): open. The kill fixture drafted at
  `/tmp/scout-mutants/fixtures/amt_l7_zero_taxable_income.json` is not in the repository (unverified whether /tmp
  still holds it).
- Mutation survivors `s8812.line18a` and `person.f8919_line10` (item 14): both still argued in
  `reports/2025/mutation.md`; whether they were re-looked at after advfix is unverified.
- BUG-1124 (f2441 fixture), BUG-1127 (W7, one `sales.special` question per return), BUG-1136 (fx-eduhsa-05, an AOC ban
  also blocks the LLC): open. BUG-1125 (W5) is recorded fixed by a help change; whether the follow-up question for
  filers 16 to 23 is still wanted is unverified.
- adlow mediums BUG-1151 (NY S-201), BUG-1152 (NY railroad S-122), BUG-1154 (Roth-only excess contributions): open.
- BUG-1212 (New York itemize choice; the fx-ny-04 subject, owner's call; lane recommendation: leave filed as low): open.
- fx-capital and fx-seqbi leftovers, per their messages (not rechecked): code H not in the `sales.code` list;
  `qbi.prior_form` asked of filers without QBI; the generate.ts premiums-over-Form-7206 differential at release.
- T-353 is done on branch `rename-t353` (TASKS-DONE.md): the 67 ids and the two s2 add-back helpers are renamed in the 2025
  tree. `year_changes.py --check` still fails on 7 operations of `changes/2026/` (BUG-1300), and 46
  pinned mutation arguments no longer hold (BUG-1301); both were already true on `next` before the rename.

**Review debt the integrations recorded** (run before the release): class M person (BUG-1207's
`person.tip_employers` and the other person changes since fx-ny's run), sc and sa against the combined form changes,
and f1040 (no candidate matched the merged computation at `25e48ec0`; rerun on Claude at `8175c23d`, agree 589:
recheck whether that settles it, unverified); index lines current on neither side (transcription sa 1, sc 3; render sa
1, 4, 17; render s1 8a); `ny_it201` render 40 and 48 (ruled a finding of BUG-0762) and 1; household transcription
`hoh_fails`; the sampled screen, false-no and completeness reviews due at release (advland's, adlow's `f4952` gate and
screens, fx-capital's `sd.sold_other`).

**Tool bugs and other open entries:** BUG-1170 (`siblings.py --check` re-tests entries already committed on `next`),
BUG-1171 (`rule.py --amend` cannot set the drop flag on a ruled class M section), BUG-1214 (unscoped interview-rules
finds nine problems on `next` itself), BUG-1215 (wording of the three new New York screening questions). Because of
BUG-1171, integration 5 set the drop flag by hand on fx-ny's 33 New York whole-dollar class M rulings
(`amb.ny.2025.whole_dollars`; the count is that commit's) and removed those lines from their fixture cases, as every
earlier ruling of that ambiguity is set. Counted on this tree: every ruling naming the ambiguity has drop set, 76 in
`reviews/ny/2025/classm/ny_it201.rulings.json` and 172 across the New York class M rulings files.

**Open owner-facing points:** T-312, T-326, T-332 and T-333 (listed in the entry below); the IRS 2026 finals are still
expected December 2026 to January 2027 (T-011, T-322).

# 2026-11-22 evening: release gating landed on `next`; integration wave in flight (superseded by the entry above where they differ)

**State (2026-11-22).** `main` = `870cc146` (round F, pushed); last release `r2026.11.16.1`. `next` = `9a2b3e9c`: round F
plus the release-gating change (next/main split, light commit tier, preflight, release-only full checks;
`docs/2026-11-05_release_gating_design.md`, amendment of 2026-11-22; `CLAUDE.md`, "Commit guard and releases"). Work is
committed on `next` or a lane branch, never on `main`; `main` moves only by `tools/release.sh`. A commit needs a green
light-tier run (`tools/check_all.sh`); the full tier runs only at a release.

**Owner decision (2026-11-22).** Back on Ultra: heavy parallel work in worktrees, with agent autonomy. The usage-scarcity
rule of 2026-11-16 has ended (`CLAUDE.md`). Reviews run on Claude (`claude-opus-5-5`; owner, 2026-11-21); DeepSeek is
qualified and not callable (`tools/transcription/families.json`).

**In flight, not on `next`** (check `git worktree list` and each branch before relying on this; none of it is released):
- `integrate-1` (worktree int1): about 500 staged files: year rollover T-339 to T-346, the 2026 finals, fixes for
  BUG-0998 to BUG-1113; BUG_INVENTORY.md highest entry there BUG-1118. [flight]
- `integrate-2` (worktree int2): batch 1+2, staged on `next`; the queue of
  `.claude/wave-2026-11-22/after-int-queue.md` waits for it. [flight]
- `adversarial-fixes` (advfix): fixes of the adversarial scouts' medium findings and T-333 mediums (Form 8919 reason code G,
  s2, s8812, retirement, person.yaml, scope.yaml); uncommitted. [flight]
- `ny-schedule-e` (nyfix): NY IT-201 line 11 and depreciation decoupling; staged. [flight]
- Lane branches off `next` (worktrees adlow, hh, left, rb, speed, wk1, wk2 ...): scout and fix lanes of the wave; each lane
  claims its forms with `tools/claims.py`. Their reports are in `.claude/scouts-2026-11-22/` and are testimony: confirm each
  finding against the archived source and the current YAML before fixing. [flight]

**Queued once integrate-2 is on `next`** (`.claude/wave-2026-11-22/after-int-queue.md`): the BUG-1094 closure (not a defect,
p970 p. 11); guards for W2 and W4; nyfix and advfix onto `next`; the 2026 operations of
`.claude/wave-2026-11-22/ty2026-ops-ready.md` (BUG-1031 AMT phase-out rate, BUG-1032 IRA rate labels, T-353 renaming of 67
ids; blocked until other branches release their form claims); BUG-0993 fix; the tool bug in `samples.confirmed_bugs()`;
the two pending nyfix defects (05 and 06).

**Open owner-facing points:** T-312 (redraft choices), T-326 (2026 preparation choices), T-332 (owner walk) and T-333
(judgment records) of the 2026-11-15 expansion areas. The IRS 2026 finals are still expected December 2026 to January 2027
(T-011, T-322).

Read first: `CLAUDE.md`, then `docs/2026-11-05_release_gating_design.md` (last section), `tools/README.md`, and the
"What governs the work" table of the entry above.

# 2026-11-17: handed to DeepSeek (opencode) until the IRS final 2026 forms; round F staged in `.claude/worktrees/fr2`

**FROZEN 2026-11-18.** Work paused for the owner's absence. Read `.claude/freeze-2026-11-18/FREEZE.md`
(main checkout, next to the worktree) or `handoffs/FREEZE-2026-11-18.md` before touching anything: it names
the exact tree state (439 files staged at `213058b3`, restore hash `6ff27dbb`), what is finished (per-form
reviews green, three pending bugs), what is open (sampled reviews 9% adjudicated, round F uncommitted), the
diagnosed cost cause (the screen subject hash change made 157 of 166 screens due at once), and the resume
steps. The DeepSeek balance is empty.

**State:** `main` = `213058b3` (pushed); last release `r2026.11.16.1`. Round F (fix round) is complete and staged, not
committed, in worktree `.claude/worktrees/fr2` (branch `fix-round-2`); its paid review round is half done. The owner
(2026-11-17) handed orchestration and reviews to DeepSeek via opencode; Claude returns for the IRS finals push.
**Read `handoffs/HANDOFF-DEEPSEEK-2026-11-17.md` first**: state, the review-family switch to decide first, the steps to
finish round F, the queue, and the lessons.

# 2026-11-15/16: fix round B1 and the coverage expansion (superseded by the entry above where they differ)

This entry holds the "What governs the work" tables and the 2026-11-15/16 record; its state statements are dated. Earlier entries are historical and are in
`handoffs/HANDOFF-NEXT-SESSION-ARCHIVE-2026-11.md`. Read this entry, then the documents in "What governs the work"
below for the kind of work you are doing, then the top of `TASKS.md`.

## State


- **Last release:** `r2026.11.16.1` (2026-11-16), the newest release tag before this commit; `git describe --tags
  --match 'r*'` gives the commits after it (a file cannot name the commit that holds it).
- **Figures**, read from this tree: `BUG_INVENTORY.md` 1,224 entries (highest BUG-1224), 105 open, 4 of them covered
  by a `TASKS.md` row (`reports/bug_status.md`); `TASKS.md` 73 rows not done; scoreboard 692 of 3,911 computed lines
  (17.7%, `reports/2025/evidence.md`); estimated filer coverage 85.9% of returns (`reports/2025/filer_coverage.md`);
  156 ambiguity entries, 152 linked to a line (`ambiguities/2025.yaml`).

- **On `main`** when this entry was written, oldest first: `c556c598` (the coverage report lists at most 8 cases per
  branch; `interview_length` runs at a release only), `a2f24909` (the whole-interview redraft landed: questions,
  coverage rows, its review round), `8a5a25d8` and `66a808c8` (tax year 2026 preparation, batches A and B: year
  changes as operations, carry, operation kinds, archive; interview walks on worker threads), `acde74b5` (fix round
  B1: the goal-1 round's eighteen fix lanes, BUG-0656 to BUG-0764), then the coverage expansion commit, which holds
  this entry.
- **Tax years:** 2025 is the only adopted year (`years.json`: `adopted` and `ny_adopted` are `[2025]`). 2026 is
  prepared, not adopted: the definition changes as operations in `changes/2026/` (checked on every check-all run),
  parameters and tables staged in `research/ty2026/`, plan in `docs/ty2026/ADOPTION.md`. The IRS finals are expected
  December 2026 to January 2027 (T-011, T-322).
- **Reviews:** qualified families by tier (owner 2026-11-17): a form is satisfied by any qualified
  family's current log. Qualified families `claude` and `deepseek` (`tools/transcription/families.json`); only Claude is callable
  (model `claude-opus-5-5`); GPT is advisory and not callable.

## Landed on 2026-11-15/16, and what is open

- **B1** (`acde74b5`): the goal-1 round's eighteen fix lanes, with their round-2 reviews and rulings.
- **Coverage expansion** (owner, 2026-11-15: release with the expansion), integrated in one lane: Schedule E with Form
  8582, Form 1116 with Schedule B, digital assets, married filing separately, dependent filers, Schedule 1 other
  income, pay not on a W-2, and the partnership and S corporation K-1 forms (Form 7203 with them) landing unwired
  (`scope.k1` still refuses). Left out: the estate and trust K-1 lane (`x2-k1e`, no class M possible before the K-1
  wiring), `qdcg_amount` (lands with Form 8615, not started), and the computing of Schedule 1 line 8u (reverted after
  two medium review findings; inmate pay refuses at `s1.line8_other` again; T-336). These areas pass the mechanical
  interview checks but have NOT had the owner's walk (T-332) or the written judgment record (T-333); until then they
  are not at the redraft's standard.
- **Release `r2026.11.15.1`** was never tagged; the last release is `r2026.11.16.1`.
- **Open findings, by owner decision left open for this release:** the 42 medium findings of the release's sampled
  reviews (mostly questions narrower than their rule, so a filer answers No and an item is dropped, about 25 of
  them in the expansion's new areas; a smaller set of logic errors in the K-1 and rental areas). The owner sets the
  fix plan after the release; `python3 tools/bug_status.py --open` lists them.
- **Interview walks of the new areas** (before/after, 2026-11-15): every typical filer of the seven areas now
  completes; the filer with none of them goes from 56 to 58 steps: digital assets (+1, by design) and
  `f1040.tax_exempt_interest` now a screen for every filer (+1, from lane g1-f7b, not justified by its note).
- Owner decisions of 2026-11-15, recorded in this documentation commit: the coverage expansion protocol adopted as
  normative, with its stop rule (section 1.1) and married filing separately run in parallel with wave X1 (section
  8.9); a defect entry whose fix is only proposed says "Proposed fix:" (`tools/README.md`, bug inventory);
  `interview_length` runs at a release, not in the full-tier commit gate (`c556c598`; `tools/release.sh` sets
  `CHECK_ALL_RELEASE=1`).

## What governs the work

Normative documents, by the kind of work. Read the one that applies before the first change.

| Work | Read |
| --- | --- |
| Any work | `CLAUDE.md` (the owner's standing rules: models, inference cost, worktrees, background waits, parallel lanes); `docs/consolidation_charter.md` (architecture, the verification system, the order of work, the documentation conventions in section 6) |
| Validation, rulings, human review | `docs/2026-10-24_validation_policy.md` |
| Adding or changing an interview question, topic or form | `docs/2026-11-13_interview_construction_protocol.md` |
| Bringing a refused form or situation into scope | `docs/2026-11-15_coverage_expansion_protocol.md` (owner decision 2026-11-15) |
| Releases and the check tiers | `docs/2026-11-05_release_gating_design.md` (approved 2026-11-05); `tools/README.md` ("Review rerun guards"; "Sampled completeness, screen and false-no reviews") |
| Tax year 2026 | `docs/ty2026/ADOPTION.md`; `docs/2026-11-14_year_change_operations.md`; `changes/2026/README.md` |
| New York | `docs/ny/INTEGRATION.md`; `docs/ny/2026-11-14_ny_year_handling.md` |

**Standing decisions** are in `CLAUDE.md`, `handoffs/HANDOFF-HARDENING-1.md` (the owner's decisions of the hardening
phase), `docs/provisional/DECISIONS.md` (questions of the interview redraft settled by the coordinator under the
owner's delegation of 2026-11-14; each says how to reverse it) and the `TASKS.md` rows that name an owner decision
(T-326 lists the 2026 preparation decisions taken on the owner's behalf, for the owner to confirm).

## What is a record, not guidance

These are records of past work. Cite them as evidence of what an agent did or found on a date; never follow them as
instructions, and check any claim in them against the tree before relying on it:

- `docs/provisional/lanes/` (one note per agent lane, with the lanes' `*_work/` scratch), `docs/provisional/walks/`,
  `docs/provisional/map_work/`, and `docs/provisional/STATUS.md`, `MAP.md`, `NORMS.md` (the redraft's working
  documents, superseded by the landing and the interview construction protocol). See `docs/provisional/README.md`.
- `docs/records/` (dated folders of a round's lane briefs, design scouts and coordinator notes, kept verbatim as worked
  examples for the coverage expansion protocol's section 8.7; placeholder ids in them are not rewritten).
- `handoffs/`, except `HANDOFF-HARDENING-1.md`; the archive of this file.
- Dated documents in `docs/` other than the normative ones above: each is a point-in-time document.

## Next

The order of work is at the top of `TASKS.md`. Open owner-facing points are listed in the entry above (T-312, T-326,
T-332, T-333); the in-flight lanes are listed there too.

# 2026-11-11/12: the interview redesign's first slice is built and on main; the owner's walk is next

**State:** `main` is pushed through `abf7d60a` (the commit after it holds this entry). Nothing is running except the
interview server the owner walks (`node engine/dist/main.js serve --dir ~/Documents/Tax-Interview --port 8791`, started
from main at `abf7d60a`). No release has been cut since `r2026.11.06.1`. All agents and paid reviews since the owner's
switch on 2026-11-10 ran on `claude-fable-5-2`.

**What the session was for.** The owner walked his own return and found the interview unanswerable by a person without
tax vocabulary (docs/2026-11-11_owner_walkthrough_notes.md). The redesign's intent and every decision are in
docs/2026-11-11_interview_redesign_intent.md: plain at the top, airtight underneath, nothing a catch-all covers
dropped, proven on a slice first. The slice's design is docs/2026-11-11_interview_redesign_slice_design.md; what the
archived credit instructions say against it is docs/2026-11-11_interview_redesign_sources_check.md. T-282 holds the
steps and the figures.

**Landed (first-parent, oldest first):**
- `ba972a9c`, `5ecc2fb9`: the instructions of eleven credit documents archived; the sources check.
- `3359c988`: the words a filer reads (`engine/src/interview-words.ts`, reports/2025/interview_words.md).
- `8acf6830`: the opening. One first question records roles and the joint status; `person.role` is not asked;
  per-person questions are reworded for display from closed word lists the build checks
  (reports/2025/person_wording.md); plain notes accompany three refusals. BUG-0607 to BUG-0609.
- `0ff57e0e`: the coverage check. Each row of interview/2025/coverage/ is a situation, its answers and the end it must
  reach, walked with no model (reports/2025/interview_coverage.md; 79 rows now).
- `e70f95bb`: health savings accounts. `f8889.unsupported` replaced by short refusing questions; the block asked
  together by the `seq` bank field and direct targets. BUG-0610 to BUG-0618.
- `abf7d60a`: credits. `scope.credits`, `s3.line12`, `s3.line14` removed; plain parents with the narrow questions
  beneath; nine questions for a filer with none of the situations. BUG-0619; BUG-0620 open.

**Tried and dropped:** a reader test (a model answering as an invented filer). It passed the interview the owner found
unanswerable; the owner judged it neither realistic nor meaningful. Its branch `worktree-agent-aba087062001bfbeb` is
unmerged; its ledger rows and `.transcription/reader/` remain in the main checkout's ignored review data.

**What the owner should know before walking.**
- The measures are the words read, the coverage check and his walk. Whole-interview words moved little (T-282 has the
  figures): the slice is three topics of many.
- Help grew wherever a review finding was answered; health savings accounts most (T-288).
- Question order is still not by topic, for two causes found late (T-284). In credits a parent is followed by its
  children except the three rare children of the foreign question.
- Open residuals a filer could meet are in BUG-0620 and BUG-0613 to BUG-0618.

**How the work went, for whoever runs lanes next.**
- Every build lane's final review round found wording that gave a wrong value or a wrongly accepted return (five in
  health savings accounts, three in credits), almost all in help sentences written to answer earlier findings. The
  rule that worked: the lane stops and reports such a finding before fixing; a unit already edited once is recorded
  open, not edited again.
- Two lane agents outgrew the model's context mid-landing. A fresh agent finished each from the worktree and a written
  handoff; ask a long-running lane for that handoff before its landing, not after.
- A lane cut from an older tip was replayed onto main by rerunning its own scripts on main's files; its form and
  fixture files main had not touched came out byte-identical.
- The server test failed once with a connection reset under load on a tree that changed no code (T-283).

**Next.** The owner walks the slice (T-282 step 4), then decides the rollout (step 5) with T-284 to T-290 in view.
T-276's remaining families and the umbrella gates U3, U4 and U1 stay on hold until then.

# Night 2026-11-10/11: phase 3 fix lanes landed, display rewording, five tech-debt items

**State:** `main` is pushed through `7e2172ad` (the next commit after it holds this entry's update). No release has
been cut since `r2026.11.06.1`. Every lane launched in the session has landed and nothing is running. Review spend in
the session, from `.transcription/costs.jsonl`: $81.59 in 140 calls ($24.87 in 59 calls on `claude-opus-5-5` before the
owner's switch, $56.71 in 81 calls on `claude-fable-5-2` after it). No open rulings; transcription, render and class M
logs current. `canonical/` in the main checkout was rebuilt at `7e2172ad`, so a UI server started now shows the merged
interview.

**Landed (first-parent, oldest first):**
- `38f7b30c`, `d7c84578`, `3f589ccc`: lanes F (test-serve), B (question review tool, first full pass, 674 findings
  ruled, BUG-0498 to BUG-0576) and E (umbrella gates design).
- `5fd0fa1c`, `bbd20a86`, `cd7aa2e0`, `85c19914`, `b90c2787`, `dbc455da`: fix lanes 1, 4b, 2, 3, 4 and 5. The 45
  value-changing findings of the question review are fixed (Schedule C; IT-201; Form 5695; carloan, s1a, otjob, s179,
  asset, div, sales; person, retirement, dependent, f2441), and once-per-return amount and yes/no questions name the
  spouse with one phrase, "(or, on a joint return, your spouse)". BUG-0577 to BUG-0593.
- `bf599378`: umbrella gate U2 (`sb.foreign_any` before the four Schedule B foreign screens; 3.0 fewer questions on
  complete full-profile returns, 111.2 to 108.2); the launch hook allows Fable for either class of agent work.
  BUG-0594, BUG-0595 open and low.
- `355d7302`: lane 7, `engine/src/spouse-wording.ts`: question text and line labels handed to an interactive client
  read "you or your spouse" on a joint return and "you" otherwise; the stored conditional text shows only while
  `f1040.status` is unanswered (it is the first or second question on every standard walk). Stored text, `canonical/`,
  `rendered/` and reports are unchanged. The build fails on a near-miss of the phrase.
- `131747ca`: lane 6, wording fixes from two independent source checks of the spouse edits (BUG-0596; BUG-0597 open).
  49 one-form Form 8962 fixtures withhold `f1095a.b_counted`.
- `e554f671`: process lane. Review tools refuse to run on stale rendered text (BUG-0599); check-all prints its step
  times by stage (`tools/check_times.py`).
- `ddb6bd99`: T-259. The Lean comparison runs over the general generator's returns (400, seed 7): 562 of 564 federal
  inputs given, 0 differences in either jurisdiction; its self-test plants 16 differences (BUG-0598).
- `2e13fd84`: T-267. The mutation check's pin digest leaves out question wording; all 81 pins re-made after each was
  shown to match and each argument was read.
- `abf6c558`: bookkeeping (T-259, T-267 done; T-269 to T-275; three studies under `docs/`).
- `bdfc9a1e`: twin lane. `tools/check_twins.py` keeps the two copies of Form 8863 Part III in step, with intended
  differences declared in `reviews/2025/twins.json` (BUG-0600).
- `2be2a2cf`: `tools/check_year_ids.py` refuses any new id that carries a tax year (baseline `tools/year_ids.json`).

- `7710ad87`: T-269. All 626 fixture defaults audited; two that were not truthful answers withheld.
- `bc0e582a`: T-271. One corpus definition for the Lean comparison and the properties check; `tools/step_output.py`
  makes check-all require the line each in-step self-test prints. The New York lines stay in the federal run.
- `1fd531f9`: T-277. Conditional withholding and consistency rules in `defaults.json`; `dependent.lawful` defaults to
  yes; 65 per-case nulls removed. BUG-0605 and BUG-0606 open.
- `e29575ff`: gate lane. Five conjunctions on `dependent` and Form 8962 rewritten as nested `choose` (the top four
  families of the interview-rules catalog): asked-and-unread questions fall from 373 to 31 on a 2,000-return sweep, no
  open question at completion can refuse the return, and the interview-rules baseline is empty (BUG-0603; BUG-0604
  closes BUG-0487 and BUG-0601).
- `7e2172ad`: T-278. The Lean evaluator answers a batch of cases per process; values byte-identical to the per-case
  binary on every case. `compare` takes 114 s standalone where it took about 270; inside the full tier
  `engine_differential` now sets wave 2 alone.

**Morning of 2026-11-11, the owner present.** Three lanes had stopped at about 06:30 on a Fable usage-credit error
with nothing changed, and were restarted. The owner then decided: the gate lane continues (it was launched overnight on
the coordinator's recommendation); the remaining 17 interview-rules families and the widening of the check wait until
he has read docs/2026-11-11_interview_rules_catalog.md; untruthful defaults are handled by conditional withholding
with a build check (T-277, done); the Lean binary gets a batch mode (T-278, done); the three newly single-gated
inputs stay unmarked and `gated_by` is decided for all such inputs at once (T-281); a mechanical backing for the
hand-written mutation arguments is opened as T-280, to be done before the remaining families.

**Decisions the owner made in the session (2026-11-10):** fix lanes may make structural changes where wording cannot
fix a finding; the spouse phrase is the conditional one, shown reworded by filing status; the rule goes on Form 5695,
IT-201 and f2441 too; lanes run their forms' reviews before committing; from mid-session all agents and review calls
use Fable (`claude-fable-5-2`) and cost limits are lifted; lanes are replayed onto main where the BUG id checks block
a merge; the restricted-stock-unit clause in `sales.wash_loss` stays only if sourced (it was not, and is removed); U2's
territory wording stays, its Form 5471 and line 8 screens are widened to the gate, the nonprofit-board and deemed-owner
cases are low bugs; independent source checks of the spouse edits; all four tech-debt items added to the queue. Then:
work through the night on the coordinator's recommendations; goals are integrity, consistency, efficiency and
intelligibility; do not minimize cost, remove cost that returns nothing.

**Decisions taken on the owner's behalf overnight, for review (each is reversible):**
- T-267 narrows the digest for parameter, enum, table and definition premises too (citations, titles and notes left
  out), beyond the task row's wording-only scope. Refusal text stays in the digest.
- T-259's self-test was widened from 3 plants on one line to 16 across the value kinds before it merged.
- Form 8863: the twin check (the study's option A) instead of merging the text. Whether the text must exist once is
  T-274.
- Year-bound ids: no id renamed. A rename cannot be carried mechanically (measured), so the check against new ones was
  built and the rename is left for adoption of the 2026 tree (T-261).
- The `f1095a.b_counted` default is unchanged; the one-form fixtures withhold the answer instead.
- Lane 7 also rewords the 32 line labels shown on the interview's values sheet; reports keep stored labels.
- Lane 6 took the extra readings lane 7 flagged (s1, sli, ssb, household), so four more forms were re-reviewed.
- The earlier Opus reviews were not rerun on Fable (no measured defect; the instruction read as forward-looking).
- The interview-rules check was not widened (T-276). The top four families were then launched before the owner woke,
  which he confirmed in the morning; the other 17 await him.

**Open, for the owner:**
- T-276 / BUG-0602: `interview-rules` still classes only the three complete returns its seed draws. Over 5,000
  generated returns 70 question templates were affected (46 lines, 21 families); four families are fixed. Decide the
  other 17 (41 lines on 13 more forms, their reviews, one fixture moving from false to unknown on an incomplete
  state) and whether to widen the check, after T-280. Catalog and a tested patch per family:
  docs/2026-11-11_interview_rules_catalog.md, docs/patches/2026-11-11_interview_rules/.
- T-280: 86 hand-written mutation arguments, none checked by a machine; five were added by the gate lane.
- T-274: must Form 8863 Part III exist once (a build-time template, which the spec does not have), and should the
  unrolled months of Form 8962 and Form 1095-A (2,346 lines) be planned with it?
- T-261: is a verdict carried under a proven rename acceptable evidence; does the 2025 tree stay under change after
  2026 is adopted; the 36 year-free names.
- T-273: options to shorten the full tier (docs/2026-11-11_check_all_timing.md).
- T-272: the older spouse wordings (about 26 parenthesised, 45 plain "you or your spouse", 21 "either of you") and the
  per-person frame are not reworded for display.
- T-275: the BUG id rule that cannot be carried out on a branch.
- U2's umbrella question is about 640 words and its line 8 screen about 190; the owner said he would judge the length
  when walking his return. Its gate's false-no and screen samples are due at the next release.
- Questions left unedited as unsure by the lanes (spouse's separate prior-year carryovers on f4952, qbi, f8960, clcw;
  `f8863.ban`; six Form 5695 "you owned / original use" questions; three IT-201 credits questions; the 8 refund
  worksheet questions, BUG-0593; `ny_it201.ask.item_c` and 13 return-level IT-201 questions).
- Whether the spouse rule should reach questions asked once per roster item (car loans, sales, assets, Form 1095-A).
- T-236: the owner's walk of his own 2025 return in the UI is still the phase's test.

**What was verified and what was only reported.** Verified by the coordinator for every landing: the commit's parent,
its tree against the tree a full-tier (or, for bookkeeping, fast-tier) run passed, the merged index tree before the
commit, and the push. Not read by the coordinator: the lanes' diffs, source pages and rulings. Independent checks
that were run: two read-only source checks of the spouse edits (81 edits: 1 wrong, 13 awkward, all fixed in lanes 5
and 6); the Form 8962 column (b) ruling (the project is right; the cause was the fixture default); deliberate breaks
of the new tests in lane 7, T-259, T-267, the twin check and the year-id check. Two agent claims were found false
and corrected: lane 5's first agent reported its render reviews current when none had run, and said its edits were
grounded in their cited pages when 31 of 43 rested on the general joint-return rule (i1040gi p. 13). Rulings by the
fix lanes' agents have had no independent read except Form 8962's.

**Process cost that returned nothing (and what was done):**
- Stale rendered text: three paid reviews repeated. Fixed (BUG-0599).
- Pin digest covering wording: 35 re-pins. Fixed (T-267).
- BUG ids: every lane replayed or held uncommitted; merges strictly one at a time. Open (T-275).
- The full tier on every wording lane, where the hook asks only the fast tier: about ten minutes per lane run, a
  coordinator mistake. The full tier is half wave 2 (`engine_differential` with `compare`). Open (T-273).
- Fixture defaults that are not truthful answers manufacture reviewer value differences (24 fixtures on Form 8962,
  fixed; `dependent.lawful`, `dependent.edu_tin_issued` not). Open (T-269).
- Review cost estimates are priced from Opus history; Fable runs at about twice the estimate, and the gate refused an
  approval set at its own estimate. Not fixed; pass about 2.2 times the estimate.
- Reviews repeated because two lanes changed forms that read each other (Schedule 3, Schedule C line 5, IT-201 line
  64). Inherent to parallel lanes with line-scoped reviews keyed to readers; order the merges, or review after merge.

**Process lessons:**
- A lane that adds BUG entries cannot merge main into itself. Either keep its work uncommitted until its turn
  (fast-forward main under it, renumber, run, commit once) or replay its commit onto main as one new commit.
- A merge commit may not add a BUG entry, and a `Fix` field is for form lines (it needs `Fix lines` and `Siblings
  checked`); a tooling fix uses `Disposition`. Use `tools/new_bug.py`.
- A lane committed on main's tip, on a tree its own full-tier run passed, merges with no second run: the merged tree
  equals the tested tree. A lane cut from an older tip needs a run on main.
- Rebuild main (`npm run build`) before committing a merge that changes how fixture defaults resolve: the commit-msg
  guard counts affected cases with the built engine, and a stale `engine/dist` makes it count 0 and refuse.
- When two lanes regenerate the same report, take either side at the merge and commit the tree the run tested, which
  carries the regenerated file; do not hand-merge generated numbers.
- `carry-back` refuses files changed on both sides: check which copy the committed log was written from (the pass ids
  in the log against the index's count) before `--prefer-worktree`. `.transcription/rerun_summary.json` is only the
  last run's summary.
- `tools/commit_tested.sh` wants `COMMIT_TESTED_TREE` set to the snapshot tree, not the tested tree.
- Ask an agent to show a new test failing against a broken implementation before trusting it; and when an agent
  reports a count it cannot explain, have it diff the two runs.
- Treat an agent's "current", "none needed" and "grounded in the cited page" as testimony until a check or an
  independent read confirms it.

**Housekeeping, done on 2026-11-11 at the owner's word:** the 24 lane worktrees of the session and their branches are
removed (each checked first: branch merged into main, no uncommitted change, no review data main lacks), and the six
`backup/*` branches of replayed lanes are deleted. Two older worktrees are kept, `agent-a64a29b0e8ab56370` and
`agent-ada089006890714fc` (lanes of earlier sessions, both merged): their ignored review logs are older than main's but
name 3 and 20 review passes that main's current logs do not, and whether those passes are superseded was not
established. Older local branches from before the session are untouched. The catalog's scripts are archived beside its
patches. `tools/README.md` still says the full tier takes about 38 minutes (median 17). The charter still says "30
input ids and 93 ambiguity ids". The spouse rule is recorded in `interview/README.md`.

**Next:** the owner's decisions above; then U3 and U4 umbrellas, then U1 once its false-no review is clean (T-265),
the interview-rules rewrites he chooses (T-276), and his walk of the return (T-236).

# Night 2026-11-09/10: gate wave finished, phase 1 closed, eight defects fixed

**State:** `main` is pushed through the interview-layout commit below. No release has been cut since `r2026.11.06.1`.
Review spend this session (Claude only, `.transcription/costs.jsonl`): about $117. No open rulings; every review,
completeness and screen check current; interview-rules baseline empty (0/0/0).

**Landed (first-parent):**
- `8ff9b742` eic.zero reviewed (BUG-0468 closed for eic); carry.py judges log currency with `subjects.log_state` (BUG-0469).
- `20edb6bb` phase 1 remainder merged: human_review docs fast tier; the 22 held tech-debt rows decided (inventory 5.1:
  1 fixed, 2 partly, 4 proposals, 4 deferred, 11 won't fix); scripts run by hand documented; source catalogs under
  `tools/sources/<year>.json` and `tools/sources/ny/<year>.json`; charter renamed `docs/consolidation_charter.md`;
  proposals T-259 to T-263.
- `bed2d176` gate wave (BUG-0471): 62/11/4 held templates to 8/6/2; reviews of the changed forms ($65); completeness
  `elsewhere()` no longer reads a param as a line; mutation survivors killed (29 cases) or pinned.
- `164ca7a2` BUG-0479 (line-scoped catalog lists summed collections) and BUG-0470 (review scope parsed outside
  parentheses) fixed.
- `62c47c07` BUG-0474 to BUG-0478 fixed (s179 working-capital interest, Schedule C home expenses, market discount and
  contingent payment refusal, final-return carryover, Form 5695 installed date); open BUG-0487, 0488, 0489.
- `b9c5b37d` T-264: the last four held families, operand order, `person.work_ssn`, BUG-0473; baseline 0/0/0; BUG-0466
  resolved. Owner-accepted fixture changes: refusal or false to unknown on five incomplete-state fixtures. Open
  BUG-0490, 0491.
- `96ef8a7b` BUG-0472 fixed (chapter 11 debtor refused at return level); BUG-0495 fixed (siblings.py found entries
  renumbered at a merge).
- `436261d6` interview layout: `interview/<year>/` and `interview/ny/<year>/` (files named by profile); BUG-0496 fixed
  (siblings.py matched a quoted heading).

**Owner decisions (2026-11-09/10):** charter undated; New York catalog moved; the five phase 1 proposals are T-259 to
T-263; the unknown-on-incomplete trade-off of nested `choose` accepted (BUG-0471, BUG-0492); the five T-264 fixture
changes accepted; Claude review spend uncapped for the night; push without asking.

**Process lessons (now in the tools or worth keeping):**
- Renumber BUG ids in a branch commit before merging, not inside the merge commit (BUG-0495, BUG-0496).
- Rebuild (`npm run compile`, `build`, `render`) on main after every merge before running review checks or triage; a
  stale `canonical/` or `rendered/` gives false failures and wrong fixture counts.
- Only one check-all run per clone at a time; a refused start means wait and retry. The detached runner, not the
  launcher, is the pid to wait on.
- A merge commit must equal the tested tree: copy the run's regenerated reports into the index before committing.

**Open, for the owner:**
- BUG-0487 (Form 8962 question order), BUG-0488 (three sales rules), BUG-0489 (Schedule C refusal display), BUG-0490
  (SIMPLE salary reduction due date), BUG-0491 (New York use tax and DMV-paid vehicle tax): all open, unfixed.
- T-259 to T-263 (phase 1 proposals). Phase 2 (process rules enforced by tools) is next in the charter.
- `reports/2025/coverage.md` is 53 MB; GitHub warns above 50 MB. Consider trimming or Git LFS.
- Two old agent worktrees remain (`agent-a64a29b0e8ab56370`, `agent-ada089006890714fc`): merged and clean, holding only
  older derived review files (log views, triage) that differ from main's; safe to remove.

- The 51 tracked-but-ignored `.transcription/` and `.classm/` files are untracked (they stay on disk; check-all copies those folders in).

# Overnight 2026-11-09: T-257, phase 0 inventory, step (c) built

**State:** `main` is pushed through `182800b1`. Landed overnight (owner asleep, working from the owner's 1:05 plan):
`e2252227` bookkeeping; `695e6ef7` T-257 (triage evaluates line-scoped sections against their own pass reply;
refusal kept as fallback); `182800b1` phase 0 inventory (`docs/2026-11-09_consolidation_inventory.md`).

**Step (c) merged (`ea25cc6a`, owner 2026-11-09):** fixtures are per-form with test-data defaults
(`fixtures/2025/defaults.json`, `fixtures/ny/2025/defaults.json`, applied only by the test loader); 178.7 to 13.3
inputs per case; a changed existing default needs a `Fixture-default-changed: <input> (<n> cases)` commit line
(`tools/hooks/commit-msg`). Argon did not review it; the owner merged without that review.

**Owner decisions (2026-11-09):** all morning recommendations accepted. Step (c) merged; the T-257 prompt change
(name the condition of `shown_when` lines in line-scoped requests) is in progress; the 16 true-valued defaults
and the 94 restated mutation-killing inputs are accepted; the safe pruning is applied (backlog plan retired,
`README.md.orig` and `tools/structural_leaks.mjs` removed; untracking the 51 tracked-but-ignored `.transcription/`
and `.classm/` files is deferred: `commit_tested.sh` commits the tested working-tree snapshot, which still holds
them, so it needs a deliberate `git rm --cached` outside that flow); finished agent
worktrees are being removed. Kept after checking: `extract_tax_table.py`, `extract_macrs_tables.py`
(yearly table extraction), `ny_policyengine.py` (NY engine differential report), `migrate_completeness_debt.py`
(documented in tools/README.md).

# Merge chain cleared, consolidation started — 2026-11-07/08

**State:** `main` is pushed through `63273754` (the education lane, the last of the merge chain); the full tier is green on it.
The education lane (`63273754`: BUG-0446/0454 fixed, BUG-0456 data fix, NY pins, `tools/structural_leaks.mjs`
prototype) closed the merge chain; its review data was carried back with `--prefer-worktree` for the person
completeness files. No release has been
cut since `r2026.11.06.1`.

**Landed this session:** Form 8889 decedent remedy (`d05db7e6`); the retrospective archived in
`docs/2026-11-07_process_retrospective/` (`f6607ed6`); `worktree_data.py fill` (`7744f501`) and
`carry-back --prefer-worktree` (`fb3bc7f6`); T-255 carry.py fixes and rerun_all.py guards (`1525cae5`: a $3.00
owner cost gate, once per round, line-scoped by default); main's mutation and engine differential green again
(`8969807a`, BUG-0457); the triage.py refusal for line-scoped passes (`f733797f`); gates lane C (`5dbc39d4`);
check-all concurrency (`c595f9ee`: per-run records under `.git/check-all-bg/runs/`, two machine-wide slots).

**Owner decisions (2026-11-07/08):**
- Consolidation (T-256) comes before coverage growth; federal coverage stays at 78.4% until the project stabilizes.
- The review machinery and the fixtures are fixed **before** any further gate lanes: step (a) T-255 (done), step (b)
  T-258 (sound leak check), step (c) per-form partial fixtures with test-data defaults plus a small whole-return set.
- Partial fixtures: explicit defaults written into the test data, never engine defaults. (This settles decision 1 of
  the entry below.)
- The cost gate is $3.00. The carry-over tool stays strict about reworded input questions.
- Discussion with Gemini 4 Argon continues in `docs/ARGON_CLAUDE_DISCUSSION.md` (append-only protocol); use it for
  analysis and design critique. Decisions stay with the owner.

**Next:** T-258 (brief to be reviewed with Argon first); then T-256 step (c) and phase 0
(charter, inventory, TY2026 rollover measurement); T-257 (triage reads line-scoped passes).

# Web UI, formal gates and readable questions — 2026-11-06/07

**State:** `main` is pushed through `5d8c6fd` (R4, the last restructuring lane). The UI runs from `main` at
http://127.0.0.1:8791 (`node engine/dist/main.js serve --dir ~/Documents/Tax-Interview`). No release was made this
session; the next `tools/release.sh` is the first full run of everything below (G2's merge had its own full run).

**Landed (in order):**
- T-236 web UI: the server and page (`814a1ea`); the re-layout with sources and tabs (`2c1b77b`); source titles and
  designations, verbatim and checked (`2c1b77b`, `c41851e`).
- Formal gates, owner-approved design `docs/2026-11-06_formal_gates_design.md` (standing rules: the interview only
  words, formats, orders, groups and labels; only the evaluator's reachability hides a question). G1 tooling
  (`05aa303`: interview-rule checks, `gated_by`, gate screen review, false-no review); G2 (`a061e28`: `choose` takes
  Bool and enum alternatives; full tier green). The T-251 interview-layer topic layer is superseded and stays unmerged
  on its branch (`worktree-agent-aeba046e877ced9d9`).
- Structured question text (`b66f4ea`, R0) and every question over 800 characters restructured into a question,
  headings and lists with no word lost: scope screens (R0), f5695 (R1, `42a384d`), dependent/retirement/f8962/f1095a
  (R2, `c1e852d`), sales/asset/sc and seven more (R3, `6c7d46a`), person/s1/sa/household/ny_it201 (R4). Each form's
  stale reviews were rerun and ruled: $28.67 in paid calls (ledger 746 rows), no meaning change found.
- T-254 check-all speed: interview checks lean (`14a06ba`, build 258 s to 64 s); worker pools for the fixture,
  integration and server tests (`cb5e58f`); interview-rules on worker threads (`e0a59b6`). Fast tier about 11 min
  to about 5 min.
- BUG-0437 fixed (`ce992c6`: structured text kept in review prompts' one-line listings). Bugs registered: BUG-0431
  to BUG-0439.

**Decisions waiting for the owner** (details in the commit messages and agent reports):
1. Partial fixtures and gates (blocks the G2 leak rewrite and every gate round): a nested gate turns a partial
   fixture's decided value unknown where an earlier operand is unanswered. Are partial fixtures' decided values
   authoritative (complete those fixtures first), or may gates turn them unknown? Measured on f8880/f8889: the owner's
   AGI-first order fails 7 recorded fixtures; the sequential order fails none but saves no questions. Also: extend the
   mutation tool to reason through Bool `choose` first (3 pinned arguments name `use_last_month`).
2. T-254 items 3-4 (branch `worktree-agent-a4eceeb8ee9a5f170`, commits `d4067d5`, `a5c2d9b`, `6358a7f`, held): a
   traced dependency scheduler and a step cache. Fresh fast tier not faster (tracing doubles traced steps); reruns
   190 s; docs tier 90 s vs 133 s; the final tree never ran the full tier; cache soundness rests on stated untraced
   assumptions. The same commit holds the BUG-0431 guard and `tools/worktree_data.py` (clone, carry-back), and fixes two
   real races of the old waves. Adopt, adopt in part, or drop. Its bug numbers clash and need renumbering.
3. R4 wording: two numbered household lists became bullets (the format has none); one `household.unmarried` sentence
   moved after its list. Reviews accepted both.
4. Stale optional-family logs: `check_logs` fails on a stale DeepSeek log even where it is not second-family eligible,
   forcing small reruns or archiving (R1, R3, R4). Tolerate them?
5. Content fixes registered, each adding a clause: BUG-0433 (Form 8615 examples), 0434 (f5695 lived-in home), 0435
   (SIMPLE IRA rollover), 0436 (sales.code adjustments), 0438 (s1.line8r grant), 0439 (IT-201 line 1 cite).
6. Review tooling (R2, R3): `triage.py` evaluates only the whole reply, not a line-scoped pass reply; line-scoped
   requests list other lines by id and type only, so models zero hidden lines (f8962 11e, f8960's Form 1040 line 11).

**Hazard learned:** agents in worktrees write paid-review outputs and ledger rows into their own clone of the
git-ignored `.transcription/`. Until `worktree_data.py carry-back` lands, carry them back by hand: append the ledger
rows after the clone point and copy changed files three-way against an untouched clone (a plain sync overwrote newer
files once this session; repaired).

**Next:** the owner's decisions above, then the first gate round (C gates) on the formal-gates design.

# Process packages, release gating and T-245 — 2026-11-05/06

**State:** `main` is pushed through `f2850ce`, release **`r2026.11.06.1`** (the first release, made by `tools/release.sh --push`: a full
run on `e04b741`, whose only rewritten report, a date stamp in `second_family.md`, is the release commit). The
working tree is clean apart from this handoff.

**Landed this session:**
- `ce1e69a`, T-237 and T-240:
  - wording-blind transcription subjects (`WORDING` = label, help, note, display, ambiguity; display and ambiguity added
    by the owner), with a no-call migration;
  - a scoped catalog on line-scoped prompts (lines-v2). The A/B cost $2.75: prompts were 33–40% cheaper, and the
    verdicts were identical except for one sales model-error disagreement, which became AGREE;
  - a usage-limit circuit breaker;
  - `tools/new_bug.py` and `tools/task_row.py`.
- `e2adfe6`, T-238, release-gated check-all (`docs/2026-11-05_release_gating_design.md`, owner-approved). Also BUG-0426:
  background runs had compared HEAD-relative checks with the snapshot itself.
- `90d823d`, T-241: inference-cost guidance in `CLAUDE.md`. It was the first fast-tier commit (7.5 min).
- `e04b741`, T-245 (BUG-0427):
  - a choose past an unknown guard is a refusal only when every way refuses, in both evaluators;
  - `properties --ny`;
  - the mutation rules sharpened, with 21 pinned arguments.

  An independent review found BUG-0428 (fixed) and BUG-0429 (labelled). BUG-0430 is registered open.

**Committing now (the tiers, T-238):** the hooks require the exact tree green in the tier the commit needs. The hook
names the path that decides it (`tools/tier_paths.py`).
- Code or data change: `tools/check_all_bg.sh --tier fast` (about 7.5 min), then `tools/commit_tested.sh -F <msg>`.
- Bookkeeping only (`tools/docs_paths.txt`): `--tier docs` (about 3 min).
- Full-tier triggers (`tools/full_paths.txt`: mutate*.ts, compare.ts, lean/, tools/engines/, engine_investigations):
  `--tier full` (about 40 min).
- Session end: commit and push, then `tools/release.sh --push`. If it commits rewritten reports, `git push` again.

**Owner decisions (2026-11-05):**
- T-238 design: fast commits on main; release at session end plus the path triggers; the docs tier kept at ~3 min.
- Sentinel alert (lab-server): a Safari top-hit preload from the owner's own phone. No action.
- T-245: the engine rule; survivors handled by the sharpened rule plus pins, after an independent check; the seven
  answered-only pins registered for later (T-250).
- New backlog after T-236: T-246 (file-tree and docs sweep) and T-247 (contributor strategy).

**Next:**
1. T-236, the web UI pilot. An AP-12 readback is required first. Decide T-248 (eager all/any refusals, BUG-0430),
   T-249 (BUG-0083 refusal gates) and T-250 (seven answered-only pins) at that readback: the UI will show refusals on
   incomplete returns.
2. T-239 (triage auto-rulings) can run alongside the pilot or after it.
3. Unregistered:
   - the NY case `ny.household.single.4000`, whose id and note misstate its taxable income ($32,000);
   - `new_bug.py` accepts a Fix field without Fix lines, a rule only `siblings.py --check` enforces. It should refuse
     or warn.
4. Leftover agent worktree `.claude/worktrees/agent-aaacbb6063a95164a`: its work is in `e04b741`. Removal needs the
   owner's command (the classifier blocks a forced removal).

**Cost this session:**
- paid review calls: $2.75 (the A/B);
- agents: Opus about 1.53M tokens (A 290k, T-238 272k, T-245 723k, review 245k); Sonnet 59k.

**Verified vs inferred:**
- Verified: every commit's tree was green in its tier, and each was pushed; the A/B results; the BUG-0426 probe; the
  T-245 full run (mutation 280+7 federal and 44 NY; compare 0 differing).
- Inferred: the 21 pinned arguments and the transparency reasoning in BUG-0428's fix. These are hand-reasoned. The
  review covered the arguments, but came before the transparency fix.

---

# New York integration — 2026-11-05

**State:** New York (Form IT-201, full-year New York City resident, tax year 2025) is on `main`. That includes the
cloud session's Phases 1 to 3 (branch `ny/2025-foundation` keeps its history) and the local integration
(`docs/ny/INTEGRATION.md`, last section). Paid review calls cost $11.64; there were no medium or higher findings; the
lows are BUG-0424 (T-244). Tax-year 2026 preparation is `d601762` (`docs/ty2026/ADOPTION.md`).

**Owner decisions (2026-11-04):**
- Keep the equivalence-review standard (parenthesized lines count as printed).
- New York reviews staged.
- The New York catalog is source-only, with printed-label matching.
- The GPT family becomes GPT-6.1 Sol (T-217).
- The process-optimization plan (`docs/2026-11-04_process_optimization.md`): register, then implement (T-237 to T-241).
- Package B is to be redesigned around release-gated check-all.
- Package C auto-rules identical-value disagreements, sampling 1 in 10.

**Next:** T-237 items 2, 3 and 9, then T-240, the T-238 release-gating design for the owner, and T-239; T-236 (the web UI
pilot, tax year 2025, local and single-user) before coverage expansion resumes; T-217 with Sol after that.

---

# Round 2 and the tooling batch — 2026-11-04

**State:** the tooling batch is f27d71d (T-218 carry-over, T-219 line-scoped reviews, T-220 yield, T-225, T-228 and
the P5 rows). Round 2 is the commit after it:
- the review-tool rows T-223 (ruling stamps), T-224 (mechanical model-error rulings), T-226 (BUG-0411), T-227 (foreign interfaces);
- the engine rows T-206 (class M selection on route branches) and T-213's input check (BUG-0412);
- the form pass: every BUG-0402 low (BUG-0408), T-216 (BUG-0409), T-215 (BUG-0410), the NUA refusal (BUG-0413), T-201 and T-207;
- the first real line-scoped review round on the 17 changed forms, with completeness and screens, all adjudicated.

Round 2 cost $41.12 in paid calls (90 calls); the yield report has an exact-join table from now on.

**Decisions taken under the standing instruction (Elliot can reverse):**
- T-191: the `bracket_schedule` op form stays in the frozen vocabulary.
- T-181 and T-208: left open as coverage expansion.
- Stale DeepSeek transcription logs of ineligible changed forms are archived (`.transcription/archive/stale-deepseek-transcription-2026-11-04/`), not rerun.
- `--lines auto` records a verified line-subject table for a pre-table log with no stale line, with no model call.
- Sibling-form review evidence comes from a line-scoped review of the sibling lines alone (f1040, f8863).

**Owner questions:** T-232 (`expect_shown`, a fixture-schema and spec change); whether transcription reviews should stop running on wording-only changes (round 2: $20.48 for 0 findings; completeness $6.70 for 1 medium and 12 lows).

**After the round-2 commit (T-094):** every form is now completeness-reviewed. f4952 and f8880 use their printed instructions; person is reviewed
whole, with the prompt limit raised to 700k characters. Cost $2.23; 2 more lows were added to BUG-0414's list.

**Round 3 (after the T-094 commit):**
- every BUG-0414 low is fixed (BUG-0415), and round 3's own lows are fixed too (BUG-0416);
- T-232 is done with no schema change: source-predicted gate values on class A and synthetic regression cases, plus 10 new synthetic cases, kill 138 of the 145 display-condition mutants, and a new rule (conjunctPrefix) proves 5 more equivalent;
- T-231 and T-196 were closed by cost decision;
- T-159: tier-3 mutation is the default and fully explained (adjusted 100.0%; the step takes about 22 minutes); T-235's retarget self-test guards the pinned arguments; T-234 fixed the EIC Worksheet A line 4 display; T-181 moved to coverage expansion (owner, 2026-11-04);
- the two rare sales lows (BUG-0417) and the findings of the sales reviews after them are fixed (BUG-0418); the last sales completeness review found nothing that isn't refused elsewhere.

Paid calls this round: $36.85 (70 calls).

**Next:** T-217 after 2026-11-06 15:49; the owner question on transcription for wording-only changes; coverage expansion stays last.

---

# Backlog and refresh rounds — 2026-11-03

**Owner decisions (2026-11-03):**
1. Inference cost: use inference only where it adds evidence (CLAUDE.md, "Inference cost"). Review and adjudicate only forms whose content changed; review-prompt changes apply prospectively; Sonnet for mechanical agent work; every paid call is logged in `.transcription/costs.jsonl` and every agent run in `research/costs/agent_runs.jsonl`. Tooling to build: T-218 (mechanical carry-over of repeat rulings), T-219 (line-scoped reviews), T-220 (findings per dollar), T-221 (noise comparison of the archived v3 replies).
2. The transcription catalog is a subset chosen from the IRS source (prompt policy `source-only-computation-v3`, BUG-0390), with the T-163 `shown_when` note.

**State:** commit 0a43f15 integrated eight parallel packages (BUG-0341 to BUG-0390). The refresh-round commit after it fixed T-212, T-210, T-175, T-211, T-214, T-205 and the T-101 remainder (BUG-0391 to BUG-0401), recorded the refresh lows as BUG-0402 (T-222), and reran and adjudicated the 17 changed forms only; the 45 unchanged forms keep their v2 logs, and their v3 replies are archived for T-221. GPT-6 Astra is at codex's usage limit until 2026-11-06 15:49 (T-217); its stale logs are archived in `.transcription/archive/stale-gpt-logs-2026-11-03/`.

**Next:** T-218, T-220 and T-219 (T-221 closed by the owner: the measurement would not change a decision), then T-222 and the remaining open rows; T-217 after 2026-11-06. Coverage expansion stays last.

---

# F1 and T-176 integration — 2026-11-03

**Owner decisions (2026-11-03), on the F1 owner questions:**
1. The dependency and EIC tie-breaker refusals stay when the other person is a non-taxpayer (no exception in p501 pp. 15-17; a refusal cannot give a wrong answer).
2. T-113's "or filer" means the filer who is the student; a filer with only an applied-for ITIN claiming the lifetime learning credit for a student with an issued number is not refused (i8863 Table 1).
3. T-104's question covers a child kidnapped before 2025 and still missing at some time in 2025.

**State:** T-176 (BUG-0325, fixed by BUG-0328) is on `main`. The F1 cloud batch (T-104 to T-113, T-153, T-154, T-167, T-168; BUG-0329 to BUG-0337, open BUG-0338 and BUG-0339) is integrated on this branch with its DeepSeek reviews rerun locally. Next: integrate `claude/t159-mutation` (tier 1 shipped; tier 2 still gated with 114 unexplained survivors), then T-178 to T-185 and the remaining backlog.

---

---

Older entries (2026-10-31 to 2026-11-03) are in [handoffs/HANDOFF-NEXT-SESSION-ARCHIVE-2026-11.md](handoffs/HANDOFF-NEXT-SESSION-ARCHIVE-2026-11.md).

# Owner decisions and parallel work — 2026-11-02

**Owner decisions (2026-11-02), on the T-169 owner questions:**
1. Schedule A line 12: state the good-used-condition and $250 acknowledgment rules in the `gift.deduction` question (done on this branch), not a gate.
2. `person.blind`: state the partial-blindness test and the certified eye-doctor statement, as wording, at the next `person` change (after the F1 cloud branch lands).
3. The self-employed health insurance double count on Schedule A line 1 (proposed by the T-169 session as PENDING-4; the `sa.line1` question has no reduction for Schedule 1 line 17 or Form 8962): wording first, a cited refusal if wording is not enough; not a computed split. Apply when integrating `claude/A-backlog`, which rewrites `sa.line1`.
4. Pub. 502 is archived as `sources/2025/p502` (2025 edition).

**Owner decisions (2026-11-02), on the A- and C-backlog owner questions:**
- A1 used property and the special allowance: refuse through the screen for now; archive the conditions later if needed.
- A2 section 168(k)(9) property: add a plain-language description to the asset questions, and ask it for vehicles too (wording).
- A3 `asset.is_section179` over-counting on Form 4562 line 2 above $4,000,000: an engineering defect to investigate and record, not an owner choice.
- A4 the 100% treatment of employee-used vehicles for operating expenses and leases: refuse through the vehicle screen.
- A5 archive Pub. 538 and settle the small business capitalization exemption from its text.
- A6 QBI-only refusals: keep refusing the whole Schedule C; record a task to narrow it with a new input.
- C1 archive Pub. 974, check it for a legitimate column A > 0 with column B = 0 month, then add a cited refusal if none exists.
- C2 keep refusing a 2025 refund already netted in column A (accepted over-refusal).
- C3 keep the 9.02% affordability test as wording; do not compute it.

**Parallel work in flight (branches to integrate; each is re-tested locally before `main`):**
- `claude/ruling-audit-1`: done. Two confirmed findings with one cause: an asset past its GDS period is never screened, so ADS property and listed property used 50% or less complete with $0 depreciation (reproduced locally for ADS). Fix after the asset work below lands; it is the new top of queue 1.
- `claude/f1-dependent` (routine), `claude/t159-mutation` (routine): running.
- `claude/A-backlog`: three pasted sessions share this branch: T-169 (partly done, report in `research/audits/B-backlog/`), T-164 so far, and T-170 so far; T-172, T-174, T-165, T-166 pending. Integrate by row; rerun the reviews of each changed form locally.

---

# Session handoff — 2026-11-02; T-161 fixed, next is T-159

**State:** T-161/BUG-0292 is fixed (BUG-0313): `person.x_other` asks about an earlier-year HSA excess whether or not a 2025 Form 8889 exists, and the refusal names Part VII. No expression changed; lines 42 to 46 stay refused. person and f5329 reviews, f5329 completeness (first run) and the screen review are rerun and ruled. See the latest commit for the suite result.

**Next:** T-159 (mutation table/guard/choose), the P2 rows, then the F1 dependent/education batch. Open deferred gaps: T-170, T-171, T-172, T-174, T-175. T-113's lifetime learning refusal is still not implemented.

---

# Session handoff — 2026-11-02; T-173 fixed, next is T-161

**State:** T-173/BUG-0310 is fixed (BUG-0312): new input `scveh.lease_smr_before`, gate `scveh.lease_smr_bad`, refusal on `scveh.lease_business`, regression `stage14.veh.refuse_lease_smr_before`. scveh reviews, class M and completeness are rerun and ruled. See the latest commit for the suite result and where it sits.

**Next:** T-161/BUG-0292 (HSA carryover, the Form 5329/person pass), then T-159 and the rows listed in the entry below. The deferred completeness gaps T-170, T-171, T-172 and T-174 stay open.

---

# Session handoff — 2026-11-02; asset/Schedule C pass closed

**State:** the asset/Schedule C pass (T-157/T-158) is ruled, reviewed and on `main` as one squashed commit of the tested tree, because the pre-push guard refuses the branch's untested WIP commits; full suite green (see the commit message). `asset-sc-pass` keeps the commit-by-commit history.

## What this session changed from the entry below

- The cloud session's Claude logs had no local raw replies, so triage could not read them. All Claude asset and sc reviews were rerun locally with fresh receipts; the handoff's 14/25 counts below were replaced by the rerun's.
- New fixes: BUG-0303 (unelected qualified improvement property on Form 4562 line 2), BUG-0304 (`ltc.payments` tested the covered person, not the filer), BUG-0306 (`scveh.screen`, a 2025 vehicle acquired before September 28, 2017). BUG-0305 closes BUG-0290 and BUG-0291.
- Reruns under both families: asset, ltc, scveh transcription and render; sc under both. Class M asset rerun (36 values, down from 322, because the tool now requests printed lines only). Completeness rerun and ruled for sc, asset, ltc and scveh (39 claims); their `stale:` debt entries are retired.
- **Correction of an inherited ruling:** the scveh line 9 render ruling "refusal located elsewhere" was wrong. It is now a finding (BUG-0310). The same inherited rulings on `sc.special` and line 7 were re-checked by reading the question, not by execution.

## Open and next

- **Queue 1, amount-affecting:** **T-173/BUG-0310** (a lessee who used the standard rate earlier can switch to actual expenses; reproduced; needs a new input), then T-161/BUG-0292 (HSA carryover).
- **Deferred real gaps from the completeness reviews:** T-170/BUG-0307 (asset, 7), T-171/BUG-0308 (ltc, 1), T-172/BUG-0309 (sc, 15), T-174/BUG-0311 (scveh, 8). Many can change an amount; they are recorded, not fixed.
- Queue 3 and the P2 backlog are as in the entry below. Optional DeepSeek transcription stays open in f4562 (14), f8606 (3), f8995 (9), qbi (4), sli (5).

## Operational notes

- After switching branches, run `npm run build` before `npm run render`: `canonical/` is git-ignored, so rendering alone restores the other branch's wording.
- A ruling edited by hand must go through `rulings.save`: a re-compare restores the log from the sidecar.
- Archives: `.transcription/archive/before-asset-sc-local-rerun-2026-11-02/`, `before-qip-ltc-fix-reruns-2026-11-02/`, `before-scveh-screen-rerun-2026-11-02/`. Ruling inputs: `.transcription/proposed/asset-sc/`.

---

# Session handoff — 2026-11-02; asset/Schedule C pass in progress (historical; superseded by the entry above)

**State:** `main` is at `1547d27` (the f8962 form pass and the BUG-0297 fix; both full-suite green on their tested
trees). The working tree is clean. The **asset/Schedule C pass (T-157/T-158) is in progress on branch
`asset-sc-pass`** (tip `27b6e8f`, pushed) and is **not merged**: its review rulings are open and its sc render review
must be rerun. Do not merge that branch or claim the pass closed until the steps below are done.

## What is closed on main

- `804cb65` **f8962 form pass** (T-134/T-162, BUG-0293–0296): the full MEC rule in `f8962.other`, the
  intentional/reckless misreporting limb, `f1095a.void` + `f8962.void_form`, `f8962.premium_adjust`; 190 gates;
  1,433 fixtures; Claude/DeepSeek/GPT-6 reviews ruled; completeness and screen reviews closed. See the entry below.
- `1547d27` **BUG-0297**: `sa.dependent` was declared only on `sa.standard`, so a claimable dependent who elected to
  itemize completed the return (witness: f1040 line 24 $4,565, Form 8962 line 24 $3,560). The refusal is now also on
  `sa.deduction`; `stage4.refuse.dependent_itemizes` is the regression; the stage8 recorded refusal follows the new
  wording; one classm `tax_on_amount` case had an incidental dependent fact corrected. The same commit carries the
  cloud audit's evidence corrections and closes the completeness reviews it pulled in. Full suite green on
  `c9978e49`.

## Asset/Schedule C pass — exact state on `asset-sc-pass`

The owner approved the decision memo (read-only, from the cloud session) and asked to start the pass:

- **Authored and committed** (`1cf431a`):
  - `sc.at_risk` now states the related-party prong (i1040sc p. 15) and corrects the nonrecourse-loan limb: a loan
    secured only by business property is not at risk (p. 14, "other than property used in the business").
  - `asset.screen` adds qualified reuse and recycling property (the 50% class, i4562 pp. 5–6) and an acquisition
    before September 28, 2017 (the 40% window begins September 28, 2017); both route through the existing
    `asset.screened` refusal. `asset.bonus_fullcase`'s label states the 100%/40% windows; `asset.after_jan19`
    points at the screen.
  - Two source-predicted refusal fixtures: `stage14.asset.refuse_reuse_recycling` and
    `stage14.asset.refuse_pre_2017`; `stage14.asset.refuse_class`'s recorded form text was refreshed. 1,435/1,435
    fixtures.
- **Claude reviews** (`99b8325`): asset transcription 2 agree / 14 disagree; sc transcription 30/25; asset render
  15 match / 0 mismatch; sc render 65/0/1 unclear with **9 lines keyed by bare line numbers** (10, 14, 2, 3, 4, 5,
  7, 8, 9), so the sc render log is incomplete and must be rerun.
- **DeepSeek reviews** (`27b6e8f`): asset transcription 1/15 (13 candidate-invalid, 2 differs) with all 15 sections
  ruled; asset render 10/5 with all 5 ruled; sc transcription 22/33 (14 candidate-invalid) with **33 sections
  still open**; sc render 70/4 with 1 missing line and 4 open.
- **Not done:** rule the Claude asset transcription (14), Claude sc transcription (25), Claude sc render (1 unclear),
  and DeepSeek sc transcription (33) and sc render (4); rerun the sc render review once to get all printed keys;
  then run the full suite and commit the tested tree.

The memo's design decisions are recorded here: the 50% reuse/recycling class and pre-September-28-2017 acquisitions
are refused (no 2025 rate for the latter; i4562 and Pub. 946 disagree on whether 168(m) applies when 168(k) does),
and the alternative to refusing the 50% class is a computed `fifty` path with an ambiguity entry. The archived
sources do not define "acquired" by binding-contract date; do not add that language without archiving the
regulation. The suggested screen reviews for `asset.screen` and `sc.at_risk` do **not** apply: both are inputs read
through helper gates (`asset.screened`, `sc.not_at_risk`) and are not refusal gates themselves.

## Cloud session

The owner's cloud Claude session is no longer part of the repository: `CLOUD_CLAUDE_INSTRUCTIONS.md` was removed in
this handoff commit. Its audit and task history are in this handoff and the experiment log. The session produced two
material results worth keeping: BUG-0297 (the itemizing dependent, fixed) and the ruling corrections in BUG-0297's
commit (DeepSeek's real f8962 model errors, the `sc.hi_screened` attribution, GPT's APTC entry gate, and the
completeness evidence for f1095a#3).

## Branches

- `asset-sc-pass` — the WIP above; keep it for the next session, do not merge until green.
- `f8962-form-pass` and `dependent-itemize-fix` — deleted after this handoff; their content is in `main` (the f8962
  tree is the parent of `804cb65`; the dependent fix's tested tree is `1547d27`). `coverage-tree` is an ancestor of
  `main`.

## Open queues and tasks

- **Queue 1, amount-affecting:** T-157 and T-158 are in progress on `asset-sc-pass`; T-161/BUG-0292 (HSA carryover)
  remains.
- **Queue 2, checker:** T-096 done.
- **Queue 3, evidence/tooling:** T-143/T-160 done. Open: T-159, T-163 (shown_when prompt wording), T-164
  (premium_adjust wording), T-165 (column B "zero if blank", BUG-0298), T-166 (affordability in f8962.other,
  BUG-0299), T-167 (stillbirth, BUG-0300), T-168 (dependent student, BUG-0301), T-169 (Schedule A details,
  BUG-0302), and the P2 rows T-139–140, T-142, T-144, T-146–148.
- **P2 review backlog:** unchanged; Claude logs are clean. Optional DeepSeek transcription remains open in f4562
  (14), f8606 (3), f8995 (9), qbi (4), scveh (19), sli (5); optional DeepSeek render in f8606 (1), f8995 (2),
  f8995a (1), ltc (1), mq (2), oi8z (1), sa (3), se (5), sli (3).
- **Next broad batch after these:** F1 dependent/education (T-104–113, T-153/154, etc.), then F2/F4/F5, then
  coverage expansion (Schedule E last).

## Reading order for the next session

1. This entry; then `TASKS.md` and `docs/2026-11-01_backlog_plan.md`.
2. `git log --oneline -3` and `git diff main asset-sc-pass` for the WIP.
3. The asset/Schedule C memo is summarized above; the original task and result were in the deleted cloud file.
4. Model authority and the GPT-6 transport are in `docs/2026-10-24_validation_policy.md` and
   `tools/transcription/README.md`.

---

# f8962 form pass closed — 2026-11-02; next is the asset/Schedule C pass

**State:** the f8962 form pass (T-134 and T-162) is committed here; `TASKS.md` moves both rows to `TASKS-DONE.md`
and `BUG_INVENTORY.md` ends at BUG-0296. The coverage tree holds **190 refusal gates**; the estimate is unchanged
at **78.4% (range 76.9–85.7)**. Full suite green on the tested tree (see the commit message). The working tree is
clean and `main` is pushed.

## What the pass changed

- `f8962.other` now states the whole minimum-essential-coverage eligibility rule: government programs (Medicare
  Part A/C, Medicaid, CHIP, TRICARE, veterans' benefits, Peace Corps), employer coverage that was offered and was
  affordable with minimum value (excluding a waiting period), employer coverage actually enrolled in including
  COBRA and retiree coverage, other HHS-designated MEC, the Marketplace Medicaid/CHIP misdetermination,
  incarceration, and the individual-market exclusion; the remedy and citation were rewritten (BUG-0293).
- `f8962.estimate_100` now carries the intentional/reckless misreporting disqualifier inline (BUG-0296).
- New `f1095a.void` question per entered form, `f8962.void_forms` count and `f8962.void_form` refusal for a VOID,
  replaced or superseded Form 1095-A (BUG-0294); the question covers a later VOID form as well as a CORRECTED one,
  after a render review of the first wording found the gap.
- New `f8962.premium_adjust` gate refusing coverage that began after the first day of a month (other than the
  birth/adoption/placement/court-order exception) and premiums refunded in 2025 (BUG-0295).
- Three new stage18 refusal fixtures and the refreshed `other_coverage` case; 1,428/1,428 CLI fixtures; build,
  render, strict citations, instruction cites, operands, signs, limits, consumers, coverage placement, refusal
  reach, properties, Lean agreement and mutation pass on the tree.

## Review evidence and the two new review-tool findings

- Claude (required family): f8962 transcription **0/97** — 85 interface gaps and 12 scope rulings, no completed-
  return amount difference; f1095a **14/15** (representation; `b_used` one model error); render f8962 91/3/1 and
  f1095a 76/1, all scope; class M f8962 clean, f1095a one model error dropped.
- DeepSeek and GPT-6 Astra were also rerun and ruled. DeepSeek f8962 has 18 real model errors (17 unpublished
  `f1095a.c_<month>` declarations and the line 24 amount); Astra has none.
- **T-163:** the transcription prompt calls `shown_when` "Optional", and all three families omitted it on every
  f8962 line. The comparison added 2026-10-31 counts visibility, so the 0/97 is mostly a request-wording gap, not
  a tax-reading failure; the visibility-only limbs are ruled interface gaps. Fixing the prompt stales every
  transcription log, so it is one bounded refresh, not a side change.
- **T-164:** the screen review found two over-refusals in the new `f8962.premium_adjust` wording ("coverage" should
  say Marketplace coverage; "a month refunded in 2025" should say a 2025 month). Accepted as over-refusal now;
  narrow the wording at the next f8962 review refresh.

## GPT-6 as an optional peer family

The owner added GPT-6 as an optional third family, equal in authority to `claude-opus-5-5` and
`deepseek-v4.1-flash` (the ranking is in `docs/2026-10-24_validation_policy.md`). `codex exec` runs in an empty
read-only scratch directory with `--ignore-user-config`; any tool event fails the call, and the model codex used
is read from its session rollout. The selected model is `gpt-6-astra`. Both gpt runs omit `shown_when`; the Astra
runs were not better than 6.1 Sol on these two forms, and the temporary comparison is in the experiment log.

## Where the queues stand

- **Queue 1, amount-affecting defects:** T-134 and T-162 are done. Open: **T-157/BUG-0290** (sc.at_risk),
  **T-158/BUG-0291** (asset allowance), **T-161/BUG-0292** (HSA carryover).
- **Queue 2, checker:** T-096 done; no open item.
- **Queue 3, evidence/tooling:** T-143 and T-160 done. Open: **T-159** (mutation table/guard/choose), **T-163**
  (shown_when prompt), **T-164** (premium_adjust wording), and the P2 rows T-139–140, T-142, T-144, T-146–148.
- **P2 review backlog:** unchanged; Claude logs are clean. Optional DeepSeek transcription remains open in f4562
  (14), f8606 (3), f8995 (9), qbi (4), scveh (19), sli (5); optional DeepSeek render in f8606 (1), f8995 (2),
  f8995a (1), ltc (1), mq (2), oi8z (1), sa (3), se (5), sli (3). These are pre-existing and optional.
- **Second-family noise:** the aggregate is 8.6% (425/4,925) after the interface-gap reclassification; per
  form-kind runs govern. f8962 DeepSeek is still above 10% because of its 18 real model errors; the f8962 pairs
  remain pending on the interface gaps until T-163.

## Next action: the asset/Schedule C pass

Do **T-157/BUG-0290** (sc.at_risk related-party prong) and **T-158/BUG-0291** (asset: the September 27, 2017
boundary and the 50% reuse/recycling class, with the owner-accepted refusal) together; they share the sc form and
the asset screen. Rerun the asset, sc and scveh reviews and the sc completeness review (the 18 claims were
discarded when the wording was reverted; rerun it). Then the **Form 5329/person pass** (T-161/BUG-0292), then
T-159, the P2 rows, and the F1 dependent/education batch.

## Operational notes

- `CLOUD_CLAUDE_INSTRUCTIONS.md` is the task channel for the owner's cloud Claude session: it polls
  `origin/f8962-form-pass` about every ten minutes, pulls, executes the tasks written in that file, and records
  the result under Completed. It never pushes to `main`. The branch contains the WIP tree and the force-added
  raw review receipts; `main` does not track them.
- The model authority ranking, the GPT-6 transport and its isolation rule are in the validation policy.
- Archives for this pass: `.transcription/archive/before-f8962-form-pass-2026-11-01/`,
  `before-final-wording-2026-11-01/`, `before-gpt6-astra-2026-11-01/`, `before-f8962-classm-2026-11-01/`,
  `before-f8962-deepseek-rerun-2026-11-01/`, `before-f8962-deepseek-higheffort-2026-11-01/`.
- Do not bypass hooks on `main`; the branch push used `--no-verify` only to hand the tree to the cloud session,
  with the owner's approval.

---

# Hardening session — 2026-11-01; next is the f8962 form pass

**State:** code tree `cbd7302` (this handoff commit's parent, pushed), working tree clean, full suite green on
tree `ea29fdda`. The P0 household
closure, the T-102 coverage correction, P1's verification repairs, P2's T-150/T-143/T-160, and the T-118 wording
fix are committed. The corrected coverage estimate is **78.4% (range 76.9–85.7)**: dependent filers are a
measured refusal category (4.7%), and the first 80% goal is open until Schedule E. `TASKS.md` is the task
authority; `docs/2026-11-01_backlog_plan.md` is the current package plan; `BUG_INVENTORY.md` ends at BUG-0292.

## What is done (commits, in order)

- `55cb9f1` P0 household closure: T-114–T-117, BUG-0272–0286, 1,425 fixtures, reviews, completeness.
- `e6a8053` T-102: SOI Table 1.7 dependent filers (4.7%); coverage 82.2% → **78.4%**; README/COVERAGE/roadmap.
- `05ede53` P1: memo aliases (BUG-0287), differential reader (BUG-0288), push-guard range and green-list lock
  (BUG-0289), `--year` forwarding; comparison loses 87,101 alias values, still 2,025 cases.
- `1a98539` P2: triage `return_states` (309 completed, not 95; 95 counted disagreements) and `tools/siblings.py`
  (T-150) with the BUG-0290+ Fix lines/Siblings checked gate and check-all self-tests.
- `10c590d` T-155: `(screen)` renderer marker; 20 lines in asset/ira/person/sc/scveh; ten render logs rerun;
  BUG-0290 (Schedule C at-risk related-party wording) and BUG-0291 (asset 40%/50% allowance) recorded.
- `338a62f` T-156: mutation `rate`, `prorate.whole`, `percent_floor.whole` and def-bind operands; **2,778
  mutants, 123 equivalent, 95.6% raw / 100.0% adjusted**. T-159 carries table keys/choose/test (measured:
  full 4,981/518 unexplained; no guards 3,559/256; no guards+branches 2,786/7).
- `d04780d` T-118: IRA excess questions use the year-end value; person reviews rerun; the `person.x_other`
  screen review found **BUG-0292/T-161** (earlier-year HSA excess alongside a 2025 Form 8889 is not asked).
- `149ebc9` T-096: guard tilings must cover the operand's domain; the four TCW sections now state their
  $100,000 precondition; integration regression; tcw reviews rerun; `stale:tcw` completeness debt retired.
- `8663f04` + `86f5b26` T-143: line-by-line candidate execution; invalid declarations and their dependency
  closure are `candidate-invalid`; typed stubs keep foreign consumers executable; `invalid_lines` recorded.
  f8889 DeepSeek now 9 valid pairs / 7 invalid; person and sc triage run with 0 failures.
- `aa70db2` T-160: person DeepSeek 70 sections ruled (62 model error, 4 representation, 3 scope, 1 ambiguity;
  six HSA lines candidate-invalid); sc DeepSeek rerun fresh and 35 sections ruled (34 model error, 1
  representation; 14 candidate-invalid through `sc.ho_line2` → line 30/31 → Form 7206). Both logs 0 open.
- `cbd7302` T-134 scoping: a screen-only `f8962.other` change was tried and **reverted**; it stales 95
  transcription disagreements per family, 20 render sections, and opens 8 completeness claims. T-134 is now
  the **f8962 form pass**; T-162 carries the extra claims; the Gemini auxiliary result is recorded.

## Where the queues stand

- **Queue 1, known amount-affecting defects:** T-118 done. Open: **T-134 + T-162** (f8962), **T-157/BUG-0290**
  (sc.at_risk), **T-158/BUG-0291** (asset allowance), **T-161/BUG-0292** (HSA carryover).
- **Queue 2, checker:** T-096 done.
- **Queue 3, evidence/tooling:** T-143 and T-160 done. Open: **T-159** (mutation table/guard/choose), and the P2
  rows T-139–140, T-142, T-144, T-146–148.
- **P2 review backlog:** Claude logs are clean. Optional DeepSeek transcription remains open in f4562 (14),
  f8606 (3), f8995 (9), qbi (4), scveh (19), sli (5); optional DeepSeek render in f8606 (1), f8995 (2),
  f8995a (1), ltc (1), mq (2), oi8z (1), sa (3), se (5), sli (3). These are pre-existing and optional.
- **Second-family noise is now 9.7% (453/4,683), 74 eligible / 74 pending** — close to the 10% limit. Person
  and sc remain pending qualification because their replies are type-invalid even though their open rulings
  are zero.

## Next action: the f8962 form pass (T-134 + T-162)

Do this as one form pass, not a screen tweak. The HEAD f8962 tree and receipts are the pre-change state.

1. **Finalize `f8962.other`.** The primary completeness review found that the initial wording ("affordable and
   provided minimum value") still misses a filer who **enrolled** in unaffordable/non-minimum-value employer
   coverage, and COBRA/retiree coverage actually enrolled in. Include: employer coverage offered that was
   affordable and provided minimum value, **or employer coverage actually enrolled in (including COBRA or
   retiree coverage)**; Medicare; Medicaid; CHIP; TRICARE; certain veterans' coverage; Peace Corps coverage;
   other HHS-designated MEC; a Marketplace Medicaid/CHIP determination later found to be based on incorrect
   information; and incarcerated enrollees (other than pending charges). Exclude individual-market coverage.
   The exact source sentences are in the 8 f8962 completeness claims (i8962 pp. 5–6, 8, 9, 14–18).
2. Add/refresh a refusal fixture for other MEC (the existing `stage18.refuse.other_coverage` tests the screen;
   add an enrolled-unaffordable-employer case) and update the remedy text.
3. Build and render. Rerun f8962 transcription and render under both families (95 disagreements per family and
   20 render sections last time). Run `triage.py --form f8962` for both families; rule with T-143 evidence.
   The old HEAD sidecars are a prior, not a carry-forward: rebind each ruling to the new context. The old f8962
   Claude log is clean; the DeepSeek log has 34 open rulings at HEAD.
4. Run `completeness_review.py --forms f8962`; rule all 8 claims. `f8962.applicable` and `f8962.line1` are
   likely covered by `sa.dependent` (the return-wide dependent refusal) — check before ruling. T-134 covers the
   `f8962.other` claim; T-162 covers VOID/CORRECTED 1095-A, SLCSP correction/blank column B, first-of-month
   enrollment and the birth/adoption exception, line 28 self-employed health insurance/PTC, and intentional or
   reckless Marketplace misreporting. Record new amount-affecting findings as BUG entries with T-162 references;
   do not silently accept a claim.
5. Run the full suite and commit the exact tested tree with `tools/commit_tested.sh`.

## After the f8962 pass

1. **Asset/Schedule C pass:** T-157/BUG-0290 (sc.at_risk related-party prong) and T-158/BUG-0291 (asset:
   refuse the 50% reuse/recycling class and the pre-September-27-2017 boundary — the owner accepted the
   refusal). Do them together; they share the sc form and the asset screen. Rerun asset/sc/scveh reviews and
   the sc completeness review (it produced 18 claims; the run was discarded when the sc wording was reverted —
   rerun it).
2. **Form 5329/person pass:** T-161/BUG-0292 — add the carried HSA excess (f5329 line 46) or extend
   `person.x_other`; f5329/person completeness. Person reviews are expensive (602k prompt).
3. **T-159:** mutation table-key/choose/test coverage. The 7 EIC table-key survivors are genuine fixture gaps
   (line 3 vs line 1; line 1 vs `earned_for_limit`); add fixtures/equivalence before enabling the full set.
4. **P2 rows:** T-139–140 (class M printed-only/interface docs), T-142 (generator unasked answers), T-144
   (mutation class M kills), T-146–148 (fixture cleanups).
5. **F1 dependent/education pass:** T-104–113, T-107/109/111, T-153/154, T-106, T-113, BUG-0282–0285. This is
   the next broad hardening batch after the named defects; coverage expansion remains last.

## Larger roadmap

The project is in the hardening program of `docs/2026-11-01_backlog_plan.md`, not coverage expansion. P0 is
closed; P1 and P2 are largely done (T-159 and the P2 rows remain); P3 form passes are now the active work:
F3 (f8962/T-134+T-162, f5695/T-132/T-145), then F1 (dependent/education), F2 (person/retirement/Form 2441),
F4 (income/investments/deductions, including the asset pass and BUG-0291), F5 (remaining forms). P4 evidence/
reporting and P5 maintenance follow; P6 coverage expansion is last.

The corrected coverage ladder is: 78.4% today; **Schedule E 84.1%** (the first step past 80%); the rest of
Schedule 1 89.9%; returns of filers who can be claimed as a dependent 94.3%; married filing separately 96.8%;
then Schedule F and Form 1116. TY2026 is the target: the final forms are expected in early 2027, the year is
adopted as a reviewed diff, and drafts cannot back a release. Do not resume coverage expansion merely because
the hardening program feels long; the plan's exit conditions are in the tracker.

## Operational notes

- **Gemini auxiliary:** the available model is **`Gemini 3.8 Flash (Medium)`** via `agy
  --model='Gemini 3.8 Flash (Medium)' --print="$(cat prompt)"`. A broad f8962 completeness pass returned
  `claims: []` while the primary review found 8, so it is too weak for broad completeness. Use it for targeted
  second opinions (the 8 f8962 claims, the 18 sc claims), source scouting, structured extraction drafts, or
  doc/log audits. Record prompt, response, prompt/response hashes and the exact model under
  `.transcription/aux/gemini/`; policy `auxiliary-third-reader-v1`; weight it below Claude/DeepSeek; it is not
  in `families.py`, `compare_families` or the noise metric unless the owner decides otherwise.
- **Archives:** preserve `.transcription/archive/before-screen-marker-refresh-2026-11-01/`,
  `before-known-defects-2026-11-01/`, `before-t096-2026-11-01/`, `before-f8962-mec-2026-11-01/`,
  `before-render-refresh-2026-11-01/` and the household archives. The f8962 archive holds the pre-attempt
  receipts; the current HEAD receipts are the same.
- **Review tools:** `tools/siblings.py --check` requires Fix lines/Siblings checked for BUG-0290+ entries and
  fails when a sibling form has no review log changed since the entry's base. `check-all` runs the pre-push
  and green-list self-tests; `tools/commit_tested.sh` commits exactly the tested tree. Do not bypass hooks.
- `docs/2026-11-01_contributor_safe_gating_sketch.md` remains untracked on disk (ignored via
  `.git/info/exclude`), not part of the repository; the owner has not adopted it.

# Household closure committed — 2026-11-01 (historical; superseded by the entry above)

P0 (household closure) is committed and pushed. HEAD is the household closure commit (parent f44bae4); the large
uncommitted tree described below is closed. T-114–117 are done; BUG-0272–0286 are recorded; the two new gates are
placed in the coverage tree (188 gates); both review families were rerun for household and f1040, and eic/f8889
transcription for the changed shared input. The full suite caught that the hh4 render batch had reviewed a stale
`rendered/` tree (it predated BUG-0286); the rendered English was regenerated, the prior receipts archived under
`.transcription/archive/before-render-refresh-2026-11-01/`, and the four render reviews rerun. All 114 hh4 rulings
plus 12 render-refresh rulings are applied and `check_logs.py` reports 0 open.
Completeness passes at 92 findings (0 new, 55 deferred baseline forms, 37 ruled); consumers pass at 438 (0 new,
380 baseline, 58 ruled); second-family model-error noise is 8.7% (409/4,675, provisional for pending reviews).
Strict citations, instruction cites, screens, coverage placement, operands, signs, limits, bug inventory and
whitespace checks pass. The full suite ran through the tested-tree guard; the commit message records its result.
See the P0 closure section of [the backlog plan](docs/2026-11-01_backlog_plan.md) for the package evidence.

Corrections made while checking the pre-commit summaries: the eic/f8889 summaries named no archive (the prior logs
are in `.transcription/archive/before-household-definition-review-2026-11-01/`); the f1040 DeepSeek line 19 ruling
claimed an interface label that does not exist (the decision rests on the printed Schedule 8812 line 14 destination);
the Claude eic scope reclassifications were confirmed against zero completed-return differences; and f8889 lines 3
and 6 are now compound ambiguity-and-model-error rulings for the withheld `last_month` partial.

Next: the approved plan continues with P1 verification integrity, then P2. T-102 is done: dependent filers are now
a measured refusal category (`dependent_filer`, 4.7% of returns), which brings the estimate to 78.4% (range 76.9% to
85.7%) and reopens the first 80% goal until Schedule E. Coverage expansion remains last. `docs/2026-11-01_contributor_safe_gating_sketch.md` remains untracked on disk
(not part of this commit); decide whether to adopt it.

# Usage pause — 2026-11-01 (superseded by the closure entry above)

The owner explicitly stopped work because usage ran out. Do not launch further work until resumed.
Read [the complete current handoff](handoffs/HANDOFF-HOUSEHOLD-CLOSE-2026-11-01.md) first.
It supersedes the execution/state notes below. P0 is unfinished; HEAD remains f44bae4, with a large
uncommitted tree. Build/render, strict citations and 1,425 CLI fixtures passed, but final review
adjudication and the full suite remain. New BUG-0280–0286 and explicit deferred tasks are recorded.
Final Claude reviews and four completeness reviews finished; the DeepSeek batch was interrupted.
Known jobs were stopped and a process check found no remaining matching review processes. No commit/push.

# Narrow baseline repair — 2026-11-01

Owner selected and implementation added as BUG-0279. See the latest tracker subsection and tools README. Historical migration reproduced 56 fingerprints; 55 untouched forms remain deferred. Current completeness blockers are dependent, f1040, f2441 and household claim1. Four new regression tests pass through the normal completeness self-test. No full suite, commit or push yet. This supersedes the pending scope choice below.

# P0 execution checkpoint — 2026-11-01 (Codex)

The latest execution evidence and unresolved choices are in the final “P0 execution checkpoint” section of
[the backlog tracker](docs/2026-11-01_backlog_plan.md). The older household to-do list below is partly superseded:
bug entries, eight regression fixtures, gate placement, round-two transcription/render reviews and all 51 rulings
are now recorded. CLI fixtures passed 1,419/1,419; `check_logs.py` passed. Household completeness has one unresolved
claim (marital-status definitions); global completeness invalidation remains unresolved. No full suite, commit or
push has occurred. Preserve the working tree and archived review receipts. The tracker records the unanswered
scope choice and the read-only counterfactual evidence; do not silently rebaseline to bypass the failure.

# Current execution — owner-approved backlog plan, 2026-11-01

Read [the temporary backlog plan](docs/2026-11-01_backlog_plan.md) for the current priority order,
package tracker, closure rules, and disposal checklist. It supersedes the execution orders below:
finish the household batch, correct reporting and verification defects, prepare the review tools,
then clear existing form/evidence/maintenance debt; coverage expansion is last.
`TASKS.md` remains the task-status authority. Delete the temporary plan and replace this pointer
when its retirement checklist is satisfied.

The tech-debt audit was investigated read-only by three Luna agents; findings and qualifications
are carried in the plan for T-152 disposition. No implementation fixes, builds, or review reruns
were performed by that investigation or by writing this plan. Preserve the existing working tree.
The household notes below remain the implementation handoff; their test claims need current checks.

# Handoff — updated 2026-11-01, session wound down for credits (Claude Opus 5.5)

## State: household pass in the working tree, NOT committed, round 2 of reviews due

HEAD f44bae4 (= origin/main, pushed). Everything below is uncommitted; do not reset, stash or clean. The owner's priority
order is in the entry below (unchanged). Step 1 (quick clearance) is done except T-113, which the owner scheduled with the
dependent and person passes. Step 4 began early with the household pass, because T-117 was medium and the owner said fix
it now.

Not mine, untracked, leave it alone: `docs/2026-11-01_tech_debt_audit.md` (appeared during the session; ask the owner).

### Done in the working tree (verified: build OK, citations 0 findings, fixtures 1411/1411 on the final tree)

- Quick clearance: T-058 (BUG-0270, `person.itin_applied` order 3; checked both ways with a scripted interview), T-149
  (BUG-0271), T-135 closed as done; owner decisions recorded: T-046 accepted (register updated), T-122 and T-138 closed,
  T-131 (add the wash-loss check, in the sales pass) and T-113 (refuse the lifetime learning credit with only an applied-for
  ATIN/ITIN, with the dependent and person passes) restated as decided. T-151 (Schedule E) added.
- Household pass, round 1 (reviewed and ruled): BUG-0272 (`household.unmarried` states the considered-unmarried rules,
  T-117), BUG-0273 (QSS kidnapped child, T-114, remedy at f1040 line 12e), BUG-0274 (TANF sentence on `home_cost` and
  `qss_eligible`, T-115; the dependent half is T-111), BUG-0275 (services wording, T-116). Reviews (both families,
  transcription and render, household and f1040) rerun on the round-1 wording and all 58 rulings applied
  (`.transcription/proposed/hhpass/`; brief section "Household pass"). Logs before it archived in
  `.transcription/archive/before-household-pass-2026-11-01/`.
- After round 1, NOT yet reviewed (round 2 due):
  - Fixes of three errors round 1 found in my rewording (owner's rule: regressions in uncommitted work are fixed whatever
    their severity; `.transcription/proposed/hhpass/household.findings.md`): F1 the lived-apart child test now carries
    the exceptions (temporary absence; born or died; adopted or placed), F2 "claims" -> "can claim", F3 the QSS kidnapped
    instruction applies only when the kidnapping kept the child away in 2025. Also P1 (medium, older): `household.unmarried`
    opens with "if your spouse died in 2025, you are considered married for the whole year: answer No" (p501 p. 6).
  - Owner's decisions 2026-11-01 on the two older mediums, implemented: new input `household.spouse_died_2025` and gate
    `household.widowed_2025` (single or head of household with a spouse who died in 2025) refusing at f1040 line 12e;
    new input `household.cp_married` and gate `household.cp_marriage_ended` (not joint, lived in a community property
    state, not married at the end of 2025, married during 2025 there) refusing at f1040 line 1a. Ripple done: question
    bank, profiles 2025, sales-2025, stage4-2025, `engine/src/generate.ts` (FIXED, answered false), `generate_cases.py`,
    1,400 fixtures answered false (8 partial-input cases need neither; they pass). household has no input contract.

### Still to do, in order

1. Bug entries for F1 to F3 (one entry citing BUG-0272/0273, tagged fix-introduced), P1, and the two gates (P2 and the
   widow); next number BUG-0276 (confirm with grep). Update TASKS: T-114 to T-117 to done when committed; add nothing for
   P1/P2 (fixed). `household.findings.md` notes P1's sibling is now covered by `household.widowed_2025`.
2. Regression fixtures for the two gates, predicted from source before recording: a single filer and a head of household
   with `spouse_died_2025` true (refused at line 12e with the new remedy) and false (computes); a single filer with
   `community_property`, `cp_married` true and `married` false (refused at line 1a), and with `married` true as head of
   household (still the old `hoh_community_property` refusal, not the new gate).
3. Offline checks: `check_consumers.py` (expect new pairs for the new inputs/gates), instruction cites, operands, signs,
   limits, `check_screens.py`, `python3 tools/coverage/tree.py --check` (the two new gates must be placed in
   `tools/coverage/tree.json` as situations under household, then `python3 tools/coverage/tree.py`), `check_logs.py`.
4. Round 2 of reviews: archive logs, `npm run render`, rerun transcription and render for household and f1040, both
   families (Claude via plain `claude -p`: the owner removed the API key from the keychain; do not use the keychain
   lookup), completeness for household; triage; adjudicate (brief: append "Household pass, round 2"); apply. The round-1
   completeness rulings (`.transcription/proposed/hhpass/completeness.rulings.json`, r8) were not merged; the rerun
   supersedes them, but r8's two PENDING claims (#3 = F1, #4 = P2) are now fixed.
5. Fix-and-review until a round finds nothing introduced and nothing medium; then `npm run check-all-bg`, and
   `tools/commit_tested.sh -F <file>`; push (pre-push checks the tree).

Then continue the owner's priorities: T-102, T-150, the remaining form passes (dependent and person with T-113 first).

Open observations, not yet tracked: triage now finds far fewer completed returns than in fix round 2 (f1040: about 95
against 500). One agent guessed the T-091 inputs, another earlier traced it to `s179.line10` (hardening). Unverified;
worth a check, since fewer completed returns weakens triage.

# Handoff — updated 2026-10-31 (Claude Opus 5.5)

## State: T-103 done; TASKS.md cleaned up; priorities set by the owner

- T-103 committed and pushed (0a0d2f4): `npm run check-all-bg` tests a snapshot in `.git/check-all-worktree` while the
  main tree stays editable; `tools/commit_tested.sh -F <file>` commits exactly the tested tree; `tools/hooks/pre-push`
  refuses untested trees (closes the merge gap, BUG-0269); the build now runs alone before its readers (BUG-0268). See
  `tools/README.md`, "Commit guard".
- TASKS.md cleanup (owner-approved): finished rows moved to `TASKS-DONE.md`; T-092 split into T-104 to T-137; leftovers
  of partial rows are T-138 to T-148; T-149 (bug-entry corrections), T-150 (fix-sibling tool), T-151 (Schedule E).
  Verification notes: `/private/var/folders/kw/rp67pf8d5ng588lqp7d_gb240000gn/T/opencode/tasks-cleanup/` (scratch).

Owner's priorities (2026-10-31), in order:
1. Quick clearance: T-058; T-149; the checks T-113, T-117, T-135; owner decisions T-046, T-122, T-131, T-138.
2. T-102 (measure dependent filers; the 82.2% headline counts them as covered).
3. T-150 (fix-sibling tool), before the form passes.
4. Form-by-form passes: each form's lows (T-104 to T-137) with its T-094 baseline items and reviews; dependent and
   household first, then person, f2441, s1 and the rest. Build T-139 (single-document printed-only class M) before the
   first single-document form. Review-tool items T-140 to T-148 at the next review-tool change.
5. Schedule E (T-151).
6. Background, on their triggers: T-011, T-012, T-034, T-040, T-057, T-095 to T-101.

# Handoff — updated 2026-10-31, end of session (Claude Opus 5.5)

## Finish first: one small commit, then push (nothing of this session is pushed yet)

State observed at handoff, branch `main`:

- `d98b8b2` T-091 commit (check-all green on exactly that tree; the hook accepted it).
- `286792c` merge of origin/main (the owner's `5765b6b`, `4486fe3`, `670e2f6`: coverage tree, T-101, T-102). Clean, no
  conflicts. Git runs no pre-commit hook on a merge and the repo has no `pre-merge-commit` hook, so this merge commit was not
  gated by check-all; the commit below covers the merged tree.
- Uncommitted, intended: `tools/coverage/tree.json` places the two new T-091 gates (`dependent.qr_kidnapped`,
  `household.hoh_absence`, kind `situation`, topic `household`; questions shown to the owner); `docs/COVERAGE.md` and the
  README coverage block regenerated by `python3 tools/coverage/tree.py` (README: only "146 situations" became "148").
  `tree.py --check` passes (185 gates). This handoff file is also uncommitted.
- A fresh `npm run check-all` was started at handoff in the background (log
  `/private/var/folders/kw/rp67pf8d5ng588lqp7d_gb240000gn/T/opencode/checkall4.log`). It may not survive the old session
  closing.

Steps:
1. Check whether it finished green on the current tree: `. tools/green.sh; [ "$(cat "$MARKER")" = "$(worktree_tree)" ] && echo green`.
   If not green, or anything changed, run `npm run check-all` (about 15 minutes; do not edit the tree while it runs).
2. `git add -A` (expect exactly README.md, docs/COVERAGE.md, tools/coverage/tree.json, HANDOFF-NEXT-SESSION.md) and
   `git commit -F <file>` with a message such as: "Place the T-091 refusal gates in the coverage tree" and a body saying the
   merge brought in tree.py --check, which requires every refusal gate placed; the two gates added by T-091 are placed as
   situations under household, and COVERAGE.md and the README block are regenerated (148 refused situations).
3. `git pull` (the owner may have pushed again; merge, do not rebase the tested commits), and if that brings anything in,
   rerun `tree.py --check` and check-all before pushing. Then `git push origin main`.

## Open questions put to the owner, unanswered

1. Add a TASKS row for an out-of-band check-all runner: snapshot the working tree to a tree object (temp index, as
   `tools/green.sh` does), test it in a linked worktree with ignored dependencies cloned (`cp -c`: `lean/.lake`, `.engines/`,
   `.transcription/`, `.classm/`, `.human-review/`, ...; `node_modules` symlinked), write the green hash to the main
   repo's marker (the marker path is per worktree), and commit exactly that tree with `git read-tree <hash>` plus a normal
   `git commit` (the hook compares the staged tree, so no hook is skipped). Wrinkles: regenerated `reports/` and `rendered/`
   belong to the tested tree; CPU contention. Recommended, after this push. Could also close the merge-commit gap above.
2. Add a TASKS row for CI (GitHub Actions) on the subset of check-all a clean clone can run (build, fixtures, integration,
   Lean comparison, mutation, citations, coverage; not `tools/engines/run.sh` or `tools/human_review/test_review.py`, which
   need ignored data), with a README badge scoped to that subset. Recommended over a badge now: no CI exists, and edits made
   on GitHub's web editor bypass the local hook.

## Session facts worth knowing

- The owner granted a one-time exception to the QMS for this session: Claude model calls billed to the API. The key is in
  the macOS keychain (`security find-generic-password -s anthropic-api-key -a tax-formalization -w`); the review tools
  read it only via `ANTHROPIC_API_KEY="$(...)"` on the command line. The exception does not carry over: ask the owner
  before using it again, and whether to delete the keychain entry.
- Background shells and subagents did not survive the session closing once already; check deliverables on disk rather
  than assuming a launched job finished.
- `.transcription/archive/before-t091-2026-10-31/` and `before-t091-r2-2026-10-31/` hold the logs before each review round.

## T-091 done and committed; next is T-092

**Read `handoffs/HANDOFF-T091.md` first (its top block is current), then `handoffs/HANDOFF-HARDENING-1.md` for the owner's
standing decisions**, including the new one: a regression introduced by uncommitted work is fixed before commit, whatever its
severity.

T-091 (BUG-0264 to BUG-0267): `dependent.spouse_relative`, `dependent.qr_all_year`, `dependent.absence_no_return`; gate
`dependent.qr_kidnapped`; the head-of-household absence refusal is the return-level gate `household.hoh_absence` (BUG-0267,
after round 1 found the per-person refusal refused returns another person qualified). Two review rounds, all ruled; round 2
found nothing. Next: T-092 (now including the newborn hospital-stay clause, Form 2441 line 2 `shown_when`, and a
considered-unmarried check), T-094 alongside, Schedule E after.

# Handoff — updated 2026-10-31 (Claude Opus 5.5)

## State: the hardening phase is under way

The first coverage goal is reached (82.2%, Stage 21). The owner then directed hardening before Schedule E. Done and
committed through a75729f: the bug root-cause analysis and the mitigation pressure test; six source-coverage checks and
two standing model reviews (screens, completeness) in check-all; BUG-0206 to BUG-0263, including the qualifying surviving
spouse test (BUG-0219) and an evaluator fix for unanswered refusal gates (BUG-0257); review-tool and engine tasks T-068 to
T-083. The full record, the owner's decisions and the facts a fresh session needs are in
`handoffs/HANDOFF-HARDENING-1.md`; read it first.

Next, per the owner: T-091 (three dependent-test logic changes) and T-092 (batched low findings); T-094 (the baseline
burn-down) is the remaining large item, and the owner has not yet chosen whether to finish it first or run it alongside;
then Schedule E (Stage 17). The working tree is clean at the last commit.

# Handoff — updated 2026-10-29, evening (Claude Opus 5.5)

## State after Stage 21: the 80% goal is reached

Stage 21, Form 5329 Parts I and VII (with Form 1099-R entries moved under each person, D1), is built, reviewed in three
rounds and committed: `handoffs/HANDOFF-STAGE-21.md`. The estimate is **82.2%** (from 79.6%), past the route's 80% goal
(`docs/2026-10-26_plan_revision.md` section E is complete). Findings BUG-0200 to BUG-0205; open review-tool and display
points T-079, T-081. Next, per the owner's standing goal: hardening (verification, loose ends, improvements to existing
code), starting from the open entries of TASKS.md and BUG_INVENTORY.md.

# Handoff — updated 2026-10-29, later (Claude Opus 5.5)

## State after Stage 19

Stage 19, the education credits (Form 8863), is built and reviewed: `handoffs/HANDOFF-STAGE-19.md`. The estimate is
79.6% (from 75.6%), short of 80%; the route's last stage, Stage 21 (Form 5329), is next: its decision batch first,
from `research/premises/stage21-form-5329.md` and its verification, then the owner's answers. Findings BUG-0194 to
BUG-0199 (BUG-0192 and 0193 closed); review-tool points T-081.

# Handoff — updated 2026-10-29 (Claude Opus 5.5)

## State after Stage 18

Stage 18, the premium tax credit (Forms 1095-A and 8962), is built, reviewed in four rounds and committed:
`handoffs/HANDOFF-STAGE-18.md`. The estimate is 75.6% (from 71.0%). Adjudication found BUG-0188 to BUG-0191 (fixed)
and BUG-0192, 0193 (open, deferred to the next change of their forms); review-tool defects are T-079; PolicyEngine-US as
a Form 8962 engine is T-078. Next: Stage 19, the education credits. Its decision batch is drafted at
`research/premises/stage19-education-credits.decisions.md` and waits for the owner's answers before authoring. Its
estimate after the stage is 79.6%, so the 80% goal also needs Stage 21 (Form 5329).

# Handoff — updated 2026-10-27, later (Claude Opus 5.5)

## State after Stage 20

Coverage work resumed on the owner's route to 80% (`docs/2026-10-26_plan_revision.md` section E: Stages 20, 18, 19,
21). Stage 20, the capital loss carryover, is built, reviewed and committed: `handoffs/HANDOFF-STAGE-20.md`. The
estimate is 71.0% (from 68.6%). Next: Stage 18, the premium tax credit; start with its decision batch from
`research/premises/stage18-premium-tax-credit.md` and its verification, checked against the current tree, and stop
for the owner's answers before authoring. Open from Stage 20: BUG-0184 (wording), T-074, T-076.

# Handoff — updated 2026-10-27 (Claude Opus 5.5)

## State on 2026-10-27

Plan revision items A, B and C (except C2) are done, each committed behind a green check-all:
citations verifiable with `--strict` (63c0d98); TY2026 rehearsal (713a566) and its seven tool
defects fixed (BUG-0177 to 0179); OpenTaxSolver modelled exactly (f7d89e3); UsTaxes as the fourth engine
(a782c87; scoreboard 243/1,532, 15.9%); mutation-equivalence second reading, prose-only 0, and the
mutation step can fail check-all (7ef41bc); the transcription hold lifted per form (73b1ebe). The
next batch fixed BUG-0165 (line 25c omitted Additional Medicare Tax withheld; all four engines now agree),
BUG-0161, 0163 (car loan column (ii) prorated), 0169, T-071, and recorded BUG-0162 as a design limit
(entries BUG-0172 to 0176), with a fourth review round adjudicated.

**Coverage gate (plan revision D):** A, B, the rehearsal and UsTaxes are done, and every confirmed
amount-affecting defect is fixed. Open entries are display-level (BUG-0180) or tasks (T-067, T-068,
T-069(2), T-070, T-072, T-073). The rehearsal cannot build 2026 data until the final i1040gi posts
(expected early 2027). Remaining plan items run alongside coverage: C2 blind whole returns, 1.5/T-066,
2.2, 2.3, 2.5, and the 21 older Claude transcription logs, migrated when their forms change.

# Handoff — updated 2026-10-26 (evening session, Claude Opus 5.5)

**Read `docs/2026-10-26_plan_revision.md` first: it controls the execution order and the gate for
resuming coverage (TY2026 target).** The earlier handoff below remains the record of the state this
session started from.

## What this session did (plan revision item A, source adjudication)

- Built executable triage (`tools/transcription/triage.py`, `triage.mjs`; policy v2 compares what the
  values sheet shows): each disagreement's project line and validated model candidate are evaluated on
  every fixture, 500 generated returns and partial records, with witnesses and whole-return state.
- Adjudicated every open Claude transcription, render and class M ruling, and the DeepSeek logs of the
  same forms, in three rounds (method: `reviews/2025/transcription/adjudication/README.md`; one summary per
  form there). Seventeen legacy DeepSeek-only logs that predate the current comparison stay pending.
- Found and fixed BUG-0147 to BUG-0160 with regressions (tax-affecting: 0147 Schedule 1-A business tips,
  0148 section 179 over the limit, 0153/0158 head of household part-year rules, 0157 Form 2441 death-year
  rule, 0159 line 25b box). Owner's decisions: skipped lines are hidden with `shown_when`; a worksheet after
  a STOP counts as skipped; part-year questions for head of household; separated-spouses box recorded as
  `amb.2025.separated_spouses_box`; round 3 is the last before commit.
- Open from round 3, to fix next: BUG-0161 (Form 2441 non-dependent screen), BUG-0162 (line 28 ACTC
  box). Tasks T-067 (helper lines `shown_when` cannot hide), T-068, T-069 (review page gaps), T-070
  (review-tool defects).
- New check-all step `refusal_reach`: every refusal fixture's return must be refused under the full interview.
- Archives (git-ignored, hash manifests): `.transcription/archive/before-adjudication-fixes-2026-10-26/`,
  `before-round3-2026-10-26/`; round proposals under `.transcription/proposed/`.

## Next, per the plan revision

B: lift T-062's hold after the commit's audit. C: UsTaxes adapter (scout note: skip self-employed returns
pending the owner's answer), blind whole returns, TY2026 rehearsal, citation locators (with T-069),
mutation second reader, the OpenTaxSolver tolerance. Then fix BUG-0161/0162 and T-070 in the next batch.

---

# Handoff — paused 2026-10-26

**Superseded in its execution order by `docs/2026-10-26_plan_revision.md` (owner amendment, 2026-10-26).** The state recorded below remains the starting point.

The owner asked to stop at a clean point and continue in a fresh session. The in-flight review batches have finished. Work is paused; do not launch more work unless the owner resumes it.

The continuing objective is to clear the integrity roadmap through the point where coverage extension can resume. **That objective is not complete.** Remaining human packets and ruling samples are optional and do not block engineering. Preserve the owner's original verdicts and existing ambiguity decisions. Use **deepseek-flash**, never Pro. Fixed-prompt paid source/calculation reviews are authorized by `CLAUDE.md`. Do not spawn sub-agents under the current developer instruction.

Read this file first, then `CLAUDE.md`, `docs/2026-10-24_validation_policy.md` and the relevant portions of `HANDOFF-INTEGRITY.md`. The controlling roadmap is `docs/2026-10-22_integrity_plan.md`, amended by that validation policy.

## Repository and validation state

- Repository: `/Users/elliotmilco/Documents/GitHub/tax-formalization`, branch `main`.
- Last commit: **9bb8205 — Fix HSA partial inputs and validate native worked examples**. It passed the entire suite: 1,083 CLI fixtures; 1,700 engine cases and 320,581 comparisons with zero unexplained differences; 2,279 mutants with 128 equivalent survivors and zero unexplained survivors; 1,683 TypeScript/Lean cases with zero differences.
- There is a substantial **uncommitted source-review/tooling batch**. Preserve it, including untracked files. Do not reset, clean, or restore older logs over it.
- Current targeted checks pass: **130 review-tool tests, 11 input-context tests, 40 adapter cases, append-only bug inventory through BUG-0146, and `git diff --check`**.
- This new batch has **not passed check-all and is not ready to commit**. `check_logs.py` fails because required Claude source rulings remain open. This is an acknowledged review backlog, not a transport or receipt-corruption failure. Do not bypass the commit hook or weaken review checks to commit it.
- The most recent numeric scoreboard remains **209 / 1,515 computed lines (13.8%)** with outside-family assertions: H=0, B=0, second-family M=57, engine=163, with overlap. The new source audits/engineering checks earn no new numeric evidence.

The filesystem sandbox permits project edits but requires escalated execution for `.git` writes. `npm run check-all` writes a tested-tree marker; after a green run, do not edit tracked/nonignored files before staging and committing. Use a body file for the commit. No full suite needs to be run merely to rediscover the known open-ruling failure.

## What the uncommitted batch does

1. **Required-interface context**, `tools/transcription/input_context.py`: every own input plus direct foreign boundaries used by either the authored form or the returned candidate, including helpers, bindings, collection fields and refusal gates. The fingerprint binds ids, printed markers, types and complete input questions. Omitting a dependency cannot shrink the context; unrelated foreign wording does not stale it. Foreign authored arithmetic is not supplied or imported as context. The old global question diagnostic remains separate.
2. **Live verification** in `compare_families.py`: current context records are checked against the actual bound request/reply, current type checks and live fingerprint. Passing headers alone are insufficient. Both logs must cover the current source-target inventory. **The global BUG-0129/T-062 qualification hold remains.**
3. **BUG-0144**: the expanded refusal checker had retained its old policy identifier. Historical policies are preserved. Current checking is `project-expression-types-v3`; context policy is `required-review-interfaces-v2`.
4. **BUG-0145**: published input records imported authored computed refusal gates, falsely requiring hidden helpers such as `asset.screened` and `person.plan_screened` from independent replies. Candidate stubs now retain input identity/type/question metadata only. Gates explicitly returned by the model on an input are preserved and checked as model IR. No authored gate placement is borrowed. Tests cover both the false rejection and explicitly malformed model gates.
5. **Explicit verified replays**, `audit_transcription.py` and `transcribe.py --from-response`: verify log/request/reply/meta identity and an exact current request/model/system match, archive the parent, and label the derived comparison with its parent hash and original policies. Parent archives and chains are hash-checked, with a depth bound. Raw replies are never repaired. Direct `--from-response` never calls a model; `rerun_all.py --resume` **can fall back to a fresh call**, so use it deliberately.
6. **T-064 election adapter**, `adapter_contracts/2025/f4952.json`: `f4952.election` is the full supplied line4g amount after its scope/limit gates, not just its capital-gain portion. Nineteen host-only cases check it and `sd.investment_election`. Four explicit foreign Schedule B/D subtotals are isolated engineering boundaries; this does not independently validate those tax calculations. The runner forbids replacing the reviewed form's arithmetic or collection entries. Dividend adapter cases remain 21. Neither adapter earns source/numeric credit; printed tax results remain blind targets.
7. **Generic protocol clarification**: own collection catalogs list input fields only, rather than implying authored computed helpers are supplied facts. Foreign catalogs remain public interfaces. Prompts emphasize defining local computed references, correctly binding collection gates and preserving the exact published result types. No source arithmetic or expected answers were added.
8. **BUG-0146**: exported targets ignored helpers read only by foreign refusal declarations. Twelve targets across five forms were missed, including `household.hoh_fails`, which gates Form1040. Discovery now includes direct refusal/visibility references; both logs are checked against the live inventory even if the authored-form subject did not change. Some IRA targets are project scope bridges and need explicit semantic classification; do not automatically exempt them. The head-of-household predicate is a real source-review gap.

No authored tax form, numeric fixture, interview question or return engine has changed since 9bb8205 in this uncommitted batch.

## Actual requests, receipts and current results

**50 actual fixed-prompt requests finished with no transport failures**, under Claude Opus 5.5 and deepseek-flash:

- Thirty replacements: both families on `asset,carloan,eic,f8995a,household,ltc,person,qdcg,s179,s1a,s8812,sa,sales,sd,sdtw`. This replaces all fifteen unverifiable Claude receipts.
- Two Form4952 requests after adapter separation.
- Eight replacements after generic protocol clarification: Flash `carloan,eic,person,qdcg,s179,s8812,f4952`; Claude `s8812`.
- Ten expanded-target requests: both families on `household,ira,s1,s179,s3`.

Thirty-two additional host replays made **no model calls**. Some were superseded by later actual requests; their parent records remain archived. Do not rerun `.transcription/replay_current_source.py` blindly: it describes an earlier exact-prompt state, and current prompts/targets have since changed.

Final read-only snapshot: **`.transcription/handoff-audit-2026-10-26.json`**.

| Diagnostic | Count |
| --- | ---: |
| Verified saved replies | 110 |
| Unverifiable receipt/subject records | 0 |
| Pass current v3 type/refusal checks | 67 |
| Pass required-interface context | 68 |
| Bound metadata + current types + current context | 59 |
| Legacy-limited receipts | 21 |
| Earlier agreements changed by current replay | 160 |

These are diagnostic counts, **not qualification or tax-bug counts**. Historical logs may record an earlier checker version even when the read-only audit now passes them. Current Flash `f4952` and `s8812` remain type-invalid; current `carloan,eic,person,qdcg,s179,household,ira,s1,s3` pass types under both families. Other older invalid records remain too.

The final comparison report has 113 form-kind pairs, 24 eligible and 89 pending. Source T is held globally; eligible R/M pairs are separate. Model-error noise is 46/2232 (2.1%) across judged second-family rows, provisional for pending reviews; individual per-form limits still apply.

**Open source rulings: Claude 207, Flash 415**, listed in `.transcription/handoff-open-rulings-2026-10-26.json`. This is the immediate commit blocker. Sixty-six unusable-IR rows were explicitly adjudicated earlier and seventeen primary-source rows were ruled; later requests superseded some of those contexts. Do not carry rulings forward automatically or treat the historical totals as current resolved-row counts. All active rulings must match their sidecar/context.

## Useful investigation leads

A host-only diagnostic ran validated candidates on existing frozen fixtures, using the normal parameter-relative input resolver. It is **not independent worked evidence** and cannot qualify a source review. Files: `.transcription/model_fixture_diagnostics.py`, `.transcription/model-fixture-diagnostics-2026-10-26.json`.

- Claude Schedule D matched 32 selected existing cases; Claude Form8995-A matched eight. This can guide source adjudication but does not prove all branches or partial-input behavior.
- Claude Schedule1-A differed on four cases, mainly fields in inactive parts and one added Medicare refusal. Establish whether final deductions differ before treating inactive intermediate amounts as tax errors. Avoid the benchmark overconstraint previously fixed in HSA BUG-0140.
- Claude Schedule A requires an unanswered gambling-loss amount when known winnings are zero, leaving line17 unknown in three cases. The authored conditional avoids that question. This is a candidate availability gap; do not call the two formulas equivalent for all partial records just because complete-record arithmetic matches. A source-based partial-input bank may be appropriate.
- Household diagnostics originally exposed omitted head-of-household interfaces. The ten expanded-target requests now include the formerly missing targets; adjudication is still needed.
- Preserve `amb.2025.s179_carryover_no_property` and its owner-adopted research (T-043). The models' Worksheet1 cost cap is the recorded alternative, not automatically model noise. Their omission of wages from line11 is a separate source error (i4562 p.5).
- Preserve `amb.2025.carloan_ratio_places`; distinguish ratio precision from the separate ScheduleC/column(ii) availability issue. Do not hide all differences behind that ambiguity label.
- Form4952 line4d includes positive short-term gains; line4e is the separate net-capital-gain quantity (f4952 p.3). A positive declared line4g election needs the form even when the interest-deduction filing exception otherwise applies (p.4).
- Sales digital boxes G–L **are in the input enum**, but are refused at transaction aggregation by `sales.one`. Earlier scope rulings on G/J distinguish that refused regime; they do not certify ungated intermediate values there.

## Archives and commands

All current-session archives were hash-verified at handoff: **233 batch artifacts plus 32 replay-parent archives** under `.transcription/archive/`:

- `before-unverified-source-replacements-2026-10-26/` — 136 artifacts.
- `before-election-adapter-2026-10-26/` — 10.
- `before-source-protocol-clarification-2026-10-26/` — 40.
- `before-foreign-gate-targets-2026-10-26/` — 47.
- `verified-replays/<stem>/<parent-log-sha>/` — exact parent log, sidecar if present, prompt, response and metadata, with manifests.

The raw receipts and these archives are git-ignored, available in this workspace. Preserve them. No original human verdict was edited. Earlier HSA and human-policy archives remain documented in `HANDOFF-INTEGRITY.md`.

Targeted checks:

```sh
python3 tools/transcription/test_review_tools.py
python3 tools/transcription/test_input_context.py
python3 tools/transcription/adapter_contracts.py
python3 tools/check_bug_inventory.py
git diff --check
```

Read-only audit and reports:

```sh
python3 tools/transcription/audit_transcription.py --report .transcription/next-audit.json
python3 tools/transcription/compare_families.py
python3 tools/transcription/check_logs.py
```

The last command currently fails on open required Claude rulings. Final logs are `/private/tmp/tax-handoff-{review-tests,context-tests,adapter-tests,bug-check,audit,families,check-logs}.log`. Request summaries are `.transcription/{source-replacements,election-adapter,source-protocol,foreign-gate}-{claude,flash}-2026-10-26.json`.

## When the owner resumes

First review the diff and current audit; finish source adjudication, replacing truly invalid IR with actual fresh source requests where needed. New calls must retain the selected models and fixed-prompt isolation; archive before overwriting. Do not repair returned IR, fabricate human readings, suppress inconvenient disputes, or release T-062's hold prematurely. Complete required checks before committing the resulting tree.

The broader roadmap still includes source migration/qualification, remaining native M migration and blind whole-return calculations, UsTaxes integration as the fourth engine, mutation-equivalence mechanization, Direct File predicate comparison, **301 citation locators**, and the year-adoption rehearsal. Do not resume coverage extension merely because this source-review batch is done. No further mandatory owner review packets are needed.
