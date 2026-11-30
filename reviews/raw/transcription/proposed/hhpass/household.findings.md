# Findings: household, adjudication of the household pass re-reviews (2026-11-01)

Subject: `forms/2025/household.yaml` after the household pass (BUG-0272 to BUG-0275; T-114 to T-117). `git diff` shows
wording and citations only: `household.unmarried` states the considered-unmarried rules; `household.qss_eligible` test 3
tells a filer with a kidnapped child to answer No, test 4 excludes "the value of your own or a household member's
services" and adds the TANF sentence; `household.home_cost` adds the TANF sentence; the `household.qss_fails` remedy at
`f1040.line12e` names the kidnapped case. No expression changed. Rulings are in `transcription.household[.deepseek].json`,
`render.household[.deepseek].json` and `completeness.rulings.json` in this directory. Nothing here has been applied.
Scratch: `/private/var/folders/kw/rp67pf8d5ng588lqp7d_gb240000gn/T/opencode/adj-hhpass-household/` (uncapped triage
`household[.deepseek].full.json`; witnesses `W*.json` and `W*.out.json` built by `scen2.py`, evaluated with
`node engine/dist/main.js eval --inputs f.json --json`).

## Word-by-word check of the new `household.unmarried`

Against i1040gi p. 14 ("You are considered unmarried for this purpose if any of the following applies"), p. 15 ("Married
persons who live apart"), p501 p. 8 (Considered Unmarried, tests 1 to 5; Nonresident alien spouse) and p. 9 (Temporary
absences):

| new text | source | verdict |
| --- | --- | --- |
| 1. legally separated under your state's law by a decree of divorce or separate maintenance; an interlocutory decree, married | i1040gi p. 14, bullet 1 | matches |
| 2. married, lived apart for the last 6 months of 2025 | i1040gi p. 15 bullet 1; p501 test 3, "Your spouse didn't live in your home during the last 6 months" | matches |
| file a separate return from your spouse | i1040gi p. 15 bullet 2; p501 test 1 | matches |
| paid over half the cost of keeping up your home for 2025 | i1040gi p. 15 bullet 3; p501 test 2 | matches |
| your home was the main home of your child, stepchild or foster child for more than half of 2025 | i1040gi p. 15 bullet 4, "(if half or less, see Exception to time lived with you, earlier)"; p501 test 4, "(See Home of qualifying person, later, for rules applying to a child's birth, death, or temporary absence during the year.)" | **narrower: the exception is dropped (F1)** |
| you can claim this child as your dependent, or could except that the child's other parent **claims** the child | i1040gi p. 15 bullet 5, "except that the child's other parent **can claim** the child"; p501 test 5, "only because the noncustodial parent **can claim** the child" | **narrower (F2)** |
| spouse counts as living in your home during a temporary absence for special circumstances (business, medical care, school, military service) if a return was reasonable to assume and you kept up the home | i1040gi p. 15 bullet 1, "Temporary absences for special circumstances, such as for business, medical care, school, or military service, count as time lived in the home"; p501 test 3, "Your spouse is considered to live in your home even if your spouse is temporarily absent due to special circumstances. See Temporary absences"; p501 p. 9, "It must be reasonable to assume the absent person will return to the home after the temporary absence. You must continue to keep up the home during the absence." | matches (BUG-0272's purpose) |
| 3. spouse a nonresident alien at any time during 2025, no election to treat as resident | i1040gi p. 14 bullet 3; p501 p. 8 | matches; reachable only past `scope.other_income`, which refuses any nonresident spouse |

The `qss_eligible` and `home_cost` changes were read against p501 pp. 9 and 11: "the value of your own or a household
member's services" = "the value of your services or those of a member of your household"; "TANF or similar payments you
received and used for the home count as paid by you" restates the TANF note for the cost of the home (the wording T-115
asked for). Neither is wider or narrower. The kidnapped clause is F3.

## Errors introduced by the household pass

All three are low (over-refusals; no wrong amount on a path the tool computes). Under the owner's standing rule for
uncommitted work they are reported as findings whatever their severity.

