# IRA Deduction Worksheet — Schedule 1, Line 20

- Document: `ira` (worksheet, tax year 2025)
- Note: Columns "Your IRA" and "Spouse's IRA" (a joint return); each column's facts and lines 2, 6, 7, 11 and 12 are that person's (person.ira_*), and lines 3 to 5 and 8 to 10 are figured once for the return. Contributions to both a traditional and a Roth IRA on a joint return, line 10 under the Kay Bailey Hutchison amounts, excess or recharacterized contributions, nonqualified deferred compensation, fellowships not on a Form W-2, reservist repayments, difficulty of care payments, nontaxable combat pay, nondeductible contributions with a 2025 distribution or conversion, and the election to deduct less than the most you can are refused. A placeholder stands for each Schedule 1 line another part of the stage computes (2a, 18, 19a, 25).

## (helper) — `ira.zero`

- **Authored helper label:** Zero
- **Encoded (NonNegDollars):** Enter $0 (sales.zero).
- Expr: `{"op":"param","ref":"sales.zero"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.joint`

- **Authored helper label:** Married filing jointly
- **Encoded (Bool):** f1040 line Filing Status = 'mfj'
- Expr: `{"eq":["f1040.status",{"const":"mfj"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, "If married filing jointly, was your spouse covered by a retirement plan?" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.joint_type`

- **Authored helper label:** Married filing jointly or qualifying surviving spouse
- **Encoded (Bool):** (f1040 line Filing Status = 'mfj' or f1040 line Filing Status = 'qss')
- Expr: `{"any":[{"eq":["f1040.status",{"const":"mfj"}],"op":"test"},{"eq":["f1040.status",{"const":"qss"}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 6, "If married filing jointly or qualifying surviving spouse" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.contrib_total`

- **Authored helper label:** Traditional IRA contributions for 2025 on this return (you and your spouse)
- **Encoded (NonNegDollars):** Add person.ira_contrib over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_contrib","op":"sum_over"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 11 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.roth_total`

- **Authored helper label:** Roth IRA contributions for 2025 on this return (you and your spouse)
- **Encoded (NonNegDollars):** Add person.sav_roth_if_ira_owner over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.sav_roth_if_ira_owner","op":"sum_over"}`
- Cite: [i1040gi] p. 95, Line 20, "You can’t deduct contributions to a Roth IRA" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.any_trad`

- **Authored helper label:** Anyone on the return made traditional IRA contributions for 2025
- **Encoded (Bool):** helper "Traditional IRA contributions for 2025 on this return (you and your spouse)" > $0 (sales.zero)
- Expr: `{"gt":["ira.contrib_total",{"param":"sales.zero"}],"op":"test"}`
- Cite: [i1040gi] p. 95, Line 20, "If you made contributions to a traditional IRA for 2025, you may be able to take an IRA deduction" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.cov_count`

- **Authored helper label:** Number of persons on the return covered by a retirement plan
- **Encoded (Count):** Add person.one over every confirmed person entry for which helper "Covered by a retirement plan (worksheet line 1a or 1b for this person)" = true, within the current person when parent-bound. An unanswered roster is unknown.
- Interpretation: amb.2025.ira_covered
- Expr: `{"collection":"person","field":"person.one","op":"sum_over","where":{"eq":["person.ira_cov",{"const":true}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 1 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.anyone_covered`

- **Authored helper label:** You (or, on a joint return, your spouse) were covered by a retirement plan, or, married filing separately, are considered covered through your spouse (Yes on line 1a or 1b)
- **Encoded (Bool):** (helper "Number of persons on the return covered by a retirement plan" > 0 (a count) or helper "Married filing separately and considered covered by a retirement plan through your spouse (asked only when you made traditional IRA contributions, were not covered yourself and lived with your spouse at some time in 2025; otherwise no)" = true)
- Expr: `{"any":[{"gt":["ira.cov_count",{"const":0,"type":"Count"}],"op":"test"},{"eq":["ira.mfs_spouse_covered_if_asked",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, "If you checked “No” on line 1a (and “No” on line 1b if married filing jointly), skip lines 2 through 6" and "Otherwise, go to line 2"; p. 96, Married persons filing separately, "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.mfs_cov_matters`

