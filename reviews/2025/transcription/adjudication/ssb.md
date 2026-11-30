# Adjudication — ssb

Method: `README.md` in this directory. Triage record: `../triage/ssb.deepseek.json`
(executable-triage-v1; 1,083 fixtures, 500 generated returns, seed 20261026, 168 partial records).
DeepSeek family only. Full ruling text is in the log and its sidecar.

## First adjudication (superseded subject)

| family | line | class | triage | deciding source | reason |
| --- | --- | --- | --- | --- | --- |
| deepseek | ssb.has_benefits | representation | 1,751/1,751 agree | i1040gi p. 31, Lines 6a and 6b | Both test the box 5 total; line 1 copies ssb.benefits. |
| deepseek | 6 | ambiguity | 1,738/1,751 agree; 11 candidate-unknown, 1 candidate-refuses, 1 project-refuses | i1040gi p. 32, line 6; p. 31, Exception | Reads Schedule 1 line 20 literally, the text at issue of amb.2025.ira_ssb_copy; the witnesses show the line 20 to line 9 cycle the register resolves. |
| deepseek | 8 | representation | 1,751/1,751 agree | i1040gi p. 32, line 8 | Same status amounts; guards grouped differently. |
| deepseek | 10 | representation | 1,751/1,751 agree | i1040gi p. 32, line 10 | Same status amounts; guards grouped differently. |
| deepseek | 16 | scope | 1,722/1,751 agree; 23 project-unknown, 5 project-refuses, 1 candidate-refuses | i1040gi p. 32, line 8; p. 31, Line 6c | Same computation; the project's lump-sum refusal sits on line 2, the candidate's on line 18, so line 6b refuses on both. |
| deepseek | 18 | model error | 529/1,751 agree; 986 candidate-unknown, 232 candidate-refuses, 4 project-refuses | i1040gi p. 31, Line 6c, "If any of your benefits are taxable" | No zero-benefit guard and an unconditional lump-sum refusal, so it asks the lump-sum election on every return. |

Findings: none. Project lines unchanged.

## Fix round 2 (superseded subject)

