# Adjudication — eic

Method: `README.md` in this directory.

## Backlog round

Subject after the person-dep package (T-101, PENDING-9). The `eic.credit` refusal now reads `household.eic_disallowed_claim`,
which is `household.credit_disallowed` and `eic.eligible`; before, it read `household.credit_disallowed` alone. The p4-docs
package added the `amb.2025.eic_below_table` link. No other eic expression changed.

Fresh reviews of 2026-11-03 (Claude, deepseek-flash and gpt-6-astra). The previous logs are archived in
`.transcription/archive/before-p4-persondep-2026-11-03/`. Rulings are in `.transcription/proposed/bklg/` (`transcription.eic.json`,
`.deepseek.json`, `.gpt.json` and `render.eic.deepseek.json`). Findings are in `reviews/raw/transcription/proposed/bklg/eic.findings.md`.

Triage records `../triage/eic.json`, `eic.deepseek.json` and `eic.gpt.json` are executable-triage-v2, rerun today: 1,495
fixtures, 500 generated returns seed 20261026, and 140 / 159 / 140 partial records. Completed-return witnesses were listed with
the cap lifted (scratch `/tmp/adj-bklg-dems/`).

- The deepseek reply is invalid: it writes instances of a nonexistent definition `eic` and has unresolved Worksheet B
  references. Its lines eligible, credit, check_27c, 4b, wsb_6, 2 and 5 are ruled by reading. It also writes eic.line6 as
  printed "6", so "6 (eic.line6)" is missing.
- `eic.eligible` is new to the logs, because household now reads it. Both executable replies read it as "a credit is
  figured". It differs from the project in value on 19 (Claude) and 16 (gpt) completed returns of the triage records, all with no earned income for the
  credit. eic.credit agrees on every completed return.
- Render: only deepseek line 1 is open (the merged Worksheet A/B line, representation, as before). Class M is outside this
  pass.

Counts:
- transcription eic: model error 13, scope 3, representation 1
- transcription eic.deepseek: representation 1, model error 14, scope 3
- transcription eic.gpt: model error 14, scope 3
- render eic.deepseek: representation 1

| family | kind | lines | class |
| --- | --- | --- | --- |
| claude | transcription | eic.eligible, eic.credit, eic.check_27c, (Step 5, 1), (Step 5, 3), (Step 5, 5), 3, 4b, 6 (eic.wsb_6), 1, 2, 6 (eic.line6), 5 | model error |
| claude | transcription | eic.separated_box, (Step 5, 2), (Step 5, 4) | scope |
| claude | transcription | eic.clergy | representation |
| deepseek | transcription | eic.self_employed | representation |
| deepseek | transcription | eic.eligible, eic.credit, eic.check_27c, 4b, 6 (eic.wsb_6), 2, 5, eic.separated_box, (Step 5, 1), (Step 5, 3), (Step 5, 5), 3, 1, 6 (eic.line6) | model error |
| deepseek | transcription | eic.clergy, (Step 5, 2), (Step 5, 4) | scope |
| gpt | transcription | eic.eligible, eic.credit, eic.check_27c, eic.clergy, (Step 5, 1), (Step 5, 3), (Step 5, 5), 3, 4b, 6 (eic.wsb_6), 1, 2, 5, 6 (eic.line6) | model error |
| gpt | transcription | eic.separated_box, (Step 5, 2), (Step 5, 4) | scope |
| deepseek | render | 1 | representation |

Package check (T-101). The narrowing is correct for Steps 1 to 4: a filer stopped there is no longer refused.
`f2.t101.credit_disallowed_no_credit_claimed` completes. But `eic.eligible` stays true past Worksheet A line 2 or Worksheet B
line 4b being zero, and those filers are still refused. Witness: `classm.ssb.4` with the Form 8862 answer Yes is refused at
eic.credit and Form 1040 lines 27a, 34 and 37, though its EIC is $0.00. Finding F1 (medium), an incomplete fix of PENDING-9
and not a regression. A low note covers the same pattern on the CTC gate.

## Fix round 2 (superseded subject)

Subject after BUG-0241: a new screen, `eic.died_2025`, refuses `eic.age_range` with the Pub. 596 referral. No other eic
expression changed. The dependent lines read by the EIC were reworded (BUG-0211 to BUG-0217, BUG-0221 to BUG-0229, BUG-0234).
Fresh reviews of 2026-10-30; previous logs archived in `.transcription/archive/before-fix-round2-2026-10-30/`. Rulings in
`.transcription/proposed/fixr2/transcription.eic.json` and `transcription.eic.deepseek.json`.

Triage `../triage/eic.json` is executable-triage-v2: 1,382 fixtures, 500 generated returns seed 20261026, 161 partial records;
2,043 comparisons. Every completed-return difference was read with the witness cap lifted. The deepseek reply is invalid: seven
helpers put `all:` mappings inside `any:` without `op: test`. `../triage/eic.deepseek.json` executed nothing, so that reply is
ruled by reading.

Render eic, render eic.deepseek and both class M eic logs have no open section. The rerun class M logs (8 cases each) have no
DISAGREE: Claude 43 AGREE and 61 SKIPPED, deepseek 52 and 52. Claude's classm.eic.2 is all SKIPPED, a Step 1 STOP where the
project hides every line. The sidecar `../../classm/eic.rulings.json` (2026-10-29) still holds 93 rulings for the previous
logs.

BUG-0241 check. The refusal is reached only through `eic.step4`. That means Steps 1 and 2 are passed, there is no qualifying
child, and the filer is not married filing separately or a married head of household. That is the point of the Step 4
question 2 referral. Evaluated cases:
- `stage21.pending.eic_death_pub596_refused`: refused.
- The same return with line 11b $65,000.00: $0.00, a Step 1 STOP.
- `stage9.eic.one_child.line5` with a death answer: $3,261.00.

The Claude reply's `eic.h_s4_died` gates the same case. Triage finds no eic.credit value difference on any compared return.
Neither too wide nor too narrow on the archived source. Pub. 596 itself is not archived.

Counts:
- Claude transcription: model error 7, scope 1, representation 1.
- Deepseek transcription: model error 7, scope 1, representation 1.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.self_employed | scope | 2,007/2,043 agree; completed returns: none | i1040gi p. 42, Step 5 q. 2 | Only scope.schedule1 refusals and records omitting that screen differ. |
| claude | transcription | eic.credit | model error | 1,945/2,043 agree; completed returns: 8 candidate-unknown | i1040gi p. 40, Step 1 q. 1 | Child-count limit needs dependent.us_half above every Step 1 limit (8 completed); no value differs; died_2025 gated alike. |
| claude | transcription | eic.check_27c | model error | 1,957/2,043 agree; completed returns: 13 candidate-unknown | i1040gi p. 43, Line 27c; p. 40 | Same us_half unknowns (13 completed). |
| claude | transcription | eic.separated_box | model error | 1,998/2,043 agree; completed returns: 1 candidate-unknown | i1040gi p. 41, Step 3 q. 3, q. 6 | Same us_half unknown (1 completed); MFS reading of last round gone. |
| claude | transcription | eic.clergy | representation | 2,043/2,043 agree | i1040gi p. 42, Step 5 q. 1; p. 43, Line 27b | No difference. |
| claude | transcription | 1 | model error | 967/2,043 agree; completed returns: 544 candidate-shows-skipped | i1040gi pp. 40, 46 | No shown_when: shown after STOPs (544 completed). |
| claude | transcription | 2 | model error | 1,824/2,043 agree; completed returns: 21 candidate-shows-skipped, 13 candidate-unknown | i1040gi pp. 40, 46 | Shown after STOPs (21 completed); us_half unknowns (13). |
| claude | transcription | 5 | model error | 1,955/2,043 agree; completed returns: 9 candidate-shows-skipped | i1040gi p. 46, lines 2, 4, 5 | Shown after STOPs (9 completed); 13 refused-return values (T-070 (2)). |
| claude | transcription | 6 (eic.line6) | model error | 1,935/2,043 agree; completed returns: 13 candidate-unknown, 10 candidate-shows-skipped | i1040gi pp. 40, 46 | Shown after STOPs (10 completed); us_half unknowns (13). |
| deepseek | transcription | eic.self_employed | representation | not executable (reply invalid) | i1040gi p. 42, Step 5 q. 2; person.yaml files_se | By reading: files_se implies a Schedule C, so equal to sc_count over zero. |
| deepseek | transcription | eic.credit | model error | not executable (reply invalid) | i1040gi p. 40, Step 1 q. 2; p. 41, Step 4 qq. 1-2 | Invalid helpers; no SSN STOP, no age test, every HOH stopped at Step 4 q. 1. |
| deepseek | transcription | eic.check_27c | model error | not executable (reply invalid) | i1040gi p. 43, Line 27c; p. 40 | Invalid dependency; checked whenever the credit is zero. |
| deepseek | transcription | eic.separated_box | model error | not executable (reply invalid) | i1040gi p. 41, Step 3 q. 3, q. 6 | Status alone; skips Steps 1 and 2. |
| deepseek | transcription | eic.clergy | scope | not executable (reply invalid) | i1040gi p. 43, Line 27b | Constant no; project refuses on scope.schedule1. |
| deepseek | transcription | 1 | model error | not executable (reply invalid) | i1040gi pp. 40, 46, 48 | Shown after STOPs; Step 5 income for Worksheet B filers. |
| deepseek | transcription | 2 | model error | not executable (reply invalid) | i1040gi p. 46 | As line 1; no-band lookups. |
| deepseek | transcription | 5 | model error | not executable (reply invalid) | i1040gi p. 46, lines 4, 5 | Looked up whatever lines 4 and 5 say. |
| deepseek | transcription | 6 (eic.line6) | model error | not executable (reply invalid) | i1040gi pp. 40, 46 | Invalid helper; figured after every STOP. |

Findings: none for eic. The Claude reply's remaining errors are display errors: lines 1, 2, 5 and 6 are shown after STOPs,
and the child-count limit asks dependent.us_half above every Step 1 limit. Its credit agrees with the project on every
completed return. The previous round's married-filing-separately reading is gone.

## T-067 (superseded subject)