### F1. `household.unmarried` drops the exception to time lived with you (BUG-0272). Low.

- **Source.** i1040gi p. 15, Married persons who live apart: "Your home was the main home of your child, stepchild, or
  foster child for more than half of 2025 (if half or less, see Exception to time lived with you, earlier)." p. 15,
  Exception to time lived with you: "If the person is your qualifying child, the child must have lived with you for more
  than half the part of the year the child was alive", and a person adopted, placed for adoption or placed as an eligible
  foster child in 2025 "is considered to have lived with you for more than half of 2025 if your main home was this
  person's main home for more than half the time since the person was adopted or placed with you in 2025". p501 p. 8,
  test 4, points to the same rules.
- **Defect.** The new condition says "for more than half of 2025" with no exception. A married filer living apart whose
  child was born in August reads it literally and answers No. Before BUG-0272 the question stated no rule, so it did not
  lead to that No.
- **Witness** (`W1`/`W2`, from `stage8.hoh.child.ctc`, head of household, child age 0, `born_died` yes, `months` 12):
  `unmarried` yes gives line 12e $23,625, line 16 $14,378, line 19 $2,200, line 24 $12,153; `unmarried` no refuses lines
  12e, 16, 19 and 24 at `household.hoh_fails`.
- **Effect.** The filer is refused at `hoh_fails`, or files jointly, a status open to a married filer. Never a wrong amount
  on the tool's own path.
- **Raised also by** the Claude render (`unmarried`, MISMATCH) and completeness household#3 (proposed real gap,
  PENDING-hhpass-1).
- **Minimal fix (not applied).** After "for more than half of 2025" add: "(a child born or who died in 2025 meets this if
  your home was the child's main home for more than half the time the child was alive; a child adopted, placed with you
  for adoption or placed as a foster child in 2025, if it was for more than half the time since; the child's temporary
  absences for special circumstances count as time in your home)", citing i1040gi p. 15, Exception to time lived with
  you, and p501 p. 8, test 4.

### F2. `household.unmarried` says the other parent "claims" the child (BUG-0272). Low.

- **Source.** i1040gi p. 15: "You can claim this child as your dependent or could claim the child except that the child's
  other parent can claim the child under the rule for Children of divorced or separated parents"; p501 p. 8, test 5: "you
  meet this test if you can't claim the child as a dependent only because the noncustodial parent can claim the child".
- **Defect.** "could except that the child's other parent claims the child" makes the test turn on what the other parent
  actually does. A custodial parent who released the claim on Form 8332 to a parent who then did not claim the child reads
  No.
- **Witness.** As F1: `unmarried` no refuses at `household.hoh_fails`; yes computes head of household.
- **Effect.** Over-refusal, rare. Raised also by the Claude render.
- **Minimal fix (not applied).** "claims" → "can claim".

### F3. The kidnapped-child clause of `household.qss_eligible` has no time anchor (BUG-0273). Very low.

- **Source.** p501 p. 11, Kidnapped child: the rule applies to a child presumed kidnapped who, because of the kidnapping,
  did not live with you all year.
- **Defect.** Test 3 ends "if the child was presumed by law enforcement authorities to have been kidnapped by someone who
  isn't a member of your family or the child's family, answer No". Read literally, a child kidnapped and returned before
  2025 who lived with the filer all of 2025, and so meets test 3 on its own terms, also gets No. The context (test 3 is
  about 2025) makes the intended reading likely, so this is a wording point, not a likely misreading.
- **Witness** (`W6`/`W7`, `stage21.pending1.qss_valid_computes`): `qss_eligible` yes gives line 12e $31,500; no refuses
  lines 12e to 24 at `household.qss_fails`, whose remedy names the kidnapped case.
- **Minimal fix (not applied).** "if the child did not live with you all of 2025 because the child was presumed by law
  enforcement authorities to have been kidnapped ..., answer No". The same timing point is T-104 for
  `dependent.kidnapped`.

## Findings that predate the household pass (medium)

Neither has a row in `TASKS.md`. Both concern the questions this pass reworded, which makes them siblings of BUG-0272.

