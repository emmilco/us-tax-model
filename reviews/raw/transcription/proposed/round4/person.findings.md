# Round 4 findings — person

Found while ruling the round-4 replies for the per-person collection (transcription `person`, `person.deepseek`; render
`person.deepseek`). Not fixed (owner's decision for round 4: each finding becomes an open bug-inventory entry).

## F1 — SEP Deduction Worksheet Step 3 is floored at zero, which the page does not print

- **Line:** `person.sep_s3` (printed "Step 3"), `forms/2025/person.yaml`: `type: NonNegDollars`,
  `op: subtract_floor0` from `person.sep_s1` take `person.sep_s2`. Rendered: "Subtract line Step 2 from line Step 1. If
  zero or less, enter -0-." Raised by the deepseek render review (MISMATCH). The English matches the project's line; the
  line is what departs from the page.
- **Source:** p560 p. 39, Deduction Worksheet for Self-Employed: "Step 3 Net earnings from self-employment. Subtract
  step 2 from step 1". No step from 3 to 21 has a "-0-" instruction, and the page has no rule for a net loss.
- **Witness (constructed, not executed):** a sole proprietor with a SEP plan (`person.plan` sep, rate 10%, contribution
  $0) and a Schedule C loss of $5,000. Step 1 is -$5,000.00. Step 2 is $0.00, because Schedule SE line 4c is below $400.
  The page's arithmetic gives Step 3 -$5,000.00, Step 5 -$454.55, Step 7 -$454.55 and Step 21 -$454.55. The project
  prints $0.00 on each of these steps.
- **Why it is a finding:** the printed worksheet steps differ from the page's arithmetic on a reachable return. The floor
  is an unprinted rule with no entry in the ambiguity register. For the like case on Schedule A, the register records
  the reading (`amb.2025.sa_medical_negative_agi`).
- **Severity:** low. No amount on Form 1040 or Schedule 1 changes. Any contribution above zero is refused at
  `person.sep_excess` on both readings, and a zero contribution deducts zero. Only printed SEP worksheet steps differ.
- **Proposed minimal fix:** record the reading in `ambiguities/2025.yaml`, with these two readings: (1) follow the
  printed arithmetic, with negative Steps 3 to 21; (2) floor Step 3 at zero, because a maximum deductible contribution
  below zero has no meaning (p560 p. 39, "This is your maximum deductible contribution"). Choose the second, cite it on
  `person.sep_s3`, and add a loss regression to stage 14 that shows Step 3 as $0.00. Computed values do not change.

## Check of BUG-0176 (no finding)

`person.sep_s1` now refuses with `person.se_screened`. The refusal carries the p560 p. 39 Step 1 citation.

- **Reachable returns:** the worksheet is read only through `person.s16`, and `person.s16` reads the plan deduction
  only with a Schedule C (`person.has_sc`). With a Schedule C, `person.se_line6` reads `person.se_line2`, which refuses
  on the same gate. So `person.se_screen` is always asked where Step 1 is used, and the new refusal fires only where
  Step 2 already refuses. It refuses no return that was not already refused.
- **Claude triage:** the claude triage of Step 1 has 62 project-refuses and 1,334 project-unknown records. All recorded
  witnesses are one of two kinds:
  - persons with no Schedule C, where Step 1 is not read. For example, classm.f5695.2 has `se_screen` supplied as true,
    and classm.f2441.1.deepseek leaves `se_screen` unasked.
  - returns already refused (classm.asset.3).
- **Note on the triage counts:** `kinds_by_return` counts the first kind under "completed", because the refusal or the
  unknown stays local to Step 1.
- **Source check:** the refusal's description, "Schedule F, Schedule K-1 box 14 code A and the other items of the
  self-employment screen", matches the parts of Step 1 that the tool does not take.