- **Authored helper label:** Whether the spouse's coverage can matter on this return (traditional IRA contributions, married filing separately, you not covered, and you lived with your spouse at some time in 2025)
- **Encoded (Bool):** Choose — [helper "Anyone on the return made traditional IRA contributions for 2025" = true → helper "Married filing separately, you not covered by a retirement plan, and you lived with your spouse at some time in 2025"] [helper "Anyone on the return made traditional IRA contributions for 2025" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.any_trad",{"const":true}],"op":"test"},"then":"ira.mfs_cov_matters_trad"},{"guard":{"eq":["ira.any_trad",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [i1040gi] p. 96, Married persons filing separately, "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.mfs_cov_matters_trad`

- **Authored helper label:** Married filing separately, you not covered by a retirement plan, and you lived with your spouse at some time in 2025
- **Encoded (Bool):** household helper "Filing status married filing separately" = true and helper "You were covered by a retirement plan (1 if Yes)" = 0 (a count) and household helper "Married filing separately, and you lived apart from your spouse for all of 2025" = false
- Expr: `{"all":[{"eq":["household.mfs",{"const":true}],"op":"test"},{"eq":["ira.cov_you",{"const":0,"type":"Count"}],"op":"test"},{"eq":["household.mfs_apart_all_year",{"const":false}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 96, Married persons filing separately, "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.mfs_spouse_covered`

- **Authored helper label:** Was your husband or wife covered by a retirement plan at work in 2025?
- **Encoded (Bool):** Input — Was your husband or wife covered by a retirement plan at work or through self-employment in 2025 (a pension, profit-sharing or 401(k), annuity, SEP, SIMPLE or other employer plan), even if they were not vested in it?
- Interpretation: amb.2025.ira_mfs_spouse_covered
- Expr: `{"op":"input","source":"Was your husband or wife covered by a retirement plan at work or through self-employment in 2025 (a pension, profit-sharing or 401(k), annuity, SEP, SIMPLE or other employer plan), even if they were not vested in it?"}`
- Cite: [i1040gi] p. 96, Married persons filing separately, "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025"; p. 96, Were You Covered by a Retirement Plan?, "profit-sharing (including 401(k)), annuity, SEP, SIMPLE, etc.) at work or through self-employment" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.mfs_spouse_covered_if_asked`

- **Authored helper label:** Married filing separately and considered covered by a retirement plan through your spouse (asked only when you made traditional IRA contributions, were not covered yourself and lived with your spouse at some time in 2025; otherwise no)
- **Encoded (Bool):** Choose — [helper "Whether the spouse's coverage can matter on this return (traditional IRA contributions, married filing separately, you not covered, and you lived with your spouse at some time in 2025)" = true → helper "Was your husband or wife covered by a retirement plan at work in 2025?"] [helper "Whether the spouse's coverage can matter on this return (traditional IRA contributions, married filing separately, you not covered, and you lived with your spouse at some time in 2025)" = false → helper "Year parameter household.no (false)"]
- Interpretation: amb.2025.ira_mfs_spouse_covered
- Expr: `{"alternatives":[{"guard":{"eq":["ira.mfs_cov_matters",{"const":true}],"op":"test"},"then":"ira.mfs_spouse_covered"},{"guard":{"eq":["ira.mfs_cov_matters",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [i1040gi] p. 96, Married persons filing separately, "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.lines2to6`

- **Authored helper label:** Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)
- **Encoded (Bool):** helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "You (or, on a joint return, your spouse) were covered by a retirement plan, or, married filing separately, are considered covered through your spouse (Yes on line 1a or 1b)" = true
- Expr: `{"all":[{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"eq":["ira.anyone_covered",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, "skip lines 2 through 6" and "Otherwise, go to line 2" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.cov_gate`

- **Authored helper label:** Social security benefits, traditional IRA contributions for 2025, and you or your spouse covered by a retirement plan
- **Encoded (Bool):** ssb helper "Any social security benefits (otherwise the worksheet is not needed)" = true and helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "You (or, on a joint return, your spouse) were covered by a retirement plan, or, married filing separately, are considered covered through your spouse (Yes on line 1a or 1b)" = true
- Interpretation: amb.2025.ira_ssb_copy
- Expr: `{"all":[{"eq":["ssb.has_benefits",{"const":true}],"op":"test"},{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"eq":["ira.anyone_covered",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 31, Lines 6a and 6b, Exception (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.cov_you`

- **Authored helper label:** You were covered by a retirement plan (1 if Yes)
- **Encoded (Count):** Add person.one over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer' and helper "Covered by a retirement plan (worksheet line 1a or 1b for this person)" = true, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.one","op":"sum_over","where":{"all":[{"eq":["person.role",{"const":"taxpayer"}],"op":"test"},{"eq":["person.ira_cov",{"const":true}],"op":"test"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 1a (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.cov_spouse`

- **Authored helper label:** Your spouse was covered by a retirement plan (1 if Yes)
- **Encoded (Count):** Add person.one over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse' and helper "Covered by a retirement plan (worksheet line 1a or 1b for this person)" = true, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.one","op":"sum_over","where":{"all":[{"eq":["person.role",{"const":"spouse"}],"op":"test"},{"eq":["person.ira_cov",{"const":true}],"op":"test"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 1b (2025; printed date 2026-02-25; sha256 482e9c48)

## 1a — `ira.line1a`

- **IRS:** Were you covered by a retirement plan (see Were You Covered by a Retirement Plan)?
- **Encoded (Bool):** helper "Anyone on the return made traditional IRA contributions for 2025" = true and (helper "You were covered by a retirement plan (1 if Yes)" > 0 (a count) or helper "Married filing separately and considered covered by a retirement plan through your spouse (asked only when you made traditional IRA contributions, were not covered yourself and lived with your spouse at some time in 2025; otherwise no)" = true)
- Expr: `{"all":[{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"any":[{"gt":["ira.cov_you",{"const":0,"type":"Count"}],"op":"test"},{"eq":["ira.mfs_spouse_covered_if_asked",{"const":true}],"op":"test"}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 1a, "Were you covered by a retirement plan (see Were You Covered by a Retirement Plan)?"; p. 96, Married persons filing separately, "you are considered covered by a plan unless you lived apart from your spouse for all of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## 1b — `ira.line1b`

- **IRS:** If married filing jointly, was your spouse covered by a retirement plan?
- **Encoded (Bool):** helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "Your spouse was covered by a retirement plan (1 if Yes)" > 0 (a count)
- Expr: `{"all":[{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"gt":["ira.cov_spouse",{"const":0,"type":"Count"}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 1b, "If married filing jointly, was your spouse covered by a retirement plan?" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line2a_sum`

- **Authored helper label:** Line 2, your column
- **Encoded (NonNegDollars):** Add person.ira_line2 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line2","op":"sum_over","where":{"eq":["person.role",{"const":"taxpayer"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 2 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line2b_sum`

- **Authored helper label:** Line 2, your spouse's column
- **Encoded (NonNegDollars):** Add person.ira_line2 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line2","op":"sum_over","where":{"eq":["person.role",{"const":"spouse"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 2 (2025; printed date 2026-02-25; sha256 482e9c48)

## 2a — `ira.line2a`

- **IRS:** Enter the amount shown below that applies to you (your IRA)
- **Encoded (NonNegDollars):** Choose — [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = true → helper "Line 2, your column"] [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.lines2to6",{"const":true}],"op":"test"},"then":"ira.line2a_sum"},{"guard":{"eq":["ira.lines2to6",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 2, "Enter the amount shown below that applies to you" (2025; printed date 2026-02-25; sha256 482e9c48)

## 2b — `ira.line2b`

- **IRS:** Enter the amount shown below that applies to you (your spouse's IRA)
- **Encoded (NonNegDollars):** Choose — [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = true → helper "Line 2, your spouse's column"] [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.lines2to6",{"const":true}],"op":"test"},"then":"ira.line2b_sum"},{"guard":{"eq":["ira.lines2to6",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 2, "Married filing jointly, enter $146,000 in both columns" (2025; printed date 2026-02-25; sha256 482e9c48)

## 3 — `ira.line3`

- **IRS:** Enter the amount from Form 1040 or 1040-SR, line 9
- **Encoded (Dollars):** Enter the amount from f1040 line 9.
- Expr: `{"from":"f1040.line9","op":"copy"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 3, "Enter the amount from Form 1040 or 1040-SR, line 9" (2025; printed date 2026-02-25; sha256 482e9c48)

## 4 — `ira.line4`

- **IRS:** Enter the total of the amounts from Schedule 1, lines 11 through 19a, plus 23 and 25
- **Encoded (NonNegDollars):** Add s1 line 11, s1 line 13, s1 line 15, s1 line 16, s1 line 17, s1 line 18, s1 line 19a, and s1 line 25.
- Expr: `{"of":["s1.line11","s1.line13","s1.line15","s1.line16","s1.line17","s1.line18","s1.line19a","s1.line25"],"op":"sum"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 4, "Enter the total of the amounts from Schedule 1, lines 11 through 19a, plus 23 and 25" (lines 12, 14 and 23 are outside this tool and refused by scope.schedule1) (2025; printed date 2026-02-25; sha256 482e9c48)

## 5 — `ira.line5`

- **IRS:** Subtract line 4 from line 3. If married filing jointly, enter the result in both columns
- **Encoded (Dollars):** Subtract line 4 from line 3.
- Expr: `{"from":"ira.line3","op":"subtract","take":"ira.line4"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 5, "Subtract line 4 from line 3. If married filing jointly, enter the result in both columns" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line6a_sum`

- **Authored helper label:** Line 6, your column
- **Encoded (NonNegDollars):** Add person.ira_line6 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line6","op":"sum_over","where":{"eq":["person.role",{"const":"taxpayer"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 6 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line6b_sum`

- **Authored helper label:** Line 6, your spouse's column
- **Encoded (NonNegDollars):** Add person.ira_line6 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line6","op":"sum_over","where":{"eq":["person.role",{"const":"spouse"}],"op":"test"}}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 6 (2025; printed date 2026-02-25; sha256 482e9c48)

## 6a — `ira.line6a`

- **IRS:** Is the amount on line 5 less than the amount on line 2? If yes, subtract line 5 from line 2 (your IRA); if no, none of your IRA contributions are deductible
- **Encoded (NonNegDollars):** Choose — [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = true → helper "Line 6, your column"] [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.lines2to6",{"const":true}],"op":"test"},"then":"ira.line6a_sum"},{"guard":{"eq":["ira.lines2to6",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 6, "Is the amount on line 5 less than the amount on line 2?" and "Subtract line 5 from line 2 in each column" (2025; printed date 2026-02-25; sha256 482e9c48)

## 6b — `ira.line6b`

- **IRS:** Is the amount on line 5 less than the amount on line 2? If yes, subtract line 5 from line 2 (your spouse's IRA)
- **Encoded (NonNegDollars):** Choose — [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = true → helper "Line 6, your spouse's column"] [helper "Lines 2 through 6 are completed (traditional IRA contributions, and someone is covered by a retirement plan)" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.lines2to6",{"const":true}],"op":"test"},"then":"ira.line6b_sum"},{"guard":{"eq":["ira.lines2to6",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, line 6, "Subtract line 5 from line 2 in each column" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line7a_sum`

- **Authored helper label:** Line 7, your column
- **Encoded (NonNegDollars):** Add person.ira_line7 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line7","op":"sum_over","where":{"eq":["person.role",{"const":"taxpayer"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 7 (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.line7b_sum`

- **Authored helper label:** Line 7, your spouse's column
- **Encoded (NonNegDollars):** Add person.ira_line7 over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_line7","op":"sum_over","where":{"eq":["person.role",{"const":"spouse"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 7 (2025; printed date 2026-02-25; sha256 482e9c48)

## 7a — `ira.line7a`

- **IRS:** Multiply line 6a by the percentage that applies to you, increased to a multiple of $10 and at least $200 (or the applicable amount, when lines 2 through 6 are skipped or line 6 is at or above the threshold) (your IRA)
- **Encoded (NonNegDollars):** Choose — [helper "Anyone on the return made traditional IRA contributions for 2025" = true → helper "Line 7, your column"] [helper "Anyone on the return made traditional IRA contributions for 2025" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.any_trad",{"const":true}],"op":"test"},"then":"ira.line7a_sum"},{"guard":{"eq":["ira.any_trad",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 7, "Multiply lines 6a and 6b by the percentage below that applies to you" (2025; printed date 2026-02-25; sha256 482e9c48)

## 7b — `ira.line7b`

- **IRS:** Multiply line 6b by the percentage that applies to you, increased to a multiple of $10 and at least $200 (or the applicable amount) (your spouse's IRA)
- **Encoded (NonNegDollars):** Choose — [helper "Anyone on the return made traditional IRA contributions for 2025" = true → helper "Line 7, your spouse's column"] [helper "Anyone on the return made traditional IRA contributions for 2025" = false → helper "Zero"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.any_trad",{"const":true}],"op":"test"},"then":"ira.line7b_sum"},{"guard":{"eq":["ira.any_trad",{"const":false}],"op":"test"},"then":"ira.zero"}],"op":"choose"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 7, "Multiply lines 6a and 6b by the percentage below that applies to you" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.wages`

- **Authored helper label:** Wages, salaries, tips, etc. (box 1 of the Forms W-2 of you and your spouse)
- **Encoded (NonNegDollars):** Add person.box1 over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.box1","op":"sum_over"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 8, "Wages, salaries, tips, etc. Generally, this is the amount reported in box 1 of Form W-2" (2025; printed date 2026-02-25; sha256 482e9c48)

## 8 — `ira.line8`

- **IRS:** Enter the total of your (and your spouse's if filing jointly): wages, salaries, tips, etc.; alimony and separate maintenance payments reported on Schedule 1, line 2a; and nontaxable combat pay
- **Encoded (NonNegDollars):** Add helper "Wages, salaries, tips, etc. (box 1 of the Forms W-2 of you and your spouse)", f1040 line 1b, f1040 line 1c, f1040 line 1g, and s1 line 2a.
- Expr: `{"of":["ira.wages","f1040.line1b","f1040.line1c","f1040.line1g","s1.line2a"],"op":"sum"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 8, "Enter the total of your (and your spouse’s if filing jointly)" and "Wages, salaries, tips, etc. Generally, this is the amount reported in box 1 of Form W-2"; p590a p. 6, What Is Compensation?, "Wages, salaries, tips, professional fees, bonuses, and other amounts you receive for providing personal services are compensation" (household employee wages, unreported tips and Form 8919 wages, Form 1040 lines 1b, 1c and 1g, are added, and strike benefits and disability pensions on line 1h, not paid for services, are not, while nontaxable combat pay is refused by ira.combat_gate) (2025; printed date 2026-02-25; sha256 482e9c48)

## 9 — `ira.line9`

- **IRS:** Enter the earned income you (and your spouse if filing jointly) received as a self-employed individual or a partner, minus any deductions on Schedule 1, lines 15 and 16. If zero or less, enter -0-
- **Encoded (NonNegDollars):** Add person.ira_se over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- **Refusal:** when ira.se_capital_gate is true, cannot complete IRA compensation from self-employment (Pub. 590-A). Self-employment income counts as IRA compensation only where your personal services are a material income-producing factor; Schedule C income mainly from investments or property is outside this tool. Cite: [p590a] pp. 6–7, Self-employment income, "earnings from your trade or business (provided your personal services are a material income-producing factor)" (2025; sha256 ca0e4287)
- Interpretation: amb.2025.ira_se_floor
- Expr: `{"collection":"person","field":"person.ira_se","op":"sum_over"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 9, "Enter the earned income you (and your spouse if filing jointly) received as a self-employed individual or a partner" and "If zero or less, enter -0-" (2025; printed date 2026-02-25; sha256 482e9c48)

## 10 — `ira.line10`

- **IRS:** Add lines 8 and 9
- **Encoded (NonNegDollars):** Add line 8 and line 9.
- Expr: `{"of":["ira.line8","ira.line9"],"op":"sum"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 10, "Add lines 8 and 9" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.age50_count`

- **Authored helper label:** Number of spouses age 50 or older at the end of 2025
- **Encoded (Count):** Add person.one over every confirmed person entry for which helper "Age 50 or older at the end of 2025" = true, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.one","op":"sum_over","where":{"eq":["person.ira_age50",{"const":true}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "($15,000 if one spouse is age 50 or older at the end of 2025; $16,000 if both spouses are age 50 or older at the end of 2025)" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.kbh_none`

- **Authored helper label:** $14,000
- **Encoded (NonNegDollars):** Enter $14,000 (ira.kbh_none).
- Expr: `{"op":"param","ref":"ira.kbh_none"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "If married filing jointly and line 10 is less than $14,000" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.kbh_one`

- **Authored helper label:** $15,000
- **Encoded (NonNegDollars):** Enter $15,000 (ira.kbh_one).
- Expr: `{"op":"param","ref":"ira.kbh_one"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "($15,000 if one spouse is age 50 or older at the end of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.kbh_both`

- **Authored helper label:** $16,000
- **Encoded (NonNegDollars):** Enter $16,000 (ira.kbh_both).
- Expr: `{"op":"param","ref":"ira.kbh_both"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "$16,000 if both spouses are age 50 or older at the end of 2025)" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.kbh_amount`

- **Authored helper label:** The amount in the caution below line 10 ($14,000; $15,000 if one spouse is age 50 or older; $16,000 if both are)
- **Encoded (NonNegDollars):** Choose — [helper "Number of spouses age 50 or older at the end of 2025" ≥ 0 (a count) and helper "Number of spouses age 50 or older at the end of 2025" < 1 (a count) → helper "$14,000"] [helper "Number of spouses age 50 or older at the end of 2025" ≥ 1 (a count) and helper "Number of spouses age 50 or older at the end of 2025" < 2 (a count) → helper "$15,000"] [helper "Number of spouses age 50 or older at the end of 2025" ≥ 2 (a count) → helper "$16,000"]
- Expr: `{"alternatives":[{"guard":{"all":[{"ge":["ira.age50_count",{"const":0,"type":"Count"}],"op":"test"},{"lt":["ira.age50_count",{"const":1,"type":"Count"}],"op":"test"}],"op":"test"},"then":"ira.kbh_none"},{"guard":{"all":[{"ge":["ira.age50_count",{"const":1,"type":"Count"}],"op":"test"},{"lt":["ira.age50_count",{"const":2,"type":"Count"}],"op":"test"}],"op":"test"},"then":"ira.kbh_one"},{"guard":{"ge":["ira.age50_count",{"const":2,"type":"Count"}],"op":"test"},"then":"ira.kbh_both"}],"op":"choose"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "If married filing jointly and line 10 is less than $14,000 ($15,000 if one spouse is age 50 or older at the end of 2025; $16,000 if both spouses are age 50 or older at the end of 2025)" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.kbh_short`

- **Authored helper label:** Married filing jointly with traditional or Roth IRA contributions and line 10 less than the amount in the caution
- **Encoded (Bool):** helper "Anyone on the return made traditional or Roth IRA contributions for 2025" = true and helper "Married filing jointly" = true and line 10 < helper "The amount in the caution below line 10 ($14,000; $15,000 if one spouse is age 50 or older; $16,000 if both are)"
- Expr: `{"all":[{"eq":["ira.any_contrib",{"const":true}],"op":"test"},{"eq":["ira.joint",{"const":true}],"op":"test"},{"lt":["ira.line10","ira.kbh_amount"],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, Caution, "stop here and use the worksheet in Pub. 590-A to figure your IRA deduction" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.both_kinds`

- **Authored helper label:** A joint return on which you or your spouse made contributions to both a traditional IRA and a Roth IRA for 2025
- **Encoded (Bool):** helper "Married filing jointly" = true and helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "Roth IRA contributions for 2025 on this return (you and your spouse)" > $0 (sales.zero)
- Interpretation: amb.2025.ira_both_kinds
- Expr: `{"all":[{"eq":["ira.joint",{"const":true}],"op":"test"},{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"gt":["ira.roth_total",{"param":"sales.zero"}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 95, Line 20, "If you are filing a joint return and you or your spouse made contributions to both a traditional IRA and a Roth IRA for 2025, don’t use the IRA Deduction Worksheet in these instructions" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.all_total`

- **Authored helper label:** Traditional and Roth IRA contributions for 2025 on this return
- **Encoded (NonNegDollars):** Add helper "Traditional IRA contributions for 2025 on this return (you and your spouse)" and helper "Roth IRA contributions for 2025 on this return (you and your spouse)".
- Expr: `{"of":["ira.contrib_total","ira.roth_total"],"op":"sum"}`
- Cite: [i8606] p. 5, Overall Contribution Limit for Traditional and Roth IRAs, "your limit on contributions to traditional and Roth IRAs is generally the smaller of $7,000 ($8,000 if age 50 or older at the end of 2025) or your taxable compensation" (2025; sha256 735fb7ae)

## (helper) — `ira.any_contrib`

- **Authored helper label:** Anyone on the return made traditional or Roth IRA contributions for 2025
- **Encoded (Bool):** helper "Traditional and Roth IRA contributions for 2025 on this return" > $0 (sales.zero)
- Expr: `{"gt":["ira.all_total",{"param":"sales.zero"}],"op":"test"}`
- Cite: [i8606] p. 5, Overall Contribution Limit for Traditional and Roth IRAs, "your limit on contributions to traditional and Roth IRAs is generally the smaller of $7,000 ($8,000 if age 50 or older at the end of 2025) or your taxable compensation" (2025; sha256 735fb7ae)

## (gate) — `ira.over_comp`

- **Authored helper label:** Traditional and Roth IRA contributions for 2025 more than the compensation on line 10
- **Encoded (Bool):** helper "Anyone on the return made traditional or Roth IRA contributions for 2025" = true and helper "Traditional and Roth IRA contributions for 2025 on this return" > line 10
- Expr: `{"all":[{"eq":["ira.any_contrib",{"const":true}],"op":"test"},{"gt":["ira.all_total","ira.line10"],"op":"test"}],"op":"test"}`
- Cite: [p590a] p. 35, Excess Contributions, "Generally, an excess contribution is the amount contributed to your traditional IRAs for the year that is more than the smaller of: • $7,000 ($8,000 if you are age 50 or older), or • Your taxable compensation for the year" (2025; sha256 ca0e4287)

## (helper) — `ira.roth_magi`

- **Authored helper label:** Modified AGI for Roth IRA purposes, taken as line 5 (Form 1040 line 11a with the IRA and student loan interest deductions added back), without subtracting Roth conversions or plan rollovers to a Roth IRA
- **Encoded (Dollars):** Enter the amount from line 5.
- Expr: `{"from":"ira.line5","op":"copy"}`
- Cite: [i8606] p. 4, Modified AGI for Roth IRA purposes, "First, figure your AGI (2025 Form 1040, 1040-SR, or 1040-NR, line 11a)" and "Adding: a. IRA deduction from Schedule 1 (Form 1040), line 20; b. Student loan interest deduction from Schedule 1 (Form 1040), line 21" (the exclusions of Forms 8815, 8839 and 2555 it also adds are refused elsewhere; conversions and plan rollovers to a Roth IRA, which it subtracts, are not, so this can only be higher than the modified AGI) (2025; sha256 735fb7ae)

## (helper) — `ira.roth_start_joint`

- **Authored helper label:** Year parameter ira.roth_start_joint ($236,000)
- **Encoded (NonNegDollars):** Enter $236,000 (ira.roth_start_joint).
- Expr: `{"op":"param","ref":"ira.roth_start_joint"}`
- Cite: [p590a] p. 2, Modified AGI limit for Roth IRA contributions, "Your filing status is married filing jointly or qualifying surviving spouse and your modified AGI is at least $236,000" (2025; sha256 ca0e4287)

## (helper) — `ira.roth_start_other`

- **Authored helper label:** Year parameter ira.roth_start_other ($150,000)
- **Encoded (NonNegDollars):** Enter $150,000 (ira.roth_start_other).
- Expr: `{"op":"param","ref":"ira.roth_start_other"}`
- Cite: [p590a] p. 2, Modified AGI limit for Roth IRA contributions, "you didn’t live with your spouse at any time in 2025 and your modified AGI is at least $150,000" (2025; sha256 ca0e4287)

## (gate) — `ira.roth_reduced`

- **Authored helper label:** Modified AGI for Roth IRA purposes in or above the Roth phase-out range ($236,000 or more married filing jointly or qualifying surviving spouse; $150,000 or more single, head of household or married filing separately and apart all year; above zero married filing separately and living with the spouse at any time in 2025)
- **Encoded (Bool):** ((f1040 line Filing Status = 'mfj' or f1040 line Filing Status = 'qss') and helper "Modified AGI for Roth IRA purposes, taken as line 5 (Form 1040 line 11a with the IRA and student loan interest deductions added back), without subtracting Roth conversions or plan rollovers to a Roth IRA" ≥ helper "Year parameter ira.roth_start_joint ($236,000)" or (f1040 line Filing Status = 'single' or f1040 line Filing Status = 'hoh' or household helper "Married filing separately, and you lived apart from your spouse for all of 2025" = true) and helper "Modified AGI for Roth IRA purposes, taken as line 5 (Form 1040 line 11a with the IRA and student loan interest deductions added back), without subtracting Roth conversions or plan rollovers to a Roth IRA" ≥ helper "Year parameter ira.roth_start_other ($150,000)" or f1040 line Filing Status = 'mfs' and household helper "Married filing separately, and you lived apart from your spouse for all of 2025" = false and helper "Modified AGI for Roth IRA purposes, taken as line 5 (Form 1040 line 11a with the IRA and student loan interest deductions added back), without subtracting Roth conversions or plan rollovers to a Roth IRA" > $0 (sales.zero))
- Expr: `{"any":[{"all":[{"any":[{"eq":["f1040.status",{"const":"mfj"}],"op":"test"},{"eq":["f1040.status",{"const":"qss"}],"op":"test"}],"op":"test"},{"ge":["ira.roth_magi","ira.roth_start_joint"],"op":"test"}],"op":"test"},{"all":[{"any":[{"eq":["f1040.status",{"const":"single"}],"op":"test"},{"eq":["f1040.status",{"const":"hoh"}],"op":"test"},{"eq":["household.mfs_apart_all_year",{"const":true}],"op":"test"}],"op":"test"},{"ge":["ira.roth_magi","ira.roth_start_other"],"op":"test"}],"op":"test"},{"all":[{"eq":["f1040.status",{"const":"mfs"}],"op":"test"},{"eq":["household.mfs_apart_all_year",{"const":false}],"op":"test"},{"gt":["ira.roth_magi",{"param":"sales.zero"}],"op":"test"}],"op":"test"}],"op":"test"}`
- Cite: [p590a] p. 2, Modified AGI limit for Roth IRA contributions, "For 2025, your Roth IRA contribution limit is reduced (phased out) in the following situations" and "your modified AGI is more than zero"; i8606 p. 4, Maximum Roth IRA Contribution Worksheet, line 6, "If zero or less, stop here; you may not contribute to a Roth IRA for 2025" (2025; sha256 ca0e4287)

## (screen) — `ira.special`

- **Authored helper label:** One of the IRA deduction special cases applies (deferred compensation, a fellowship not on a Form W-2, a reservist repayment, difficulty of care payments)
- **Encoded (Bool):** (helper "Income from a nonqualified deferred compensation plan or a nongovernmental section 457 plan" = true or helper "Taxable non-tuition fellowship or stipend payments not reported on a Form W-2" = true or helper "A repayment to an IRA of a qualified reservist distribution (the answer to scope.reservist_repaid)" = true or helper "Difficulty of care payments used to increase the nondeductible IRA contribution limit" = true)
- Expr: `{"any":[{"eq":["ira.deferred_comp",{"const":true}],"op":"test"},{"eq":["ira.fellowship",{"const":true}],"op":"test"},{"eq":["ira.reservist_repaid",{"const":true}],"op":"test"},{"eq":["ira.care_payments",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 95, Line 20, "The income should be shown in (a) box 11 of your Form W-2, (b) box 12 of your Form W-2 with code Z, or (c) box 15 of Form 1099-MISC" and "Don’t include any repayments of qualified reservist distributions"; p590a p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes"; p590a p. 16, Difficulty of care payments (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.deferred_comp`

- **Authored helper label:** Income from a nonqualified deferred compensation plan or a nongovernmental section 457 plan
- **Encoded (Bool):** Input — Did you (or your spouse on a joint return) have income from a nonqualified deferred compensation plan or a nongovernmental section 457 plan included in box 1 of your Form W-2 or box 1 of Form 1099-NEC (it should be shown in box 11 of your Form W-2, in box 12 with code Z, or in box 15 of Form 1099-MISC, but count it even if it is not)?
- Expr: `{"op":"input","source":"Did you (or your spouse on a joint return) have income from a nonqualified deferred compensation plan or a nongovernmental section 457 plan included in box 1 of your Form W-2 or box 1 of Form 1099-NEC (it should be shown in box 11 of your Form W-2, in box 12 with code Z, or in box 15 of Form 1099-MISC, but count it even if it is not)?"}`
- Cite: [i1040gi] p. 95, Line 20, "The income should be shown in (a) box 11 of your Form W-2, (b) box 12 of your Form W-2 with code Z, or (c) box 15 of Form 1099-MISC" and "Don’t include any repayments of qualified reservist distributions"; p590a p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes"; p590a p. 16, Difficulty of care payments (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.fellowship`

- **Authored helper label:** Taxable non-tuition fellowship or stipend payments not reported on a Form W-2
- **Encoded (Bool):** Input — Did you (or your spouse on a joint return) receive taxable non-tuition fellowship or stipend payments for graduate or postdoctoral study that were not reported on a Form W-2?
- Interpretation: amb.2025.ira_fellowship
- Expr: `{"op":"input","source":"Did you (or your spouse on a joint return) receive taxable non-tuition fellowship or stipend payments for graduate or postdoctoral study that were not reported on a Form W-2?"}`
- Cite: [i1040gi] p. 95, Line 20, "The income should be shown in (a) box 11 of your Form W-2, (b) box 12 of your Form W-2 with code Z, or (c) box 15 of Form 1099-MISC" and "Don’t include any repayments of qualified reservist distributions"; p590a p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes"; p590a p. 16, Difficulty of care payments (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.reservist_repaid`

- **Authored helper label:** A repayment to an IRA of a qualified reservist distribution (the answer to scope.reservist_repaid)
- **Encoded (Bool):** scope helper "The answer to scope.reservist_repaid, asked only when the question scope.armed_forces is answered Yes (false otherwise)" = true
- Expr: `{"eq":["scope.reservist_repaid_if_armed_forces",{"const":true}],"op":"test"}`
- Cite: [i1040gi] p. 95, Line 20, "The income should be shown in (a) box 11 of your Form W-2, (b) box 12 of your Form W-2 with code Z, or (c) box 15 of Form 1099-MISC" and "Don’t include any repayments of qualified reservist distributions"; p590a p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes"; p590a p. 16, Difficulty of care payments (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.care_payments`

- **Authored helper label:** Difficulty of care payments used to increase the nondeductible IRA contribution limit
- **Encoded (Bool):** Input — Did you (or your spouse on a joint return) use difficulty of care payments (qualified foster care payments) to increase your nondeductible IRA contribution limit?
- Expr: `{"op":"input","source":"Did you (or your spouse on a joint return) use difficulty of care payments (qualified foster care payments) to increase your nondeductible IRA contribution limit?"}`
- Cite: [i1040gi] p. 95, Line 20, "The income should be shown in (a) box 11 of your Form W-2, (b) box 12 of your Form W-2 with code Z, or (c) box 15 of Form 1099-MISC" and "Don’t include any repayments of qualified reservist distributions"; p590a p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes"; p590a p. 16, Difficulty of care payments (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.se_capital`

- **Authored helper label:** Is any Schedule C income on this return from a business in which your (or your spouse's) personal services are not a material income-producing factor (for example, income mainly from investments or from property)?
- **Encoded (Bool):** Input — Is any Schedule C income on this return from a business in which your (or your spouse's) personal services are not a material income-producing factor (for example, income mainly from investments or from property)?
- Expr: `{"op":"input","source":"Is any Schedule C income on this return from a business in which your (or your spouse's) personal services are not a material income-producing factor (for example, income mainly from investments or from property)?"}`
- Cite: [p590a] pp. 6–7, Self-employment income, "earnings from your trade or business (provided your personal services are a material income-producing factor)" (2025; sha256 ca0e4287)

## (gate) — `ira.se_capital_gate`

- **Authored helper label:** Traditional IRA contributions with Schedule C income not from personal services (screen)
- **Encoded (Bool):** Choose — [helper "Anyone on the return made traditional IRA contributions for 2025" = true → helper "Schedule C income not from personal services (asked only when the return has Schedule C income; otherwise no)"] [helper "Anyone on the return made traditional IRA contributions for 2025" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.any_trad",{"const":true}],"op":"test"},"then":"ira.se_capital_if_sc"},{"guard":{"eq":["ira.any_trad",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [p590a] pp. 6–7, Self-employment income, "provided your personal services are a material income-producing factor" (2025; sha256 ca0e4287)

## (helper) — `ira.se_capital_if_sc`

- **Authored helper label:** Schedule C income not from personal services (asked only when the return has Schedule C income; otherwise no)
- **Encoded (Bool):** Choose — [s1 helper "The return has a Schedule C" = true → helper "Is any Schedule C income on this return from a business in which your (or your spouse's) personal services are not a material income-producing factor (for example, income mainly from investments or from property)?"] [s1 helper "The return has a Schedule C" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["s1.has_sc",{"const":true}],"op":"test"},"then":"ira.se_capital"},{"guard":{"eq":["s1.has_sc",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [p590a] pp. 6–7, Self-employment income, "provided your personal services are a material income-producing factor" (2025; sha256 ca0e4287)

## (gate) — `ira.special_gate`

- **Authored helper label:** Traditional IRA contributions with an IRA deduction special case (screen)
- **Encoded (Bool):** helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "One of the IRA deduction special cases applies (deferred compensation, a fellowship not on a Form W-2, a reservist repayment, difficulty of care payments)" = true
- Expr: `{"all":[{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"eq":["ira.special",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 95, Line 20, "But read the following list before you fill in the worksheet" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.no`

- **Authored helper label:** Year parameter household.no (false)
- **Encoded (Bool):** Enter false (household.no).
- Expr: `{"op":"param","ref":"household.no"}`
- Cite: [i1040gi] p. 95, Line 20, "If you were a member of the U.S. Armed Forces, earned income includes any nontaxable combat pay you received" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.combat_gate`

- **Authored helper label:** Traditional IRA contributions with nontaxable combat pay
- **Encoded (Bool):** Choose — [helper "Anyone on the return made traditional IRA contributions for 2025" = true → s8812 helper "Any nontaxable combat pay (Form W-2, box 12, code Q)?"] [helper "Anyone on the return made traditional IRA contributions for 2025" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.any_trad",{"const":true}],"op":"test"},"then":"s8812.combat_pay"},{"guard":{"eq":["ira.any_trad",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [i1040gi] p. 95, Line 20, "If you were a member of the U.S. Armed Forces, earned income includes any nontaxable combat pay you received" (2025; printed date 2026-02-25; sha256 482e9c48)

## (gate) — `ira.excl_gate`

- **Authored helper label:** Traditional IRA contributions, someone covered by a retirement plan, and Form 2555 or 4563 or income excluded as a bona fide resident of Puerto Rico
- **Encoded (Bool):** helper "Anyone on the return made traditional IRA contributions for 2025" = true and helper "You (or, on a joint return, your spouse) were covered by a retirement plan, or, married filing separately, are considered covered through your spouse (Yes on line 1a or 1b)" = true and sa helper "Do you (or, on a joint return, your spouse) file Form 2555 or Form 4563, or exclude income from sources within Puerto Rico?" = true
- Expr: `{"all":[{"eq":["ira.any_trad",{"const":true}],"op":"test"},{"eq":["ira.anyone_covered",{"const":true}],"op":"test"},{"eq":["sa.excluded_income",{"const":true}],"op":"test"}],"op":"test"}`
- Cite: [i1040gi] p. 96, Were You Covered by a Retirement Plan?, "If you were covered by a retirement plan and you file Form 2555 or 8815, or you exclude employer-provided adoption benefits, see Pub. 590-A to figure the amount, if any, of your IRA deduction" (2025; printed date 2026-02-25; sha256 482e9c48)

## 11a — `ira.line11a`

- **IRS:** Enter traditional IRA contributions made, or that will be made by the due date of your 2025 return not counting extensions, for 2025 to your IRA
- **Encoded (NonNegDollars):** Add person.ira_contrib over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_contrib","op":"sum_over","where":{"eq":["person.role",{"const":"taxpayer"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 11, "Enter traditional IRA contributions made, or that will be made by the due date of your 2025 return not counting extensions (April 15, 2026, for most people), for 2025 to your IRA on line 11a" (2025; printed date 2026-02-25; sha256 482e9c48)

## 11b — `ira.line11b`

- **IRS:** Enter traditional IRA contributions made, or that will be made by the due date of your 2025 return not counting extensions, for 2025 to your spouse's IRA
- **Encoded (NonNegDollars):** Add person.ira_contrib over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_contrib","op":"sum_over","where":{"eq":["person.role",{"const":"spouse"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 11, "and to your spouse’s IRA on line 11b" (2025; printed date 2026-02-25; sha256 482e9c48)

## 12a — `ira.line12a`

- **IRS:** Enter the smallest of line 7a, 10, or 11a. This is the most you can deduct (your IRA)
- **Encoded (NonNegDollars):** Add person.ira_deduction over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'taxpayer', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_deduction","op":"sum_over","where":{"eq":["person.role",{"const":"taxpayer"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "On line 12a, enter the smallest of line 7a, 10, or 11a" (2025; printed date 2026-02-25; sha256 482e9c48)

## 12b — `ira.line12b`

- **IRS:** Enter the smallest of line 7b, 10, or 11b. This is the most you can deduct (your spouse's IRA)
- **Encoded (NonNegDollars):** Add person.ira_deduction over every confirmed person entry for which helper "Whose entry is this, yours or your spouse's?" = 'spouse', within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_deduction","op":"sum_over","where":{"eq":["person.role",{"const":"spouse"}],"op":"test"}}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "On line 12b, enter the smallest of line 7b, 10, or 11b" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.total`

- **Authored helper label:** Add the amounts on lines 12a and 12b
- **Encoded (NonNegDollars):** Add person.ira_deduction over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_deduction","op":"sum_over"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "Add the amounts on lines 12a and 12b and enter the total on Schedule 1, line 20" (2025; printed date 2026-02-25; sha256 482e9c48)

## (screen) — `ira.deduct_less`

- **Authored helper label:** Do you want to deduct less than the most you can deduct, treating the rest as a nondeductible contribution?
- **Encoded (Bool):** Input — The most you (and your spouse) can deduct for your traditional IRA contributions is figured on line 12 of the IRA Deduction Worksheet. Do you want to deduct a smaller amount and treat the rest as a nondeductible contribution?
- Interpretation: amb.2025.ira_deduct_less
- Expr: `{"op":"input","source":"The most you (and your spouse) can deduct for your traditional IRA contributions is figured on line 12 of the IRA Deduction Worksheet. Do you want to deduct a smaller amount and treat the rest as a nondeductible contribution?"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "Or, if you want, you can deduct a smaller amount and treat the rest as a nondeductible contribution (see Form 8606)" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.has_deduction`

- **Authored helper label:** An IRA deduction above zero (line 12a and 12b together)
- **Encoded (Bool):** helper "Add the amounts on lines 12a and 12b" > $0 (sales.zero)
- Expr: `{"gt":["ira.total",{"param":"sales.zero"}],"op":"test"}`
- Cite: [p590a] p. 16, Form 8606, "When you file, you can even designate otherwise deductible contributions as nondeductible contributions" (2025; sha256 ca0e4287)

## (gate) — `ira.less_gate`

- **Authored helper label:** An IRA deduction above zero and the election to deduct less
- **Encoded (Bool):** Choose — [helper "An IRA deduction above zero (line 12a and 12b together)" = true → helper "Do you want to deduct less than the most you can deduct, treating the rest as a nondeductible contribution?"] [helper "An IRA deduction above zero (line 12a and 12b together)" = false → helper "Year parameter household.no (false)"]
- Expr: `{"alternatives":[{"guard":{"eq":["ira.has_deduction",{"const":true}],"op":"test"},"then":"ira.deduct_less"},{"guard":{"eq":["ira.has_deduction",{"const":false}],"op":"test"},"then":"ira.no"}],"op":"choose"}`
- Cite: [p590a] p. 16, Form 8606, "When you file, you can even designate otherwise deductible contributions as nondeductible contributions" (2025; sha256 ca0e4287)

## (helper) — `ira.line20`

- **Authored helper label:** The total of lines 12a and 12b for Schedule 1, line 20
- **Encoded (NonNegDollars):** Enter the amount from helper "Add the amounts on lines 12a and 12b".
- **Refusal:** when ira.less_gate is true, cannot complete An IRA deduction smaller than the most you can deduct (Form 8606). Deducting less than the most you can and treating the rest as nondeductible is outside this tool; the tool takes the most you can deduct. Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "Or, if you want, you can deduct a smaller amount and treat the rest as a nondeductible contribution (see Form 8606)" (2025; printed date 2026-02-25; sha256 482e9c48)
- Expr: `{"from":"ira.total","op":"copy"}`
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "Add the amounts on lines 12a and 12b and enter the total on Schedule 1, line 20" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.dist_4a_sum`

- **Authored helper label:** IRA distributions placed on Form 1099-R by an exception on line 4a, everyone on the return (Form 1040 lines 4a and 4b, not part of this worksheet)
- **Encoded (NonNegDollars):** Add person.ira_amount_a over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_amount_a","op":"sum_over"}`
- Cite: [i1040gi] p. 27, Lines 4a and 4b, "If the distribution from your IRA is fully taxable, enter the total distribution on line 4b; don’t make an entry on line 4a" (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.dist_4a_any`

- **Authored helper label:** Some IRA distribution on the return goes on line 4a under an exception
- **Encoded (Bool):** helper "IRA distributions placed on Form 1099-R by an exception on line 4a, everyone on the return (Form 1040 lines 4a and 4b, not part of this worksheet)" > $0 (sales.zero)
- Interpretation: amb.2025.line4a_several
- Expr: `{"gt":["ira.dist_4a_sum",{"param":"sales.zero"}],"op":"test"}`
- Cite: [i1040gi] p. 27, More than one distribution, "Enter the total amount of those distributions on line 4a." (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.dist_box1_total`

- **Authored helper label:** Total of box 1 of every Form 1099-R for an IRA distribution on the return (Form 1040 line 4a when any distribution goes there; not part of this worksheet)
- **Encoded (NonNegDollars):** Add person.ira_box1 over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Interpretation: amb.2025.line4a_several
- Expr: `{"collection":"person","field":"person.ira_box1","op":"sum_over"}`
- Cite: [i1040gi] p. 27, More than one distribution, "Enter the total amount of those distributions on line 4a." (2025; printed date 2026-02-25; sha256 482e9c48)

## (helper) — `ira.basis_total`

- **Authored helper label:** Total basis in traditional IRAs on the Forms 8606 of this return (line 14 of each); a target of the interview, so that each Form 8606 is completed
- **Encoded (NonNegDollars):** Add person.ira_8606_line14 over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.
- Expr: `{"collection":"person","field":"person.ira_8606_line14","op":"sum_over"}`
- Cite: [f8606] Form 8606 (2025), line 14, "This is your total basis in traditional IRAs for 2025 and earlier years" (2025; sha256 748a2bf2)
