# Proposed finding — household

## household.hoh_fails: the death-year rule for the head of household qualifying person is defaulted

**Line.** `household.hoh_fails` (gate on Form 1040 line 12e), through `dependent.hoh_test2`
(`dependent.lived_half`, from the input `dependent.months`) and `dependent.hoh_test1` (the input
`dependent.parent_home_paid`). The open triage difference in the Claude log (project-refuses on
`audit.household.hoh_community_property`) is the owner's choice `amb.2025.hoh_community_property`
and is not part of this finding. The candidate reused `dependent.hoh_test1` and `dependent.hoh_test2`,
so its review never tested them (the BUG-0146 gap). This finding comes from checking those lines
against the source.

**Source.**
- i1040gi p. 15 (the "Exception to time lived with you" paragraph continued from p. 14): "If the person
  for whom you kept up a home was born or died in 2025, you still may be able to file as head of
  household. If the person is your qualifying child, the child must have lived with you for more than
  half the part of the year the child was alive. If the person is anyone else, see Pub. 501."
- p501 p. 9, Death or birth: "To qualify you for head of household filing status, the qualifying person
  (as defined in Table 4) must be one of the following. • Your qualifying child or qualifying relative
  who lived with you for more than half the part of the year they were alive. • Your parent for whom
  you paid, for the entire part of the year your parent was alive, more than half the cost of keeping
  up the home your parent lived in." The same page has a worked example: a parent who died on
  September 2, whose apartment upkeep the filer paid over half of until her death, qualifies the filer
  as head of household.

**What the project does.** The `dependent.months` question tells the filer: "for any other person born
or who died in 2025 ... enter 12 only if your home was their home for the entire time they were alive
... and 0 otherwise". That is the all-year rule for a qualifying relative who is a member of the
household (i1040gi p. 21). Applied to head of household Test 2, it turns a relative who lived with
the filer for more than half, but not all, of the part of 2025 they were alive into 0 months, so
`dependent.lived_half` is false. The Test 1 question `dependent.parent_home_paid` asks about the
parent's main home "for all of 2025". A filer whose parent died in 2025 answers it no, though Pub. 501
asks only about the part of the year the parent was alive.

**Witnesses.** These were constructed from fixture `stage8.hoh.parent.test1` (single, head of household,
a dependent parent, wages $120,000) and evaluated with the project engine (`engine/dist/eval.js`).

| case | changed inputs | project | source |
| --- | --- | --- | --- |
| Test 2: parent who died in 2025 and lived with the filer more than half, but not all, of her life that year | `household.home_cost` true, `dependent[parent].months` 0 (as instructed), `dependent[parent].parent_home_paid` false | `household.hoh_fails` true; `f1040.line12e` refused ("Head of household is checked but the tests are not met") | qualifying person (p501 p. 9, first bullet); with `months` 7 the same return computes line 12e $23,625.00 |
| Test 1: parent who lived alone and died in 2025, filer paid over half her upkeep until death | `dependent[parent].parent_home_paid` false (the literal answer to "for all of 2025"), `household.home_cost` false | `household.hoh_fails` true; line 12e refused | qualifying person (p501 p. 9, second bullet and example); the unchanged fixture (answer yes) computes $23,625.00 |

**Why the project is wrong.** The return is reachable: a head of household filer whose dependent
parent or other relative died during 2025. The project's questions instruct an answer that fails the
test the archived Pub. 501 says is met, and the return is refused with a message that the tests are not
met. This is an answer the source needs (the person lived with you more than half of the part of the
year they were alive, or you paid the parent's upkeep for the entire part of the year they were alive)
replaced by a stricter default.

**Proposed minimal fix (not applied).**
1. `forms/2025/dependent.yaml`, `dependent.months` source: keep the qualifying-child sentence. Split
   the "any other person" sentence into two cases. For a person entered as `household_member` or
   `other` (or `sibling_descendant` claimed only as a household member), keep "enter 12 only if your
   home was their home for the entire time they were alive ..., and 0 otherwise". For any other
   relative, use "enter 12 if your home was their home for the entire time they were alive, 7 if for
   more than half but not all of that time, and 0 otherwise". Cite p501 p. 9, Death or birth. Both
   readers stay correct: `dependent.qr_relationship` tests `months == 12` only for the
   household-member kinds, and `dependent.lived_half` (`months > 6`) is what Test 2 reads.
2. `dependent.parent_home_paid` source: change "for all of 2025" to "for all of 2025 (or, if your parent
   died in 2025, for the entire part of 2025 your parent was alive)", citing p501 p. 9.
3. Add a regression fixture for each witness above, expecting line 12e $23,625.00, with the p501 p. 9
   quotation as evidence.

A born-in-2025 non-child relative is the mirror case (the same p501 bullet); the same wording covers it.