Subject after T-067 (owner's decision 2026-10-29, worksheet markers): the Step 5 worksheet lines `(Step 5, 1)` to
`(Step 5, 5)` now carry `shown_when: eic.reached_step5`; no computing expression changed. Fresh reviews of 2026-10-29
(claude-opus-5-5 and deepseek-flash, transcription and render; render eic and eic.deepseek have no open section).
Triage `../triage/eic.json` (1,998 comparisons, 124 partial records) and `../triage/eic.deepseek.json` (2,005
comparisons, 131 partial records), both executable-triage-v2 with 1,374 fixtures and 500 generated returns seed
20261026; both replies are valid. Every completed-return difference was read with the witness cap lifted
(`triage.mjs` direct, scratch only; T-083). Rulings in `.transcription/proposed/t067/transcription.eic[.deepseek].json`.
Both reviewers had i1040gi pp. 40-60; no page gap.

T-067 check (`eic.reached_step5` = `eic.reached_step3` and `eic.step34`): it is true exactly when Step 1 questions 1
and 2, Step 2 and Step 3 (filer with a qualifying child) or Step 4 (filer without) are passed, the point at which
i1040gi p. 42 says "No. Complete the following worksheet" (Step 5, question 1); Step 1 questions 3 and 4, Step 2
question 4, Step 4 question 6 and Step 5 question 1 Yes are refusals. The worksheet precedes Step 5 questions 2 and 3,
so it stays shown for a Worksheet B filer and after the question 3 STOP. Evaluated: shown on classm.eic.4 and
stage9.eic.no_schedule_c.earned_over_limit (question 3 STOP); hidden on classm.f1040.2 (Step 1 q1, line 11b
$258,609.00), stage13.eic_spouse_no_ssn (Step 1 q2), stage9.eic.investment_income (Step 2), stage9.eic.no_child.over65
(Step 4 q2). No line the source completes is hidden and no skipped Step 5 line is shown. The fresh logs give no
independent test of it: the Step 5 lines AGREE in both families because the comparison ignores `shown_when` (T-076 (2));
neither reply uses `shown_when`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.credit | model error | 1,906/1,998; 38 candidate-unknown (8 completed, all line 11b $120,000 or $215,300), 38 candidate-refuses, 3 value (refused), 9 project-unknown, 4 project-refuses | i1040gi p. 40, Step 1 q1 | Child-count limit needs dependent.us_half above every Step 1 limit; the 3 values are MFS filers with household.married no passed through Step 4 q1. |
| claude | transcription | eic.check_27c | model error | 1,914/1,998; 46 candidate-unknown (13 completed, all above the largest limit), 1 value (generated 480, refused), 37 refusals | i1040gi p. 43, Line 27c; p. 40 | Same unknowns; same MFS reading. |
| claude | transcription | eic.separated_box | model error | 1,954/1,998; 4 value (classm.eic.8, generated 115, 415; refused), 3 candidate-unknown (1 completed), 37 refusals | i1040gi p. 41, Step 3 q3, q6; amb.2025.separated_spouses_box | MFS filer with household.married no gets no box; child-count unknowns. |
| claude | transcription | eic.clergy | scope | 1,981/1,998; 17 project-refuses (scope.schedule1) | i1040gi p. 42, Step 5 q1; p. 43, Line 27b | Cited screen; no value difference. |
| claude | transcription | 4b | model error | 658/1,998; 1,311 candidate-shows-skipped (720 completed) | i1040gi p. 47, Worksheet B use; p. 42, Step 5 q2 | No shown_when: Worksheet B line 4b shown for every filer (classm.f2441.2.deepseek $85,000). |
| claude | transcription | 2 | model error | 1,286/1,998; 622 candidate-unknown (302 completed: 289 no-band), 63 candidate-shows-skipped (23 completed) | i1040gi p. 40; p. 46 | Looked up and shown after STOPs (classm.f4952.2.deepseek $308). |
| claude | transcription | 5 | model error | 1,517/1,998; 409 candidate-unknown (185 completed, no-band), 22 shows-skipped (10 completed), 11 value (refused, T-070 (2)) | i1040gi p. 46, lines 2, 4, 5 | Shown where skipped (stage14.eic.wsb_line5_stop_27c $83). |
| claude | transcription | 6 (eic.line6) | model error | 1,182/1,998; 756 candidate-unknown (365 completed), 29 shows-skipped (10 completed) | i1040gi pp. 40, 46 | Shown after STOPs (stage13.eic_spouse_no_ssn $649). |
| deepseek | transcription | eic.self_employed | model error | 1,754/2,005; 169 value (55 completed, all a Schedule C without Schedule SE), 82 candidate-refuses | i1040gi p. 42, Step 5 q2 | Schedule SE only; misses Schedule C losses and small profits. |
| deepseek | transcription | eic.credit | model error | 1,050/2,005; 40 value (20 completed: 9 Schedule C without SE, 11 ignored STOPs), 836 candidate-unknown (368 completed) | i1040gi pp. 40-42; p. 47 | No Steps 1 to 5; Worksheet A for Schedule C filers (classm.eic.3 $4,910 / $5,490). |
| deepseek | transcription | eic.check_27c | model error | 731/2,005; 344 value (212 completed: 204 no-box STOPs checked, 8 box STOPs missed), 845 candidate-unknown | i1040gi p. 43, Line 27c; p. 40, Step 1 | Checked whenever the credit is zero. |
| deepseek | transcription | eic.separated_box | model error | 1,191/2,005; 177 value (54 completed), 194 candidate-unknown (93 completed), 443 project-refuses | i1040gi p. 41, Step 3 q3, q6; Form 1040 box | Status alone: unmarried HOH, above-limit and no-child filers get the box. |
| deepseek | transcription | eic.clergy | scope | 1,948/2,005; 21 project-refuses, 36 project-unknown (no scope.schedule1) | i1040gi p. 43, Line 27b | Cited screen; constant no. |
| deepseek | transcription | 1 | model error | 808/2,005; 994 shows-skipped (471 completed), 98 value (16 completed, all Worksheet B filers) | i1040gi pp. 40, 46, 48 | Shown after STOPs; Step 5 earned income instead of Worksheet B line 6. |
| deepseek | transcription | 2 | model error | 854/2,005; 898 candidate-unknown (359 completed), 94 shows-skipped (42 completed), 22 value (10 completed, Worksheet B filers) | i1040gi p. 46 | As line 1. |
| deepseek | transcription | 5 | model error | 1,074/2,005; 160 shows-skipped (110 completed), 735 candidate-unknown | i1040gi p. 46, lines 4, 5 | Looked up when line 4 is Yes (classm.f2441.1.deepseek $65). |
| deepseek | transcription | 6 (eic.line6) | model error | MISSING; reply printed "6" for the requested "6 (eic.line6)" | i1040gi pp. 40, 46 | Reply format; by reading also figured after every STOP. |

Findings: none. `eic.reached_step5` hides the Step 5 lines exactly when the flowchart never reaches Step 5, and the
T-067 change altered no filed amount. Tooling: T-076 (2) (shown_when not compared) means no review exercised the new
condition; T-083 (witness cap) required direct `triage.mjs` runs for every completed difference.

## Stage 19 round 2 (superseded subject)

Fresh reviews of 2026-10-29 (Claude claude-opus-5-5 and deepseek-flash, transcription; Claude class M). eic was not
reviewed in Stage 19 round 1; its only change since round 4 is BUG-0195, the wording of `eic.us_home` ("Was your main
home, and your spouse's if filing a joint return, in the United States for more than half of 2025?", i1040gi p. 42,
Step 4, question 3, now quoted by the label and question), which changes no expression. Triage `../triage/eic.json`
(executable-triage-v2; 1,325 fixtures, 500 generated returns seed 20261026, 110 partial records; 1,935 comparisons). The
deepseek reply fails the project schema (`eic.self_employed`, `eic.separated_box`: any/all lists of bare ids), so
`../triage/eic.deepseek.json` is `invalid` and its lines are ruled by reading. Rulings in
`.transcription/proposed/stage19/round2/` (`transcription.eic[.deepseek].json`, `classm.eic.json`). Round 4 reasoning
was reused and re-checked against the new replies and witnesses. No difference turns on `eic.us_home`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.credit | model error | 1,830/1,935; 0 value; 38 candidate-unknown (8 completed), 55 candidate-refuses, 9 project-unknown, 3 project-refuses | i1040gi p. 40, Step 1 q1 | Child count needed above every Step 1 limit (classm.f8995a.1, dependent.us_half); refusals scope; project unknowns withhold tax-exempt interest. |
| claude | transcription | eic.check_27c | model error | 1,847/1,935; 0 value; 46 candidate-unknown (13 completed), 32 candidate-refuses, 10 project-refuses | i1040gi p. 43, Line 27c; p. 40 | Same unknowns; the round 4 household.married reading is gone; refusals on refused returns. |
| claude | transcription | eic.separated_box | model error | 1,891/1,935; 0 value; 3 candidate-unknown (1 completed), 32 candidate-refuses, 9 project-refuses | i1040gi p. 41, Step 3 q3 and q6; p. 44 | Same terms as the project (amb.2025.separated_spouses_box); unknowns as eic.credit (audit.household.hoh_married_no_community_property). |
| claude | transcription | 4b | model error | 661/1,935; 1,227 candidate-shows-skipped (641 completed), 21 candidate-unknown, 8 candidate-refuses, 18 project-refuses | i1040gi p. 47; p. 42, Step 5 q2 | Shown for filers who never use Worksheet B (classm.f2441.2.deepseek $85,000). |
| claude | transcription | 2 | model error | 1,683/1,935; 66 candidate-shows-skipped (22 completed), 46 candidate-unknown, 96 project-unknown (all refused), 44 refusals | i1040gi p. 40; p. 46 | Shown after STOPs (classm.f4952.2.deepseek $308); project unknowns are "no band" lookups where `eic.eligible` itself refuses (T-070 (2)). |
| claude | transcription | 5 | model error | 1,608/1,935; 242 candidate-shows-skipped (151 completed), 50 candidate-unknown, 35 refusals | i1040gi p. 46, lines 4 and 5 | Figured and shown when line 4 is Yes (classm.f2441.1.deepseek $65). |
| claude | transcription | 6 (eic.line6) | model error | 1,824/1,935; 25 candidate-shows-skipped (10 completed), 48 candidate-unknown, 38 refusals | i1040gi pp. 40, 46 | Shown after STOPs (stage13.eic_spouse_no_ssn $649). |
| deepseek | transcription | eic.self_employed | model error | invalid (schema) | i1040gi p. 42, Step 5 q2 | Declaration fails validation; the reading is otherwise the project's Schedule C test. |
| deepseek | transcription | eic.credit | model error | invalid; by reading | i1040gi p. 40, Steps 1 and 2; p. 42, Step 4 | No Steps 1 to 5 at all: table credit for every filer. |
| deepseek | transcription | eic.check_27c | model error | invalid; by reading | i1040gi p. 43, Line 27c | Checked whenever the credit is zero (as round 4). |
| deepseek | transcription | eic.separated_box | model error | invalid (schema) | i1040gi p. 41, Step 3 q3 and q6 | Declaration fails; no Steps 1 and 2, no household.married. |
| deepseek | transcription | eic.clergy | scope | invalid; by reading | i1040gi p. 43, Line 27b | Constant no; the project refuses on scope.schedule1. |
| deepseek | transcription | 1, 2, 5, 6 (eic.line6) | model error | invalid; by reading | i1040gi pp. 40, 42, 46 | Figured and shown on every return, after any STOP; line 1 omits the merged Worksheet B line 6. |
| claude | class M | classm.eic.2, (Step 5, 1) to (Step 5, 5) | model error (drop) | reply blank, project $31,939.00 / $0.00 | i1040gi p. 40, Step 1 q1 | Reply format "Step 5, n" (T-070 (1)); its blank is the source reading; the project's Step 5 helpers shown on a return that never reaches Step 5 are open T-067 (BUG-0151). |
| claude | class M | classm.eic.4 and classm.eic.6, (Step 5, 1) to (Step 5, 5) | model error | reply values equal the project's ($5,137.00 / $0.00) | i1040gi p. 42, Step 5 | Reply format only (T-070 (1)); nothing to drop. |
| claude | class M | classm.eic.5, 6 (eic.line6) | representation (drop) | model $0.00; project hidden (internal $4,080.00) | i1040gi p. 40, Step 1 q2 | No valid SSN: line 6 hidden, credit $0.00; class M compared the hidden value (T-079 (1)). |

Class M check (BUG-0195): none of the 16 disagreements turns on the reworded question; `eic.us_home` is Yes on cases 2, 4
and 5 and No on case 6, whose return is refused (`sa.excluded_income`).

Findings: none. Every disputed project line stands; the BUG-0195 wording matches the source and introduced no error.

## Round 4 (superseded subject)

Fresh reviews of 2026-10-27 (Claude claude-opus-5-5 and deepseek-flash). The only eic change since round 3 is T-071:
`eic.separated_box` now links `amb.2025.separated_spouses_box`, which changes no value. The batch also changed person and
f1040 inputs upstream. Triage records `../triage/eic.json` (1,747 comparisons, 136 partial records) and
`../triage/eic.deepseek.json` (1,739 comparisons, 128 partial records), both executable-triage-v2 with 1,111 fixtures and
500 generated returns seed 20261026. The full ruling text is in `.transcription/proposed/round4/transcription.eic[.deepseek].json`.
Both reviewers were given i1040gi pp. 40–60, so there is no page gap. The round 3 rulings were reused as prior reasoning
and re-checked against the new replies and witnesses. Value differences on refused returns, where `shown_when` itself
refuses, are ruled scope, as in round 3.

T-071 check: the link matches the expression (the box only on the Step 3, question 6 "No" path) and the register's chosen
reading. Worksheet B check: the project checks 27c on the line 4b STOP ("If line 4b is zero or less, STOP ... Check the box
on Form 1040 or 1040-SR, line 27c", p. 47; the column text misplaces "27c") through eligibility with line 2 of zero
(stage14.eic.wsb_stop_27c).

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.credit | model error | 1,630/1,747; 0 value; 40 candidate-unknown (8 completed), 65 candidate-refuses, 9 project-unknown, 3 project-refuses | i1040gi p. 40, Step 1 q1 | Child count needed above every Step 1 limit (classm.f4952.1); refusals scope; project unknowns withhold tax-exempt interest (representation). |
| claude | transcription | eic.check_27c | model error | 1,653/1,747; 5 value, 50 candidate-unknown (13 completed), 35 candidate-refuses, 4 project-refuses | i1040gi p. 43, Line 27c; p. 41, Step 4 q1 | Same unknowns; MFS read through household.married (generated 71, refused). |
| claude | transcription | eic.separated_box | model error | 1,702/1,747; 3 value, 3 candidate-unknown (1 completed), 35 candidate-refuses, 4 project-refuses | i1040gi p. 41, Step 3 q6; p. 44 | Same unknowns (audit.household.hoh_married_no_community_property); MFS reading (classm.eic.6, refused). |
| claude | transcription | eic.clergy | representation | 1,747/1,747 | i1040gi p. 43, Line 27b | Constant no behind scope.schedule1. |
| claude | transcription | 4b | model error | 639/1,747; 1,080 candidate-shows-skipped (510 completed), 21 candidate-unknown, 7 candidate-refuses | i1040gi p. 47, Worksheet B use; p. 42, Step 5 q2 | Shown for filers who never use Worksheet B (classm.f2441.2.deepseek $85,000). |
| claude | transcription | 2 | model error | 1,126/1,747; 537 candidate-unknown (220 completed), 53 candidate-shows-skipped, 31 candidate-refuses | i1040gi p. 40, Step 1 q1; p. 46 | Table lookups above the table after STOPs; shown after STOPs (classm.dependent.5 $649). |
| claude | transcription | 5 | model error | 1,321/1,747; 362 candidate-unknown, 15 candidate-shows-skipped (7 completed), 41 candidate-refuses, 4 value, 4 project-refuses | i1040gi p. 46, lines 4–5; p. 47, line 5 | Shown after STOPs (stage14.eic.wsb_line5_stop_27c $83); values are refused returns (scope). |
| claude | transcription | 6 (eic.line6) | model error | 1,038/1,747; 648 candidate-unknown, 22 candidate-shows-skipped (10 completed), 39 candidate-refuses | i1040gi pp. 40, 46 | Shown after STOPs (stage13.eic_spouse_no_ssn $649). |
| deepseek | transcription | eic.self_employed | model error | 696/1,739; 150 value (42 completed), 820 candidate-unknown, 73 candidate-refuses | i1040gi p. 42, Step 5 q2 | Schedule SE filers only, plus Schedule 1-A tip counts and any se_screen answer; misses Schedule C losses. |
| deepseek | transcription | eic.credit | model error | 1,518/1,739; 13 value (10 completed), 161 candidate-unknown, 30 candidate-refuses, 15 project-refuses, 2 project-unknown | i1040gi p. 42 Step 5 q2; p. 47 | Worksheet A on wages for Schedule C filers (classm.f8880.1 $0 / $2,798; classm.s8812.3 $300 / $0). |
| deepseek | transcription | eic.check_27c | model error | 596/1,739; 933 value (441 completed) | i1040gi p. 43, Line 27c; p. 40, Step 1 q1 | Checks 27c whenever the credit is zero (classm.f2441.2.deepseek). |
| deepseek | transcription | eic.separated_box | model error | 1,300/1,739; 430 project-refuses, 4 value, 3 candidate-unknown | i1040gi p. 41, Step 3 q6; p. 40, Step 1 | Box without Steps 1 and 2 (generated 72, line 11b $274,465). |
| deepseek | transcription | eic.clergy | model error | 901/1,739; 795 candidate-unknown, 26 value (8 completed), 17 project-refuses | i1040gi p. 43, Line 27b | Any se_screen answer read as clergy (classm.f5695.2). |
| deepseek | transcription | 1 | model error | 451/1,739; 773 candidate-unknown, 306 candidate-shows-skipped, 101 value, 87 project-refuses, 21 candidate-refuses | i1040gi pp. 40, 42, 46 | Shown after STOPs; Worksheet B values on the merged line interface gap. |
| deepseek | transcription | 2 | model error | 361/1,739; 1,153 candidate-unknown, 46 candidate-shows-skipped, 24 value, 57 candidate-refuses, 82 project-refuses, 16 project-unknown | i1040gi p. 46 | Shown after STOPs (classm.sd.1 $2,798); stage14.eic.wsb_loss $614 / $649 merged line and routing. |
| deepseek | transcription | 5 | model error | 945/1,739; 654 candidate-unknown, 102 candidate-shows-skipped (74 completed), 32 candidate-refuses, 6 value | i1040gi p. 46, lines 4–5 | Looks up line 5 on every return (classm.f2441.1.deepseek $65). |
| deepseek | transcription | 6 (eic.line6) | model error | 558/1,739; 1,115 candidate-unknown, 43 candidate-refuses, 15 value, 6 candidate-shows-skipped, 2 project-refuses | i1040gi pp. 40, 46 | As lines 2 and 5; refuses completed returns on its se_screen clergy gate. |

Findings: none. Every disputed project line stands, and the T-071 change is correct.

## Round 3 (superseded subject)

Fresh reviews of 2026-10-26 (Claude claude-opus-5-5 and deepseek-flash) against the subject after BUG-0156. That fix
hides Worksheet A lines 3 and 5 after the line 2 STOP (`eic.show3`, `eic.show5`) and Worksheet B lines 4b and 6 unless
they are reached (`eic.show_wsb4b`, `eic.show_wsb6`, new `eic.reached_step5`), and relabels `eic.credit`. Triage records
`../triage/eic.json` (1,731 comparisons, 132 partial records) and `../triage/eic.deepseek.json` (1,725 comparisons, 126
partial records). Both are executable-triage-v2, with 1,099 fixtures and 500 generated returns seed 20261026. Full ruling
text: `.transcription/proposed/round3/transcription.eic[.deepseek].json`, `render.eic.deepseek.json` and
`classm.eic.json`. Render eic (Claude) has no open section. Both transcription reviewers were given i1040gi pp. 40–60;
no page gap. Triage counts a line as shown when its `shown_when` itself refuses or is unknown (classm.sc.1:
`eic.eligible` refuses on an HSA gate). The value differences on refused returns are therefore partly display
artifacts with no filed amount, and they are ruled scope.

BUG-0156 check: the fix is right. On every inspected witness, a candidate value that the project hides is on a return where
the source STOPs or skips (Step 1 question 1, Step 1 question 2, line 4 Yes) or the filer never reaches the worksheet.
`eic.show3`/`show5` require line 2 above zero and `eic.show_wsb4b` requires Step 5, so these lines cannot show after those
STOPs. Worksheet A lines 1, 2 and 6 and Worksheet B line 6 still show $0 for a Worksheet B filer whose line 4b is zero or
less (STOP), which the zero rule permits. The Step 5 lines are helpers that `shown_when` cannot hide (T-067). No
reviewed case shows a nonzero project amount on them without reaching Step 5 (classm.eic.2 shows $0.00), so no T-067
ruling arose.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.credit | model error | 1,628/1,731; 0 value; 41 candidate-unknown (8 completed), 51 candidate-refuses, 8 project-unknown, 3 project-refuses | i1040gi p. 40, Step 1 q1 | Needs the child count and line 2a above every Step 1 limit (classm.f4952.1); refusals scope; project unknowns withhold line 2a (representation). |
| claude | transcription | eic.check_27c | model error | 1,631/1,731; 0 value; 48 candidate-unknown (13 completed), 51 candidate-refuses, 1 project-refuses | i1040gi p. 43, Line 27c; p. 40, Step 1 q1 | Same unknowns through eic.h_pre; refusals scope (sa.dependent cited). |
| claude | transcription | eic.separated_box | model error | 1,675/1,731; 0 value; 3 candidate-unknown (1 completed), 51 candidate-refuses, 2 project-refuses | i1040gi p. 41, Step 3 q6; p. 44 | Married test now right; same eic.h_pre unknowns (audit.household.hoh_married_no_community_property). |
| claude | transcription | eic.clergy | representation | 1,731/1,731 | i1040gi p. 43, Line 27b | Constant no behind scope.schedule1, as the project. |
| claude | transcription | 1 | model error | 724/1,731; 825 candidate-shows-skipped (347 completed), 104 value, 74 project-refuses, 4 candidate-refuses | i1040gi p. 40 Step 1 q1; p. 46 Worksheet A use | Shown after STOPs (classm.f2441.2.deepseek $85,000); Worksheet B values on the merged line are an interface gap (classm.scveh.3); refusals scope. |
| claude | transcription | 2 | model error | 1,375/1,731; 64 candidate-shows-skipped, 44 value, 49 candidate-unknown, 26 candidate-refuses, 101 project-unknown, 72 project-refuses | i1040gi p. 46, Worksheet A use and line 2 | Shown after STOPs (classm.sd.1 $2,798); merged-line values interface gap (classm.s8812.3 $300 / $0); refused-return differences scope. |
| claude | transcription | 5 | model error | 1,546/1,731; 101 candidate-shows-skipped (70 completed), 51 candidate-unknown, 27 candidate-refuses, 6 value | i1040gi p. 46, lines 2, 4 and 5 | Shown after line 4 Yes and STOPs (classm.f2441.1.deepseek $65); the 6 values are refused returns where eic.show5 refuses (scope). |
| claude | transcription | 6 (eic.line6) | model error | 1,596/1,731; 24 candidate-shows-skipped, 32 value, 49 candidate-unknown, 30 candidate-refuses | i1040gi pp. 40, 46 | Shown after STOPs (stage13.eic_spouse_no_ssn $649); merged-line values interface gap. |
| deepseek | transcription | eic.self_employed | representation | 1,725/1,725 | i1040gi p. 42, Step 5 q2 | Statutory-employee and clergy additions are refused elsewhere. |
| deepseek | transcription | eic.credit | model error | 665/1,725; 12 value, 254 candidate-refuses (126 completed), 563 candidate-unknown, 230 project-refuses | i1040gi pp. 40–42, Steps 1, 2 and 4 | No Step 1, 2 or age tests (stage9.eic.investment_income $0 / $1,369); refuses Worksheet B though person.eic_se is published. |
| deepseek | transcription | eic.check_27c | model error | 441/1,725; 240 value (118 completed), 254 candidate-refuses, 541 candidate-unknown, 248 project-refuses | i1040gi p. 43, Line 27c; p. 40, Step 1 q1 | Checks 27c on Worksheet A line 2 zero after a Step 1 q1 STOP (classm.f5695.4 no / yes). |
| deepseek | transcription | eic.separated_box | model error | 977/1,725; 144 value (35 completed), 182 candidate-unknown, 422 project-refuses | i1040gi p. 44; p. 41, Step 3 q3 | Filing status only: unmarried head of household gets the box (classm.f5695.1). |
| deepseek | transcription | eic.clergy | scope | 1,676/1,725; 0 value; 15 project-refuses, 34 project-unknown | i1040gi p. 43, Line 27b | Project refuses on the cited scope.schedule1 screen; unknowns are records without it (representation). |
| deepseek | transcription | 4b | model error | 491/1,725; 905 candidate-shows-skipped (418 completed), 297 candidate-refuses (127 completed), 21 candidate-unknown, 11 project-refuses | i1040gi p. 47, Worksheet B use | Shown for filers who never reach Worksheet B (classm.f2441.2.deepseek $85,000); refuses Worksheet B. |
| deepseek | transcription | 1 | model error | 698/1,725; 853 candidate-shows-skipped (363 completed), 92 value, 78 project-refuses, 4 candidate-refuses | i1040gi p. 40 Step 1 q1; p. 46 | As the Claude line 1. |
| deepseek | transcription | 2 | model error | 698/1,725; 819 candidate-unknown (307 completed), 68 candidate-shows-skipped, 20 value, 39 candidate-refuses, 74 project-refuses, 7 project-unknown | i1040gi p. 46 | Table lookup above the table with no outside-the-table case after a Step 1 STOP; shown after STOPs; merged-line values interface gap. |
| deepseek | transcription | 5 | model error | 757/1,725; 184 candidate-shows-skipped (114 completed), 754 candidate-unknown, 30 candidate-refuses | i1040gi p. 46, lines 4 and 5 | Looks up line 5 on every return (classm.f2441.1.deepseek $65). |
| deepseek | transcription | 6 (eic.line6) | model error | 826/1,725; 830 candidate-unknown, 24 candidate-shows-skipped, 11 value, 34 candidate-refuses | i1040gi pp. 40, 46 | As lines 2 and 5; merged-line values interface gap. |
| deepseek | render | 1 | representation | MISMATCH: Worksheet B line 6 on line 1 | i1040gi pp. 46, 48 | The English states the merge ("or Worksheet B, line 6"); lines 7–11 of Worksheet B repeat Worksheet A lines 2–6. |
| claude | classm | classm.eic.1, .2, .9 — (Step 5, 1) to (Step 5, 5) (15) | model error | MISSING: reply named "Step 5, n" without parentheses; values equal the project (eic.1, eic.9) or blank where Step 5 is not reached (eic.2, project $0.00) | i1040gi p. 42, Step 5 worksheet; p. 40, Step 1 q1 | Reply format, not the tax reading; nothing to drop; no T-067 finding (no nonzero amount on an unreached line). |
| claude | classm | classm.eic.9 — 5 | model error (drop) | project $281.00 / model $1,819.00 | i1040gi p. 56, EIC Table row 48,650–48,700 | Model read the two-children column; the line is also after the Worksheet B line 5 STOP. |

Findings: none. Every disputed project line stands, and the BUG-0156 fix changed no filed amount and introduced no error.

## Round 2 (superseded subject)

Round 2 rules the fresh 2026-10-26 replies against the subject changed by BUG-0152.

Triage records: `../triage/eic.json`, `../triage/eic.deepseek.json` (executable-triage-v2; 1,094 fixtures, 500 generated
returns, seed 20261026, 136 partial records; 1,730 comparisons). Full ruling text is in
`.transcription/proposed/round2/transcription.eic.json` and `transcription.eic.deepseek.json`; findings in
`.transcription/proposed/round2/eic.findings.md`. Both reviewers were given i1040gi pp. 40-60, which hold every deciding
sentence; no interface gap for missing pages. Render eic and eic.deepseek have no open sections.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.self_employed | model error | 891/1,730 agree; 802 candidate-unknown, 37 candidate-refuses | i1040gi p. 42, Step 5 q2 | Candidate needs person.se_screen of filers without a Schedule C, never asked; clergy cases are behind scope.schedule1. |
| claude | transcription | eic.credit | model error | 1,540/1,730; 139 cand-unknown, 32 cand-refuses, 10 proj-unknown, 9 proj-refuses; 0 value | i1040gi pp. 40-46, STOPs | Same se_screen unknowns; refusals on refused returns or cited gates; project unknowns withhold line 2a. |
| claude | transcription | eic.check_27c | model error | 1,551/1,730; 148 cand-unknown, 17 cand-refuses, 9 proj-refuses, 5 value | i1040gi p. 41, Step 4 q1; p. 43, Line 27c | Candidate makes an MFS filer's "married" depend on household.married (generated 71). |
| claude | transcription | eic.separated_box | model error | 1,699/1,730; 17 cand-refuses, 8 proj-refuses, 3 value, 3 cand-unknown | i1040gi p. 44, Special rule for separated spouses | Same MFS reading (classm.eic.7); needs dependent.us_half above every Step 1 limit. |
| claude | transcription | eic.clergy | model error | 916/1,730; 786 cand-unknown, 28 cand-refuses | i1040gi p. 43, Line 27b | Adds the se_screen gate; same unknowns. |
| claude | transcription | 4b | finding | 936/1,730; 764 cand-unknown, 22 cand-refuses, 8 proj-refuses; 0 value | i1040gi p. 47, Worksheet B use and line 4b; p. 42 Step 5 | Candidate se_screen unknowns; project shows 4b on every return (R2-F2). |
| claude | transcription | 1 | model error | 458/1,730; 764 cand-unknown, 313 cand-shows-skipped, 99 value, 70 proj-refuses, 26 cand-refuses | i1040gi p. 43 Step 6; p. 46 Worksheet A use | Shows line 1 after STOPs and Worksheet A for Worksheet B filers; merged-line differences interface gap. |
| claude | transcription | 2 | model error | 692/1,730; 748 cand-unknown, 89 proj-unknown, 77 proj-refuses, 47 cand-shows-skipped, 41 cand-refuses, 36 value | i1040gi p. 46, Worksheet A | As line 1; classm.s8812.3 ($300 vs $0) is the merged-line interface gap. |
| claude | transcription | 5 | finding | 1,544/1,730; 126 cand-unknown, 38 cand-refuses, 12 cand-shows-skipped, 6 proj-refuses, 4 value | i1040gi p. 46, line 2 STOP; lines 4-5 | Candidate shows line 5 after STOPs; project shows lines 3 and 5 after the line 2 STOP (R2-F1). |
| claude | transcription | 6 (eic.line6) | model error | 983/1,730; 677 cand-unknown, 35 cand-refuses, 23 value, 6 cand-shows-skipped, 6 proj-refuses | i1040gi p. 46, Worksheet A use, line 6 | As line 2. |
| deepseek | transcription | eic.self_employed | model error | 898/1,730; 808 cand-unknown, 24 value | i1040gi p. 42, Step 5 q2 | Treats any se_screen answer as clergy. |
| deepseek | transcription | eic.credit | model error | 1,420/1,730; 137 cand-unknown, 68 proj-refuses, 56 proj-unknown, 44 cand-refuses, 5 value | i1040gi p. 41 Step 4 q1; p. 42 Step 5 q2; p. 47 | Stops every HOH at Step 4 q1, counts a child without SSN as none, refuses or skips Worksheet B. |
| deepseek | transcription | eic.check_27c | model error | 334/1,730; 876 value, 380 proj-refuses, 57 proj-unknown, 48 cand-unknown, 35 cand-refuses | i1040gi p. 40, Step 1 q1 | Checks 27c on Worksheet A line 2 zero after the Step 1 question 1 STOP, which has no 27c instruction. |
| deepseek | transcription | eic.separated_box | model error | 1,122/1,730; 415 proj-refuses, 128 cand-unknown, 59 value, 6 cand-refuses | i1040gi p. 44; p. 41, Step 3 q3 | Status only: unmarried HOH gets the box; household.married was in the interface. |
| deepseek | transcription | eic.clergy | model error | 901/1,730; 786 cand-unknown, 28 value, 15 proj-refuses | i1040gi p. 43, Line 27b | Every se_screen answer read as clergy. |
| deepseek | transcription | 4b | finding | 615/1,730; 764 cand-unknown, 312 cand-refuses, 39 proj-refuses | i1040gi p. 47, Part 2 and line 4b | Candidate refuses Worksheet B; project shows 4b on every return (R2-F2). |
| deepseek | transcription | 1 | model error | 698/1,730; 831 cand-shows-skipped, 99 value, 97 proj-refuses, 5 cand-refuses | i1040gi p. 42 Step 5 q2; p. 46 | Shows line 1 after STOPs; ignores Worksheet B. |
| deepseek | transcription | 2 | model error | 1,356/1,730; 105 proj-unknown, 90 proj-refuses, 64 cand-shows-skipped, 49 cand-unknown, 35 value, 31 cand-refuses | i1040gi p. 46 | As line 1; needs us_half the source does not need. |
| deepseek | transcription | 5 | finding | 1,460/1,730; 184 cand-shows-skipped, 49 cand-unknown, 35 cand-refuses, 2 proj-refuses | i1040gi p. 46, line 2 STOP; lines 4-5 | Candidate's own shown_when omits the STOPs (classm.eic.8); project R2-F1. Triage ignores candidate shown_when. |
| deepseek | transcription | 6 (eic.line6) | model error | 1,600/1,730; 49 cand-unknown, 38 cand-refuses, 23 value, 20 cand-shows-skipped | i1040gi p. 46 | Shows line 6 after STOPs; Worksheet A for Worksheet B filers. |

Findings: R2-F1 (Worksheet A lines 3 and 5 shown after "If line 2 is zero, STOP", also after the Worksheet B line 4b STOP)
and R2-F2 (Step 5 worksheet lines and Worksheet B lines 4b and 6 shown on returns that STOP before Step 5, on filers who do
not use Worksheet B, and line 6 after the Worksheet B line 5 STOP); both gaps left by BUG-0152, no filed amount changes.

## Round 1 (superseded subject)

Triage records: executable-triage-v1 (1,083 fixtures, 500 generated returns, seed 20261026, 134 partial records; 1,717
comparisons). Full ruling text is in `.transcription/proposed/eic.json` and `eic.deepseek.json`; findings in
`.transcription/proposed/eic.findings.md`.

| family | line | class | triage | deciding source | reason |
| --- | --- | --- | --- | --- | --- |
| claude | eic.self_employed | scope | 1,682/1,717 agree; 14 candidate-refuses, 21 candidate-unknown | i1040gi p. 42, Step 5 question 2 | Extra scope.schedule1 branch: refusals the project makes on that screen; unknowns on fixtures omitting an always-asked screen. |
| claude | eic.credit | ambiguity | 1,637/1,717 agree; 54 candidate-refuses, 13 candidate-unknown, 3 project-refuses, 10 project-unknown | i1040gi p. 46, Worksheet A line 2; p. 40, Step 1 question 1 | Below-$1 table lookup (amb.2025.eic_below_table); refusals only on Step 1 STOP returns; project refusals cited; unknowns on unreachable records. |
| claude | eic.check_27c | model error | 1,662/1,717 agree; 4 value, 13 candidate-unknown, 34 candidate-refuses, 4 project-refuses | i1040gi p. 41, Step 4 question 1 | Candidate treats MFS as not married-separate, passes Step 4 and checks 27c at Worksheet B. |
| claude | eic.separated_box | model error | 1,677/1,717 agree; 3 value, 34 candidate-refuses, 3 project-refuses | i1040gi p. 41, Step 3 questions 4 and 6 | Misses the box for MFS filers who did not share a home the last 6 months. |
| claude | 1 | finding | 1,717/1,717 agree | i1040gi p. 43, Step 6 | Equal; both compute Worksheet A on returns that STOP before it (F2). |
| claude | 2 | ambiguity | 1,434/1,717 agree; 268 candidate-unknown, 14 candidate-refuses, 1 project-refuses | i1040gi p. 46, line 2; amb.2025.eic_below_table | Below-$1 lookup; refusals scope; project also computes line 2 on stopped returns (F2, noted). |
| claude | 5 | finding | 1,717/1,717 agree | i1040gi p. 46, lines 4 and 5 | Both put a lookup on a skipped or blank line 5 (F1). |
| claude | 6 (eic.line6) | ambiguity | 1,574/1,717 agree; 143 candidate-unknown | i1040gi p. 46, line 2; amb.2025.eic_below_table | Below-$1 lookup; project line 6 nonzero on stopped returns (F2, noted). |
| deepseek | eic.self_employed | representation | 1,717/1,717 agree | i1040gi p. 42, Step 5 question 2 | Observed equivalence on the sample. |
| deepseek | eic.credit | model error | 892/1,717 agree; 18 value, 720 candidate-unknown, 58 candidate-refuses, 26 project-unknown, 3 project-refuses | i1040gi pp. 40-41, Steps 1-4 STOPs | Omits the filer-SSN, investment-income and Step 3/4 STOPs; needs off-table lookups the source never reaches. |
| deepseek | eic.check_27c | model error | 411/1,717 agree; 323 value, 624 candidate-unknown, 323 project-refuses, 35 candidate-refuses, 1 project-unknown | i1040gi p. 40, Step 1 questions 1-2 | Checks 27c on the Step 1 question 1 STOP, which carries no 27c instruction. |
| deepseek | eic.separated_box | model error | 1,274/1,717 agree; 4 value, 402 project-refuses, 34 candidate-refuses, 3 candidate-unknown | i1040gi p. 41, Step 3 questions 4 and 6 | Misses the separated-spouse box; project refusals are cited screens elsewhere. |
| deepseek | eic.clergy | model error | 894/1,717 agree; 25 value, 783 candidate-unknown, 15 project-refuses | i1040gi p. 43, Line 27b | Uses the general self-employment screen as the clergy test. |
| deepseek | 1 | finding | 1,372/1,717 agree; 265 value, 80 project-refuses | i1040gi p. 42, Step 5 question 2; p. 48, Worksheet B line 6; p. 43, Step 6 | Candidate ignores Worksheet B; project computes line 1 on stopped returns (F2). |
| deepseek | 2 | finding | 1,270/1,717 agree; 32 value, 293 candidate-unknown, 76 project-refuses, 32 project-unknown, 14 candidate-refuses | i1040gi p. 43, Step 6; p. 46, line 2 | Values inherit line 1; project line 2 nonzero or off-table on stopped returns (F2). |
| deepseek | 5 | finding | 1,529/1,717 agree; 92 value, 95 project-unknown, 1 candidate-refuses | i1040gi p. 46, lines 4 and 5 | Candidate zero on the skipped line; project carries a lookup or no value (F1). |
| deepseek | 6 (eic.line6) | finding | 1,527/1,717 agree; 20 value, 170 candidate-unknown | i1040gi p. 43, Step 6; p. 46, line 2 | Values inherit line 1; project line 6 nonzero on stopped returns (F2). |

Findings: F1 (Worksheet A line 5 not zero when skipped or blank) and F2 (Worksheet A evaluated on returns that STOP
before it; depends on reading a STOP as a skip), both under the skipped-line rule; Form 1040 line 27a is unaffected.

## Household pass, round 3 — 2026-11-01 (superseded subject)

Subject after `BUG-0280` (rewording of the `household.married` question, which `eic` reads as an input; no authored eic expression changed). Fresh transcription reviews ran in the hh3 refresh (`.transcription/hh3-{claude,flash}-summary.json`). The previous logs were archived under `.transcription/archive/before-household-definition-review-2026-11-01/` with a checked hash manifest; they are identical to the last committed versions (84fa330). `check_logs.py` reports the current snapshots and subjects current. Models: `claude-opus-5-5` and `deepseek-flash` (render `eic` and `eic.deepseek` were unaffected and remain 0 open). The Claude transcription reply validates and executes (`triage/eic.json`, `executable-triage-v2`: 1,425 fixtures, 500 generated returns seed 20261026, 156 partial records from 40 bases; 2,081 comparisons per line; zero completed-return value differences). The DeepSeek transcription reply fails type validation at `eic.self_employed` and `eic.clergy` (`collection reference requires sum_over`; `triage/eic.deepseek.json`, state `invalid`); lines outside their dependency closure are ruled by reading. Proposed rulings are in `.transcription/proposed/hhpass4/`.

Counts:
- Claude transcription: representation 1, scope 8, model error 7.
- DeepSeek transcription: scope 2, model error 15.
- Render: 0 open sections.
- Findings: none.

### transcription — eic

- **eic.credit**: scope — i1040gi pp. 40–48, Steps 1 to 6 and Worksheets A and B. The candidate delegates to eic.line6 with its declared scope/refusal gates; the project gates on eic.eligible and carries the cited Step 1/2/4 scope screens (scope.schedule1, scope.other_income, scope.other_line16, sa.excluded_income, household.credit_disallowed, eic.died_2025). All 2081 comparisons produce zero completed-return differences; the 150 differences are all on incomplete or already-refused records from refusal-gate and question-order placement. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1931 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 36, "project-unknown": 48}, "refused": {"candidate-refuses": 38, "candidate-unknown": 18, "project-refuses": 2, "project-unknown": 7}}.
- **eic.check_27c**: scope — i1040gi p. 43, Line 27c, and pp. 40–46 STOP instructions. Both sides check the box on the STOPs that instruct checking line 27c; all 2081 comparisons produce zero completed-return differences, and the 105 differences occur only on incomplete or refused records from scope-gate and child-count evaluation order. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1976 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 43}, "refused": {"candidate-refuses": 38, "candidate-unknown": 22, "project-refuses": 1}}.
- **eic.separated_box**: scope — i1040gi p. 41, Step 3, questions 3 and 6, and p. 44 (amb.2025.separated_spouses_box). Both sides require a married filer filing separately or as head of household with an EIC qualifying child who passes the separated-spouse residence/separation condition after Steps 1 and 2; all 2081 comparisons produce zero completed-return differences, and the 47 differences are on incomplete or refused records from scope gates. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 2034 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 3}, "refused": {"candidate-refuses": 38, "candidate-unknown": 2, "project-refuses": 3}}.
- **eic.clergy**: representation — i1040gi p. 42, Step 5, question 1, and p. 43, Line 27b. The candidate's constant false with a scope.schedule1 refusal and the project's scope.schedule1 test with the same refusal agree on all 2081 comparisons. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 2081 agreements; differences by return state {}.
- **(Step 5, 1)**: model error — i1040gi p. 42, Step 5, question 1: "No. Complete the following worksheet"; T-067. The candidate has shown_when: null and shows the Step 5 worksheet line on every return, including 193 completed returns that STOP before reaching Step 5; the project hides the line with shown_when: eic.reached_step5. A nonzero amount shown on a worksheet line the filer never reaches is a model error under the skipped-line rule. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 518 agreements; differences by return state {"completed": {"candidate-shows-skipped": 193}, "incomplete": {"candidate-shows-skipped": 524, "project-unknown": 88}, "refused": {"candidate-shows-skipped": 339, "project-refuses": 405, "project-unknown": 14}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **(Step 5, 2)**: scope — i1040gi p. 42, Step 5, line 2 (Medicaid waiver payments). Both sides evaluate to zero on supported returns; the candidate omits shown_when: eic.reached_step5 (which does not trigger candidate-shows-skipped on a zero constant under executable-triage-v2), so all 502 differences are project-refuses/project-unknown on incomplete or refused records where eic.reached_step5 evaluates upstream scope screens. Zero completed-return differences. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1579 agreements; differences by return state {"incomplete": {"project-unknown": 88}, "refused": {"project-refuses": 398, "project-unknown": 16}}.
- **(Step 5, 3)**: model error — i1040gi p. 42, Step 5, line 3; T-067. As on (Step 5, 1), the candidate omits shown_when and shows a nonzero Step 5 subtotal on 193 completed returns that never reach Step 5; the project hides it with eic.reached_step5. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 540 agreements; differences by return state {"completed": {"candidate-shows-skipped": 193}, "incomplete": {"candidate-shows-skipped": 524, "project-unknown": 88}, "refused": {"candidate-shows-skipped": 339, "project-refuses": 383, "project-unknown": 14}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **(Step 5, 4)**: scope — i1040gi p. 42, Step 5, line 4 (nontaxable combat pay election). Both sides evaluate to zero on supported returns and refuse combat pay via s8812.combat_pay; all 532 differences are on incomplete or refused records where the project's shown_when: eic.reached_step5 evaluates upstream scope gates. Zero completed-return differences. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1549 agreements; differences by return state {"incomplete": {"project-unknown": 88}, "refused": {"candidate-refuses": 5, "project-refuses": 425, "project-unknown": 14}}.
- **(Step 5, 5)**: model error — i1040gi p. 42, Step 5, line 5; T-067. As on (Step 5, 1) and (Step 5, 3), the candidate omits shown_when and shows a nonzero Step 5 earned-income total on 193 completed returns that STOP before reaching Step 5; the project hides it with eic.reached_step5. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 547 agreements; differences by return state {"completed": {"candidate-shows-skipped": 193}, "incomplete": {"candidate-shows-skipped": 524, "project-unknown": 88}, "refused": {"candidate-refuses": 5, "candidate-shows-skipped": 335, "project-refuses": 375, "project-unknown": 14}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **4b**: model error — i1040gi p. 47, Worksheet B: "Use this worksheet if you answered 'Yes' to Step 5, question 2"; i1040gi p. 42, Step 5, question 2. The candidate omits shown_when and shows Worksheet B line 4b on every return, including 319 completed returns that never use Worksheet B or STOP before Step 5; the project hides line 4b with eic.show_wsb4b. Where both show the line, zero value differences occur. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 347 agreements; differences by return state {"completed": {"candidate-shows-skipped": 319}, "incomplete": {"candidate-shows-skipped": 661, "candidate-unknown": 16, "project-unknown": 20}, "refused": {"candidate-refuses": 7, "candidate-shows-skipped": 389, "candidate-unknown": 5, "project-refuses": 309, "project-unknown": 8}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **6 (eic.wsb_6)**: model error — i1040gi p. 48, Worksheet B, line 6, and p. 47, Part 4, line 5 STOP. The candidate omits shown_when and shows Worksheet B line 6 on 315 completed returns that do not use Worksheet B or STOP before reaching line 6; the project hides it with eic.show_wsb6. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 365 agreements; differences by return state {"completed": {"candidate-shows-skipped": 315}, "incomplete": {"candidate-shows-skipped": 663, "candidate-unknown": 16, "project-unknown": 18}, "refused": {"candidate-refuses": 5, "candidate-shows-skipped": 377, "candidate-unknown": 5, "project-refuses": 309, "project-unknown": 8}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **1**: model error — i1040gi p. 46, Worksheet A, line 1, and p. 48, Worksheet B, line 6. The candidate omits shown_when and shows line 1 on 253 completed returns that STOP before reaching the EIC worksheet; the project hides line 1 unless eic.eligible is true. Where both show the line, zero value differences occur. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 549 agreements; differences by return state {"completed": {"candidate-shows-skipped": 253}, "incomplete": {"candidate-shows-skipped": 533, "project-unknown": 80}, "refused": {"candidate-refuses": 5, "candidate-shows-skipped": 338, "project-refuses": 309, "project-unknown": 14}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **2**: scope — i1040gi p. 46, Worksheet A, line 2 (and amb.2025.eic_below_table). The candidate zeroes line 2 when earlier STOPs fail and otherwise looks up line 1 in the EIC Table by qualifying-child count; all 2081 comparisons produce zero completed-return differences, and the 152 differences are on incomplete or refused records from scope-gate and question-order placement. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1929 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 36, "project-unknown": 48}, "refused": {"candidate-refuses": 38, "candidate-unknown": 19, "project-refuses": 3, "project-unknown": 7}}.
- **3**: model error — i1040gi p. 46, Worksheet A, lines 2 and 3 ("If line 2 is zero, STOP"). The candidate omits shown_when and shows line 3 (Form 1040 line 11b) on 314 completed returns that STOP before Worksheet A or at line 2; the project hides line 3 with eic.show3. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 668 agreements; differences by return state {"completed": {"candidate-shows-skipped": 314}, "incomplete": {"candidate-shows-skipped": 575, "candidate-unknown": 5, "project-unknown": 32}, "refused": {"candidate-shows-skipped": 450, "candidate-unknown": 1, "project-refuses": 30, "project-unknown": 6}}. Sample witnesses: {"id": "classm.f8889.1.deepseek", "kind": "fixture"}, {"id": "classm.f4952.1.deepseek", "kind": "fixture"}.
- **5**: scope — i1040gi p. 46, Worksheet A, lines 4 and 5. The candidate returns zero when line 5 is skipped and looks up line 3 in the EIC Table when line 5 is used, agreeing with the project's eic.show5-gated line 5 on all completed returns; the 50 differences are on incomplete or refused records from scope gates. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 2031 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 5}, "refused": {"candidate-refuses": 38, "candidate-unknown": 5, "project-refuses": 1}}.
- **6 (eic.line6)**: scope — i1040gi p. 46, Worksheet A, line 6 (and p. 48, Worksheet B, line 11). Both sides select line 2 when line 4 is Yes or line 3 is below the threshold and the smaller of lines 2 and 5 otherwise; all 2081 comparisons produce zero completed-return differences, and the 150 differences are on incomplete or refused records from scope-gate and question-order placement. Evidence: triage/eic.json, executable-triage-v2, 2081 comparisons, 1931 agreements; differences by return state {"incomplete": {"candidate-refuses": 1, "candidate-unknown": 36, "project-unknown": 48}, "refused": {"candidate-refuses": 38, "candidate-unknown": 19, "project-refuses": 1, "project-unknown": 7}}.

### transcription — eic.deepseek

- **eic.self_employed**: model error — Validation failure: the candidate expression references collection field person.se_screen directly on a return-level line without sum_over (`triage/eic.deepseek.json`, state invalid: "eic.eic.self_employed: collection reference requires sum_over" and "comparison operands have incompatible types"). By reading, it also treats any person.se_screen answer as self-employment rather than refusing unsupported Schedule SE cases. No sampled equivalence is claimed.
- **eic.credit**: model error — i1040gi pp. 40–48, Steps 1 to 6 and Worksheets A and B. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail type validation (`triage/eic.deepseek.json`, state invalid), and eic.credit also declares eic.self_employed and eic.clergy in its refuses list. By reading, it omits the Step 1 question 1 AGI limit, Step 1 question 2 filer EIC SSN test, Step 2 investment income test, and Worksheet B, computing the Worksheet A credit without those STOPs. No sampled equivalence is claimed.
- **eic.check_27c**: model error — i1040gi p. 43, Line 27c, and p. 40, Step 1. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail type validation (`triage/eic.deepseek.json`, state invalid), and eic.check_27c lists them in refuses. By reading, its condition is misfired (testing whether a filer passes childless age/home tests and has line 2 <= 0), missing the Step 1 question 2, Step 3 question 6, and Step 4 question 3/5 STOP boxes. No sampled equivalence is claimed.
- **eic.separated_box**: model error — i1040gi p. 41, Step 3, questions 3 and 6, and p. 44 (amb.2025.separated_spouses_box). Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail type validation (`triage/eic.deepseek.json`, state invalid); this line is outside their closure and is ruled by reading. By reading, it tests f1040.status == "mfs" or "hoh" without household.married == true and without requiring Steps 1 and 2 to pass, so an unmarried HOH filer or an above-limit filer can check the box. No sampled equivalence is claimed.
- **eic.clergy**: model error — Validation failure: the candidate expression is {"ref": "person.se_screen"} on a return-level line without sum_over (`triage/eic.deepseek.json`, state invalid: "eic.eic.clergy: collection reference requires sum_over"). The project tests scope.schedule1. This adjudicates the invalid declaration; no sampled equivalence is claimed.
- **(Step 5, 1)**: model error — i1040gi p. 42, Step 5, line 1; T-067. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and this line lists eic.clergy in refuses. By reading, it also omits shown_when: eic.reached_step5 and shows line 1z on returns that STOP before Step 5. No sampled equivalence is claimed.
- **(Step 5, 2)**: scope — i1040gi p. 42, Step 5, line 2. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid); this line does not depend on them. By reading, both expressions evaluate to constant zero (with scope.other_income refusing Medicaid waiver cases), and omitting shown_when on a zero constant does not display a nonzero skipped value. No sampled equivalence is claimed.
- **(Step 5, 3)**: model error — i1040gi p. 42, Step 5, line 3; T-067. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and this line lists eic.clergy in refuses. By reading, it also omits shown_when: eic.reached_step5 and shows the Step 5 subtotal on returns that STOP before Step 5. No sampled equivalence is claimed.
- **(Step 5, 4)**: scope — i1040gi p. 42, Step 5, line 4. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid); this line does not depend on them. By reading, both expressions evaluate to constant zero and refuse nontaxable combat pay via s8812.combat_pay. No sampled equivalence is claimed.
- **(Step 5, 5)**: model error — i1040gi p. 42, Step 5, line 5; T-067. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and this line lists eic.clergy in refuses. By reading, it also omits shown_when: eic.reached_step5 and shows Step 5 earned income on returns that STOP before Step 5. No sampled equivalence is claimed.
- **4b**: model error — i1040gi p. 47, Worksheet B, line 4b. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and line 4b lists both in refuses. By reading, it copies (Step 5, 5) without person.eic_se (refusing every self-employed filer even though person.eic_se is in the supplied interface) and omits shown_when: eic.show_wsb4b. No sampled equivalence is claimed.
- **6 (eic.wsb_6)**: model error — i1040gi p. 48, Worksheet B, line 6. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and eic.wsb_6 lists both in refuses. By reading, it inherits line 4b's omission of person.eic_se and omits shown_when: eic.show_wsb6. No sampled equivalence is claimed.
- **1**: model error — i1040gi p. 46, Worksheet A, line 1, and p. 48, Worksheet B, line 6. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and line 1 lists eic.clergy in refuses. By reading, it copies (Step 5, 5) unconditionally, omitting Worksheet B line 6 for self-employed filers and omitting shown_when: eic.eligible. No sampled equivalence is claimed.
- **2**: model error — i1040gi p. 46, Worksheet A, line 2. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and line 2 lists eic.clergy in refuses. By reading, it looks up line 1 in the EIC Table on every return without shown_when: eic.eligible and without the below-$1 table guard (amb.2025.eic_below_table), and inherits line 1's omission of Worksheet B. No sampled equivalence is claimed.
- **3**: model error — i1040gi p. 46, Worksheet A, line 3. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid); this line is outside their closure and is ruled by reading. By reading, it omits shown_when: eic.show3 and shows Form 1040 line 11b on returns that STOP before Worksheet A or at line 2. No sampled equivalence is claimed.
- **5**: model error — i1040gi p. 46, Worksheet A, lines 4 and 5. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid); this line is outside their closure and is ruled by reading. By reading, it omits shown_when: eic.show5 and looks up line 3 in the EIC Table whenever line 3 >= threshold, even after earlier STOPs. No sampled equivalence is claimed.
- **6 (eic.line6)**: model error — i1040gi p. 46, Worksheet A, line 6. Executable triage was unavailable for this entire reply because eic.self_employed and eic.clergy fail validation (`triage/eic.deepseek.json`, state invalid), and eic.line6 lists eic.clergy in refuses. By reading, it omits shown_when: eic.eligible and computes line 6 after earlier STOPs from a line 1 that ignores Worksheet B. No sampled equivalence is claimed.

