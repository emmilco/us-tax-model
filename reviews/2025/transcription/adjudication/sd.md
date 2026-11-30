# Adjudication — sd

Method: `README.md` in this directory.

Backlog round (fresh replies of 2026-11-03, after the income and tooling packages): triage `../triage/sd.json` and
`../triage/sd.deepseek.json` (executable-triage-v2, both evaluated; 1,495 fixtures, 500 generated returns, seed 20261026,
120 partial records; 2,115 comparisons; DeepSeek invalid_lines `sd.line18`, `sd.line20`). Witnesses were listed with
the cap lifted (scratch `/tmp/adj-bklg-income/full/`, same counts). The subject changed only by the `sd.filed` citation
(doc i1040gi) and, through Form 8949, the new `sales.wash_bad` gate; the prompt now carries the T-140 note that lines 6
and 14 hold the carryover negative. Pages given are unchanged (still not i1040sd p. 2). Full ruling text:
`.transcription/proposed/bklg/transcription.sd[.deepseek].json`. Render sd had no open sections.

## Backlog round

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | 6, 14 | scope | 2,057/2,115 agree; 18 project-refuses (`sd.other_forms`), 40 project-unknown; no value | f1040sd p. 1, lines 6, 14 "( )" | With the T-140 note the candidate holds the carryover negative, the same as the project. The 26 and 22 Stage 20 sign-flip differences are gone. |
| claude | transcription | 20 | scope | 2,070/2,115; 44 project-refuses, 1 project-unknown; no value | f1040sd p. 2, line 20 | The same predicate over its own lines 18 and 19, which now agree. The 4 Stage 20 value differences (positive line 14 into g28.line5) are gone. |
| claude | transcription | sd.filed | model error | 2,027/2,115; 4 value (classm.f8863.3 and .deepseek, refused; stage20.line21_at_both_bounds, stage20.mut.line21_below_limit, incomplete), 43 project-refuses, 41 project-unknown | i1040gi p. 31, Exception 1; i1040sd p. 10, "Otherwise, you don’t have any carryovers" | Files whenever the gate is Yes, even with lines 6 and 14 at $0. None of the 4 is on a completed return. |
| claude | transcription | sd.investment_election | scope | 2,039/2,115; 65 candidate-refuses (all on refused returns), 9 project-refuses, 2 project-unknown | i1040sd p. 15, line 3 | Both give line 4g. |
| claude | transcription | sd.to1040 | scope | 2,043/2,115; 71 project-refuses, 1 project-unknown | f1040sd p. 2, line 16 | The extra zero branch is equal. |
| claude | transcription | sd.net_gain | representation | 2,043/2,115; only cited gates, 1 withheld div.box2c | i1040gi p. 38, line 3 | min(max(15, 0), max(16, 0)) = max(min(15, 16), 0). |
| claude | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 2,025 or 2,026 (1a(g), 8a(g): 1,960) of 2,115; 49–71 project-refuses, 40–84 project-unknown; no value | f1040sd p. 1, lines 1a–10 | Digital boxes G–L are refused by `sales.one` (T-003). No refusal is `sales.wash_bad`. |
| deepseek | transcription | sd.net_gain | model error | 690/2,115; 89 value (candidate always larger; 32 on completed returns, e.g. classm.f1040.2 $1,237.00 against $50,930.00, classm.s8812.3.deepseek $71,995.00 against $156,839.00), 1,240 candidate-unknown | i1040gi p. 38, line 3, "the smaller of line 15 or line 16" | Takes line 16 alone and ignores line 15. |
| deepseek | transcription | sd.line19 | model error | 808/2,115; 9 value, all line 17 No (completed: generated 162 $6,330.85, 188 $9,215.81), 1,240 candidate-unknown | f1040sd p. 2, line 17, "No. Skip lines 18 through 21" | No line 17 guard. |
| deepseek | transcription | sd.line18, 20 | model error | not executed: `sd.sd.__type_gate_6` (`sales.special` in `refuses`) | host type check | Rules the declaration. Line 18's constant 0 misses the box 2d rule on i1040sd p. 2, which was not given. |
| deepseek | transcription | sd.filed | model error | 148/2,115; 1,870 candidate-unknown, "cycle at sd.filed" (332 completed) | i1040gi p. 31, Exception 1 | Copies qdcg.schedule_d_filed, which copies sd.filed, so the line is circular. |
| deepseek | transcription | sd.to1040, 21 | model error | 779/2,115; 1,240 candidate-unknown (134 completed), no value | f1040sd p. 2, lines 16, 21; i1040sd p. 10 | The expressions are algebraically the project's. The candidate's lines 6 and 14 declare `refuses: [clcw.spouse_screen]`, which needs the screen on every gate-No return (all 1,240 witnesses). |
| deepseek | transcription | sd.investment_election | scope | 2,037/2,115; 74 project-refuses (43 `f4952.bad_election`; 1 `sales[s3].wash_bad`, generated 310), 4 project-unknown | i1040sd p. 15, line 3 | Copies the raw line 4g; the project's election carries the cited gates. |
| deepseek | transcription | 4, 5, 11, 12 | representation | 2,115/2,115 agree | f1040sd p. 1 | 0 − 0 against 0. |
| deepseek | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 2,000 or 2,001 of 2,115; 70–71 project-refuses, 44 project-unknown; no value | f1040sd p. 1, lines 1a–10 | Digital boxes G–L are refused by `sales.one` (T-003). |

