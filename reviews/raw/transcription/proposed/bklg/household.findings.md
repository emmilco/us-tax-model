# Backlog round (2026-11-03): findings for household and scope

Subject: `forms/2025/household.yaml` with the person-dep gates `household.ctc_disallowed_claim` and
`household.eic_disallowed_claim` (PENDING-9, T-101, BUG-0350 in TASKS.md), and `forms/2025/scope.yaml` with the
`scope.schedule1` church-organization wording (PENDING-5). Rulings: `transcription.household{,.deepseek,.gpt}.json`,
`render.household{,.deepseek}.json` and `render.scope.deepseek.json`. The scope transcription logs and the Claude scope
render log have no open section.

No finding of medium or higher severity.

## Errors introduced by the packages

None found.

- **`household.ctc_disallowed_claim`:** true when `household.credit_disallowed` is true and Schedule 8812 line 8 is more
  than line 11. That is line 12 above zero, read without line 12, so there is no cycle. i1040s8812 p. 2 requires Form
  8862 "to claim the CTC, ACTC, or ODC".
- **`household.eic_disallowed_claim`:** true when `household.credit_disallowed` is true and `eic.eligible` (Steps 1 to 5,
  including the AGI test `eic.below_top`). i1040gi p. 43.
- **What all three families did:** each copied the input, which is the pre-package over-refusal.
- **Triage of both gates (identical in all three families):**
  - The one completed-return difference is the package's own regression `f2.t101.credit_disallowed_no_credit_claimed`
    (project false).
  - The project-refuses records are already refused by Schedule 8812 line 8 or line 11, or by `eic.eligible`, so the
    narrowing adds no refusal.
  - The candidate-unknowns are records where the project needs no answer.
- **Accepted over-refusal, recorded by the package:** the pooled question still refuses Schedule 8812 for a filer whose
  only disallowance was the EIC.
- **`scope.schedule1`:** the wording matches i1040sse p. 1.

## Post-fix rerun (BUG-0350 review correction: `household.eic_disallowed_claim` also requires `eic.line6` above zero)

Rulings: `fx.render.household.deepseek.json` (2). The household transcription logs have no open section.

- **The fix introduced no error.** `eic.line6` is the credit itself: `eic.credit` is `eic.line6` when `eic.eligible`,
  Worksheet B filers included, so the gate is now "disallowance answer, Steps 1 to 5 passed, credit above zero". That
  matches i1040gi p. 43 (Form 8862 goes with a claim of the credit). No cycle: `eic.line6` does not read `eic.credit`.
- **Triage after the fix (all three families, rerun today; 264 partial records, 2,259 comparisons):** the gate's
  completed-return differences are the two regressions `f2.t101.credit_disallowed_no_credit_claimed` and
  `f2.t101.credit_disallowed_eic_zero` (project false, each candidate true, as the candidates copy the input), plus
  three candidate-unknowns on partial records. The project-refuses records (6) are refused records on which
  `eic.eligible` refuses. The carried transcription rulings on this gate remain right in class; their quoted counts are
  from the pre-fix record.

## Low

- **L1 (predates the packages; not in TASKS.md):** `household.taxpayer_work_ssn` and `household.taxpayer_work_ssn_count`
  cite i1040gi p. 18, Step 3, question 4.
  - That question is the child tax credit's "Did you, or your spouse if filing a joint return, and this child have SSNs
    valid for employment".
  - The line is the taxpayer's own answer (role taxpayer). Schedule 1-A reads it: `s1a.tip_ssn` and `s1a.ot_ssn` when
    not filing jointly, and `s1a.line36a_senior` for the taxpayer's line 36a.
  - The Claude and deepseek replies followed the cite and counted either spouse. On generated 49, 150 and 255 (completed,
    joint, taxpayer without a work SSN) that would give line 36a to the wrong spouse.
  - Encoding is right; the cite misleads.
  - Minimal fix: cite i1040gi p. 110 (Schedule 1-A Part V, a valid SSN for the senior deduction) and pp. 101 and 106,
    the readers' own sentences, in place of p. 18 Step 3 question 4.
- **L2 (observation):** `household.ctc_ssn` accepts `person.work_ssn` without `person.tin`. A Claude reply that required
  `person.tin` differs only on that contradictory answer pair: 19 records, one completed (generated 147). No change is
  proposed, because an SSN valid for employment is an SSN.
- **L3 (accepted residual, BUG-0350 review correction):** the deepseek render of `ctc_disallowed_claim` notes that
  Schedule 8812 line 8 more than line 11 (line 12 positive) does not mean a credit is claimed (line 14 is the smaller of
  lines 12 and 13; line 27 can be zero). The gate then refuses a return that would claim $0. Refusal only; tightening on
  line 14 or 27 would read lines downstream of the refused line 12. Ruled scope (`fx.render.household.deepseek.json`).