The subject after BUG-0249 reworded `ssb.terror_disability`: "for the September 11 attacks, any injury eligible for coverage
by the September 11 Victim Compensation Fund, whether or not you made a claim". No ssb expression changed. Both families
were reviewed. Triage is `../triage/ssb[.deepseek].json` (executable-triage-v2: 1,382 fixtures, 500 generated returns with
seed 20261026, 156 partial records from 40 bases, 2,038 comparisons). An uncapped scratch re-run gave the same counts. The
rulings are in `.transcription/proposed/fixr2/` (`transcription.ssb[.deepseek].json` and `render.ssb.json`).

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | ssb.has_benefits, 8, 10 | representation | 2,038/2,038 | i1040gi pp. 31-32 | Same tests and status amounts. |
| both | transcription | 6 | ambiguity (+ scope; claude + model error) | 10 completed candidate-unknown, all IRA returns with $0 benefits (cycle or line 18's screens); refusals ira.cov_gate / ira.less_gate | i1040gi pp. 31-32; amb.2025.ira_ssb_copy | Reads Schedule 1 line 20 literally. |
| claude | transcription | 9 | representation and scope | 312 completed project-unknown and 4 completed project-refuses, all $0 benefits (worksheet unused, line 18 $0); 65 values, all MFS-together on refused returns | i1040gi pp. 31-32 | No Form 1040 amount differs; MFS refused. |
| claude | transcription | 18 | model error and ambiguity | 198 completed candidate-unknown (f1040.tax_exempt_interest, $0 benefits), 4 cycle | i1040gi p. 31 | No zero-benefit guard. |
| deepseek | transcription | 8, 10 | model error and scope | 128 values, all MFS-together, refused | i1040gi p. 32, line 8 | $25,000 / $9,000 on a skipped line, unreachable. |
| deepseek | transcription | 18 | model error (+ scope) | 514 completed candidate-unknown (pub915 490), 4 completed candidate-refuses (pub915 supplied with $0 benefits) | i1040gi p. 31 | Pub. 915 screens asked of every return. |
| claude | render | 6 | scope | MISMATCH | i1040gi p. 98, line 12; amb.2025.ira_ssb_copy | Deduct-less election refused for the return by ira.less_gate (checked with benefits). |

The brief's check: the new wording is i1040gi p. 31's own rule ("injuries eligible for coverage ... are treated as
incurred as a direct result of the attack"). It is not wider than the source and not narrower, and the gate refuses as
before. Findings: none. Observation: without benefits the project's worksheet lines 2 to 17 show as awaiting the
Pub. 915 screens, which the interview does not ask. No amount is shown, line 18 is $0, and nothing is printed on Form
1040 from them.

## Refresh round

Fresh reviews of 2026-11-03 under prompt policy source-only-computation-v3 (claude-opus-5-5 and deepseek-flash), after the refresh-round fixes (BUG-0399: lines 8 to 15 hidden for married filing separately living together, ssb.lines8_to_15). Triage: `../triage/ssb[.deepseek].json`, written by triage.py this round (executable-triage-v2: 1,565 fixtures, 500 generated returns seed 20261026, partial records from 40 bases). Triage applies only the project's shown_when, so a reply's own shown_when was compared by reading. Full ruling text: `.transcription/proposed/rf/{transcription,render}.ssb[.deepseek].json`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| both | transcription | 6 | ambiguity (+ scope) | no completed difference | amb.2025.ira_ssb_copy; i1040gi p. 32 | Line 20 read literally. |
| claude | transcription | 7, 9, 11 to 16 | representation and scope | lump-sum partials, refused returns | i1040gi p. 32, STOPs | Reply hides after the STOPs; project shows $0. |
| claude | transcription | 8, 10 | model error and scope | MFS-together, refused | i1040gi p. 32, line 8 | $25,000 / $9,000 on a skipped line. |
| claude | transcription | 17 | model error and finding (SSB-L1, low) | pub915 needed with $0 benefits; stage10.ss.none shows line 17 $17,000 and line 10 $9,000 after the line 9 STOP | i1040gi p. 32, lines 7, 9 | Project shows lines after a STOP. |
| both | transcription | 18 | model error (+ scope) | completed candidate-unknown, $0 benefits | i1040gi p. 31 | No zero-benefit guard. |
| deepseek | transcription | ssb.has_benefits | representation | agree on sample | i1040gi p. 31 | Same test. |

Fix check: BUG-0399 is correct for married filing separately living together. Findings: SSB-L1 (low, display) in `.transcription/proposed/rf/ssb.findings.md`.

## Landing round (2026-11-14)

Interview redraft (landing worktree), Claude line-scoped pass 8aebc36a3d4a. Triage `reviews/raw/transcription/triage/2025/ssb.json` (executable-triage-v2, regenerated 2026-11-14 on the fresh build; not rerun). Rulings applied with `rule.py`; full text in the log and sidecar.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | ssb.lump_sum | representation | 2,324/2,773; 6 value (refused mutation records only), 443 project-unknown | i1040gi p. 31, Line 6c | The reply adds ssb.any, which the project's only reader (worksheet line 2) already implies. |

Counts: representation 1 (1). Findings: none. Project lines unchanged.

## Goal-1 coverage-expansion round (2026-11-15)

Lane xadj-e (claude-opus-5-5, judgment; tax year 2025, us), coverage-expansion merge worktree xint. Open lines of the Claude transcription log after the line-scoped round-2 review, ruled against `reviews/raw/transcription/triage/2025/ssb.json` (fresh for this reply), the archived sources and `forms/2025/ssb.yaml`. Rulings `/tmp/xadj/e/ssb.transcription.json` (as amended), applied with `rule.py --kind transcription`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | 8 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 9 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 10 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 11 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 12 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 13 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 14 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 15 | representation | executable triage 2,993/3,053 agree; 60 candidate-refuses, all on returns the project refuses too, no value differs, nothing completed | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | The witnesses are separate returns of a filer who lived with the spouse, where the project hides lines 8 through 15, as i1040gi Social Security Benefits Worksheet line 8 says: 'Married filing separately and you lived with your spouse at any time in 2025, skip lines 8 through 15; multiply line 7 by 85% (0.85) and enter the result on line 16', and the reply's chain carries a refusal of the same return; on every return that completes, including the MFS fixtures that now derive ssb.lived_apart from household.mfs_apart_all_year, both give the same line. |
| claude | transcription | 18 | representation | executable triage 2,960/3,053 agree; 93 candidate-unknown, no value differs (completed: 14 candidate-unknown) | i1040gi Social Security Benefits Worksheet, line 8 (MFS lived together) and line 18 | Same smaller-of line 16 or 17; the reply reads ssb.lump_elect, which the interview does not ask on these returns, so it is unknown where the project computes. i1040gi Social Security Benefits Worksheet line 18. |

Counts: claude transcription representation 9. Findings: none. Left open: none.