## Landing round (2026-11-14)

Lane land3-adj3 (claude-opus-5-5, judgment), interview redraft landing (uncommitted over main 83c7d1c0). Open lines of the line-scoped Claude pass 3f7b5a85aafa, ruled on `reviews/raw/transcription/triage/2025/eic.json` (executable-triage-v2; 1,986 fixtures, 500 generated returns seed 20261026, 120 partial records; 2,606 comparisons per line), `--explain` witnesses, the reply (`.transcription/eic.lines-*.response.txt`) and the sources. Rulings `/tmp/land3-adj3/eic.json`, applied with `rule.py`; full text in the log and sidecar. The reply now declares shown_when on most worksheet lines, but none of them tests Steps 1 to 4 (its own eic.h_r5), and Step 5 lines 1, 3 and 5 have none; the triage applies only the project's shown_when, so the reply's was read and the shows-skipped counts on returns its own condition hides (no Schedule C for Worksheet B, a Schedule C for Worksheet A) are artifacts. eic.credit, the Form 1040 line 27a amount, agrees on every completed return.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.eligible | model error | 2,292/2,606 agree; completed: 92 value | i1040gi pp. 40-42, Steps 1-5; pp. 46-48 | Read as "can take the credit" (adds worksheet STOPs); false on filers with no credit. Credit agrees. |
| claude | transcription | eic.credit | scope | 2,424/2,606 agree; completed: none | i1040gi pp. 40-48 | No completed difference; refusal placement (Form 8862, combat pay) on refused/incomplete records. |
| claude | transcription | eic.check_27c | scope | 2,442/2,606 agree; completed: none | i1040gi p. 43, Line 27c | No completed difference. |
| claude | transcription | eic.separated_box | scope | 2,567/2,606 agree; completed: none | i1040gi p. 41, Step 3; amb.2025.separated_spouses_box | No completed difference. |
| claude | transcription | (Step 5, 1) | model error | 677/2,606 agree; completed: 645 candidate-shows-skipped | i1040gi pp. 40-42 | No shown_when: shown on returns that STOP in Steps 1-4. |
| claude | transcription | (Step 5, 2) | scope | 1,918/2,606 agree; completed: none | i1040gi p. 42, line 2 | $0 both; nothing completed. |
| claude | transcription | (Step 5, 3) | model error | 687/2,606 agree; completed: 645 candidate-shows-skipped | i1040gi pp. 40-42 | As (Step 5, 1). |
| claude | transcription | (Step 5, 4) | model error | 1,780/2,606 agree; completed: 2 candidate-refuses | i1040gi p. 42, line 4 | Refuses combat pay on two completed returns that never reach Step 5. |
| claude | transcription | (Step 5, 5) | model error | 691/2,606 agree; completed: 643 candidate-shows-skipped, 2 candidate-refuses | i1040gi pp. 40-42 | As (Step 5, 1), plus the combat pay refusal. |
| claude | transcription | 4b | model error | 402/2,606 agree; completed: 882 candidate-shows-skipped, 2 candidate-refuses | i1040gi p. 47, Worksheet B | Shown for any Schedule C filer, with no Steps 1-4 test (stage14.asset fixtures, Step 1 STOP). |
| claude | transcription | 6 (eic.wsb_6) | model error | 419/2,606 agree; completed: 879 candidate-shows-skipped, 2 candidate-refuses | i1040gi p. 48, Worksheet B line 6 | As 4b. |
| claude | transcription | 1 | model error | 640/2,606 agree; completed: 647 candidate-shows-skipped, 29 value, 2 candidate-refuses | i1040gi p. 46, Worksheet A | Shown with no Steps 1-4 test (stage9.eic.no_child Step 4 STOPs); Schedule C differences are layout. |
| claude | transcription | 2 | model error | 1,672/2,606 agree; completed: 28 candidate-shows-skipped, 25 value, 2 candidate-refuses | i1040gi p. 46, line 2 | As 1 ($308 on Step 4 STOP returns). |
| claude | transcription | 3 | model error | 919/2,606 agree; completed: 857 candidate-shows-skipped | i1040gi p. 46, line 3 | As 1, through line 2 above zero. |
| claude | transcription | 4 | model error | 1,683/2,606 agree; completed: 392 candidate-shows-skipped, 15 value, 2 candidate-refuses | i1040gi p. 46, line 4 | As 3. |
| claude | transcription | 5 | model error | 2,184/2,606 agree; completed: 160 candidate-shows-skipped | i1040gi p. 46, lines 4-5 | As 3, by reading. |
| claude | transcription | 6 (eic.line6) | model error | 2,322/2,606 agree; completed: 25 value, 17 candidate-shows-skipped, 2 candidate-refuses | i1040gi p. 46, line 6 | As 3; eic.credit agrees. |