T-140 check: with the sign note in the prompt, Claude's lines 6 and 14 hold the carryover negative and no sd line has
a sign-convention value difference: lines 7 and 15 agree, and line 20's value differences are gone. DeepSeek's lines 6
and 14 also agree by expression, but their `refuses: [clcw.spouse_screen]` declarations make every downstream DeepSeek
line unknown on gate-No returns.

Package check: the only sd.yaml change is the `sd.filed` citation; no sd value changed. The new `sales.wash_bad` gate
appears once among the sd differences: a project refusal on generated 310, an invalid generated entry that the
generator keeps raw on purpose. No error was introduced.

Findings: none.

Stage 20 (fresh replies of 2026-10-27 after the capital loss carryover): triage `../triage/sd.json` and
`../triage/sd.deepseek.json` (executable-triage-v2, both evaluated; 1,159 fixtures, 500 generated returns, seed 20261026,
120 partial records; 1,779 comparisons). The reviewers had f1040sd pp. 1–2, i1040sd pp. 10, 11, 12, 15 and i1040gi
pp. 31, 38 (not i1040sd p. 2). Full ruling text: `.transcription/proposed/stage20/transcription.sd[.deepseek].json`
and `render.sd.deepseek.json`. Render sd (Claude) had no open sections.

## Stage 20 (superseded subject)

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | 6, 14 | representation | 1,695 and 1,699 of 1,779 agree; 26 and 22 value (all sign flips: classm.sd.2 −$16,565/$16,565, −$17,835/$17,835), 20 project-refuses, 38 project-unknown | f1040sd p. 1, lines 6, 14 ("( )"), 7, 15 | Same worksheet amount held positive and subtracted. The project holds it negative under the owner's sign decision (T-004), and lines 7 and 15 agree. |
| claude | transcription | 7, 15 | scope | 1,739 (all 1,704 in-scope agree) and 1,704 of 1,779; only project-refuses (40, 74) and 1 unknown | f1040sd p. 1, lines 7, 15 | Subtracting a positive carryover equals adding a negative one; the differences are cited gates. |
| claude | transcription | sd.filed | model error | 1,694/1,779; 1 value (stage20.line21_at_both_bounds, completed: project false, candidate true), 40 project-refuses, 44 project-unknown | i1040sd p. 10, "Otherwise, you don’t have any carryovers"; i1040gi p. 31, Exception 1, "You have no capital losses" | A Yes to the gate with worksheet lines 8 and 13 at $0 leaves no capital loss, so Schedule D is not required; the candidate requires it. |
| claude | transcription | 20 | interface gap | 1,721/1,779; 4 value (classm.sd.2, stage20.blind.r7, generated 235), 53 project-refuses, 1 project-unknown | f1040sd p. 2, line 20; i1040sd p. 11, 28% worksheet line 5 | The candidate's positive line 14 enters the project's g28.line5, which expects a negative loss. The interface lists g28.line5 and u1250.line16 only as Dollars, so the candidate could not see that they read line 14 negative. |
| claude | transcription | sd.investment_election | scope | 1,642/1,779; 58 project-refuses, 24 candidate-refuses (all on refused returns), 55 project-unknown | i1040sd p. 15, applicability and line 3 | Both give line 4g; the differences are cited gates and Schedule B gates. |
| claude | transcription | sd.to1040 | scope | 1,704/1,779; 74 project-refuses, 1 project-unknown | f1040sd p. 2, line 16 | Same values; only cited gates differ. |
| claude | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 1,679 or 1,667 (1a(g), 8a(g): 1,628) of 1,779; 60–72 project-refuses, 40–79 project-unknown, no value | f1040sd p. 1, lines 1a–10 | Digital boxes G–L are refused by `sales.one` (T-003). Column (h) is computed as (d) − (e) + (g). The constant 0 in column (g) of lines 1a and 8a matches, because `sales.bad_aggregate` refuses aggregate entries with adjustments. |
| deepseek | transcription | 6, 14 | model error | 662/1,779; 1,081 candidate-unknown (gate-No returns, 413 completed, e.g. classm.f2441.1.deepseek), no value, 20 project-refuses, 16 project-unknown | i1040sd p. 10, "Otherwise, you don’t have any carryovers" | Drops the `sd.carryover` choice, so it needs the 2024 figures and the spouse screen on returns the interview never asks them for. |
| deepseek | transcription | sd.filed | model error | 822/1,779; 882 candidate-unknown, no value | i1040gi p. 31, Exception 1; i1040sd p. 10 | Tests worksheet lines 8 and 13 without the gate (same defect). |
| deepseek | transcription | sd.line19 | model error | 689/1,779; 9 value (line 17 No, box 2b: generated 162 $6,330.85 against $0), 1,022 candidate-unknown | f1040sd p. 2, line 17, "No. Skip lines 18 through 21" | Shows the section 1250 worksheet result on a skipped line. |
| deepseek | transcription | sd.line18 | interface gap | 1,519/1,779; 55 value (all box 2d with line 17 Yes: classm.f8889.1.deepseek $823, classm.sdtw.5 $3,800), 84 project-refuses, 121 project-unknown | i1040sd p. 11, Line 18; p. 2 (not given) | Candidate is 0; the box 2d trigger is on a page the reviewer lacked (as in round 2). |
| deepseek | transcription | 20 | interface gap | 758/1,779; 20 value (box 2d, line 17 Yes: classm.g28.2, generated 0, 78, 90, 100), 945 candidate-unknown, 4 candidate-refuses, 51 project-refuses | f1040sd p. 2, lines 17, 20 | Follows from the constant line 18. The unknowns are inherited from lines 6 and 14; the refusals are evaluation order on refused returns. |
| deepseek | transcription | sd.to1040, sd.net_gain, 21 | representation | 663/1,779 each; 1,022 candidate-unknown (inherited from lines 6 and 14), no value | f1040sd p. 2, lines 16, 21; i1040gi p. 38, line 3 | Algebraically equal: a zero branch, the min/max identity, 0 − 0. |
| deepseek | transcription | 4, 5, 11, 12 | representation | 1,779/1,779 agree | f1040sd p. 1 | 0 − 0 against 0. |
| deepseek | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 1,667/1,779 each; 72 project-refuses, 40 project-unknown, no value | f1040sd p. 1, lines 1a–10 | Adds the digital boxes G–L, which `sales.one` refuses (T-003). |
| deepseek | render | 20 | representation | MISMATCH ("should be skipped" when line 17 is No) | f1040sd p. 2, line 17; sd.yaml note; README skipped-line rule | Boolean flow predicate shown on a skipped line, under the documented exemption; no amount reads it on that path. |

