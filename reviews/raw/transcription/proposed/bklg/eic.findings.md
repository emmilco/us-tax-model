# Findings — eic (backlog round, 2026-11-03)

Not applied. Both concern the person-dep package's T-101 narrowing (PENDING-9 in
`research/audits/person-dep/PROPOSED_BUGS.md`), which is uncommitted work.

## F1 (medium): `household.eic_disallowed_claim` still refuses filers who cannot take the EIC

- **Line:** `household.eic_disallowed_claim` (forms/2025/household.yaml), the refusal gate of `eic.credit`.
  It is `household.credit_disallowed` and `eic.eligible`. `eic.eligible` is "Steps 1 to 5 passed in order".
  It stays true when Worksheet A line 2 or Worksheet B line 4b is zero, so "STOP You can't take the credit".
- **Source:** i1040gi p. 46, Worksheet A, line 2: "If line 2 is zero, STOP You can’t take the credit."; p. 47,
  Worksheet B: "If line 4b is zero or less, STOP You can’t take the credit."; p. 43: "You must file Form 8862 if
  your EIC for a year after 1996 was reduced or disallowed for any reason other than a math or clerical error"
  (the requirement is for claiming the credit, as PENDING-9 itself reads it).
- **Witnesses (evaluated with `node engine/dist/main.js eval`, scratch inputs in /tmp/adj-bklg-dems/):**
  - `classm.ssb.4`. With `household.credit_disallowed` false: eic.eligible true, eic.line1 $0.00, eic.credit
    $0.00, Form 1040 line 34 $920.00. With it true: eic.credit, Form 1040 lines 27a, 34 and 37 refuse on
    `household.eic_disallowed_claim`.
  - `stage14.eic.wsb_stop_27c` behaves the same way: line 27a is $0.00 with the answer No, and the return refuses
    with the answer Yes.
  - Triage shows the class is wider. eic.eligible is true with no earned income for the credit on 19 completed
    returns of the Claude review sample (`reviews/2025/transcription/triage/eic.json`, eic.eligible value
    differences; the Claude and gpt replies both read "eligible" as "credit figured").
- **Symptom:** the PENDING-9 symptom is a whole-return refusal when no credit is claimed. It remains for every
  filer who passes Steps 1 to 5 but whose worksheet gives no credit. The narrowing removed the refusal only for
  filers stopped in Steps 1 to 4. This is not a regression: before the package these returns refused as well. It
  is an incomplete fix of the package's own bug.
- **Minimal proposed fix:** make the gate `household.credit_disallowed` and `eic.eligible` and `eic.line6` more
  than zero. `eic.line6` is the credit figured on Worksheet A line 6 or Worksheet B line 11, and it does not read
  `eic.credit`, so the gate has no cycle. Regression: `classm.ssb.4` with the answer Yes completes with line 34
  $920.00. Not tested in a scratch copy.

## Low

- **CTC side, by construction.** `household.ctc_disallowed_claim` is the answer Yes and Schedule 8812 line 8
  more than line 11. It refuses when line 12 is positive but both line 14 and line 27 are $0.00, for example no tax
  liability and earned income not over $2,500 (f1040s8812 p. 2, line 19 "No. Leave line 19 blank and enter -0- on
  line 20").
  - Witness: `stage8.hoh.actc.one_child.low_wages` with W-2 wages of $2,000 has line 12 $2,200.00, line 14
    $0.00 and line 27 $0.00. With the answer Yes, lines 12, 14, 27 and Form 1040 lines 19, 28 and 37 refuse.
  - In that witness the EIC ($689.00) is also claimed, so the return refuses through F1's gate anyway. A return
    where only this gate refuses needs no EIC.
  - Fix in the same spirit: line 14 or line 27 above zero, which needs a non-cyclic formulation. Owner's call,
    since the package accepted the pooled over-refusal.