Counts: model error 13, scope 4.

Findings: none.

## Goal-1 round (2026-11-15)

Lane b1-adj-d (claude-opus-5-5, judgment, tax year 2025, jurisdiction us), in the B1 integration worktree (nx-b1, uncommitted). Open lines of the Claude transcription log (pass 72610e26e3ba), ruled on `reviews/raw/transcription/triage/2025/eic.json` (executable-triage-v2; 2,028 fixtures, 500 generated, 121 partial; 2,649 comparisons per line) and `--explain` witnesses, the reply, the archived sources and `forms/2025/eic.yaml`. Rulings `/tmp/b1-adj-d/eic.json`, applied with rule.py; full text in the log and sidecar.

The reply's eic.eligible refuses on household.eic_disallowed_claim, which reads household.eic_claimed and so eic.eligible: a cycle that leaves eligible and credit unknown on Schedule C returns. Its worksheet shown_when conditions split Worksheet A from B by Schedule C but test no Step 1-4 STOP, as in the landing round.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.eligible | model error | 1,117/2,649 agree; completed: 825 candidate-unknown (cycle), 12 value | i1040gi pp. 40-42 | Cycle through household.eic_disallowed_claim; also adds the worksheet STOP. |
| claude | transcription | eic.credit | model error | 1,188/2,649 agree; completed: 825 candidate-unknown (cycle) | i1040gi pp. 40-48 | Inherits the cycle; no value differs where it evaluates. |
| claude | transcription | eic.check_27c | representation | 2,378/2,649 agree; completed: 30 candidate-unknown; no value | i1040gi p. 43, Line 27c | Refusal on scope.nonresident read without its gate. |
| claude | transcription | (Step 5, 1) | model error | 705/2,649 agree; completed: 657 candidate-shows-skipped | i1040gi pp. 40-42 | No shown_when. |
| claude | transcription | (Step 5, 2) | scope | 1,863/2,649 agree; completed: none | i1040gi p. 42, line 2 | $0 both. |
| claude | transcription | (Step 5, 3) | model error | 715/2,649 agree; completed: 657 candidate-shows-skipped | i1040gi pp. 40-42 | As (Step 5, 1). |
| claude | transcription | (Step 5, 4) | model error | 1,823/2,649 agree; completed: 17 candidate-unknown, 2 candidate-refuses | i1040gi p. 42, line 4 | Combat pay read or refused before Step 5. |
| claude | transcription | (Step 5, 5) | model error | 783/2,649 agree; completed: 641 candidate-shows-skipped, 17 unknown, 2 refuses | i1040gi pp. 40-42 | As (Step 5, 1) and (Step 5, 4). |
| claude | transcription | 4b | model error | 1,945/2,649 agree; completed: 132 candidate-shows-skipped, 1 unknown | i1040gi p. 47, Worksheet B | Shown for any Schedule C filer, no Steps 1-4 test. |
| claude | transcription | 6 (eic.wsb_6) | model error | 1,953/2,649 agree; completed: 130 candidate-shows-skipped, 1 unknown | i1040gi p. 48, Worksheet B line 6 | As 4b. |
| claude | transcription | 1 | model error | 822/2,649 agree; completed: 626 shows-skipped, 15 hides-shown, 16 unknown, 2 refuses | i1040gi p. 46, Worksheet A | No Steps 1-4 test; hides-shown is layout. |
| claude | transcription | 2 | model error | 1,796/2,649 agree; completed: 20 shows-skipped, 15 hides-shown, 17 unknown, 2 refuses | i1040gi p. 46, line 2 | Table credit shown on Step 4 STOP returns ($308, $1,369). |
| claude | transcription | 3 | model error | 1,059/2,649 agree; completed: 707 shows-skipped, 13 hides-shown | i1040gi p. 46, lines 2-3 | As 1. |
| claude | transcription | 4 | model error | 1,558/2,649 agree; completed: 402 shows-skipped, 12 hides-shown, 16 unknown, 2 refuses | i1040gi p. 46, line 4 | As 3. |
| claude | transcription | 5 | model error | 2,250/2,649 agree; completed: 9 shows-skipped, 15 unknown, 2 refuses | i1040gi p. 46, lines 4-5 | Shown on a Step 1 STOP return ($3,261). |
| claude | transcription | 6 (eic.line6) | model error | 2,220/2,649 agree; completed: 15 shows-skipped, 15 hides-shown, 17 unknown, 2 refuses | i1040gi p. 46, line 6 | As 2. |