### P1. A filer whose spouse died in 2025 is told nothing and answers Yes to "unmarried at the end of 2025". Medium.

- **Source.** p501 p. 6, Spouse died during the year: "If your spouse died during the year, you are considered married for
  the whole year for filing status purposes." i1040gi p. 13, Single: the widowed filer may check Single only if "widowed
  before January 1, 2025"; Married Filing Jointly: "Your spouse died in 2025 and you didn't remarry in 2025."
- **Defect.** `household.unmarried` (old and new wording alike) asks "Were you unmarried at the end of 2025". A widow or
  widower of 2025 with a child is literally unmarried at the end of the year. They answer Yes and get head of household,
  where the source makes them married (a joint return, or a separate one, which the tool refuses). No household or
  filing-status question asks about a spouse's death in 2025 (`qss_eligible` does, but only for qualifying surviving
  spouse; `f2441.spouse_died` serves Form 2441 only).
- **Witness** (`W3`, `stage8.hoh.child.ctc`, standing for a 2025 widow with a 10-year-old child): head of household
  computes, with line 12e $23,625 and line 16 $14,378. On a joint return line 12e would be the $31,500 joint standard
  deduction, with joint rates. The status, and every amount from line 12e on, is wrong.
- **Not introduced.** The old question had the same words "unmarried ... at the end of 2025". The new text did not
  address it. The household cited pages (i1040gi pp. 14, 15; p501 pp. 8, 9, 11) do not include p501 p. 6 or i1040gi
  p. 13, so no review was shown the rule.
- **Minimal fix (not applied).** Add to `household.unmarried`: "If your spouse died in 2025, you are considered married for
  the whole year: answer No." Cite p501 p. 6. Sibling: `f1040.status` single has no check for the same filer (i1040gi
  p. 13). That is f1040's, which another adjudicator holds; it is noted here only as the sibling.

### P2. A filer divorced during 2025 in a community property state computes with no screen (completeness household#4). Medium if reached.

- **Source.** i1040gi p. 23: "If you and your spouse lived in a community property state, you must usually follow state law
  to determine what is community income and what is separate income. For details, see Form 8958 and Pub. 555."
- **Defect.** `household.community_property` is asked of every filer not filing jointly. The only gates are
  `hoh_community_property` (married at the end of 2025, head of household; the owner's decision 10,
  `amb.2025.hoh_community_property`) and `rdp_community_property`. A filer whose marriage ended in 2025 after living
  with the spouse in a community property state computes from the income entered.
- **Witness** (`W5`, `audit.household.single_community_property`: single, `community_property` yes, `rdp` no): line 1a
  $215,300, line 16 $40,919, no refusal. Under state law, the income earned while married may be half the former
  spouse's (and half of the former spouse's may be the filer's).
- **Uncertainty.** Whether any income is community turns on state law (dates of separation), which is not archived
  (Pub. 555 is not archived). The owner's decision covered only the married head of household.
- **Proposed handling.** An owner's decision. Either extend the gate to "lived in a community property state with a
  spouse at any time in 2025 and not filing jointly", or register the computed reading.

## Low (for TASKS)

None new. The two predating lows this round touches already have rows: the kidnapped-child timing on `dependent.kidnapped`
(T-104) and the TANF sentence still due on `dependent.parent_home_paid` (T-111).

## Observations (not findings)

- **Condition 3 of `household.unmarried`** (a nonresident alien spouse) is correct but has no computed path:
  `scope.other_income` refuses any return where "you or your spouse" had nonresident alien status in 2025.
- **The transcription comparison does not see input wording.** `household.unmarried`, `qss_eligible` and `home_cost` are
  inputs, so the household pass changed no compared expression. Every transcription difference this round comes from the
  replies, and the uncapped reruns reproduce the recorded counts exactly. Only the Claude render and completeness
  household#3 read the new words, and both found F1.
- **The deepseek reply's hoh_fails and qss_fails**, AGREE in T-091 round 2, now drop `f1040.status` again (model errors).
  The Claude reply's hsa_both is new and cyclic (model error).
