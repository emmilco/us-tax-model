# Fix round 2 findings: household (2026-10-30)

Proposed only; nothing applied.

## F1: The qualifying surviving spouse question leaves out the kidnapped-child rule

- **Line:** `household.qss_eligible` (the question text), and so `household.qss_fails` refusing at `f1040.line12e`
  (BUG-0219).
- **Source:** i1040gi p. 15, Qualifying Surviving Spouse, Exception to time lived with you: "Temporary absences by you
  or the child for special circumstances ... count as time lived in the home. Also see Kidnapped child, later, under Who
  Qualifies as Your Dependent, if applicable." i1040gi p. 21, Kidnapped child: "you may be able to take the child into
  account in determining your eligibility for head of household or qualifying surviving spouse filing status". p501
  p. 11, Kidnapped child: "You may be eligible to file as a qualifying surviving spouse even if the child who qualifies
  you for this filing status has been kidnapped. You can claim qualifying surviving spouse filing status if all the
  following statements are true. 1. The child is presumed by law enforcement authorities to have been kidnapped by
  someone who isn't a member of your family or the child's family. 2. In the year of the kidnapping, the child lived
  with you for more than half the part of the year before the kidnapping. ... 4. You would have qualified for qualifying
  surviving spouse filing status if the child had not been kidnapped."
- **Defect:** Test 3 of the question lists temporary absences and the birth, death and adoption exceptions, but not the
  kidnapped-child exception. A surviving spouse whose qualifying child was presumed kidnapped meets the status under
  p501 p. 11. Reading the question literally, that filer answers No to test 3 and is refused with the remedy "the tests
  are not met", which is not true. The question is narrower than its source.
- **Witness:** stage21.pending1.qss_valid_computes (qss, a daughter who lived with the filer all year). As the
  fixture stands, line 12e is $31,500.00 and line 24 $686.00. With `household.qss_eligible` false, the literal
  answer for a kidnapped child, lines 12e, 16 and 24 are refused at `household.qss_fails`. With the child entered
  and `dependent[daughter].kidnapped` true, line 12e is $31,500.00 and line 24 is refused at
  `dependent[daughter].kidnapped`.
- **Severity:** low. The case ends in a refusal on every path, because the tool refuses kidnapped children
  through `dependent.kidnapped` (BUG-0234), so no wrong amount is computed. What is wrong is which refusal fires and
  what it tells the filer. A child who is not entered as a dependent (for example one with gross income of $5,200 or
  more) is reached only through this question.
- **Minimal proposed fix:** Add to test 3 of `household.qss_eligible`: "(if the child was presumed by law enforcement
  authorities to have been kidnapped by someone who isn't a member of your family or the child's family, answer No:
  the kidnapped-child rule of Pub. 501 is outside this tool)". Extend the `household.qss_fails` remedy at
  `f1040.line12e` with "or the qualifying child was presumed kidnapped (Pub. 501, outside this tool)", and cite
  p501 p. 11. Regression: the witness above with the question answered No, expecting the refusal with the new remedy.

## Notes (not findings)

- The `household.qss_fails` remedy says "a child or stepchild (not a foster child) you can claim as a dependent". The
  question, following p. 15 test 2, also accepts a child you could claim except for the child's $5,200 gross income,
  the child's joint return, or your being claimable. Only the remedy wording is narrower; the gate is not.
- The gate trusts the filer's answer. A qss return whose only entered child lived with the filer 5 months, with the
  question answered Yes, computes (scenario on the same fixture). The source allows a qualifying child who is not
  entered (p. 15, "If the child isn't claimed as your dependent, enter the child's name"), so no entry cross-check is
  required. Such a return carries contradictory answers.
- `household.rdp_community_property` was checked against i1040gi p. 23, p525 p. 24 ("Registered domestic partners
  (RDPs) domiciled in community property states") and p501 p. 6 (registered domestic partners are not married for
  federal tax). It refuses a partner in a community property state on single, head of household and qss returns, and
  computes when either answer is No. It is neither wider nor narrower than the source, apart from a harmless
  over-refusal: the community property question asks "at any time in 2025", not about domicile.
- The ambiguity register's `amb.2025.hoh_community_property` reason still says a registered domestic partner "is not
  asked and is a gap to note"; BUG-0220 closed that gap. The register is stale testimony there and should be updated
  when it is next edited.