Counts: model error 14, representation 1, scope 1. Findings: none.


## Goal-1 coverage-expansion round (2026-11-15)

Lane xadj-a (claude-opus-5-5, judgment; tax year 2025, us), coverage-expansion merge worktree xint (uncommitted). Open lines of the Claude transcription log (line-scoped pass of 2026-11-15), ruled on `reviews/raw/transcription/triage/2025/eic.json` (3,000 comparisons per line), its completed-return witnesses, the reply, the archived sources and `forms/2025/eic.yaml`. Rulings `/tmp/xadj/a/eic.transcription.json`, applied with `rule.py --kind transcription`; full text in the log and sidecar. New this round: on a separate return the reply answers Step 3 question 4 from the eic.same_home input, not from household.mfs_living as the project does, and so allows the credit on two MFS returns whose spouse lived with the filer in the last 6 months (stage9.mut.eic_mfs_child_same_home, $3,261; stage15.refuse.f2441.mfs_benefits, $65); the project's $0 follows Step 3 questions 4 and 5.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | eic.eligible | model error | triage 2,550/3,000 agree; 221 value, 110 project-unknown, 102 candidate-unknown, 15 candidate-refuses, 2 project-refuses; on completed returns: 172 value, 53 candidate-unknown | i1040gi pp. 40-42 | Read as 'can take the credit' (adds the worksheet zero STOP): false on filers whose credit is zero; the credit agrees on those returns. As the Landing round. Its helper eic.h_age_count also cites person.born_after_1960, which does not exist (triage error). i1040gi pp. 40-42. |
| claude | transcription | eic.credit | model error | triage 2,760/3,000 agree; 100 candidate-unknown, 95 project-unknown, 29 project-refuses, 12 candidate-refuses, 4 value; on completed returns: 53 candidate-unknown, 2 value | amb.2025.mfs_lived_apart; i1040gi p. 41 | On a separate return the reply answers Step 3 question 4 from the eic.same_home input, which the interview no longer asks of a married filer filing separately; the project reads it from household.mfs_living (eic.same_principal_home, amb.2025.mfs_lived_apart). On stage9.mut.eic_mfs_child_same_home and stage15.refuse.f2441.mfs_benefits (MFS, spouse lived with the filer in the last 6 months, not legally separated) the r |
| claude | transcription | eic.separated_box | model error | triage 2,948/3,000 agree; 27 candidate-unknown, 11 candidate-refuses, 8 project-refuses, 4 value, 2 project-unknown; on completed returns: 2 value, 1 candidate-unknown | amb.2025.mfs_lived_apart; i1040gi p. 41 | On a separate return the reply answers Step 3 question 4 from the eic.same_home input, which the interview no longer asks of a married filer filing separately; the project reads it from household.mfs_living (eic.same_principal_home, amb.2025.mfs_lived_apart). On stage9.mut.eic_mfs_child_same_home and stage15.refuse.f2441.mfs_benefits (MFS, spouse lived with the filer in the last 6 months, not legally separated) the r |
| claude | transcription | eic.check_27c | representation | triage 2,762/3,000 agree; 118 candidate-unknown, 98 project-unknown, 11 candidate-refuses, 11 project-refuses; on completed returns: 50 candidate-unknown | i1040gi p. 43 | No value differs on a completed return; the differences are refusal placement and ungated reads. i1040gi p. 43, Line 27c. As the Goal-1 round. |
| claude | transcription | (Step 5, 2) | scope | triage 2,233/3,000 agree; 581 project-refuses, 186 project-unknown; on completed returns: none | i1040gi p. 42 | Nothing completed differs; the differences are the project's refusals and unknowns on records the reply evaluates. i1040gi p. 42, line 2. As the earlier rounds. |
| claude | transcription | (Step 5, 1) | model error | triage 864/3,000 agree; 1461 candidate-shows-skipped, 549 project-refuses, 126 project-unknown; on completed returns: 893 candidate-shows-skipped | i1040gi pp. 40-42 | No shown_when: shown on returns that STOP in Steps 1-4. The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). |
| claude | transcription | (Step 5, 3) | model error | triage 864/3,000 agree; 1461 candidate-shows-skipped, 549 project-refuses, 126 project-unknown; on completed returns: 893 candidate-shows-skipped | i1040gi pp. 40-42 | No shown_when: shown on returns that STOP in Steps 1-4. The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). |
| claude | transcription | (Step 5, 4) | model error | triage 2,064/3,000 agree; 568 project-refuses, 196 candidate-unknown, 166 project-unknown, 6 candidate-refuses; on completed returns: 115 candidate-unknown, 2 candidate-refuses | i1040gi p. 42 | Combat pay read or refused on returns that never reach Step 5. i1040gi p. 42, line 4. As the Goal-1 round. |
| claude | transcription | (Step 5, 5) | model error | triage 872/3,000 agree; 1279 candidate-shows-skipped, 536 project-refuses, 196 candidate-unknown, 111 project-unknown, 6 candidate-refuses; on completed returns: 784 candidate-shows-skipped, 115 candidate-unknown, 2 candidate-refuses | i1040gi pp. 40-42 | As (Step 5, 1) and (Step 5, 4). The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). |
| claude | transcription | 4b | model error | triage 2,951/3,000 agree; 15 candidate-unknown, 14 candidate-refuses, 10 project-refuses, 10 project-unknown; on completed returns: 5 candidate-unknown | i1040gi pp. 47-48 | The completed-return unknowns are the reply's ungated reads; it shows Worksheet B for a Schedule C filer with no Steps 1-4 test. i1040gi pp. 47-48. As the Goal-1 round. |
| claude | transcription | 6 (eic.wsb_6) | model error | triage 2,951/3,000 agree; 18 project-unknown, 14 candidate-refuses, 10 project-refuses, 7 candidate-unknown; on completed returns: 1 candidate-unknown | i1040gi pp. 47-48 | The completed-return unknowns are the reply's ungated reads; it shows Worksheet B for a Schedule C filer with no Steps 1-4 test. i1040gi pp. 47-48. As the Goal-1 round. |
| claude | transcription | 1 | model error | triage 2,723/3,000 agree; 132 project-unknown, 96 candidate-unknown, 21 candidate-hides-shown, 14 candidate-refuses, 10 project-refuses, 4 candidate-shows-skipped; on completed returns: 44 candidate-unknown, 16 candidate-hides-shown, 2 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |
| claude | transcription | 2 | model error | triage 2,723/3,000 agree; 132 project-unknown, 96 candidate-unknown, 21 candidate-hides-shown, 14 candidate-refuses, 10 project-refuses, 4 candidate-shows-skipped; on completed returns: 44 candidate-unknown, 16 candidate-hides-shown, 2 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |
| claude | transcription | 3 | model error | triage 2,793/3,000 agree; 108 project-unknown, 54 candidate-unknown, 17 candidate-hides-shown, 14 candidate-refuses, 10 project-refuses, 4 candidate-shows-skipped; on completed returns: 20 candidate-unknown, 13 candidate-hides-shown, 2 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |
| claude | transcription | 4 | model error | triage 2,800/3,000 agree; 108 project-unknown, 54 candidate-unknown, 14 candidate-refuses, 13 candidate-hides-shown, 10 project-refuses, 1 candidate-shows-skipped; on completed returns: 20 candidate-unknown, 12 candidate-hides-shown, 1 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |
| claude | transcription | 5 | model error | triage 2,858/3,000 agree; 96 project-unknown, 23 candidate-unknown, 11 candidate-refuses, 10 project-refuses, 2 candidate-shows-skipped; on completed returns: 7 candidate-unknown, 1 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |
| claude | transcription | 6 (eic.line6) | model error | triage 2,757/3,000 agree; 140 project-unknown, 54 candidate-unknown, 21 candidate-hides-shown, 14 candidate-refuses, 10 project-refuses, 4 candidate-shows-skipped; on completed returns: 20 candidate-unknown, 16 candidate-hides-shown, 2 candidate-shows-skipped | i1040gi pp. 40-42 | The reply's worksheet shown_when tests no Step 1-4 STOP, as the Landing and Goal-1 rounds ruled (i1040gi pp. 40-42, 46-48). The two candidate-shows-skipped returns are the MFS cases above (the reply's question 4, see eic.credit); hides-shown differences are the Worksheet A/B layout. |

Counts: claude transcription model error 15, representation 1, scope 1.

Findings: none. Left open: none.

Render (same round): line-scoped Claude render pass, 2 match, 0 mismatch; nothing to rule. Class M (same round): whole-form Claude pass, 80 agree, 0 disagree; nothing to rule.