Stage 20 check. Lines 6 and 14 take worksheet lines 8 and 13 behind the gate, held negative. Their values were
checked by hand on classm.sd.2. The worksheet's applicability test needs no gate line: an independent brute force over
112,395 random 2024 loss returns found no case with lines 8 or 13 nonzero outside test (a) or (b). `sd.filed`'s new
line 6/14 test is right on the one triage difference. Removing the carryover refusals changed no line-1a–10 total.

Findings: F1, low, English only: the labels of lines 4, 5, 11 and 12 still say "source/carryover screening" after
the carryover refusal was removed (see `.transcription/proposed/stage20/sd.findings.md`; it also notes the
pre-existing `doc: f1040sd` on `sd.filed`'s i1040gi quotes). No tax amount differs. Suspected tooling limitation:
triage evaluates the candidate's sd lines inside the project's g28 and u1250, and the published interface does not
state their sign contract, so a sign choice that is legitimate within sd shows up as line 18/20 differences.

Round 2 (fresh replies of 2026-10-26 after BUG-0149): triage `../triage/sd.json` (executable-triage-v2; 1,094
fixtures, 500 generated returns, seed 20261026, 120 partial records; 1,714 comparisons) and `../triage/sd.deepseek.json`
(state "invalid": the refusal declarations of `sd.line18` and `sd.line19` name the collection field `sales.special`,
rejected as `sd.sd.__type_gate_6` and `__type_gate_7`; nothing executed). Only lines 18, 19 and 20 of the DeepSeek reply
carry that failure; the rest are ruled by reading. Full ruling text:
`.transcription/proposed/round2/transcription.sd[.deepseek].json`. Render sd had no open rulings.

## Round 2 (superseded subject)

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | sd.line18 | interface gap | 1,390/1,714 agree; 52 value (all line 17 Yes, box 2d: classm.f8889.1.deepseek $823, classm.tcw.1 $400), 115 project-refuses, 157 project-unknown | f1040sd p. 2, line 18; i1040sd p. 2, Capital Gain Distributions (not given) | Candidate is 0 always; the box 2d rule is on a page the reviewer lacked. No line 17 No difference remains, so the candidate agrees with the BUG-0149 fix. |
| claude | transcription | sd.line19 | scope | 1,528/1,714; 79 project-refuses, 107 project-unknown, no value | f1040sd p. 2, line 17; i1040sd pp. 11–12, Line 19 | Box 2b is the only in-scope trigger; the line 17 guard is the BUG-0149 fix. |
| claude | transcription | sd.investment_election | scope | 1,596/1,714; 67 project-refuses, 34 project-unknown, 17 candidate-refuses | i1040sd p. 15, worksheet applicability and line 3 | Both give line 4g; the differences are cited gates and Schedule B gates on refused returns. |
| claude | transcription | sd.filed | interface gap | 1,556/1,714; 45 value (no sales, line 18 or 19 positive), 52 project-refuses, 61 project-unknown | i1040gi p. 31, Line 7a, Exception 1 (not given) | Candidate omits boxes 2b and 2d; the filing rule is on a page the reviewer lacked. BUG-0149 changes no value. |
| claude | transcription | sd.to1040 | scope | 1,630/1,714; 83 project-refuses, 1 project-unknown | f1040sd p. 2, line 16 | Same values; only the cited gates behind lines 16 and 21 differ. |
| claude | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | each 1,552/1,714; 82 project-refuses, 80 project-unknown, no value | f1040sd p. 1, lines 1a–10; i1040sd p. 11, Example 2 | Added digital boxes G–L and the dropped route test on lines 2, 3, 9 and 10 reach only refused entries (T-003). Column (h) is computed as (d) − (e) + (g). |
| claude | transcription | 7, 15 | scope | 1,664/1,714 (50 refuses); 1,630/1,714 (83 refuses, 1 unknown) | f1040sd p. 1, lines 7 and 15 | The carryover sign does not matter because carryovers are refused (T-004). |
| claude | transcription | 20 | interface gap | 1,624/1,714; 22 value (project line 18 positive: classm.tcw.1), 63 project-refuses, 4 candidate-refuses, 1 project-unknown | f1040sd p. 2, line 20 | Follows from the zero line 18. The 963 line-17-No differences of round 1 are gone. |
| deepseek | transcription | sd.line18, sd.line19 | model error | not executed: `sd.sd.__type_gate_6`/`_7` fail | host type check | Ruled on the invalid refusal declaration (`sales.special`). The constant 0 is consistent with BUG-0149. |
| deepseek | transcription | 20 | model error | not executed | host type check (closure) | Reads lines 18 and 19, whose declarations fail. |
| deepseek | transcription | sd.filed | model error | not executed (ruled by reading) | i1040gi p. 38 (given); p. 31, Exception 1 | Makes every capital gain distribution require Schedule D, against the given p. 38 sentence. |
| deepseek | transcription | sd.to1040, sd.net_gain, 21 | representation | not executed (ruled by reading) | f1040sd p. 2, lines 16 and 21; i1040gi p. 38, line 3 | Algebraically equal: zero branch; min/max identity; negative loss limit. |
| deepseek | transcription | 4, 5, 6, 11, 12, 14 | representation | not executed (ruled by reading) | f1040sd p. 1 | 0 − 0 against 0, behind the same screens. |
| deepseek | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | not executed; the Claude filters with the same boxes agree in scope | f1040sd p. 1, lines 1a–10 | Digital boxes G–L are refused by `sales.one` (T-003). |

BUG-0149 check: neither fresh candidate gives a nonzero line 18 or 19 when line 17 is No. The fix follows f1040sd
p. 2, line 17 ("No. Skip lines 18 through 21"). No new error was found downstream (`sd.filed`, line 20,
`f1040.gate.sdtw`, Schedule D Tax Worksheet line 11).

Findings: none for sd in round 2. Two interface gaps come from review pages that were not given (i1040sd p. 2,
i1040gi p. 31). A fresh request with those pages would be needed to get a usable review of lines 18 and 20 and
`sd.filed`.

## Round 1 (superseded subject)

Triage records: `../triage/sd.json` (executable-triage-v1;
1,083 fixtures, 500 generated returns, seed 20261026, 120 partial records) and
`../triage/sd.deepseek.json` (state invalid: the refusal declarations of `sd.line18` and `sd.line19`
name the collection field `sales.special`, reported as `sd.sd.__type_gate_6` and `__type_gate_8`; no
open DeepSeek line reads either, so those lines are ruled by reading). Full ruling text is in
`.transcription/proposed/sd.json` and `sd.deepseek.json`.

| family | line | class | triage | deciding source | reason |
| --- | --- | --- | --- | --- | --- |
| claude | sd.line18 | finding | 1,618/1,703 agree; 5 value, 79 project-refuses, 1 project-unknown | f1040sd p. 2, line 17; i1040sd p. 11, Line 18 | The project keeps the 28% worksheet result when line 17 is No; on the Form 4952 path it puts it on worksheet line 11 and opens lines 41–43 (tax unchanged). |
| claude | sd.line19 | finding | 1,613/1,703 agree; 10 value, 79 project-refuses, 1 project-unknown | f1040sd p. 2, line 17; i1040sd p. 11, Line 19 | Same for the section 1250 result; on the Form 4952 path worksheet line 11 shows $500 for a 0 and lines 35–40 are opened (tax unchanged). |
| claude | sd.investment_election | scope | 1,585/1,703 agree; 70 project-refuses, 31 project-unknown, 17 candidate-refuses | i1040sd p. 15, worksheet applicability and line 3 | Both yield line 4g; differences are the election's cited gates, screen answers, and the project's own Schedule B gates reached by the candidate. |
| claude | sd.filed | model error | 1,545/1,703 agree; 43 value, 56 project-refuses, 59 project-unknown | i1040gi p. 31, Line 7a, Exception 1 | The candidate leaves out boxes 2b/2d, which require Schedule D; all 43 value differences are such returns. |
| claude | sd.to1040 | scope | 1,616/1,703 agree; 86 project-refuses, 1 project-unknown | f1040sd p. 2, line 16 | The values are the same; only the cited gates behind lines 16 and 21 differ. |
| claude | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | each 1,540/1,703 agree; 83 project-refuses, 80 project-unknown | f1040sd p. 1, lines 1a–10; i1040sd p. 11, Example 2 | The extra digital and non-basis-reported aggregate boxes reach only entries that `sales.one` refuses; the unknowns are withheld screen answers. |
| claude | 7 | scope | 1,653/1,703 agree; 50 project-refuses | f1040sd p. 1, line 7 | The line 6 sign does not matter because carryovers are refused (T-004); the only differences are `sales.one` refusals. |
| claude | 15 | scope | 1,616/1,703 agree; 86 project-refuses, 1 project-unknown | f1040sd p. 1, line 15 | Same for line 14. |
| claude | 20 | representation | 588/1,703 agree; 963 value, 151 project-refuses, 1 project-unknown | f1040sd p. 2, lines 16–17; sd.yaml convention | When line 17 is No the project shows its Yes/No predicate on the skipped line 20, as the documented convention for Boolean flow predicates allows; no amount reads it; the refusals are cited gates. |
| deepseek | sd.investment_election | scope | not executable (reply invalid elsewhere) | i1040sd p. 15 | The expression is identical to the Claude candidate's and yields line 4g; the only differences are refusals. |
| deepseek | sd.filed | model error | not executable | i1040gi p. 31, Line 7a, Exception 1 | It tests sales only, so returns with box 2b/2d amounts are wrongly marked as not needing Schedule D. |
| deepseek | sd.to1040 | representation | not executable | f1040sd p. 2, line 16 | Its value equals the project's on every input. |
| deepseek | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | not executable | f1040sd p. 1, lines 1a–10 | It adds the printed digital boxes, which the project refuses through `sales.digital`; the result is the same within scope (T-003). |

Findings: sd.line18 and sd.line19 (worksheet results kept when line 17 is No), in the Claude log; see `reviews/raw/transcription/proposed/sd.findings.md`. No tax amount differs.

## Landing round (2026-11-14)

Line-scoped pass da3c033dcfd8 (receipt `reviews/raw/transcription/sd.lines-33cef6d8af35`, 41 lines, 6 agree, 35 open) after the
interview redraft: `sd.other_forms` is now derived from plain-language source-form questions (`sd.sold_other`,
`sd.business_property`, `sd.installment`, `sd.like_kind`, `sd.sec1256`, `sd.condemned`, `sd.small_business_stock`,
`sd.trader_election`, `sd.f2439`, `sd.casualty`), and the line filters read `sales.route_if_chosen` (asked only after
`sd.route_each`). Triage `reviews/raw/transcription/triage/2025/sd.json`, pass da3c033dcfd8 (executable-triage-v2;
1,986 fixtures, 500 generated returns seed 20261026, 40 partial bases, 392 partial records; 2,878 comparisons per line).
Full ruling text is in the log and its sidecar. Lane land3-adj2.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 2,482–2,484 of 2,878 agree; 115–116 project-refuses, 278–280 project-unknown; no value | f1040sd p. 1, lines 1a–10; i1040sd p. 10, lines 1a and 8a | Digital boxes G–L added; refused by `sales.one` (T-003). Route test dropped on 2, 3, 9, 10 is covered by `sales.bad_aggregate`. Unknowns withhold asked screen answers (`div.any` behind `sd.f2439_if_dividends`, `sd.sold_other`). |
| claude | transcription | sd.distributions_if_dividends | model error | 32 of 2,878; 2,846 candidate-unknown "cycle at sd.distributions_if_dividends" (1,017 completed, e.g. stage14.asset.hy_5yr) | f1040sd p. 1, line 13; f1099div box 2a | Gates box 2a on `div.has_capital_gain`, which is `sd.distributions_if_dividends > 0`: the line reads itself. The parent question is `div.any`. |
| claude | transcription | 13 | model error | 33 of 2,878; 2,790 candidate-unknown (cycle), 55 project-refuses (`div.bad_components`) | f1040sd p. 1, line 13 | Copies the circular helper; otherwise equal to the project (which adds the zero term `div.screen`). |
| claude | transcription | sd.filed | model error | 806 of 2,878; 1,903 candidate-unknown (cycle, 894 completed), 92 project-refuses, 75 project-unknown, 2 value (completed: stage20.line21_at_both_bounds, stage20.mut.line21_below_limit; project false, candidate true) | i1040gi p. 31, Line 7a, Exception 1; i1040sd p. 10, "Otherwise, you don’t have any carryovers" | Files whenever `sd.carryover` is Yes, even with lines 6 and 14 at $0; the raw box 2b/2c/2d test is the T-003 form of the project's test but reads through the circular helper. |

Counts: 35 = 32 scope + 3 model error. Findings: none. The redraft's new gates appear only as project refusals or
withheld answers; no value differs on any column line, and the only value differences (`sd.filed`) are the carryover
model error ruled in earlier rounds.

Observation (tooling, not a finding): the line-scoped catalog listed `div.has_capital_gain` as a derived Bool gate
with no label or definition, although it is computed from the line under review (`sd.distributions_if_dividends`).
The reply chose it as the line's gate and became circular.

## Landing round (2026-11-14), render

Line-scoped Claude render review, pass cd301108d3f1. `carry.py --kind render` ruled nothing. Ruled by lane land3-adj9;
rulings in `/tmp/land3-adj9/sd.json`, applied with rule.py.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | render | 5 | finding (low) | MISMATCH; sd.other_forms tests no K-1 case | f1040sd line 5 | Value right (`scope.k1` refuses through scope.schedule1 at Form 1040 line 8); `sd.other_forms`'s label still names K-1 gains. BUG-0638. |
| claude | render | 12 | finding (low) | As line 5 | f1040sd line 12 | As line 5. |

2 lines: 2 finding (low). Finding BUG-0638 (`bug_pending/land3-adj9-03.md`): drop the K-1 words from
`sd.other_forms`'s label and name scope.k1 in the citations of lines 5 and 12. No value is wrong.

## Goal-1 round (2026-11-15)

Lane b1-adj-a (claude-opus-5-5, judgment, tax year 2025, jurisdiction us), in the B1 integration worktree. Open lines of the Claude transcription log (line-scoped pass 847822bf2d2b, after F6 added `sd.qof` to `sd.other_forms`; triage `reviews/raw/transcription/triage/2025/sd.json`, 2,028 fixtures, 500 generated returns seed 20261026, 431 partial records) and render log (pass 2465ffb3826a). Full ruling text is in the logs and sidecars; rulings files `/tmp/b1-adj-a/<form>.json` (transcription) and `/tmp/b1-adj-a/render/<form>.json` (render), applied with rule.py. The deepseek family is dormant and not ruled.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | 1a–10, columns (d)(e)(g)(h) (32 lines) | scope | 2,498–2,675 of 2,959 agree; 99–145 project-refuses, 185–316 project-unknown; no value | f1040sd p. 1, lines 1a–10; f8949 boxes G–L | Digital boxes G–L added; refused by sales.one (T-003). Route test dropped on 2, 3, 9, 10 is covered by sales.bad_aggregate. Unknowns withhold asked screen answers (div.any, sd.qof and the other sd.other_forms boxes). |
| claude | transcription | sd.f2439_if_dividends | representation | 2,952/2,959 agree; 7 project-unknown (div.any withheld on refused records) | i1040sd, line 11 (Form 2439 from a fund or REIT) | The conjunction equals the gated choose. |
| claude | transcription | sd.filed | model error | 2,702/2,959 agree; 2 value (completed: stage20.line21_at_both_bounds, stage20.mut.line21_below_limit; project false, reply true); refusals and unknowns are sd.other_forms screens | i1040gi p. 31, Line 7a, Exception 1; i1040sd p. 10 | Files whenever sd.carryover is Yes, though the worksheet can leave no carryover; the new sd.qof term is refused through sd.other_forms. |
| claude | render | 5 | scope | MISMATCH; no K-1 gate | f1040sd line 5 | The line's cite now names scope.k1 through scope.schedule1 (BUG-0638 fixed). |
| claude | render | 12 | scope | As line 5 | f1040sd line 12 | As line 5. |

Counts: claude transcription: scope 32, representation 1, model error 1; claude render: scope 2. Findings: none. No line left open. Class M (sd) not ruled in this section: its rerun was held by the coordinator.

## Goal-1 coverage-expansion round (2026-11-15)

Lane xadj-f (claude-opus-5-5, judgment, tax year 2025, jurisdiction us), in the coverage-expansion merge worktree (xint). Claude transcription log, line-scoped pass da3c033dcfd8 (sd.filed and the 32 transaction-line totals, now pairing A/G, B/H, C/I, D/J, E/K, F/L; sd.filed now testing 1099-DIV boxes 2b and 2d: x1-digital D6). Triage did not evaluate this reply: its declarations of sd.filed and lines 4, 5, 11 and 12 reference sd.other_forms, which does not resolve (invalid_lines), so carry ruled nothing and every ruling here rests on the two expressions and the source. Rulings file `/tmp/xadj/f/sd.transcription.json`. Render log, line-scoped: match 34, mismatch 0.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | sd.filed | model error | expressions (no triage) | i1040gi p. 31, Line 7a, Exception 1 | The reply drops the box 2b/2d tests (its note: no input), files on a carryover Yes that leaves no loss, and adds sd.qof (refused by the project). |
| claude | transcription | 1a(d), 1a(e), 1a(g), 8a(d), 8a(e), 8a(g) | representation | values identical; the reply adds a shown_when | i1040sd p. 10, Lines 1a and 8a | The same total; display only. |
| claude | transcription | 1a(h), 1b(h), 2(h), 3(h), 8a(h), 8b(h), 9(h), 10(h) | representation | reply (g) + (d) - (e) of the line; project the sum of sales.h | Schedule D (2025), column (h) | Linear: sales.h = (d) - (e) + (g) per entry. |
| claude | transcription | 2, 3, 9, 10 (d), (e), (g) | representation | the reply drops the detail-route condition | i1040sd p. 10; sales.bad_aggregate | Box B/H, C/I, E/K, F/L entries routed to the totals are refused at sales.one, so the condition holds on every computed return. |

Counts: claude transcription: model error 1, representation 26; render: all match. Findings: none. No line left open.

## Goal-1 coverage-expansion round (2026-11-15), class M

Lane xadj-f. Claude class M log (whole): agree 126, disagree 0, skipped 12. Nothing to rule.
