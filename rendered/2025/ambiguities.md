# Ambiguity register, tax year 2025

## amb.2025.multiplication_subcent

- Text at issue: Percentage calculations can produce fractional cents when exact-cents mode is used. The form instructions do not specify subcent handling.
- Candidate readings: Round the product half-up to the nearest cent at the multiplication. | Truncate the product toward zero to whole cents. | Carry the exact fraction forward until some later rounding step.
- **Chosen:** Round the product half-up to the nearest cent at the multiplication.
- Reason: Matches the half-up convention of the printed whole-dollar rounding rules. The whole-dollar default is unaffected: whole-dollar amounts multiplied by these rates produce exact cents, so the reading only matters when cents are turned on.

- Status: Applied throughout Stages 1–4; whole-dollar mode remains deferred.
- Cite: [i1040gi] QDCGT worksheet, lines 18 and 21; Rounding Off to Whole Dollars, p. 23 (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ss_wages

- Text at issue: Schedule 3 line 11 says total wages without naming W-2 boxes.
- Candidate readings: Box 1 taxable compensation | Social Security wages and tips in boxes 3 plus 7
- **Chosen:** Use boxes 3 plus 7, summed across employers separately per person.
- Reason: Owner approved the Stage 2 proposal. iw2w3 p. 18 defines these boxes and their combined wage base; box 1 can exclude deferrals subject to Social Security.
- Status: Owner approved modeling interpretation; source transcription review remains open.
- Cite: [iw2w3] p. 18, boxes 3 and 7; compare i1040gi p. 117, Schedule 3 line 11 (2025; printed date 2025-02-19; sha256 bfecbc99)

## amb.2025.sales_rounding

- Text at issue: Form 8949 permits cents or rounding all amounts; Form 1040 says add cents before rounding a line total. Row versus total reconciliation is not explicit.
- Candidate readings: Preserve exact cents throughout. | Round each row before aggregation. | Round totals after aggregating exact rows.
- **Chosen:** Preserve exact cents throughout Stage 3; whole-dollar mode remains deferred.
- Reason: Avoid choosing a reconciliation policy without explicit support; cents are expressly permitted.
- Status: Stage 3 implementation choice; whole-dollar default not implemented.
- Cite: [i8949] p. 3, Rounding Off to Whole Dollars; compare i1040gi p. 23 (2025; printed date 2026-01-20; sha256 f077991c)

## amb.2025.digital_wash

- Text at issue: i1040sd p. 5: "The wash sale rules generally apply to transactions involving digital assets that are also stock or securities for tax purposes (tokenized securities)." Pub. 550 p. 86 states the wash sale rules for "stock or securities". Neither says how a filer tells whether a digital asset is a tokenized security, and "generally" leaves room for exceptions the archive does not state.
- Candidate readings: Allow code W on a digital asset sale (boxes G to L), with the filer deciding whether the asset is a tokenized security; the wording of the wash-sale question says the rule generally applies only to one. | Refuse code W on boxes G to L.
- **Chosen:** The first (sales.wash_loss and sales.has_w apply to boxes G to L as to A to F).
- Reason: The instructions apply the wash sale rules to tokenized securities and provide box 1i of Form 1099-DA for a reported wash sale loss (i8949 p. 10, code W), so a refusal would refuse a case the instructions expect. Most digital assets are not stock or securities, and the question tells the filer so. Were the reading wrong for some asset, column (g) of that one sale would be wrong by the loss the filer entered.
- Status: Coordinator's decision D5 of the coverage-expansion round X1, settled as the digital-asset scout recommends (2026-11-15).
- Cite: [i1040sd] p. 5, Wash Sales, "The wash sale rules generally apply to transactions involving digital assets that are also stock or securities for tax purposes (tokenized securities)."; i8949 p. 10, "the amount of nondeductible wash sale loss shown in box 1g on Form 1099-B or box 1i on Form 1099-DA is incorrect" (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.digital_transaction_costs

- Text at issue: i8949 p. 9, code E: "Selling expenses resulting from transactions reported on Form 1099-B or Form 1099-S may have differing treatment than digital asset transaction costs reported on Form 1099-DA." The archive does not say what the differing treatment is; the Form 1099-DA instructions are not archived.
- Candidate readings: Keep code E refused on every sale (the adjustment code "other"), including digital asset transaction costs. | Treat digital asset transaction costs like selling expenses (a negative column (g) adjustment).
- **Chosen:** The first (sales.bad_code refuses the code "other").
- Reason: The instructions say the treatment may differ and do not state it, so computing it would assert a rule the archive does not hold. The refusal is the existing one. To be revisited once the 2025 Form 1099-DA and its instructions are archived.
- Status: Coordinator's decision D4 of the coverage-expansion round X1, settled as the digital-asset scout recommends (2026-11-15).
- Cite: [i8949] p. 9, "Selling expenses resulting from transactions reported on Form 1099-B or Form 1099-S may have differing treatment than digital asset transaction costs reported on Form 1099-DA." (2025; printed date 2026-01-20; sha256 f077991c)

## amb.2025.nft_collectible

- Text at issue: The instructions name non-fungible tokens as digital assets (i1040gi p. 15, i8949 p. 3) and define collectibles, whose gain is taxed at up to 28%, as works of art, rugs, antiques, metals, gems, stamps, coins, alcoholic beverages and similar tangible property (i1040sd p. 11, Line 18). They do not say whether a non-fungible token whose underlying asset is such a thing is a collectible. IRS guidance on that question (Notice 2023-27) is not archived.
- Candidate readings: Refuse a sale of a non-fungible token whose underlying asset is a collectible, through the special-sales question. | Treat every non-fungible token as an ordinary digital asset, not a collectible.
- **Chosen:** The first (sales.special lists it, and sales.one refuses on sales.special).
- Reason: Computing the sale at the ordinary capital gain rates would understate the tax if such a token is a collectible, and the archive cannot settle it either way. The refusal is narrow (a token whose underlying asset is a collectible) and uses the existing gate. To be revisited once Notice 2023-27 is archived.
- Status: Coordinator's decision D2 of the coverage-expansion round X1, settled as the digital-asset scout recommends (2026-11-15).
- Cite: [i1040sd] p. 11, Line 18, "Collectibles include works of art, rugs, antiques, metals (such as gold, silver, and platinum bullion), gems, stamps, coins, alcoholic beverages, and certain other tangible property."; i1040gi p. 15, Digital Assets, "digital assets include non-fungible tokens (NFTs)" (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.digital_income_value

- Text at issue: i1040gi p. 92, Line 8v, says to report "ordinary income in connection with digital assets that isn’t reported elsewhere" (forks, staking, mining) but does not say when it is received or how it is valued. The archive gives the value only for digital assets received as payment for services: "At the time of the payment, the fair market value of one unit of digital asset A is $10,000. You report $10,000 in self-employment income" (i8949 p. 11, Example 6). IRS rulings on forks and staking (Rev. Rul. 2019-24, Rev. Rul. 2023-14) are not archived.
- Candidate readings: The amount is the fair market value of the digital assets at the time they were received, as the filer determines it. | Some other time or measure of value.
- **Chosen:** The first (s1.digital_amount asks for the fair market value when received).
- Reason: It is the only valuation the archive states for digital assets received as income (Example 6), and the tool only sums the amount the filer enters; it determines neither the time of receipt nor the value.
- Status: Lane x1-digital reading (2026-11-15); the input is the filer's figure.
- Cite: [i8949] p. 11, Example 6—Digital asset, "At the time of the payment, the fair market value of one unit of digital asset A is $10,000. You report $10,000 in self-employment income" (2025; printed date 2026-01-20; sha256 f077991c)

## amb.2025.digital_8v_nii

- Text at issue: i8960 p. 1, Reminders: "Income derived from transactions involving digital assets may be subject to the tax imposed on net investment income (NII) under section 1411(a)". The archive does not say whether income received in digital assets from staking, mining or a hard fork (Schedule 1 line 8v) is net investment income, or on which line of Form 8960 it would go.
- Candidate readings: Refuse a return with an amount on Schedule 1 line 8v whose modified adjusted gross income is over the threshold (Form 8960 is filed). | Treat line 8v income as not net investment income.
- **Chosen:** The first (f8960.digital_nii refuses at Form 8960 line 7).
- Reason: "May be subject" leaves the question open, and either computed answer could be wrong by 3.8% of the income. Below the threshold the net investment income tax is zero whatever the answer, so only returns over it are refused.
- Status: Coordinator's decision D3 of the coverage-expansion round X1, settled as the digital-asset scout recommends (2026-11-15).
- Cite: [i8960] p. 1, Reminders, Digital assets, "Income derived from transactions involving digital assets may be subject to the tax imposed on net investment income (NII) under section 1411(a)" (2025; printed date 2026-02-04; sha256 b10fbb23)

## amb.2025.sd4952_selection

- Text at issue: Schedule D line 20 directs Form 4952 filers to SDTW, while the worksheet applicability text specifies an amount on Form 4952 line 4g and gives exceptions.
- Candidate readings: Follow line 20 literally for every Form 4952 filer. | Apply the detailed worksheet applicability and exceptions.
- **Chosen:** Use the detailed worksheet conditions, including line 4g and exceptions.
- Reason: The worksheet explicitly limits its own use and the Form 1040 line 16 instructions repeat the line 4g condition.
- Status: Explicit Stage 3 source interpretation for review.
- Cite: [i1040sd] p. 15, Schedule D Tax Worksheet, applicability; compare f1040sd line 20 and i1040gi p. 36 (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.box2c_scope

- Text at issue: The computed-scope table includes Form 1099-DIV box 2c, but the refusal list excludes Form 8949 code Q and Form 6251.
- Candidate readings: Expand the distribution-only section 1202 exclusion path and associated AMT treatment. | Retain the explicit code Q/Form 6251 exclusions and refuse box 2c pending scope expansion.
- **Chosen:** Refuse nonzero box 2c; no exclusion or AMT amount is silently omitted.
- Reason: Archived Schedule D instructions require the exclusion on Form 8949 code Q and describe an AMT adjustment for 50/60/75-percent exclusions. The existing explicit exclusions are retained; the owner was notified and asked, then said continue without selecting an expansion.
- Status: Scope conflict disclosed; expansion remains open.
- Cite: [i1040sd] p. 8, Gain from Form 1099-DIV and Alternative Minimum Tax (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.eic_below_table

- Text at issue: Worksheet A, line 2 says to look up the earned income in the EIC Table, whose first row is "At least 1 But less than 50". An earned income below $1 (for example, no wages) has no row.
- Candidate readings: The credit on line 2 is zero, so "If line 2 is zero, STOP. You can't take the credit" applies. | The return is refused because the table gives no value.
- **Chosen:** The credit on line 2 is zero.
- Reason: Every column of the table is zero at the far end and rises from $2 to $11 in the first row, so the credit is built up from earned income; with no row for less than $1 the table grants nothing there, and the worksheet's own instruction for a zero line 2 ends the computation. Rev. Proc. 2024-40 section 2.06(1) describes the credit as a percentage of earned income up to the earned income amount, which is zero at zero earned income.

- Status: Owner approved ($0) after the check that it cannot err; below $1 every column's credit, figured at the steepest build-up rate (45%), is under $0.45 and rounds to $0, and earned income is never negative in scope (self-employment is refused).
- Cite: [i1040gi] p. 46, Worksheet A, line 2; p. 49, EIC Table, first row (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.hsa_last_month_change

- Text at issue: Form 8889 line 3 instructions, rule 2, "If the last-month rule ... applies, you are considered an eligible individual for the entire year. You are treated as having the same HDHP coverage for the entire year as you had on the first day of the last month", and rule 4, "If you were, or were considered, an eligible individual for the entire year and you changed your type of coverage during the year, enter on line 3 ... the greater of" the Line 3 Limitation Chart and Worksheet or the maximum for the December 1 coverage.
- Candidate readings: Under the last-month rule, line 3 is the maximum for the December 1 coverage (rule 2's same coverage for the year). | Under the last-month rule with a change of coverage type, line 3 is the greater of the chart and the December 1 maximum (rule 4 names a filer who "were considered" eligible all year).
- **Chosen:** The greater of the chart and the December 1 maximum when the coverage type changed among the eligible months; the December 1 maximum otherwise (f8889.line3_last_month).
- Reason: Rule 4 names the filer considered eligible all year, which is the last-month rule's filer, so it reads as the stricter fit to the text; the result is never less than rule 2's amount. Found by the Stage 11 class M hand-work (the model applied rule 4; the second transcription read rule 2); the owner chose rule 4.

- Status: Owner ruling after Stage 11 (keep rule 4).
- Cite: [i8889] p. 4, Line 3, rules 2, 3 and 4 (2025; sha256 da6f2f58)

## amb.2025.hsa_last_month_all_year

- Text at issue: Form 8889 instructions p. 2, Last-month rule, "You may consider yourself an 'eligible individual' for the entire year if you are an eligible individual on the 1st day of the last month", and p. 4, Line 3, rule 2, "You are treated as having the same HDHP coverage for the entire year as you had on the first day of the last month"; rules 3 and 4 name a filer who "were, or were considered," eligible for the entire year; Pub. 969 p. 5 adds "if you didn't otherwise have coverage". Whether a filer eligible in all twelve months can use the rule's coverage treatment for the line 6 spouse rules (Step 1's "months you were treated as having family coverage") and line 7.
- Candidate readings: Any filer eligible on December 1 who uses the last-month rule is treated as having the December 1 coverage for all twelve months. | The rule applies only to a filer not eligible in every month; a filer eligible all year keeps the actual months of family coverage.
- **Chosen:** The first (f8889.use_last_month, read by f8889.step1_total, f8889.married_family, f8889.self_in_family and line 7).
- Reason: The rule is open to anyone eligible on December 1 and its coverage treatment is unqualified in the Form 8889 instructions; Pub. 969 Example 2 treats a filer covered all year who changed to family coverage as contributing under the last-month rule. The filer answers whether they use it, so a filer eligible all year who does not gets the second reading's result. Found by the Stage 16 transcription review of f8889.

- Status: Owner ruling after Stage 16 (reading 1).
- Cite: [i8889] p. 2, Last-month rule; p. 4, Line 3, rules 2 to 4; p. 7, Line 6, Step 1 (2025; sha256 da6f2f58)

## amb.2025.hsa_step4_other_limits

- Text at issue: Form 8889 instructions p. 7, Line 6, Step 4, "Determine any other contribution limits that apply for the tax year and add that amount to the result in Step 3", for spouses with separate HSAs and family coverage, when line 3 is raised by rule 4 (p. 4, the greater of the Line 3 Limitation Chart and the December 1 maximum) above the chart total.
- Candidate readings: Step 4 is the self-only monthly amount for each eligible month without family coverage; the amount by which rule 4 raises line 3 is family-coverage limit, divided between the spouses in Step 2. | Step 4 is line 5 less Step 1, so the rule 4 increase is added in full to the filer's own line 6.
- **Chosen:** The first (f8889.step4_total, f8889.step4).
- Reason: The spouse rule divides the family-coverage limit (Pub. 969 p. 6, "If either spouse has family HDHP coverage, both spouses are treated as having family HDHP coverage. ... the contribution limit is split equally between the spouses unless you agree on a different division"), and rule 4's increase is a family-coverage amount, not an "other contribution limit". On the witness (joint, family coverage 10 months and on December 1, the limit split equally) line 6 is $4,279.17 under the first reading and $4,987.50 under the second; the first is also the greater of rule 4's two amounts after the division. Found by the Stage 21 round-3 adjudication of f8889 (deepseek-flash and Claude transcriptions).

- Status: Owner decision, 2026-10-29 (keep the first reading).
- Cite: [i8889] p. 7, Line 6, Steps 1 to 4; p. 4, Line 3, rule 4 (2025; sha256 da6f2f58)

## amb.2025.hsa_split_spouse_eligible

- Text at issue: Form 8889 instructions p. 7, Line 6, Step 1, "Refigure the contribution limit ... only for the months you were treated as having family coverage", for spouses with separate HSAs when one spouse was not an eligible individual in some of those months (for example, enrolled in Medicare), against Pub. 969 p. 6, Rules for married people, "Caution: The rules for married people apply only if both spouses are eligible individuals."
- Candidate readings: Step 1 counts every month you were treated as having family coverage, and the whole amount is divided with the spouse, whether or not the spouse was an eligible individual in that month. | Step 1 counts only the months both spouses were eligible individuals treated as having family coverage; for a month in which only you were an eligible individual with family coverage, the family amount is yours alone and is added in Step 4 ("any other contribution limits").
- **Chosen:** The second (f8889.step1_shared, f8889.alone, f8889.split). Because the tool records month counts, not the months themselves, the two spouses' months are matched only when the counts are equal, when one spouse was treated as having family coverage all year and the other had no eligible month of self-only coverage, or when one spouse had no eligible month; other patterns are refused (f8889.family_months_bad).
- Reason: Pub. 969 limits the married rules to months both spouses are eligible individuals, and the Form 8889 instructions state the treated-as-family rule only "if you and your spouse are both eligible individuals" (p. 4). Under the first reading a spouse on Medicare with an old HSA halves the other spouse's limit for months the Medicare spouse could not contribute at all. On the witness (joint; you on family coverage all year, your spouse eligible January to June only, the limit split equally) your line 6 is $4,275 under the first reading and $6,412.50 under the second; your spouse's is $2,137.50 under both. Found by the 2026-11-22 adversarial scout of education credits and HSAs (M1).

- Status: Decided by the owner 2026-11-23 (the shared-months reading, as built in lane fx-eduhsa).
- Cite: [i8889] p. 4, How To Complete Part I; p. 7, Line 6, Steps 1 to 4; p969 p. 6, Rules for married people (2025; sha256 da6f2f58)

## amb.2025.sli_ratio_places

- Text at issue: The Student Loan Interest Deduction Worksheet, line 7, says "Enter the result as a decimal (rounded to at least three places)".
- Candidate readings: Round the ratio to exactly three decimal places (half-up), the least precision the text allows. | Keep the ratio at full precision, which also satisfies "at least three places".
- **Chosen:** Round the ratio half-up to three decimal places (the prorate atom with places 3 on sli.line8_figured).
- Reason: The owner's ruling. Three places is the least precision the text allows and the usual hand computation; the readings differ by at most a few cents of deduction (for example $167.50 against $166.67 on line 8 when line 6 is $1,000 and line 1 is $2,500).

- Status: Owner ruling, Stage 11.
- Cite: [i1040gi] p. 99, Student Loan Interest Deduction Worksheet—Schedule 1, Line 21, line 7 (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.sa_dep_earned

- Text at issue: The Standard Deduction Worksheet for Dependents defines earned income as wages and other pay for personal services plus any taxable scholarship or fellowship grant, and adds "Generally, your earned income is the total of the amount(s) you reported on Form 1040 or 1040-SR, line 1z, and Schedule 1, lines 3, 6, 8r, 8t, and 8u minus the amount, if any, on Schedule 1, line 15". It does not say whose earned income counts on a joint return.
- Candidate readings: Use the printed formula (line 1z plus Schedule 1 lines 3, 6, 8r, 8t and 8u, minus line 15), as the return reports them; on a joint return these lines hold both spouses' amounts. | Build earned income from the definition item by item, leaving out amounts on line 1z that are not pay for personal services, and on a joint return use only the claimable spouse's earned income.
- **Chosen:** The printed formula over the return's lines (sa.dep_earned). Lines 6, 8t and 8u are refused before this worksheet is reached (Schedule F, and Schedule 1 lines 8t and 8u through s1.line8_other), so only lines 1z, 3, 8r and 15 enter it. On a joint return the lines hold both spouses' amounts. A total below zero is entered as zero (Pub. 501 Table 8, line 1, "If none, enter -0-"), which leaves line 2 unchanged: any earned income of $900 or less gives $1,350. Line 2 is figured as the larger of earned income plus $450 and $1,350 (Pub. 501 p. 24, "the greater of"), the same amount as the worksheet's Yes and No.

- Reason: The worksheet gives the formula for the lines a filer has in hand, and Pub. 501 Example 4 applies it with a business loss reducing earned income ($7,000 of wages less a $3,000 loss, $4,000). Line 1z can hold amounts that are not plainly pay for services (taxable employer-provided adoption benefits, line 1f); the formula counts them as written, and the word "Generally" is read as covering them. The joint-return reading is the worksheet's own: line 3 prints the joint amount and line 1 counts both spouses' boxes, and it says "your earned income" of a return whose lines are combined. A joint return where only one spouse is claimable and both have earned income may read differently; no archived text settles it.

- Status: Lane x2-dep reading (coverage expansion, filers who can be claimed as a dependent).
- Cite: [i1040gi] p. 35, Standard Deduction Worksheet for Dependents—Line 12e, note to line 2 (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.sa_dep_qss

- Text at issue: The Standard Deduction Worksheet for Dependents, line 3, lists amounts for "Single or married filing separately", "Married filing jointly" and "Head of household", and none for a qualifying surviving spouse, though a qualifying surviving spouse may be someone another person can claim as a dependent (the filing status instructions, condition 2c, "You could be claimed as a dependent on someone else's return").
- Candidate readings: Use the married filing jointly amount, as the regular standard deduction does for a qualifying surviving spouse. | Refuse, since the worksheet gives no amount for the status.
- **Chosen:** Refuse (gate sa.dep_qss, on sa.standard and sa.deduction).
- Reason: The worksheet is silent on the status, and taking the joint amount would be the tool's reading, not the text's. The case is rare (a widowed parent whom another person can claim). The refusal costs that filer the return; it does not compute a deduction the text does not give.

- Status: Lane x2-dep reading (coverage expansion, filers who can be claimed as a dependent).
- Cite: [i1040gi] p. 35, Standard Deduction Worksheet for Dependents—Line 12e, line 3 (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.qbi_cooperative_patron

- Text at issue: Form 8995 says to use the form if "you aren't a patron of an agricultural or horticultural cooperative"; the Instructions for Form 8995 and the Form 1040 instructions for line 13a say "you aren't a patron in a specified agricultural or horticultural cooperative".
- Candidate readings: Only a patron of a specified agricultural or horticultural cooperative is outside Form 8995 (the instructions). | Any patron of an agricultural or horticultural cooperative is outside Form 8995 (the form).
- **Chosen:** Refuse any patron of an agricultural or horticultural cooperative, specified or not (qbi.unsupported).
- Reason: The owner asked for the strictly accurate reading. Refusing every patron satisfies both texts: a filer the form excludes is never computed on it, and a filer the instructions exclude is a patron the form also excludes. The cost is a refusal for a patron of a cooperative that is not specified, which the instructions would allow.

- Status: Owner ruling (choose the strictly accurate reading), after Stage 10.
- Cite: [f8995] Form 8995 (2025), note above line 1; i8995, Who Can Use Form 8995; i1040gi line 13a (2025; created 2025-09-12; sha256 55380ad2)

## amb.2025.eic_valid_ssn

- Text at issue: For the EIC a child's valid SSN is "a number issued by the Social Security Administration unless 'Not Valid for Employment' is printed on the social security card and the number was issued solely to allow the recipient ... to apply for or receive a federally funded benefit", issued on or before the due date of the return. The child tax credit asks for "an SSN valid for employment" issued before the due date.
- Candidate readings: Reuse the child tax credit question for the EIC count. | Ask a separate per-person question in the EIC's own words.
- **Chosen:** Ask a separate per-person question in the EIC's own words (dependent.eic_ssn).
- Reason: The two definitions differ for a number issued on the due date itself and for a card marked "Not Valid for Employment" for a reason other than federally funded benefits. The owner preferred the separate question as the safer reading; it is asked only for a person who is already a qualifying child for the EIC.

- Status: Owner ruling, Stage 9 follow-up.
- Cite: [i1040gi] pp. 44-45, Social security number (SSN) (EIC); p. 18, Step 3, question 4 (child tax credit) (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.carloan_ratio_places

- Text at issue: Proposed § 1.163-16(d)(2)(iii)(A) and (d)(4) allocate a loan's interest "on a pro rata basis" between the part that is a specified passenger vehicle loan and the rest, without saying how the ratio is figured or rounded.
- Candidate readings: Round the ratio (qualifying debt divided by the loan) half-up to six decimal places, then the interest to the cent. | Keep the ratio exact and round only the allocated interest to the cent. | Round the ratio to three places, as the Student Loan Interest Deduction Worksheet does.
- **Chosen:** Round the ratio half-up to six decimal places (the prorate atom with places 6 on carloan.mixed_prorated and carloan.refi_interest, and on carloan.sc_mixed_prorated and carloan.sc_refi for the QPVLI part of the Schedule C interest in column (ii)), the product half-up to the cent.
- Reason: The owner's ruling. Six places keeps the existing prorate atom unchanged; at the $10,000 cap on line 24 the result differs from an exact ratio by less than one cent, while three places could differ by about $5.

- Status: Owner ruling, Stage 12.
- Cite: [fr-2025-24154] pp. 20–22, Proposed § 1.163-16(d)(2)(iii)(A) and (d)(4) (Federal Register Vol. 91, No. 1 (2026-01-02), proposed rules REG-113515-25 (Car Loan Interest Deduction), FR Doc. 2025-24154; sha256 4d243f55)

## amb.2025.hsa_line7_months

- Text at issue: The Additional Contribution Amount Worksheet for Form 8889 line 7 says "$1,000 × number of months eligible", for a married filer age 55 or older when "You or your spouse had family coverage under an HDHP and were, or were considered to be, an eligible individual on the first day of the month" and "You were not enrolled in Medicare for the month". It does not say whether a month of self-only coverage, in a year with family coverage in other months, counts.
- Candidate readings: Count every month you were, or were considered to be, an eligible individual (an eligible individual is never enrolled in Medicare). | Count only the months treated as having family coverage.
- **Chosen:** Count every month treated as eligible (f8889.elig_months, all twelve under the last-month rule).
- Reason: Line 3 leaves out the additional contribution amount for every month once a married filer had family coverage at any time (p. 5, Note), so counting only family months would drop it for the self-only months altogether, which nothing in the instructions says. The worksheet's own words are "number of months eligible", and "If items (1) and (2) apply to all months during 2025, enter $1,000". Both readings agree when every eligible month has family coverage.

- Status: Owner accepted, after Stage 13.
- Cite: [i8889] p. 5, Line 3, Note; p. 7, Line 7 Additional Contribution Amount and the worksheet (2025; sha256 da6f2f58)

## amb.2025.auto_later_year_basis

- Text at issue: Pub. 946 chapter 5, Depreciation Worksheet for Passenger Automobiles, line 16 says of the special depreciation allowance "Enter -0- if this is not the year you placed the car in service", so for a later year line 18 (the basis for depreciation) is the business cost less the section 179 deduction only. Chapter 4, Figuring the Unadjusted Basis of Your Property, says the table rates apply to unadjusted basis, which reduces the original basis by "Any special depreciation allowance taken on the property".
- Candidate readings: Later years apply the table rate to the business cost less the section 179 deduction (the worksheet as printed). | Later years apply the table rate to the basis reduced by the special allowance taken in the first year (the general rule).
- **Chosen:** Neither is computed: a vehicle placed in service 2019 to 2024 that took a special allowance in its first year is refused (scveh.screen).
- Reason: The owner's ruling. The two passages give different amounts for the common case of a vehicle that took the 100% allowance, and the publication does not say which governs; vehicles that took no special allowance, or only section 179, are computed the same under both.
- Status: Owner ruling, Stage 14.
- Cite: [p946-html] Chapter 5, Depreciation Worksheet for Passenger Automobiles, line 16; chapter 4, Figuring the Unadjusted Basis of Your Property (2025; sha256 b5ac23e5)

## amb.2025.auto_unrecovered_basis

- Text at issue: Pub. 946 chapter 5, Deductions After the Recovery Period: "Unrecovered basis is the cost or other basis of the passenger automobile reduced by any ... depreciation, and section 179 deductions that would have been allowable if you had used the car 100% for business and investment use and the passenger automobile limits had not applied." Its example reduces the basis by the amounts allowed under the limits ($31,500 less $16,935), and in its last year allows $1,875 where the table amount is $1,814.
- Candidate readings: Reduce the basis by the deductions allowable at 100% business use under the limits, each the lesser of the table amount and the limit (the example's method). | Reduce the basis by the deductions allowable at 100% business use without the limits (the definition's last clause), which leaves no unrecovered basis. | As the first reading, but allow the limit in a year where it exceeds the table amount (the example's last row).
- **Chosen:** The first reading: each year's deduction at 100% business use is the lesser of the table amount (with the section 179 deduction in year 1) and that year's limit (scveh.d1 to scveh.d6).
- Reason: The second reading would make the section meaningless, since the limits are what create unrecovered basis; the example computes it with the limits ("At the end of 2024, you had an unrecovered basis of $14,565 ($31,500 − $16,935)") and its 60% variation confirms business use is taken as 100%. The example's last row ($1,875 allowed against $1,814) is taken as an error: the lesser of the two is the rule of every other row. The difference arises only when the unrecovered basis is below the year's limit.
- Status: Owner accepted, after Stage 14.
- Cite: [p946-html] Chapter 5, Deductions After the Recovery Period, and its example (2025; sha256 b5ac23e5)

## amb.2025.mq_joint

- Text at issue: Pub. 946 chapter 4, Which Convention Applies?: the mid-quarter convention applies if "the total depreciable bases of MACRS property you placed in service during the last 3 months of the tax year ... are more than 40% of the total depreciable bases of all MACRS property you placed in service during the entire year." It does not say whether spouses filing a joint return are one taxpayer for the test.
- Candidate readings: Both spouses' property together, as one return. | Each spouse's property separately.
- **Chosen:** Both spouses' property together (mq.q4 and mq.total sum over every person on the return).
- Reason: The owner's ruling; section 179's limits are already figured once for a joint return (i4562 line 11, "combine the total taxable incomes for you and your spouse").
- Status: Owner ruling, Stage 14.
- Cite: [p946-html] Chapter 4, Which Convention Applies?, Mid-quarter convention (2025; sha256 b5ac23e5)

## amb.2025.vehicle_business_pct

- Text at issue: Form 4562 instructions, Column (c): "For automobiles and other vehicles, determine this percentage by dividing the number of miles the vehicle is driven for trade or business purposes ... by the total number of miles the vehicle is driven for all purposes." No precision is given.
- Candidate readings: Six decimal places, half-up. | Hundredths of a percent. | Whole percent.
- **Chosen:** Business miles over total miles to six decimal places, half-up (the prorate atom with places 6 wherever the percentage is applied).
- Reason: The owner's ruling.
- Status: Owner ruling, Stage 14.
- Cite: [i4562] p. 14, Column (c)—Business/investment use percentage (2025; sha256 5c1c95b7)

## amb.2025.sep_rate_places

- Text at issue: Pub. 560 chapter 5, Rate Worksheet for Self-Employed, line 3: "Self-employed rate as a decimal rounded to at least 3 decimal places (line 1 ÷ line 2)"; the Rate Table for Self-Employed gives six (10% is 0.090909).
- Candidate readings: Six decimal places (the Rate Table). | Three decimal places (the least the worksheet allows).
- **Chosen:** Six decimal places, half-up (person.sep_s5); only whole-percent plan rates are accepted, which the Rate Table covers.
- Reason: For whole-percent plan rates the Rate Table applies, and it prints six places; "at least 3" permits six.
- Status: Owner accepted, after Stage 14.
- Cite: [p560] chapter 5, Rate Table for Self-Employed and Rate Worksheet for Self-Employed (For use in preparing 2025 returns; sha256 1f1f7abe)

## amb.2025.f7206_line15_person

- Text at issue: Form 7206 line 7: "Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax, by the percentage on line 6"; the Schedule 1 line 17 worksheet, line 2, subtracts "any deductions on Schedule 1, lines 15 and 16". On a joint return Schedule 1 lines 15 and 16 combine both spouses.
- Candidate readings: Use the amounts of the spouse whose business establishes the plan (their own Schedule SE line 13 and SEP or SIMPLE deduction). | Use the whole of Schedule 1, lines 15 and 16.
- **Chosen:** The first: sc.f7206_line7 uses person.se_line13 and sc.f7206_line9 uses person.s16 of the business's owner.
- Reason: Line 5 of Form 7206 and its line 9 ("attributable to the same trade or business") look only at the businesses of the person whose insurance it is; the other spouse's self-employment tax is not attributable to this business. The readings agree when only one spouse is self-employed.
- Status: Owner accepted, after Stage 14.
- Cite: [f7206] Form 7206 (2025), lines 5 to 9; i1040gi Schedule 1 line 17 worksheet, line 2 (2025; created 2025-10-02; sha256 822203c9)

## amb.2025.f7206_ratio_places

- Text at issue: Form 7206 line 6: "Divide line 4 by line 5". No precision is given.
- Candidate readings: Six decimal places, half-up. | Exact.
- **Chosen:** Six decimal places, half-up (prorate with places 6 on sc.f7206_line7_pos and sc.f7206_line9_pos).
- Reason: Six places is the precision of the other ratios in this tool; with one business the ratio is exactly 1.
- Status: Owner accepted, after Stage 14.
- Cite: [f7206] Form 7206 (2025), line 6 (2025; created 2025-10-02; sha256 822203c9)

## amb.2025.f7206_plan_attribution

- Text at issue: Form 7206 line 9: "Enter the amount, if any, from Schedule 1 (Form 1040), line 16, ... attributable to the same trade or business in which the insurance plan is established." The instructions do not say how a contribution figured on all of a person's businesses is attributed to one.
- Candidate readings: In proportion to the business's share of the person's net profits (line 4 over line 5, as line 7 does for self-employment tax). | Wholly to the business under which the plan is established.
- **Chosen:** In proportion to the business's net profit over the total of the person's net profits (sc.f7206_line9).
- Reason: A SEP or SIMPLE plan is supported only for a person with one Schedule C (Pub. 560 p. 7, "If you have more than one business, but only one has a retirement plan, only the earned income from that business is considered for that plan"; a plan with more than one Schedule C is refused, person.plan_screened), and with one business both readings give the whole amount.
- Status: Owner accepted, after Stage 14. Reason corrected after T-044 (BUG-0078; owner ruling to refuse a plan with more than one Schedule C); the reading is unchanged.
- Cite: [f7206] Form 7206 (2025), lines 6, 7 and 9 (2025; created 2025-10-02; sha256 822203c9)

## amb.2025.qbi_attribution

- Text at issue: Form 8995 instructions, Line 1: "To figure the total amount of QBI, you must consider all items that are attributable to the trade or business. This includes, but isn't limited to, ... deductible part of self-employment tax, self-employment health insurance deduction, and contributions to qualified retirement plans." No method is given for a person with more than one business.
- Candidate readings: Self-employment tax and retirement contributions in proportion to each business's net profit; the health insurance deduction to the business of its Form 7206. | Each item in proportion to net profit.
- **Chosen:** The first (sc.qbi_se, sc.qbi_plan, sc.qbi_ded). Line 2 of Form 8995, the total, does not depend on the method.
- Reason: Form 7206 is figured for the business under which the plan is established, so its deduction is attributable to that business; self-employment tax is figured on all businesses together, as on Form 7206 line 7, and a retirement plan is supported only for a person with one Schedule C (person.plan_screened), so its contributions belong to that business.
- Status: Owner accepted, after Stage 14.
- Cite: [i8995] Line 1, Determining your qualified business income (2025; printed date 2026-01-26; sha256 875843ba)

## amb.2025.s179_carryover_no_property

- Text at issue: Form 4562 instructions, Worksheet 1: "1. Enter total cost of section 179 property ... placed in service during the tax year beginning in 2025 ... 3. Enter the smaller of line 1 or line 2 here ... 4. Enter the amount from line 3 here and on Form 4562, line 1"; Line 5: "If line 5 is zero, you cannot elect to expense any section 179 property. In this case, skip lines 6 through 11, enter zero on line 12, and enter the carryover of any disallowed deduction from 2024 ... on line 13."
- Candidate readings: As printed: with no section 179 property placed in service in 2025, line 1 and line 5 are zero and a 2024 carryover is carried again, not deducted. | Line 1 is the $2,500,000 limit whether or not property was placed in service, so a carryover can be deducted up to the income limit.
- **Chosen:** The second. s179.line1 is the $2,500,000 the line 1 instruction states, so line 5 is the dollar limitation and a carryover is deducted up to the dollar limitation less the 2025 election and up to the business income limit (line 11). On a separate return line 5 is 50% of the limitation, the instruction's allocation when the spouses elect no other.
- Reason: Research for the owner (ambiguities/research/amb.2025.s179_carryover_no_property.md) quotes the archived 26 U.S.C. 179(b)(3)(B), Treas. Reg. 1.179-2(b) and 1.179-3(b) to (d), and P.L. 119-21 sec. 70306. The carryover's room is "the limitation of paragraphs (1) and (2)", the dollar amount, which the cost of 2025 property reduces only above $4,000,000. Form 4562 computes exactly that when line 1 is the $2,500,000 the line 1 instruction states (p. 4). The optional Worksheet 1 instead takes the smaller of that and the cost of 2025 property, a cap that changes no return without a carryover and departs from the statute on a return with one.
- Status: Owner ruling after Stage 14 (T-043), on the research memo.
- Cite: [i4562] p. 4, Line 1 and Worksheet 1; p. 5, Line 5 (2025; sha256 5c1c95b7)

## amb.2025.meals_full_exceptions

- Text at issue: Schedule C instructions, Line 24b, Amount of deduction: "However, you can fully deduct meals and incidentals furnished or reimbursed to an employee if you properly treat the expense as wages subject to withholding. You can also fully deduct meals and incidentals provided to a nonemployee to the extent the expenses are includible in the gross income of that person and reported on Form 1099-NEC. See chapter 5 of Pub. 15, Employer's Tax Guide, for details and other exceptions. See also chapter 8 of Pub. 334."
- Candidate readings: Only the two cases the instruction names are deducted in full. | The two named cases and the other exceptions to the 50% limit, as Pub. 463 lists them (Exception to the 50% Limit for Meals, p. 16), each deducted in full.
- **Chosen:** The second (sc.meals_100). Of Pub. 463's six exceptions, exception 2 (an employee reimbursed under an accountable plan) concerns employees and is not a Schedule C expense; exception 1 is the instruction's first case; exceptions 3 to 6 are the client-reimbursed independent contractor, recreation for employees, food for the general public, and meals sold to the public. The question asks for none of the amounts entered elsewhere on Schedule C, such as cost of goods sold.
- Reason: The instruction says other exceptions exist and points to Pub. 15 chapter 5 and Pub. 334 chapter 8. Pub. 15 (2025) chapter 5 covers whether meals are wages and lists no exceptions to the limit; Pub. 334 (2025), Travel and Meals, repeats the 50% rule and refers to Pub. 463, which lists the exceptions. Asking for the named cases only would leave a filer whose meals fall under another exception with no correct entry.
- Status: Owner ruling after Stage 14 (T-042).
- Cite: [p463] p. 16, Exception to the 50% Limit for Meals, exceptions 1 to 6 (For use in preparing 2025 returns; sha256 ddc3bb15)

## amb.2025.vehicle_s179_claimed

- Text at issue: Pub. 946, Depreciation Worksheet for Passenger Automobiles, line 10: "Section 179 deduction claimed this year (not more than line 9)"; Form 4562 line 11: "The total cost you can deduct is limited to your taxable income from the active conduct of a trade or business."
- Candidate readings: The section 179 cost elected for the vehicle this year (Form 4562 column (i)), not more than line 9. | The part of that election deducted this year after the business income limit of Form 4562 line 11, the rest being carried over.
- **Chosen:** The first (scveh.line10 through scveh.s179_line10).
- Reason: The two differ only when the business income limit cuts the year's section 179 deduction and the vehicle carries part of it. The basis is reduced by the whole amount elected, the carryover included, since Pub. 946 says that on a disposition before the carryover is used "you must add it back to the property's basis" (p. 20); the worksheet then limits the year's depreciation by the same amount. The second reading would let the year's depreciation room grow by an amount that is still deductible later.
- Status: Owner accepted, 2026-11-01 (TASKS.md T-046).
- Cite: [p946] p. 62, Depreciation Worksheet for Passenger Automobiles, line 10; p. 20, Carryover of disallowed deduction (For use in preparing 2025 returns; sha256 07fadfb2)

## amb.2025.dc_ineligible_providers

- Text at issue: i2441 p. 2, item 4: "The person who provided the care wasn't your spouse, the parent of your qualifying child, or a person whom you can claim as a dependent. If your child (including stepchild or foster child) provided the care, they must have been age 19 or older by the end of 2025 and they can't be your dependent"; p503 p. 8, Payments to Relatives or Dependents: "A person for whom you (or your spouse if filing jointly) can claim as a dependent", "Your child ... who was under age 19 at the end of the year, even if they aren't your dependent", "A person who was your spouse any time during the year" and "The parent of your qualifying person if your qualifying person is your child and under age 13".
- Candidate readings: Pub. 503's list of four (dcprov.related), which is broader for a spouse (at any time during the year) and narrower for a parent (only of your child under 13). | The instructions' list (your spouse, the parent of your qualifying child, your dependent, your child under 19).
- **Chosen:** The first (dcprov.related asks Pub. 503's list; a Yes refuses Form 2441).
- Reason: The owner's decision (Stage 15, decision 6). The publication is the more specific text, and both lists agree on a dependent and a child under 19. A provider in either list refuses, so the reading decides only which question is asked.
- Status: Owner ruling, Stage 15 (T-048); reason revisited after Stage 18 (T-049).
- Cite: [p503] p. 8, Payments to Relatives or Dependents, "However, don't count any amounts you pay to" (For use in preparing 2025 returns; sha256 3a00d0c1)

## amb.2025.dc_line1e_attribution

- Text at issue: i2441 p. 4, Lines 4 and 5: "If filing jointly, figure your and your spouse's earned income separately" and earned income "generally includes ... The amount shown on Form 1040, 1040-SR, or 1040-NR, line 1z"; line 1z includes line 1e (Form 2441 line 26), a figure for the return, not for either spouse.
- Candidate readings: Line 1e is the earned income of the spouse whose Forms W-2 show box 10; when both spouses' (or neither spouse's) Forms W-2 show box 10 on a joint return, line 1e is above zero and a credit remains (line 31 above zero), the form is refused. | Line 1e is split between the spouses in proportion to each spouse's part of line 12. | Line 1e is the filer's (line 4) earned income.
- **Chosen:** The first (person.dc_1e, f2441.attrib_gate). On a return that is not joint there is one person and line 1e is theirs. When the split is undetermined but no credit remains (line 31 is zero, so line 3 and line 6 are zero whatever lines 4 and 5 hold), line 1e is shown in the taxpayer's line 4, keeping lines 4 and 5 together equal to line 1z plus self-employment earnings; the credit cannot differ.
- Reason: The owner's decision (Stage 15, decision 6). Taxable benefits arise from one spouse's plan; the instructions give no rule for dividing a joint line 26, and the case where it matters (benefits over the exclusion with a credit still left) is rare, since excluded benefits of $5,000 leave at most $1,000 of the $6,000 limit.
- Status: Owner ruling, Stage 15 (T-048); the display of line 1e on line 4 in the undetermined case with no credit is an agent reading for the owner's review.
- Cite: [i2441] p. 4, Lines 4 and 5, "If filing jointly, figure your and your spouse's earned income separately" (2025; sha256 86f0669e)

## amb.2025.dc_line30

- Text at issue: Form 2441 line 30: "Complete line 2 on page 1 of this form. Don't include in column (d) any benefits shown on line 28 above. Then, add the amounts in column (d) and enter the total here"; the instructions give no rule for dividing line 28 among the qualifying persons.
- Candidate readings: Line 30 is the total of the qualified expenses incurred and paid in 2025 for all qualifying persons less line 28, and not less than zero; column (d) shows each person's expenses before excluding benefits. | Each person's column (d) is asked net of the benefits that paid for that person's care, and line 30 is their sum.
- **Chosen:** The first (f2441.line30; dependent.dc_paid and dependent.dc_line2d ask and show each person's expenses including those paid with dependent care benefits).
- Reason: The owner's decision (Stage 15, decision 6). The total is determined by the text and verifiable; an allocation of line 28 among persons is not. In Pub. 503's example (the Paris family, p. 13) the benefits covered one child's expenses and the total less the benefits is the line 30 the example uses ($19,500 less $1,000).
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [f2441] Form 2441 (2025), line 30 (2025; created 2025-03-18; sha256 6c3c2d19)

## amb.2025.separated_spouses_box

- Text at issue: Form 1040 (2025), Dependents section: "Check if your filing status is MFS or HOH and you lived apart from your spouse for the last 6 months of 2025, or you are legally separated according to your state law under a written separation agreement or a decree of separate maintenance and you did not live in the same household as your spouse at the end of 2025"; the instructions mention the box only for the earned income credit (i1040gi p. 41, Step 3, question 6; p. 44, "If you meet these requirements, make sure you check the box").
- Candidate readings: The box is checked when the earned income credit's special rule for separated spouses is used (Step 3, question 6). | The box is checked whenever its printed condition holds, whether or not the earned income credit is claimed.
- **Chosen:** The first (eic.separated_box, copied to f1040.separated_spouses).
- Reason: The owner's decision (2026-10-26, source adjudication). The only instructions for the box are the earned income credit's, and no amount depends on it; the alternative would add questions for the separation-agreement branch on returns that do not claim the credit.
- Status: Owner ruling, 2026-10-26.
- Cite: [f1040] Form 1040 (2025), Dependents section, the box for the special rule for separated spouses (2025; created 2025-09-05; sha256 3d31c226)

## amb.2025.dc_plan_maximum

- Text at issue: Form 2441 line 21: "However, don't enter more than the maximum amount allowed under your dependent care plan"; i2441 p. 5, Line 21: "if your dependent care plan only allows a maximum of $4,000 to be excluded, substitute $4,000". The text speaks of one plan; spouses, or one person with two employers, may have more than one.
- Candidate readings: One plan maximum for the return (f2441.plan_max), the smaller of it and $5,000; refused when the plans allow different maximums. | The $5,000 limit, reduced only if every plan's maximum is lower. | The sum of the plans' maximums, not more than $5,000.
- **Chosen:** The first (f2441.plan_max, f2441.plans_differ).
- Reason: The owner's decision (Stage 15, decision 6), confirmed 2026-10-30. Where every plan allows the same maximum, readings 1 and 2 agree but reading 3 differs (two $3,000 plans give $3,000 under reading 1 and $5,000 under reading 3); the owner keeps reading 1 for that case. Where the plans allow different maximums the text does not decide, so that case is refused.
- Status: Owner ruling, Stage 15 (T-048); same-maximum case confirmed 2026-10-30 (screen review PENDING-1-2).
- Cite: [i2441] p. 5, Line 21, "Don't enter more than the maximum amount allowed under your dependent care plan" (2025; sha256 86f0669e)

## amb.2025.f2441_mfs_no_credit

- Text at issue: i2441 p. 2, Married Persons Filing Separately: "If you don't meet all of the requirements to be treated as unmarried, you can’t generally take the credit." The instructions do not say whether Part II is left blank or line 11 is entered as zero, nor what "generally" excepts.
- Candidate readings: Line 11 (and Schedule 3 line 2) is zero; Part III is completed for the exclusion. | Part II is not completed at all.
- **Chosen:** The first (f2441.line11 is zero when f2441.mfs_married is true).
- Reason: Both readings put no credit on Schedule 3 line 2, so the return is the same; a zero line 11 also keeps Part III (which needs lines 27 to 31 only for the credit) free of a partly completed Part II. The "generally" names no exception in the archived 2025 sources (i2441 pp. 1 to 2, Pub. 503 pp. 7 to 8), whose only route to the credit on a separate return is the considered-unmarried rule of line A. Settled by the coordinator under the owner's delegation for the MFS expansion (scout-mfs, section 3.7).
- Status: Coordinator decision under owner delegation, 2026-11-15 (married filing separately expansion, lane L3).
- Cite: [i2441] p. 2, Married Persons Filing Separately, "If you don't meet all of the requirements to be treated as unmarried, you can’t generally take the credit" (2025; sha256 86f0669e)

## amb.2025.dc_rate_nonpositive_agi

- Text at issue: Form 2441, line 8: "Enter on line 8 the decimal amount shown below that applies to the amount on line 7", in a table whose first band is "Over $0 But not over 15,000".
- Candidate readings: Line 7 of zero or less takes the first band's .35. | Line 7 of zero or less has no decimal amount, and the credit is not figured.
- **Chosen:** The first (tables/2025/dc_rate.yaml, the first band open below).
- Reason: The owner's ruling. Line 7 (adjusted gross income) of zero or less gives taxable income of zero and no tax on Form 1040 line 16, but since Stage 18 Schedule 2 line 1a can be positive there (a repayment of excess advance premium tax credit, limited by Table 5 to $375 or $750 when household income is below the poverty line), so line 18, and with it the Credit Limit Worksheet's lines 3 and 10, can be above zero, and the readings can differ in the credit. The ruling chose the first reading, a rate for line 8, regardless of that; T-049 re-examined the reason after Stage 18.
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [f2441] Form 2441 (2025), line 8 (2025; created 2025-03-18; sha256 6c3c2d19)

## amb.2025.f5695_17abc_section_a

- Text at issue: Form 5695, after line 17c: "If you checked the No box for line 17a, 17b, or 17c, you cannot claim the energy efficient home improvement credit. Do not complete Part II, Section A." The instructions for lines 17a to 17c say each time "If you check the No box, you can't take the energy efficient home improvement credit."
- Candidate readings: A No on line 17a, 17b or 17c zeroes Section A (lines 18b, 19h and 20d) only; Section B and the home energy audit are figured by their own tests (lines 21a, 21b and 26a). | A No on any of them disallows the whole of Part II.
- **Chosen:** The first (f5695.sec_a_claimed gates lines 18b, 19h and 20d only).
- Reason: The owner's decision. Section B has its own residence test on line 21a, "a home located in the United States that you use as a residence", which is not limited to the main home, and its own original-use test on line 21b, and the audit has its own test on line 26a; the form's direction is "Do not complete Part II, Section A". Reading the No as disallowing Section B would make line 21a's wider residence test unreachable for anyone without Section A improvements on a main home.
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [f5695] Form 5695 (2025), lines 17a to 17c and 21a; i5695 p. 5, Lines 17a Through 17e (2025; created 2025-03-20; sha256 e2ac6a5c)

## amb.2025.f5695_category_cap

- Text at issue: Form 5695 lines 22d, 23d, 24d and 25e cap 30% of each category's total cost at $600 ("Multiply line 22c by 30% (0.30). Enter the results. Do not enter more than $600"); the instructions list "A credit limit of $600 for any qualified energy property item" (i5695 p. 2).
- Candidate readings: The form's cap of $600 on each category (central air conditioners, water heaters, furnaces and boilers, enabling property), whatever the number of items in it. | A cap of $600 on each item, so that two central air conditioners could give up to $1,200 before line 28.
- **Chosen:** The first (f5695.ac_capped, wh_capped, furnace_capped and enabling_capped against f5695.item_max).
- Reason: The owner's decision to encode the form as printed. The joint occupancy list of credit limits (i5695 p. 3) also gives the limit by category ("$600 for central air conditioners"). The two readings differ only for a filer with two or more items in one category whose 30% exceeds $600 together, and line 28's $1,200 limit narrows even that.
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [f5695] Form 5695 (2025), lines 22d, 23d, 24d and 25e; i5695 p. 2, Energy Efficient Home Improvement Credit (Part II), "A credit limit of $600 for any qualified energy property item" (2025; created 2025-03-20; sha256 e2ac6a5c)

## amb.2025.f5695_battery_second_home

- Text at issue: i5695 p. 2: lines 1 to 4 each say "The home doesn't have to be your main home"; qualified battery storage technology costs are for technology "installed in connection with your home located in the United States", with nothing said either way about a main home. Fuel cell property, by contrast, is for "your main home".
- Candidate readings: Battery storage technology on any home in the United States you used as a residence counts, as lines 1 to 4 do. | Battery storage technology counts only on the main home, as fuel cell property does.
- **Chosen:** The first (f5695.line5a asks for battery storage technology installed in connection with your home in the United States, not your main home).
- Reason: The owner's decision. The text names the main home where it means it (fuel cell property, line 7a) and does not for the battery; the Part I general rule is that improvements to "more than one home that you used as a residence" go on one Form 5695 (i5695 p. 2).
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [i5695] p. 2, Qualified battery storage technology costs, "installed in connection with your home located in the United States" (2025; sha256 55113467)

## amb.2025.f5695_section_b_residence

- Text at issue: Form 5695 line 21a: "a home located in the United States that you use as a residence"; i5695 p. 3, Section B: "a home that you used during 2025"; but the Schedule 3 line 5b instructions describe the credit as for improvements "to your main home" (i1040gi p. 116) and line 17d says "You can only claim the energy efficient home improvement credit on one main home" (i5695 p. 5).
- Candidate readings: Section B property (lines 22 to 25 and 29) counts on any home in the United States you use as a residence, a second home or a rented home included; Section A and the audit require the main home. | All of Part II requires the main home.
- **Chosen:** The first (f5695.line21a's question says the home may be a second home or a home you rent).
- Reason: The owner's decision. Line 21a and the Section B paragraph state the wider test, line 21c asks for "each home", and Fact Sheet 2025-01 says "such property may be installed in the taxpayer’s second home" and that "the taxpayer may rent the home". The main-home statements are in Section A (lines 17a and 17d) and in a summary in the Form 1040 instructions.
- Status: Owner ruling, Stage 15 (T-048).
- Cite: [fs-2025-01] p. 5, Energy Efficient Home Improvement Credit - Qualifying residence, "In this case, the taxpayer may rent the home in which such property is installed, and such property may be installed in the taxpayer’s second home" (FS-2025-01, January 2025; sha256 8565a0b8)

## amb.2025.clwb_claiming_part1

- Text at issue: i1040s8812 p. 4, Credit Limit Worksheet A: "Complete Credit Limit Worksheet B only if you meet all the following. 1. You are claiming one or more of the following credits. ... c. Residential clean energy credit, Form 5695, Part I." Whether one is claiming the credit depends on Form 5695 line 15, which is limited by a worksheet that reads Credit Limit Worksheet B line 14 when Worksheet B is completed.
- Candidate readings: Claiming the credit means completing Form 5695 Part I with line 13 (the credit before the tax limit, the 2024 carryforward included) more than zero. | Claiming the credit means Form 5695 line 15 (the credit allowed) is more than zero.
- **Chosen:** The first (f5695.claiming_part1).
- Reason: The second is circular (line 15 depends on whether Worksheet B is completed). The readings cannot differ in any amount. With Worksheet B completed, the Part I limit subtracts Worksheet B line 14, which is never more than Schedule 8812 line 12, instead of Form 1040 line 19, the smaller of line 12 and Credit Limit Worksheet A line 3; so the limit with Worksheet B is at least the limit without it. If line 13 is more than zero and line 15 is zero with Worksheet B, it is zero without it too, and Credit Limit Worksheet A line 4 (Worksheet B line 15, Schedule 3 line 5a) is zero either way; if line 15 is more than zero, both readings complete Worksheet B.
- Status: Agent reading, Stage 15 (T-048), for the owner's review.
- Cite: [i1040s8812] p. 4, Credit Limit Worksheet A, "Complete Credit Limit Worksheet B only if you meet all the following" (2025; printed date 2026-01-23; sha256 bb9788cd)

## amb.2025.savers_ineligible_column

- Text at issue: Form 8880, Caution and Who Can Take This Credit: "You cannot take this credit if either of the following applies ... The person(s) who made the qualified contribution or elective deferral (a) was born after January 1, 2008; (b) is claimed as a dependent on someone else’s 2025 tax return; or (c) was a student".
- Candidate readings: On a joint return, an ineligible spouse's own column is zero (line 6 of that column), and the other spouse's column is figured as usual. | On a joint return, one ineligible spouse bars the whole credit.
- **Chosen:** The first (f8880.line6a and f8880.line6b through f8880.elig_a and f8880.elig_b).
- Reason: The owner's decision (Stage 15 premise map, decision 4). The test is of "the person(s) who made the qualified contribution or elective deferral", so it reads as a test of each contributor, and the form keeps each spouse's contributions in their own column. Whether a person is claimed as a dependent is asked of each person (person.sav_claimed), not read from the return's "can claim" question; it is asked only when someone can claim you or your spouse (sa.dependent), since otherwise no one is claimed.
- Status: Owner decision, Stage 15 (T-048).
- Cite: [f8880] p. 2, Who Can Take This Credit, "The person(s) who made the qualified contribution or elective deferral (a) was born after January 1, 2008; (b) is claimed as a dependent on someone else’s 2025 tax return; or (c) was a student" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.savers_line4_gross

- Text at issue: Form 8880, Line 4: "Enter the total amount of distributions you, and your spouse if filing jointly, received after 2022 and before the due date of your 2025 return (including extensions) from any of the following types of plans", followed by a list of distributions not to include.
- Candidate readings: The gross distribution (Form 1099-R box 1) less the part rolled over, the listed kinds excluded; a nontaxable part (basis recovered, a qualified Roth distribution) counts. | The taxable amount of each distribution.
- **Chosen:** The first (retirement.sav_gross; f8880.line4a and f8880.line4b).
- Reason: The owner's decision (Stage 15 premise map, decision 4). The text says "total amount of distributions" and excludes only the kinds it lists; a rollover is excluded because it is "not taxable as the result of a rollover", and the other exclusions it lists either need a form this tool refuses (retirement.special, retirement.bad_code) or are asked for each Form 1099-R (retirement.sav_military, retirement.sav_404k, retirement.sav_inherited).
- Status: Owner decision, Stage 15 (T-048).
- Cite: [f8880] p. 2, Line 4, "Enter the total amount of distributions"; "Don’t include any of the following" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.savers_2026_joint

- Text at issue: Form 8880, Line 4: "Exception. Don’t include your spouse’s distributions with yours when entering an amount on line 4 if you and your spouse didn’t file a joint return for the year the distribution was received." A distribution received in 2026, before the due date of the 2025 return, is received in a year whose return is not yet filed.
- Candidate readings: A 2026 distribution counts as from a year filed jointly when the 2025 return is joint (both columns). | A 2026 distribution counts as from a year filed jointly only if the spouses expect to file jointly for 2026. | A 2026 distribution goes in the column of the spouse who received it only.
- **Chosen:** The first (person.sav_prior_joint includes 2026; f8880.prior_joint).
- Reason: The owner's decision (Stage 15 premise map, decision 4). The 2026 return cannot be known when the 2025 return is prepared, and the 2025 return's filing status is the one fact available.
- Status: Owner decision, Stage 15 (T-048).
- Cite: [f8880] p. 2, Line 4, "Exception. Don’t include your spouse’s distributions with yours when entering an amount on line 4 if you and your spouse didn’t file a joint return for the year the distribution was received" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.savers_inherited_plans

- Text at issue: Form 8880, Line 4, among the distributions not to include: "Distributions from an inherited IRA by a nonspousal beneficiary." The list names no inherited employer plan.
- Candidate readings: Only an inherited IRA of a nonspouse beneficiary is excluded; distributions from an inherited 401(k), 403(b) or other plan count. | Distributions to a nonspouse beneficiary from any inherited plan are excluded.
- **Chosen:** The first (retirement.sav_inherited is asked of IRA distributions only).
- Reason: The owner's decision (Stage 15 premise map, decision 4), the literal reading of the list.
- Status: Owner decision, Stage 15 (T-048).
- Cite: [f8880] p. 2, Line 4, "Distributions from an inherited IRA by a nonspousal beneficiary" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.savers_sep_contrib

- Text at issue: Form 8880, Line 2: "Elective deferrals (including designated Roth contributions under section 402A, if applicable) to a 401(k), 403(b), governmental 457(b), SEP, SIMPLE, or the federal TSP." A self-employed person's own SEP contribution (Pub. 560 chapter 2) is an employer contribution, not an elective deferral; the person's SIMPLE IRA salary reduction contributions (chapter 3) are.
- Candidate readings: The self-employed SIMPLE salary reduction contributions (person.simple_deferral) count on line 2; the self-employed SEP contribution (person.sep_contrib) does not. | Both count. | Neither counts.
- **Chosen:** The first (person.sav_simple_plan).
- Reason: The owner's decision (Stage 15 premise map, decision 2). Only elective deferrals to a SEP (code F, a salary reduction SEP) are named; a SEP contribution a self-employed person makes for themselves is a nonelective contribution.
- Status: Owner decision, Stage 15 (T-048).
- Cite: [f8880] p. 2, Line 2, "Elective deferrals (including designated Roth contributions under section 402A, if applicable) to a 401(k), 403(b), governmental 457(b), SEP, SIMPLE, or the federal TSP" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.dc_born_died_half_year

- Text at issue: Pub. 503, Who Is a Qualifying Person?, "treated as having lived with you for more than half of 2025 if your home was the person's home more than half the time they were alive in 2025"; the dependent tests ask whether a person who is not your qualifying child lived with you "the entire time" (dependent.months).
- Candidate readings: A person over 12 unable to care for themselves who was born or died in 2025 qualifies on the time they were alive, as Pub. 503 says. | The dependent tests' answer stands, so such a person may not be counted.
- **Chosen:** The second, as encoded (no question is added); it can only leave out a qualifying person, so it never overstates the credit.
- Reason: The owner's ruling (Stage 15 question 13). The case is rare, and asking it would add a question for every dependent.
- Status: Owner ruling, Stage 15 (handoffs/HANDOFF-STAGE-15.md, question 13). Superseded by BUG-0157: dependent.dc_disabled_qp reads dependent.dc_lived_half, which applies the first reading from the Pub. 503 text; no ambiguity remains, and the entry is kept as the record of the ruling (BUG-0341).
- Cite: [p503] p. 3, Who Is a Qualifying Person? (For use in preparing 2025 returns; sha256 3a00d0c1)

## amb.2025.dc_employer_care_value

- Text at issue: Form 2441 instructions, Line 16, "Enter the total of all qualified expenses incurred in 2025 for the care of your qualifying person(s)"; Columns (a) and (b), "If you were covered by your employer's dependent care plan and your employer furnished the care (either at your workplace or by hiring a care provider), enter your employer's name in column (a)". The archived sources do not say whether the value of care the employer furnished is an expense incurred for line 16 (BUG-0262).
- Candidate readings: The value of employer-furnished care is not a qualified expense incurred for line 16. | It is a qualified expense incurred for line 16.
- **Chosen:** The first when line 16 is at least line 15, where line 17 is line 15 under either reading and no amount differs; otherwise the return is refused (f2441.employer_care_l16). The questions tell the filer to leave the value out.
- Reason: Session reading under the owner's standing delegation (2026-11-03, T-123); a refusal covers the only case in which the readings give different amounts.
- Status: Session reading, 2026-11-03 (T-123, BUG-0343).
- Cite: [i2441] p. 5, Line 16; p. 3, Columns (a) and (b) (2025; sha256 86f0669e)

## amb.2025.line8z_kinds

- Text at issue: Schedule 1, line 8z: "Other income. List type and amount". i1040gi p. 92 gives examples; the project has no text values, so the type cannot be written.
- Candidate readings: A collection of line 8z entries, each with a kind from a fixed list (shown on the values sheet in place of the type) and an amount; the kinds that need no other form or worksheet are computed and the rest refused. | One total for line 8z with a notice that the filer writes the type on the form.
- **Chosen:** The first (oi8z). Computed kinds: RTAA payments (Form 1099-G box 5) and kickbacks, side commissions, push money or similar payments not from self-employment; fees as a nonprofessional executor or personal representative, found property, and taxable damages not paid on account of a physical injury or sickness (oi8z.injury refuses those that are), added by scout-s1-other D2. Recoveries of 2024 itemized deductions are figured on form rec and added to line 8z; the kind recovery stays refused at the entry. Refused kinds: recoveries (Pub. 525 Recoveries), loss on corrective distributions, charitable deduction recaptures (Schedule 2 line 17g), the taxable part of disaster relief payments, Coverdell ESA or QTP distributions (Form 5329), dividends on insurance policies above the net premiums, and any other kind.
- Reason: The owner's decision D4 (Stage 16). The closed list is the premise map's R-OI-2 less insurance dividends: Form 8960 line 7 takes "Other items of NII ... reported on Schedule 1 (Form 1040), line 8z", and an insurance policy dividend above the premiums paid may be net investment income (an amount from an insurance contract) that this tool would leave off Form 8960; an entry cannot read the return's income to refuse only above the Form 8960 threshold (that would be a cycle through line 8z), so the conservative reading refuses it.
- Status: Owner decision D4, Stage 16 (T-053), amended by scout-s1-other D2 (settled as the scout recommends, coordinator delegation, 2026-11-15; insurance dividends stay refused); the refusal of insurance dividends is the authoring agent's conservative choice, for the owner.
- Cite: [i1040gi] p. 92, Line 8z, "List the type and amount of income" and "Examples of income to report on line 8z include the following"; i8960 p. 13, Line 7—Other Modifications to Investment Income, "Other items of NII (or properly allocable deductions) not otherwise included on Form 8960 reported on Schedule 1 (Form 1040), line 8z" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.gambling_losses

- Text at issue: Schedule A, line 16 (i1040sca p. 11): "Gambling losses ... but only to the extent of gambling winnings reported on Schedule 1 (Form 1040), line 8b." A filer who does not itemize deducts none (p525 p. 33, "If you itemize your deductions on Schedule A (Form 1040), you can deduct gambling losses").
- Candidate readings: Line 16 is the smaller of the year's gambling losses and line 8b; it enters Schedule A line 17 like any other itemized deduction, so it counts only when itemized deductions are taken; with no winnings it is zero and the losses are not asked. | Gambling losses are not computed (Schedule A line 16 stays refused).
- **Chosen:** The first (sa.other_itemized_gambling, sa.other_itemized); a professional gambler (s1.gambling_pro) is refused at line 8b.
- Reason: The owner's decision D14 (Stage 16). The comparison of itemized and standard deductions (sa.itemizes) already applies the "only when itemizing" condition. Whether a professional gambler is asked only when there are winnings is the authoring agent's reading (a professional gambler with no winnings has nothing on line 8b or line 16).
- Status: Owner decision D14, Stage 16 (T-053).
- Cite: [i1040sca] p. 11, Other Itemized Deductions, "but only to the extent of gambling winnings reported on Schedule 1 (Form 1040), line 8b"; p525 p. 33, Gambling winnings, "If you’re in the trade or business of gambling, use Schedule C (Form 1040)" (2025; printed date 2025-12-08; sha256 b0999b12)

## amb.2025.jury_24a_cap

- Text at issue: Schedule 1, line 24a (i1040gi p. 99): "Enter your jury duty pay if you gave the pay to your employer because your employer paid your salary while you served on the jury." Nothing says what to do with an amount given to the employer above the jury duty pay on line 8h.
- Candidate readings: The amount given to the employer is asked; an amount above line 8h is an impossible entry and is refused. | Line 24a is the smaller of the amount given and line 8h.
- **Chosen:** The first (s1.jury_over refuses s1.line24a).
- Reason: The pay given to the employer is part of the pay received (p525 p. 34, "you can deduct the amount turned over to your employer"), so a larger amount is an entry error to correct, not a case to cap silently; as with w2.g_bad, the refusal fires only on an impossible entry. Premise map Q14, left open by D3.
- Status: The authoring agent's reading, Stage 16 (T-053), for the owner.
- Cite: [i1040gi] p. 99, Line 24a, "Enter your jury duty pay if you gave the pay to your employer because your employer paid your salary while you served on the jury" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_not_itemized

- Text at issue: i1040gi p. 88, Line 1, TIP: "None of your refund is taxable if, in the year you paid the tax, you either (a) didn’t itemize deductions, or (b) elected to deduct state and local general sales taxes instead of state and local income taxes." Pub. 525 p. 24 also says that when you could choose income or sales taxes "the maximum refund that you may have to include in income is limited to the excess of the tax you chose to deduct for that year over the tax you didn’t choose to deduct", which read alone suggests a cap rather than zero for a filer who deducted sales taxes.
- Candidate readings: Schedule 1 line 1 is zero, and the worksheet is not used, when you did not itemize for 2024 or deducted general sales taxes instead of income taxes; the worksheet is used only when you itemized and deducted income taxes. | A filer who deducted sales taxes includes the income tax refund up to the excess of the sales tax over the income tax.
- **Chosen:** The first (refund.worksheet, refund.taxable).
- Reason: The owner's decision D5, with the verification's correction E5 of the premise map. The cap in Pub. 525 limits the refund of the tax you chose to deduct; for an income tax refund when sales tax was deducted, Pub. 525 p. 24, Example 27, says "Because you didn’t choose to deduct the state income tax, you don’t include the state income tax refund in income", agreeing with the TIP. A refund of the sales tax itself is a different recovery, refused (refund.other).
- Status: Owner decision, Stage 16 (T-053, D5).
- Cite: [i1040gi] p. 88, Line 1, "None of your refund is taxable if, in the year you paid the tax"; p525 p. 24, State tax refund, "Because you didn’t choose to deduct the state income tax, you don’t include the state income tax refund in income" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_exceptions

- Text at issue: i1040gi pp. 88-89, Line 1: "Exception. See Itemized Deduction Recoveries in Pub. 525 instead of using the State and Local Income Tax Refund Worksheet in these instructions if any of the following applies", items 1 to 9; Pub. 525 p. 24 adds a nonresident alien. The exceptions say when the worksheet may not be used; they do not say whether they matter when no worksheet is needed because you did not itemize for 2024 or deducted sales taxes.
- Candidate readings: Ask items 1 and 5 (a refund for another year; 2024 state or local income tax paid in 2025, such as a last 2024 estimated payment made in 2025, or paid before 2024, such as a 2024 estimated payment made in December 2023) and Form 1099-G box 8 of every refund, and the rest (items 3, 4, 6, 7, 8, 9 and a 2024 Form 1040-NR) only when the worksheet would be used; refuse on Yes. Item 2 (refunds of other taxes) is asked of every return with the other recoveries. | Ask every exception of every refund, before the itemizing questions.
- **Chosen:** The first (refund.box8 and refund.not_prior_year on refund.taxable; refund.exc_tax and refund.exc_who on refund.line1; refund.other on Schedule 1 line 1).
- Reason: The TIP is stated for "the year you paid the tax", which is 2024 only when the refund is for 2024 and was paid then, so items 1 and 5 can make a refund taxable even when you did not itemize for 2024, and a part of the refund for a 2025 payment changes the 2025 deduction for taxes (Pub. 525 p. 24, Example 28). A 2024 refund of tax paid before 2024 is a recovery for the year in which the tax was paid (Pub. 525 p. 24, Recovery for 2 or more years), so it is asked with item 5 and refused by refund.not_prior_year. Items 3, 4, 6, 7, 8 and 9 and the nonresident rule change only how much of a refund of a deducted tax is included; when no income tax was deducted for 2024, none is (Pub. 525 p. 24, Deductions not itemized). Box 8 sends a taxable refund to Schedule C or F whatever the itemizing. A recovery deducted on an earlier Form 8960 is refused by f8960.refund when Form 8960 is filed (modified AGI above the threshold); below the threshold it changes no amount.
- Status: Agent reading within the owner's decision D5, Stage 16 (T-053), for the owner's review.
- Cite: [i1040gi] pp. 88–89, Line 1, "Exception. See Itemized Deduction Recoveries in Pub. 525 instead of using the State and Local Income Tax Refund Worksheet"; p525 p. 24, Deductions not itemized (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_cap_5d

- Text at issue: i1040gi p. 90, State and Local Income Tax Refund Worksheet, line 1: "But don’t enter more than the amount of your state and local income taxes shown on your 2024 Schedule A, line 5d." Line 5d of the 2024 Schedule A is the total of line 5a (income or general sales taxes), 5b (real estate taxes) and 5c (personal property taxes); the income tax alone is on line 5a.
- Candidate readings: Cap line 1 at the amount on 2024 Schedule A line 5d, as printed. | Cap line 1 at the income tax part, line 5a.
- **Chosen:** The first (refund.line1).
- Reason: The owner's decision D6(a). The worksheet names line 5d. A refund larger than the income tax deducted on line 5a is exception 4 territory when sales taxes could have been deducted, and is caught there (refund.exc_tax).
- Status: Owner decision, Stage 16 (T-053, D6).
- Cite: [i1040gi] p. 90, State and Local Income Tax Refund Worksheet—Schedule 1, Line 1, line 1, "But don’t enter more than the amount of your state and local income taxes shown on your 2024 Schedule A, line 5d" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_paid_5d

- Text at issue: i1040gi p. 90, State and Local Income Tax Refund Worksheet, line 2: "the amount of state and local income taxes (or general sales taxes), real estate taxes, and personal property taxes paid in 2024 (generally, this is the amount reported on your 2024 Schedule A, line 5d)". "Generally" admits a paid amount different from line 5d without saying when.
- Candidate readings: Ask the amount reported on 2024 Schedule A line 5d, and use it both for the line 1 limit and for the amount paid on line 2. | Ask the amount paid in 2024 separately from line 5d.
- **Chosen:** The first (refund.line5d_prior_year).
- Reason: The owner's decision D6(b). The worksheet itself takes line 5d as the usual amount, and a filer reads it from the 2024 return.
- Status: Owner decision, Stage 16 (T-053, D6).
- Cite: [i1040gi] p. 90, State and Local Income Tax Refund Worksheet—Schedule 1, Line 1, line 2, "(generally, this is the amount reported on your 2024 Schedule A, line 5d)" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_boxes_2024

- Text at issue: i1040gi p. 90, State and Local Income Tax Refund Worksheet, line 6: "Check any boxes that apply. You were born before January 2, 1960. You are blind. Spouse was born before January 2, 1960. Spouse is blind." with the footnote "If your filing status is married filing separately, you can check the boxes for your spouse only if your spouse had no income, isn’t filing a return, and can’t be claimed as a dependent on another person’s return." The boxes are those of the 2024 standard deduction; the 2024 spouse may not be the 2025 spouse, and the worksheet does not say when blindness is judged or when a spouse box applies for a 2024 status other than married filing separately.
- Candidate readings: Ask four yes/no questions about 2024 (born before January 2, 1960; blind at the end of 2024; the same for the spouse on the 2024 return, with the married filing separately conditions in the spouse questions); ask the spouse questions only when the 2024 filing status was married filing jointly or married filing separately; each box checked adds the per-box amount. | Ask one count of boxes checked. | Derive the boxes from the 2025 person records.
- **Chosen:** The first (refund.you_born, refund.you_blind, refund.spouse_born, refund.spouse_blind, refund.spouse_boxes).
- Reason: The owner's decision D6(c) (four yes/no questions, since a 2024 spouse may not be the 2025 one). Blindness at the end of the year and the spouse boxes for a joint or separate return follow the standard deduction instructions (i1040gi p. 33, Line 12d, for 2025, "If you or your spouse (if you are married and filing a joint return) were born before January 2, 1961, or were blind at the end of 2025" and "Don’t check any boxes for your spouse if your filing status is head of household"); a single or qualifying surviving spouse return has no spouse whose boxes it checks. The worksheet's "number of boxes checked" times the amount is written as the sum of the amount for each box checked (no atom makes a count from yes/no answers on a return-level form); the two are equal.
- Status: Owner decision D6(c), Stage 16 (T-053); the timing of blindness and the statuses with spouse boxes are the agent's reading, for the owner's review.
- Cite: [i1040gi] p. 90, State and Local Income Tax Refund Worksheet—Schedule 1, Line 1, line 6, "Check any boxes that apply"; p. 33, Line 12d, "Don’t check any boxes for your spouse if your filing status is head of household" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.refund_two_returns

- Text at issue: i1040gi p. 90, State and Local Income Tax Refund Worksheet, lines 1, 2, 4 and 5 test a refund against one 2024 return ("your 2024 Schedule A, line 5d", "line 5e", "line 17" and "the filing status claimed on your 2024 Form 1040 or 1040-SR"). A couple filing jointly for 2025 who each filed their own 2024 return (each single before marrying, or married filing separately) can have refunds of tax deducted on two different 2024 returns. The Exception (items 1 to 9, p. 89) does not name the case; item 9 covers only a refund from a joint state return when the 2025 return is not joint with the same person.
- Candidate readings: On a joint 2025 return, ask whether the refunds are of both spouses' 2024 tax on separate 2024 returns. If so, none is taxable when neither return itemized with state and local income taxes deducted, and otherwise the return is refused. When only one spouse's refund is involved, the worksheet's 2024 figures are that spouse's own 2024 return's. | Run the worksheet once for each spouse's refund against that spouse's 2024 return and add the two taxable parts. | Run one worksheet on the combined refund against whichever 2024 return is entered.
- **Chosen:** The first (refund.two_returns, refund.two_itemized, refund.worksheet, and the refusal on refund.taxable).
- Reason: The worksheet is written for one 2024 return, and a recovery is included only to the extent the deduction reduced the tax of the year in which it was taken (Pub. 525 p. 24, Itemized Deduction Recoveries), so a refund belongs with the return on which its tax was deducted. The instructions do not say how to combine two 2024 returns. The second reading is the likely method, but it is arithmetic the instructions do not print, and it doubles the worksheet's questions for a rare case. The third can be wrong in either direction (BUG-0593). When neither 2024 return deducted state and local income taxes, the TIP on p. 88 makes the answer zero whichever return is meant, so it is not refused.
- Status: Agent reading (lane g1-f4, BUG-0593), for the owner's review.
- Cite: [i1040gi] p. 90, State and Local Income Tax Refund Worksheet—Schedule 1, Line 1, line 1, "But don’t enter more than the amount of your state and local income taxes shown on your 2024 Schedule A, line 5d"; p. 88, Line 1, "None of your refund is taxable if, in the year you paid the tax" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.alimony_screen

- Text at issue: Form 1040 instructions, Lines 2a and 2b and Line 19a: alimony under a divorce or separation agreement entered into on or before December 31, 2018 (and not changed to exclude it) is income to the recipient and deductible by the payer; "If you are including alimony payments from more than one divorce or separation agreement in your income, enter the total". Pub. 504 adds the recapture rule (Worksheet 1), the statement for more than one recipient and the rules for payments partly child support.
- Candidate readings: Compute lines 2a and 19a from the amounts received and paid under pre-2019 agreements, and refuse, by one screen, more than one agreement or recipient, a recapture of alimony, and payments of which part is child support. | Compute them for any number of agreements, as line 2a's total, refusing only the recapture. | Refuse alimony altogether.
- **Chosen:** The first (s1.alimony, s1.alimony_unsupported; amounts under an agreement entered into after 2018, or paid after a change after 2018 that expressly applies the post-2018 rules (one that states that those rules apply, or that alimony isn't deductible by the payer or isn't included in the recipient's income), are not asked, as the questions say, and are neither income nor deductible).
- Reason: The owner's decision (Stage 16 decision batch, D2, with the screens of the premise map, R-ALI-1 and R-ALI-2). The statement listing the other agreements and recipients, and the recapture worksheet, are not prepared; a payment partly child support needs the Pub. 504 allocation rules.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [p504] p. 12, Alimony, "If you paid alimony to more than one person, enter the SSN or ITIN of one of the recipients"; p. 16, Recapture of Alimony; p. 13, Underpayment (2025; sha256 61bb4d52)

## amb.2025.s1_unnumbered_lines

- Text at issue: Schedule 1 line 2b ("Date of original divorce or separation agreement"), line 19b ("Recipient's SSN") and line 19c (the date again) are not amounts; the project has no text or date values for them.
- Candidate readings: Ask nothing and show a notice on the values sheet that the filer writes them on the form. | Ask them and show them on the values sheet.
- **Chosen:** The first (s1.line2b_notice, s1.line19b_notice, s1.line19c_notice, shown when line 2a or line 19a is more than zero).
- Reason: The owner's decision (Stage 16 decision batch, D12). No amount depends on them.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 89, Line 2b, "enter the month and year of your original divorce or separation agreement"; p. 95, Line 19c, "On line 19c, enter the month and year of your original divorce or separation agreement" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ewp_oid

- Text at issue: Form 1040 instructions, Line 18: "The Form 1099-INT or Form 1099-OID you received will show the amount of any penalty you were charged." The Schedule B screen (sb.unsupported) refuses only original issue discount not reported on a Form 1099-OID, so a penalty on a Form 1099-OID passes it.
- Candidate readings: One penalty input per interest payer that takes the penalty from either form (Form 1099-INT box 2, or the penalty shown on Form 1099-OID). | A Form 1099-INT box 2 input per payer, and a screen refusing a penalty reported on Form 1099-OID.
- **Chosen:** The first (interest.penalty, totaled on s1.line18 and copied to Form 8960 line 10).
- Reason: The owner's decision (Stage 16 decision batch, D2, as corrected by the verification, E4) allows an input or a screen; the instruction treats the two forms alike, so an input loses nothing. Form 1099-OID is not archived, so its box number is not named.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 95, Line 18, "The Form 1099-INT or Form 1099-OID you received will show the amount of any penalty you were charged" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.cod_fully_taxable

- Text at issue: Form 1040 instructions, Line 8c: "Canceled debt may be shown in box 2 of Form 1099-C. However, part or all of your income from cancellation of debt may be nontaxable. See Pub. 4681". Pub. 4681 lists exceptions (gifts, student loans, deductible debt, price reductions) and exclusions (bankruptcy, insolvency and others, Form 982), and treats foreclosures, repossessions and abandonments separately.
- Candidate readings: Compute line 8c only for canceled nonbusiness debt that is fully taxable, refusing by one screen every exception or exclusion, business, rental or farm debt, foreclosures, repossessions and abandonments, deductible interest, nonrecourse debt and debt owed jointly with someone other than the spouse on the return. | Also compute an excepted student loan as not income (the premise map's R-COD-3).
- **Chosen:** The first (s1.cod_amount, s1.cod_unsupported). Student loans are refused with the other exceptions.
- Reason: The owner's decision (Stage 16 decision batch, D2, "fully taxable canceled nonbusiness debt"). An excepted student loan discharge is nontaxable and usually comes with no Form 1099-C (p. 3, TIP), so a filer who reports one is refused rather than told how much of it to include; the conservative choice where D2 is silent.
- Status: Owner decision, Stage 16 (T-053); the student loan refusal is the encoding's choice, for the owner.
- Cite: [p4681] p. 3, General Rules, "There are several exceptions and exclusions that may result in part or all of a canceled debt being nontaxable"; p. 4, Exceptions (2025; sha256 d87305a0)

## amb.2025.hsa_partial_exception

- Text at issue: Form 8889 instructions, Lines 17a and 17b: "If any of the exceptions apply to any of the distributions included on line 16, check the box on line 17a. Enter on line 17b only 20% (0.20) of any amount included on line 16 that does not meet any of the exceptions." When only part of line 16 is excepted (for example, the account beneficiary turned 65 during the year), the part subject to the tax depends on when each distribution was made.
- Candidate readings: The line 17a box as a question, and when it is checked, an input for the part of line 16 subject to the tax (at most line 16). | Refuse a partial exception.
- **Chosen:** The first (f8889.line17a, f8889.subject_part).
- Reason: The owner's decision (Stage 16 decision batch, D13). With the box unchecked all of line 16 is subject to the tax; with it checked and nothing subject, line 17b is zero.
- Cite: [i8889] p. 9, Exceptions to the Additional 20% Tax, "Enter on line 17b only 20% (0.20) of any amount included on line 16 that does not meet any of the exceptions" (2025; sha256 da6f2f58)

## amb.2025.ira_both_kinds

- Text at issue: i1040gi p. 95, Line 20, item 2: "If you are filing a joint return and you or your spouse made contributions to both a traditional IRA and a Roth IRA for 2025, don’t use the IRA Deduction Worksheet in these instructions."
- Candidate readings: Refuse a joint return with any traditional and any Roth contribution for 2025 between the spouses (you traditional and your spouse Roth included). | Refuse only when one spouse contributed to both kinds.
- **Chosen:** The first (ira.both_kinds).
- Reason: The owner's decision (Stage 16 decision 8). The Kay Bailey Hutchison limit reduces one spouse's limit by Roth contributions made for the other spouse (p590a p. 10), so the cross case can matter; the broad reading is the one that cannot leave a return the worksheet does not serve.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 95, Line 20, "If you are filing a joint return and you or your spouse made contributions to both a traditional IRA and a Roth IRA for 2025, don’t use the IRA Deduction Worksheet in these instructions" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_age50

- Text at issue: The IRA Deduction Worksheet uses "age 50 or older at the end of 2025" for the applicable amount, the line 7 rate and the caution below line 10; it gives no birth-date rule.
- Candidate readings: Ask each person directly whether they were age 50 or older at the end of 2025 (person.ira_age50). | Derive it from a birth-date cut (born before January 1, 1976, or before January 2, 1976 under the day-before rule Pub. 501 states for age 65).
- **Chosen:** The first.
- Reason: The owner's decision (Stage 16 decision 9(a)). The archived text states the day-before rule only for age 65 and the standard deduction; asking the age at the end of 2025 is the worksheet's own wording, as person.simple_age is for the SIMPLE catch-up.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, "$8,000 if age 50 or older at the end of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_covered

- Text at issue: i1040gi p. 96: "The “Retirement plan” box in box 13 of your Form W-2 should be checked if you were covered by a plan at work even if you weren’t vested in the plan. You are also covered by a plan if you were self-employed and had a SEP, SIMPLE, or qualified retirement plan." Pub. 590-A p. 12 adds plan-year rules and exceptions (reservists, volunteer firefighters) that box 13 alone does not settle.
- Candidate readings: One question per person whether they were covered by a retirement plan at work, with W-2 box 13 named in its help (person.ira_work_plan), together with the self-employed person's own SEP or SIMPLE plan already asked (person.plan, read only with a Schedule C). | A box 13 input on each Form W-2, with a question for coverage not shown on a W-2.
- **Chosen:** The first (person.ira_cov).
- Reason: The owner's decision (Stage 16 decision 9(b)). A self-employed person's own qualified plan other than a SEP or SIMPLE (such as a solo 401(k)) is refused by scope.schedule1, so person.plan covers the self-employed plans this tool computes.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 96, Were You Covered by a Retirement Plan?, "The “Retirement plan” box in box 13 of your Form W-2 should be checked if you were covered by a plan at work even if you weren’t vested in the plan" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_se_floor

- Text at issue: IRA Deduction Worksheet line 9: "Enter the earned income you (and your spouse if filing jointly) received as a self-employed individual or a partner ... minus any deductions on Schedule 1, lines 15 and 16. If zero or less, enter -0-." Pub. 590-A p. 7: "If you have a net loss from self-employment, don’t subtract the loss from your salaries or wages when figuring your total compensation."
- Candidate readings: Floor each person's self-employment earned income at zero, then add the two (person.ira_se, ira.line9). | Add the spouses' amounts and floor the total, as the worksheet prints it.
- **Chosen:** The first.
- Reason: The owner's decision (Stage 16 decision 9(c)). Pub. 590-A treats a self-employment loss as not reducing wages; the readings differ only on a joint return where one spouse has a self-employment loss and the other a profit.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [p590a] p. 7, Self-employment loss, "If you have a net loss from self-employment, don’t subtract the loss from your salaries or wages when figuring your total compensation" (2025; sha256 ca0e4287)

## amb.2025.ira_se_earned

- Text at issue: IRA Deduction Worksheet line 9: "Generally, this is your (and your spouse’s if filing jointly) net earnings from self-employment if your personal services were a material income-producing factor, minus any deductions on Schedule 1, lines 15 and 16." Pub. 590-A pp. 6-7: "compensation is the net earnings from your trade or business (provided your personal services are a material income-producing factor) reduced by" the plan deduction and the deductible part of self-employment tax.
- Candidate readings: The person's Schedule C net profit or loss (person.sc_total), less that person's Schedule 1 lines 15 and 16, with personal services taken as a material income-producing factor. | Schedule SE net earnings from self-employment (line 6, 92.35% of the profit), less lines 15 and 16. | Ask whether personal services were a material income-producing factor, and refuse when not.
- **Chosen:** The first.
- Reason: Pub. 590-A names the net earnings "from your trade or business" reduced by the two deductions, which is the net profit; the 92.35% figure would reduce the profit for the tax twice. A Schedule C business whose income comes mainly from capital rather than the owner's services is not screened (an open question for the owner).
- Status: Authoring reading, Stage 16 (T-053); for the owner.
- Cite: [p590a] p. 6, What Is Compensation?, "If you are self-employed (a sole proprietor or a partner), compensation is the net"; p. 7, "earnings from your trade or business (provided your personal services are a material income-producing factor) reduced by the total of" (2025; sha256 ca0e4287)

## amb.2025.ira_ssb_copy

- Text at issue: The Social Security Benefits Worksheet line 6 reads Schedule 1 line 20 (i1040gi p. 32, "Enter the total of the amounts from Schedule 1, lines 11 through 20, and 23 and 25"), and the IRA Deduction Worksheet line 3 reads Form 1040 line 9, which includes the taxable benefits (p. 97). The instructions route every case in which both are figured to Pub. 590-A (p. 31, Exception) or skip lines 2 through 6 of the IRA worksheet (p. 97), but the line graph has a cycle the build rejects.
- Candidate readings: The Social Security Benefits Worksheet reads its own copy of line 20 figured on the no-coverage path (the smallest of the applicable amount, line 10 and line 11 for each person, person.ira_ssb), which equals line 20 on every return the worksheet serves; the copy refuses when someone is covered and there are traditional contributions (the p. 31 exception), and ssb.pub915 keeps its own question. | IRA worksheet line 3 reads Form 1040 line 9 without the taxable benefits. | Derive the p. 31 refusal from the contribution and coverage answers instead of ssb.pub915.
- **Chosen:** The first (ssb.ira_line20, person.ira_ssb, ira.cov_gate).
- Reason: The owner's decision (Stage 16 decision 7). The IRA worksheet stays a literal transcription, and the special case sits where the instructions carve the exception, in the social security worksheet's own list. The copy's refusal fires only on a return that ssb.pub915 already refuses when answered as the instructions require.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 31, Lines 6a and 6b, Exception; p. 97, IRA Deduction Worksheet—Schedule 1, Line 20, "If you checked “No” on line 1a (and “No” on line 1b if married filing jointly), skip lines 2 through 6" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_line7_cents

- Text at issue: IRA Deduction Worksheet line 7: "Multiply lines 6a and 6b by the percentage below that applies to you. If the result isn’t a multiple of $10, increase it to the next multiple of $10 (for example, increase $490.30 to $500)." Line 6 can carry cents, and the product can then have a fraction of a cent.
- Candidate readings: Round the product half-up to the cent (multiply_rate, amb.2025.multiplication_subcent), then increase it to the next multiple of $10. | Increase the exact product to the next multiple of $10.
- **Chosen:** The first.
- Reason: The project's rule for products (amb.2025.multiplication_subcent). The readings differ only when the exact product is less than half a cent above a multiple of $10.
- Status: Authoring reading, Stage 16 (T-053).
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 7, "If the result isn’t a multiple of $10, increase it to the next multiple of $10 (for example, increase $490.30 to $500)" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_deduct_less

- Text at issue: IRA Deduction Worksheet line 12: "This is the most you can deduct. ... Or, if you want, you can deduct a smaller amount and treat the rest as a nondeductible contribution (see Form 8606)."
- Candidate readings: Compute the most you can deduct and refuse the election to deduct less (ira.deduct_less). | Take an input for the amount you choose to deduct.
- **Chosen:** The first.
- Reason: The owner's decision (Stage 16 decision 8). An input with no default would be asked of every filer with a deduction; the election is rare.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [i1040gi] p. 98, IRA Deduction Worksheet—Continued, line 12, "Or, if you want, you can deduct a smaller amount and treat the rest as a nondeductible contribution (see Form 8606)" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.ira_fellowship

- Text at issue: Pub. 590-A p. 6: "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes." IRA Deduction Worksheet line 8 lists wages, alimony and combat pay only.
- Candidate readings: Refuse the IRA deduction when such payments exist (ira.special, with box 11 and code Z amounts, reservist repayments and difficulty of care payments). | Add them to line 8. | Follow the worksheet and leave them out.
- **Chosen:** The first.
- Reason: The owner's decision (Stage 16 decision 8). The worksheet and the publication disagree; refusing cannot be wrong. Box 11 and code Z amounts are refused rather than taken as W-2 inputs, by the same decision.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [p590a] p. 6, What Is Compensation?, "certain non-tuition fellowship and stipend payments not reported to you on Form W-2 are treated as taxable compensation for IRA purposes" (2025; sha256 ca0e4287)

## amb.2025.savers_traditional

- Text at issue: Form 8880 line 1: "Traditional and Roth IRA contributions, and ABLE account contributions by the designated beneficiary for 2025. Do not include rollover contributions."
- Candidate readings: Count every traditional IRA contribution for 2025, deductible or not (IRA Deduction Worksheet line 11), with the Roth contributions. | Count only the deductible part.
- **Chosen:** The first (person.sav_line1 adds person.ira_contrib).
- Reason: The owner's decision (Stage 16 decision 10). The line names traditional IRA contributions without limiting them to the deductible ones. Excess or recharacterized contributions, traditional or Roth, are refused by one screen per person (person.ira_excess), which also answers Stage 15 owner question 4.
- Status: Owner decision, Stage 16 (T-053).
- Cite: [f8880] Form 8880 (2025), line 1, "Traditional and Roth IRA contributions" (2025; created 2025-11-04; sha256 ba2b2877)

## amb.2025.sa_medical_negative_agi

- Text at issue: Schedule A line 2 says "Enter amount from Form 1040 or 1040-SR, line 11b", line 3 "Multiply line 2 by 7.5% (0.075)" and line 4 "Subtract line 3 from line 1. If line 3 is more than line 1, enter -0-". When line 11b is negative, the printed arithmetic makes line 3 negative and line 4 larger than line 1: a deduction with nothing paid when line 1 is zero. The instruction allows "only the part of your medical and dental expenses that exceeds 7.5% of the amount of your adjusted gross income on Form 1040 or 1040-SR, line 11b".
- Candidate readings: Follow the printed arithmetic with the signed amount: line 3 negative, line 4 above line 1. | Enter line 11b on line 2 at no less than zero, so line 3 is never negative and line 4 never exceeds line 1.
- **Chosen:** The second (sa.agi_floor, copied to line 2).
- Reason: The instruction names a part of the expenses, and no part of the expenses exceeds the expenses themselves; the signed reading would deduct $324.85 of medical expenses on a return with none (engine differential case se-00255, BUG-0094). Tax-Calculator (calcfunctions.ItemDed, posagi = max(c00100, 0.)) and PolicyEngine-US both floor adjusted gross income at zero before taking the percentage. Equivalent to flooring line 3 at zero; the floor is placed on line 2's operand so that lines 3 and 4 keep their printed wording.
- Status: Applied for BUG-0094; both engines agree; the owner's decision is not yet recorded.
- Cite: [i1040sca] p. 1, Medical and Dental Expenses, "You can deduct only the part of your medical and dental expenses that exceeds 7.5% of the amount of your adjusted gross income on Form 1040 or 1040-SR, line 11b" (2025; printed date 2025-12-08; sha256 b0999b12)

## amb.2025.foster_parent_relationship

- Text at issue: Step 4 of "Who Qualifies as Your Dependent" lists "your father, mother, grandparent, or other direct ancestor" among the relatives who need not live with you all year (i1040gi p. 19) without saying whether a foster parent is a parent; Pub. 501 says "Your father, mother, grandparent, or other direct ancestor, but not foster parent" (p501 p. 19). The input dependent.relationship has one value, parent, for "father or mother".
- Candidate readings: A foster parent is a parent for Step 4, so the all-year test does not apply. | A foster parent is not a parent; a foster parent is a qualifying relative only as any other person who lived with you all year as a member of your household.
- **Chosen:** The second, as Pub. 501 states it; the gloss of the parent value says so and sends a foster parent to the other value, which carries the all-year test.
- Reason: The owner's decision of 2026-10-22 (integrity plan decision 9, Direct File finding F2). The 1040 instructions do not state the exclusion; Pub. 501 does, and the Direct File fact dictionary (TY2024) excludes a foster parent from its qualifying relative relationship test. A gloss on the existing value was chosen over a new enumeration value because no line computes on the distinction once the person is routed to the all-year test.
- Status: Owner decision, 2026-10-22 (docs/2026-10-22_integrity_plan.md, decision 9; reviews/2025/direct-file/predicates.md, finding F2).
- Cite: [p501] p. 19, Relatives who don't have to live with you, "Your father, mother, grandparent, or other direct ancestor, but not foster parent" (2025 returns; PDF created 2026-02-04; sha256 288b62a4)

## amb.2025.filer_under_16

- Text at issue: The archived instructions state no minimum age for a filer or a spouse on a joint return; the only sentence naming age 16 concerns electronic signatures (i1040gi p. 66, "You can’t use the Self-Select PIN method if you are a first-time filer under age 16 at the end of 2025"). Direct File (TY2024) knocks out a primary filer or a joint-return spouse under 16.
- Candidate readings: Compute the return for a filer of any age (the text has no rule). | Refuse a return on which you, or your spouse if filing jointly, were under age 16 at the end of 2025 (household.filer_under16), as an entry check.
- **Chosen:** The second. The refusal cites the one sentence the text has about age 16 and names the register entry; it does not claim the text forbids the return.
- Reason: The owner's decision of 2026-10-22 (integrity plan decision 10). A return for a child under 16 is one the tool's slice does not model well (Form 8615 is refused through scope.other_line16 only when the filer knows to answer it); the refusal makes the age an explicit entry rather than a silent assumption.
- Status: Owner decision, 2026-10-22 (docs/2026-10-22_integrity_plan.md, decision 10). The archived text states no such rule; this entry is the refusal's authority.
- Cite: [i1040gi] p. 66, Self-Select PIN, "You can’t use the Self-Select PIN method if you are a first-time filer under age 16 at the end of 2025" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.hoh_community_property

- Text at issue: i1040gi p. 23, Community Property States: "If you and your spouse lived in a community property state, you must usually follow state law to determine what is community income and what is separate income. For details, see Form 8958 and Pub. 555." The text names nine states (Arizona, California, Idaho, Louisiana, Nevada, New Mexico, Texas, Washington, and Wisconsin). p555 p. 2, Domicile: "If you and your spouse (or your RDP) have different domiciles, check the laws of each to see if you have community property, community income, or both." A married person filing as head of household (considered unmarried) reports their own income, which state law may define as half the community income.
- Candidate readings: Compute the return from the income entered, leaving community income allocation to the filer. | Refuse a married filer who files as head of household where either spouse lived in, or had a permanent home in, a community property state (household.hoh_community_property, through household.cp_any), since the tool cannot apply Pub. 555.
- **Chosen:** The second, for the nine states the instructions list (Direct File''s knockout tests eight; Louisiana is in the text and so in the question).
- Reason: The owner's decision of 2026-10-22 (integrity plan decision 10). The archived text states the community income rule but not a prohibition on the filing status; the refusal rests on the rule being outside the tool, not on a forbidden status. Married filing separately, the other case Direct File knocks out, is refused in a community property state by household.mfs_community_property (amb.2025.mfs_community_property). A registered domestic partner in Nevada, Washington or California (same paragraph) is asked and refused by household.rdp_community_property (BUG-0220).
- Status: Owner decision, 2026-10-22 (docs/2026-10-22_integrity_plan.md, decision 10).
- Cite: [i1040gi] p. 23, Community Property States, "If you and your spouse lived in a community property state, you must usually follow state law to determine what is community income and what is separate income. For details, see Form 8958 and Pub. 555" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.mfs_community_property

- Text at issue: i1040gi p. 14, Married Filing Separately: "Different rules apply to people in community property states; see Pub. 555." p504 p. 22, Community Property: "If your domicile is in a community property state during any part of your tax year, you may have community income" and "If you and your spouse file separate returns, you must report half of any income described by state law as community income". p555 p. 2, Domicile: "The law of the state, or the law of the foreign country, where you are domiciled will determine if you have community property, community income, or both. If you and your spouse (or your RDP) have different domiciles, check the laws of each"; p. 3: "When this publication refers to where you live, it means your domicile." The question asks where the filer lived or had a permanent home, and, for a filer who answers No, where the husband or wife did (household.spouse_cp_domicile).
- Candidate readings: Compute the separate return from the income entered, leaving the community income split to the filer. | Refuse a married filing separately return where the filer, or the husband or wife, lived in or had a permanent home in a community property state at any time in 2025 (household.mfs_community_property, through household.cp_any).
- **Chosen:** The second, on household.community_property and, when the filer answers No, household.spouse_cp_domicile, for the nine states the instructions list.
- Reason: The same ground as amb.2025.hoh_community_property (owner decision of 2026-10-22, integrity plan decision 10): the community income split of Pub. 555 is outside the tool. "Lived in" is broader than "domicile": a filer who lived in one of the states only temporarily is refused too, which errs toward refusing (settled as design decision D1 of the married-filing-separately scout, by the coordinator under the owner's delegation, 2026-11-15). The permanent-home clause and the question on the husband or wife cover the other side: a filer domiciled in one of the states who lived elsewhere (Pub. 555 makes active military pay earned while domiciled there community income, p. 6), and spouses with different domiciles, whose income Pub. 555 settles by the law of each (p. 2), which the tool cannot apply. The question on the husband or wife is not asked after a marriage that ended in 2025 (single or unmarried head of household): one step for about 14% of returns against a very rare case (coordinator, 2026-11-16). Such a return, where only the former husband or wife lived in or had a permanent home in one of the states, is computed without the split.
- Status: Coordinator decision under owner delegation, 2026-11-15 (docs/provisional/DECISIONS.md, lane mfs-l1, D1); the permanent-home clause and household.spouse_cp_domicile proposed in lane A1-jr, 2026-11-16, for the owner.
- Cite: [p555] p. 2, Domicile, "The law of the state, or the law of the foreign country, where you are domiciled will determine if you have community property, community income, or both. If you and your spouse (or your RDP) have different domiciles, check the laws of each"; p. 3, Domicile, "When this publication refers to where you live, it means your domicile."; p504 p. 22, Community Property, "If your domicile is in a community property state during any part of your tax year, you may have community income" (Rev. December 2024 (Publication 555 (Rev. 12-2024), Catalog Number 15103C, Feb 18, 2025); current irs-pdf edition, not year-specific; sha256 7a1e1f3a)

## amb.2025.mfs_lived_apart

- Text at issue: i1040gi p. 31, Line 6d, and p. 32, Social Security Benefits Worksheet, line 8: "lived apart from your spouse for all of 2025" and "lived with your spouse at any time in 2025"; p. 97, IRA Deduction Worksheet, line 2, the same words; p. 15, Married persons who live apart: "You lived apart from your spouse for the last 6 months of 2025. Temporary absences for special circumstances ... count as time lived in the home." Only the 6-month test states how a temporary absence counts; the all-year test is silent, and Pub. 915 only repeats the line 6d words (p. 1). p501 p. 8, Considered Unmarried, measures the 6-month test by the home: "Your spouse didn't live in your home during the last 6 months of the tax year." None says how spouses who were separated but shared a home count. The Earned Income Credit asks "Did you and your spouse have the same principal residence for the last 6 months of 2025?" (p. 41, Step 3, question 4) where its special rule says "You lived apart from your spouse for the last 6 months of 2025" (p. 44).
- Candidate readings: A temporary absence counts as living together for every test (all of 2025, the last 6 months, and EIC question 4), and EIC question 4 is No only when the spouses did not live together at any time in the last 6 months. | A temporary absence counts as living together only for the 6-month test; the all-year test reads physical living apart. | EIC question 4 is Yes only when the spouses shared a home for all of the last 6 months. | Spouses who were separated but shared a home lived apart for the all-year test (and for the 6-month test).
- **Chosen:** The first, with time in a shared home counted as living together whether or not the spouses were separated (the fourth reading rejected). One question (household.mfs_living) asks when the spouses lived together, with the temporary absence rule and the shared home in its help, and every test reads it.
- Reason: The 6-month rule's statement of temporary absences is the only one the archived text gives, and p501 p. 9 states the same rule for living in the home generally; applying it to the all-year test asks one fact once (norm N8). The EIC's special rule (p. 44) states the separated-spouse test as living apart for the last 6 months, so a spouse who lived with the filer at some time in those months fails it; the third reading would let that filer pass question 4 while failing the rule the question applies. The archived 6-month tests are stated by the home ("lived in the home", "didn’t live in your home"), so spouses under one roof did not live apart for them; reading the all-year test the same way asks one fact once, and the fourth reading would need a second question on estrangement that no source defines.
- Status: Coordinator decision under owner delegation, 2026-11-15 (docs/provisional/DECISIONS.md, lane mfs-l1); the shared home reading proposed in lane A1-jr, 2026-11-16, for the owner.
- Cite: [i1040gi] p. 15, Married persons who live apart, "Temporary absences for special circumstances, such as for business, medical care, school, or military service, count as time lived in the home"; p. 44, Special rule for separated spouses, "You lived apart from your spouse for the last 6 months of 2025"; p501 p. 8, Considered Unmarried, "Your spouse didn't live in your home during the last 6 months of the tax year" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.mfs_lived_apart_boxes

- Text at issue: i1040gi p. 31, Line 6d: "If you are married filing separately and you lived apart from your spouse for all of 2025, check the box on line 6d. If you don’t check the box on line 6d, you may get a math error notice from the IRS." The instruction sits under Lines 6a, 6b, 6c, and 6d (social security benefits) and does not say whether the box is checked on a return with no benefits.
- Candidate readings: Check line 6d on every married filing separately return whose filer lived apart all year. | Check line 6d only where the return has social security benefits (the worksheet is used).
- **Chosen:** The second.
- Reason: The box tells the IRS which line 8 base the worksheet used; without benefits there is no worksheet and no math error to avoid, and the first reading would ask every separate filer when they lived together for a box no amount depends on.
- Status: Coordinator decision under owner delegation, 2026-11-15 (docs/provisional/DECISIONS.md, lane mfs-l1).
- Cite: [i1040gi] p. 31, Line 6d, "If you are married filing separately and you lived apart from your spouse for all of 2025, check the box on line 6d. If you don’t check the box on line 6d, you may get a math error notice from the IRS." (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.sep_loss_floor

- Text at issue: Pub. 560 p. 39, Deduction Worksheet for Self-Employed, Step 3: "Net earnings from self-employment. Subtract step 2 from step 1", with no "-0-" instruction on Step 3 or any later step. With a Schedule C loss, Step 1 is negative, and the printed arithmetic carries a negative amount through Steps 5 and 7 to Step 21, "This is your maximum deductible contribution". The worksheet then says to enter "your actual contribution, not to exceed your maximum deductible contribution", which no contribution of zero or more can satisfy.
- Candidate readings: Follow the printed arithmetic: Steps 3, 5, 7 and 21 negative on a loss. | Floor Step 3 at zero (person.sep_s3), so Steps 5, 7 and 21 are zero on a loss.
- **Chosen:** The second.
- Reason: A maximum deductible contribution below zero has no meaning, and the first reading would make a zero contribution exceed it, refusing every return with a SEP plan and a Schedule C loss at person.sep_excess. On the second, a zero contribution deducts zero and any contribution above zero is refused as excess, which is the deduction the first reading gives wherever it gives one. Where both readings complete the return, no Form 1040 or Schedule 1 amount differs; only the printed worksheet steps do (BUG-0180, regression stage14.sep.loss_floor).
- Status: Applied for BUG-0180; the owner's decision is not yet recorded.
- Cite: [p560] p. 39, chapter 5, Deduction Worksheet for Self-Employed, Step 3, "Subtract step 2 from step 1", and Step 21, "This is your maximum deductible contribution" (For use in preparing 2025 returns; sha256 1f1f7abe)

## amb.2025.clcw_line1_signed

- Text at issue: Capital Loss Carryover Worksheet line 1: "Enter the amount from your 2024 Form 1040, 1040-SR, or 1040-NR, line 15. If the amount would have been a loss if you could enter a negative number on that line, enclose the amount in parentheses". The 2024 Form 1040 prints line 15 as line 11 less line 14, floored at zero, so the would-be loss is not on the return; the filer has to work it out.
- Candidate readings: Ask for one signed amount, the 2024 line 15 before its zero floor, with help text. | Ask for 2024 Form 1040 lines 11 and 14, as printed, and take line 1 as line 11 less line 14 (clcw.line1).
- **Chosen:** The second.
- Reason: Both lines are printed on the 2024 return, so nothing is computed by hand, and their difference is the amount the worksheet describes (2024 Form 1040 line 15 subtracts line 14 from line 11, archived under sources/2024). Owner's decision D2(a), 2026-10-27.
- Status: Owner decision, 2026-10-27 (research/premises/stage20-capital-loss-carryover.decisions.md, D2).
- Cite: [i1040sd] p. 10, Capital Loss Carryover Worksheet—Lines 6 and 14, line 1, "If the amount would have been a loss if you could enter a negative number on that line, enclose the amount in parentheses" (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.clcw_line2_printed

- Text at issue: Capital Loss Carryover Worksheet line 2: "Enter the loss from your 2024 Schedule D, line 21, as a positive amount". Pub. 550 says the carryover counts the year's allowable deduction "whether or not you claimed it", so where the 2024 return understated line 21 the printed and the allowable figures differ.
- Candidate readings: Take line 2 as printed on the 2024 Schedule D, refusing figures that cannot be right (more than $3,000, more than the loss on 2024 line 16, or less than the smaller of that loss and $1,500). | Recompute line 2 as the allowable loss from 2024 lines 7 and 15 and the 2024 filing status.
- **Chosen:** The first (clcw.line2, refused on clcw.bad; the lower bound is $1,500 because the 2024 status is not asked).
- Reason: The worksheet names the printed line, and the second reading needs the 2024 filing status as another question. The $3,000 bound applies whatever the 2024 status was, since a 2024 return married filing separately can precede a 2025 single return and its $1,500 limit cannot be assumed. Owner's decision D2(b), 2026-10-27.
- Status: Owner decision, 2026-10-27 (research/premises/stage20-capital-loss-carryover.decisions.md, D2).
- Cite: [p550] p. 102, Capital Losses, "whether or not you claimed it and whether or not you filed a return for the current year" (2025 returns; printed date 2026-03-05; sha256 83552968)

## amb.2025.clcw_to_2026

- Text at issue: Schedule D instructions, line 21: "You have a capital loss carryover from 2025 to 2026 if you have a loss on line 16" and "To figure any capital loss carryover to 2026, you will use the Capital Loss Carryover Worksheet in the 2026 Instructions for Schedule D. If you want to figure your carryover to 2026 now, see Pub. 550." Pub. 550 states the rule in prose; its worksheet is the one from 2024 to 2025.
- Candidate readings: Show no carryover to 2026, leaving it to the 2026 instructions. | Apply the 13 lines of the 2025 worksheet to this return, reading each 2024 figure as the 2025 one (clcw_next_year).
- **Chosen:** The second.
- Reason: The archived 2024 and 2025 editions of the worksheet differ only in their years (sources/2024/i1040sd p. 11, sources/2025/i1040sd p. 10), and the lines give Pub. 550's rule, "the amount of your total net loss that is more than the lesser of" the allowable deduction and taxable income increased by it (checked by brute force over random cases in the Stage 20 premise map and its verification). The figures are the inputs the 2026 return needs. Owner's decision D4, 2026-10-27.
- Status: Owner decision, 2026-10-27 (research/premises/stage20-capital-loss-carryover.decisions.md, D4).
- Cite: [i1040sd] p. 14, Line 21, "If you want to figure your carryover to 2026 now, see Pub. 550" (2025; printed date 2025-12-11; sha256 650643a6)

## amb.2025.ptc_dependent_filing

- Text at issue: Form 8962 line 2b counts the modified AGI of dependents "who are required to file an income tax return because their income meets the income tax return filing threshold". Chart B of the Form 1040 instructions gives the income thresholds for dependents; Chart C adds other reasons to file (self-employment earnings of $400 or more, advance payments of the premium tax credit), which are not income meeting a threshold in the sense of Chart B.
- Candidate readings: Count a claimed dependent required to file by Chart B (unearned, earned or gross income), not by Chart C alone. | Count any claimed dependent required to file for any reason, Chart C included.
- **Chosen:** The first (dependent.ptc_files, with Chart B in its question).
- Reason: The instructions name the income filing threshold, which is Chart B's test; Chart C's reasons are other requirements. The statute (26 U.S.C. 36B, archived as usc-26-36b) is the second reading. Owner's decision D7(b), 2026-10-28.
- Status: Owner decision, 2026-10-28 (research/premises/stage18-premium-tax-credit.decisions.md, D7).
- Cite: [i8962] p. 8, Line 2b, "Only include your dependents who are required to file an income tax return because their income meets the income tax return filing threshold." (2025; sha256 f4ac86ad)

## amb.2025.ptc_not_applicable

- Text at issue: Below 100% of the federal poverty line without the Marketplace-estimate exception, i8962 says "you are not an applicable taxpayer and you are not eligible to take the PTC. If APTC was paid for any individuals in your tax family, skip lines 7 and 8, and go to line 9." Unlike its rule for married filing separately, it does not say to enter -0- on line 24.
- Candidate readings: Line 24 is zero and line 25 the advance payments, so the excess is repaid up to the Table 5 limit. | Leave line 24 to the columns (e) figured without lines 7 and 8.
- **Chosen:** The first (f8962.line24 is zero when f8962.applicable is false).
- Reason: A taxpayer who is "not eligible to take the PTC" is allowed none; the columns that would figure it read the skipped lines 7 and 8. Owner's decision D7(a), 2026-10-28.
- Status: Owner decision, 2026-10-28 (research/premises/stage18-premium-tax-credit.decisions.md, D7).
- Cite: [i8962] p. 10, "If APTC was paid for any individuals in your tax family, skip lines 7 and 8, and go to line 9." (2025; sha256 f4ac86ad)

## amb.2025.ptc_1095a_cents

- Text at issue: i8962 p. 22, Entering amounts from Form 1095-A: "You should round the amounts on Form 1095-A to the nearest whole dollar and enter dollars only on Form 8962."
- Candidate readings: Keep the Form 1095-A amounts in exact cents. | Round each amount to the nearest dollar before it is used.
- **Chosen:** The first.
- Reason: "should" leaves rounding to the filer, and the tool keeps every entered amount as given (as amb.2025.sales_rounding does); a return that rounds can differ by a few dollars. Owner's decision D7(c), 2026-10-28.
- Status: Owner decision, 2026-10-28 (research/premises/stage18-premium-tax-credit.decisions.md, D7).
- Cite: [i8962] p. 22, "You should round the amounts on Form 1095-A to the nearest whole dollar and enter dollars only on Form 8962." (2025; sha256 f4ac86ad)

## amb.2025.ptc_annual_route

- Text at issue: Form 8962 line 10 is answered Yes when every Form 1095-A has full-year coverage with no changes in columns A and B; line 11 then uses the annual contribution amount (line 8a), where the monthly lines would use line 8b, line 8a divided by 12 and rounded to the dollar. The two can differ by a few dollars.
- Candidate readings: Line 10 is a test; when it holds, line 11 is used. | Let the filer choose whichever route gives the larger credit.
- **Chosen:** The first (f8962.line10 derived from the entries).
- Reason: The instructions make line 10 a test ("Check “Yes” and continue to line 11 if all of the following apply"), not a choice. Owner's decision D7(d), 2026-10-28.
- Status: Owner decision, 2026-10-28 (research/premises/stage18-premium-tax-credit.decisions.md, D7).
- Cite: [i8962] p. 14, Line 10, "Check “Yes” and continue to line 11 if all of the following apply for each qualified health plan" (2025; sha256 f4ac86ad)

## amb.2025.edu_ratio_places

- Text at issue: Form 8863 lines 6 and 17 say "Enter the result as a decimal (rounded to at least three places)".
- Candidate readings: Round the ratio half-up to exactly three decimal places, the least precision the text allows. | Keep the ratio at full precision, which also satisfies "at least three places".
- **Chosen:** The first (the prorate atom with places 3 on f8863.line7 and f8863.line18), as amb.2025.sli_ratio_places reads the same words.
- Reason: The owner's Stage 11 ruling on the same words, applied by the Stage 19 decision batch (Settled item 4). The readings differ by at most a few dollars of credit.
- Status: Owner decision, 2026-10-29 (research/premises/stage19-education-credits.decisions.md, Settled item 4).
- Cite: [f8863] p. 1, Part I, line 6, "Less than line 5, divide line 4 by line 5. Enter the result as a decimal (rounded to at least three places)." (2025; sha256 a251a1cf)

## amb.2025.edu_filer_tin

- Text at issue: i8863 p. 3, the American opportunity credit's fifth requirement: "Filers and students must have been issued a TIN by the due date of their 2025 return (including extensions)." On a joint return both spouses are filers.
- Candidate readings: Both spouses on a joint return must have a TIN by the due date (household.all_tin). | One spouse suffices.
- **Chosen:** The first; without it an American opportunity credit student goes to the lifetime learning credit (line 31).
- Reason: Both spouses are filers of a joint return, and the text says "Filers". The 2026 draft instructions read one spouse as enough, but under the new valid-SSN rule of P.L. 119-21 sec. 70606, which is not the 2025 text. Owner's decision D7(a), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage19-education-credits.decisions.md, D7).
- Cite: [i8863] p. 3, Student qualifications, "5. Filers and students must have been issued a TIN by the due date of their 2025 return (including extensions)." (2025; sha256 195cfd5e)

## amb.2025.edu_age_rule

- Text at issue: i8863 p. 7 tests the age "at the end of 2025" (under 18, age 18, over 18 and under 24) without saying when a birthday on January 1 counts.
- Candidate readings: Age at the end of 2025 by the day-before-the-birthday rule, from birth dates (born before January 2, 2008, January 2, 2007 and January 2, 2002). | The age in whole years on December 31, 2025, as the filer states it.
- **Chosen:** The first (person.sav_born, person.edu_over18 and person.edu_age24 feeding person.edu_kid).
- Reason: Pub. 501 states the rule for age 65 and the project's other birth-date questions apply it. Owner's decision D7(b), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage19-education-credits.decisions.md, D7).
- Cite: [i8863] p. 7, Line 7, "You don’t qualify for a refundable American opportunity credit if 1 (a, b, or c), 2, and 3 below apply to you." (2025; sha256 195cfd5e)

## amb.2025.edu_fulltime

- Text at issue: i8863 p. 7, line 7 condition 1c says "a full-time student (defined later)"; the definition that follows is headed "Solely for purposes of determining whether a scholarship is considered support".
- Candidate readings: The 5-month definition applies to condition 1c as well. | Condition 1c uses some other meaning of full-time student, which the instructions do not give.
- **Chosen:** The first (person.edu_fulltime asks the 5-month definition).
- Reason: Condition 1c points to "(defined later)", and the only definition later is the 5-month one. Owner's decision D7(c), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage19-education-credits.decisions.md, D7).
- Cite: [i8863] p. 7, Full-time student, "you were a full-time student for 2025 if during any part of any 5 calendar months during the year you were enrolled as a full-time student at an eligible educational institution (defined earlier)" (2025; sha256 195cfd5e)

## amb.2025.edu_1098t_date

- Text at issue: The Form 1098-T exception for a form the institution did not furnish: i8863 p. 1 says the request must be made "After January 31, 2026, but before you file the return"; Pub. 970 p. 2 says "After February 2, 2026 (January 31 falls on a Saturday)".
- Candidate readings: After February 2, 2026 (Pub. 970, the later revision). | After January 31, 2026 (i8863).
- **Chosen:** The first, in the help text of person.edu_1098t and dependent.edu_1098t.
- Reason: Pub. 970 is the later revision and explains the shift (January 31 falls on a Saturday). Owner's decision D7(d), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage19-education-credits.decisions.md, D7).
- Cite: [p970] p. 2, Reminders, "After February 2, 2026 (January 31 falls on a Saturday), but before you file your 2025 tax return, you or the student must request that the educational institution furnish Form 1098-T." (2025; sha256 167f3d6d)

## amb.2025.f5329_line1_codes

- Text at issue: i5329 p. 3, line 1, "Enter the amount of early distributions includible in income"; on its face this would take code 2 distributions too, with the same amount on line 2.
- Candidate readings: Line 1 holds only code 1 and code S distributions; a code 2 distribution, whose exception is shown by the code, is left off Form 5329. | Line 1 also takes code 2 distributions, offset on line 2.
- **Chosen:** The first (retirement.l1 is the taxable amount of a code 1 or S entry only).
- Reason: The tax is the same either way. Owner's decision D8(a), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D8).
- Cite: [i5329] p. 3, Line 1, "Enter the amount of early distributions includible in income (other than qualified disaster recovery distributions) that you received from:" (2025; sha256 aec3d325)

## amb.2025.f5329_line4_cents

- Text at issue: Form 5329 line 4 is 10% of line 3 for the person; i1040gi p. 112 says for the no-form path "multiply the taxable amount of the distribution by 10%", per distribution.
- Candidate readings: Figure line 4 once per person, at the cent, as the form does. | Figure 10% of each distribution and add them.
- **Chosen:** The first (f5329.tax10 and f5329.tax25 on the person's line 3).
- Reason: The two can differ by a cent on the no-form path only. Owner's decision D8(b), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D8).
- Cite: [f5329] p. 1, Part I, line 4, "Additional tax. Enter 10% (0.10) of line 3." (2025; sha256 2ad77023)

## amb.2025.f5329_birth_cap

- Text at issue: Exception 19: i5329 p. 5, "a distribution of up to $5,000 if made during the 1-year period beginning on the date your child was born or adopted"; p590b p. 28, "must not exceed $5,000 per taxpayer".
- Candidate readings: $5,000 per person for each birth or adoption. | $5,000 per person in all.
- **Chosen:** The first (person.x_cap19 is $5,000 times the number of births or adoptions).
- Reason: The instructions tie the amount to each birth or adoption, and the publication to each taxpayer; the statute (26 U.S.C. 72(t)(2)(H)) is to be archived as a second printing. Owner's decision D8(c), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D8).
- Cite: [p590b] p. 28, Qualified birth or adoption distribution, "A qualified birth or adoption distribution must not exceed $5,000 per taxpayer." (2025; sha256 d18a592e)

## amb.2025.f5329_medical_joint

- Text at issue: Exception 05 covers "unreimbursed medical expenses during the year minus 7.5% of your adjusted gross income"; on a joint return both spouses may claim it, and the archived text does not say how the joint excess is shared.
- Candidate readings: The excess of the joint medical expenses over 7.5% of joint AGI is one amount, shared by both spouses' forms. | Each spouse may use the whole excess.
- **Chosen:** The first (person.x_c05 limits each person to Schedule A line 4, and s2.e05_over refuses when the spouses together exceed it).
- Reason: Owner's decision D8(d), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D8).
- Cite: [i5329] p. 5, Line 2, "Qualified retirement plan distributions up to the amount you paid for unreimbursed medical expenses during the year minus 7.5% of your adjusted gross income (AGI) for the year." (2025; sha256 aec3d325)

## amb.2025.f5329_education_k12

- Text at issue: Exception 08 is for "IRA distributions made for qualified higher education expenses" (i5329 p. 5); p590b p. 27 also lists "Additional qualified education expenses in connection with elementary and secondary tuition".
- Candidate readings: The filer's adjusted qualified education expenses as entered, including K-12 tuition that p590b lists. | Higher education expenses only.
- **Chosen:** The first (retirement.exc_amount, as entered for exception 08).
- Reason: Owner's decision D8(e), 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D8).
- Cite: [i5329] p. 5, Line 2, "IRA distributions made for qualified higher education expenses." (2025; sha256 aec3d325)

## amb.2025.f5329_simple_limits

- Text at issue: Line 4 taxes the part of line 3 from a code S distribution at 25%; when a limited exception (05, 09, 19, 22 or 23) exceeds its limit across several distributions, the text does not say which distributions the limit falls on.
- Candidate readings: Refuse when a limited exception exceeds its limit for a person who also has a code S distribution. | Apply the limit first to the distributions taxed at 10% (or at 25%, or in proportion).
- **Chosen:** The first (person.x_limit_binds refuses Form 5329 line 4).
- Reason: The split changes the tax and the text gives no rule, so the tool refuses the narrow case rather than choose one; a session choice within the owner's D4, reported to the owner.
- Status: Owner decision, 2026-10-29 (confirmed the session reading made within D4, research/premises/stage21-form-5329.decisions.md).
- Cite: [i5329] p. 5, Line 4, "If any amount on line 3 was a distribution from a SIMPLE IRA received within 2 years from the date you first participated in the SIMPLE IRA plan, you must multiply that amount by 25% instead of 10%." (2025; sha256 aec3d325)

## amb.2025.f5329_joint_box

- Text at issue: The Schedule 2 line 8 box ("If not required, check here") on a joint return where one spouse must file Form 5329 and the other has only code 1 distributions taxed in full.
- Candidate readings: Prepare a Form 5329 for every person with an early distribution whenever anyone on the return must file one; check the box only when no one must. | Per person: the second spouse's 10% goes on line 8 directly beside the first spouse's form.
- **Chosen:** The first (s2.tax_favored_accounts_file and f5329.files; s2.tax_favored_accounts_box).
- Reason: The tax is the same either way, and the instructions give no way to mark the mixed case. Owner's decision D5, 2026-10-29.
- Status: Owner decision, 2026-10-29 (research/premises/stage21-form-5329.decisions.md, D5).
- Cite: [f1040s2] p. 1, Part II, line 8, "Additional tax on IRAs or other tax-favored accounts. Attach Form 5329 if required. If not required, check here" (2025; created 2025-05-08; sha256 64d867b6)

## amb.2025.ctc_spouse_itin_application

- Text at issue: i1040gi p. 22, after the credit for other dependents sentence: "If you apply for an ITIN on or before the due date of your 2025 return (including extensions) and the IRS issues you an ITIN as a result of the application, the IRS will consider your ITIN as issued on or before the due date of your return." Whether it also applies to the child tax credit's rule that the other spouse on a joint return "must have either an SSN or ITIN, and it must have been issued on or before the due date".
- Candidate readings: The deeming applies to the credit for other dependents only; the child tax credit's other spouse needs an SSN or ITIN issued by the due date. | The deeming applies wherever an ITIN must be issued by the due date, including the child tax credit's other spouse.
- **Chosen:** The first (household.id_count reads person.tin, not person.itin_applied; household.tin_count, for the credit for other dependents, reads both).
- Reason: The Schedule 8812 instructions, the specific source for the credit, state the other-spouse rule under "SSN Required Before the Due Date of Your Return To Claim the CTC and ACTC" without the deeming sentence and print the deeming sentence only under "TIN Required by Due Date of Your Return To Claim the ODC"; the general instructions place it after the credit for other dependents sentence. This keeps BUG-0049's reading. Raised by the completeness-review experiment (D5); the owner left the ruling to the session's judgment, 2026-10-30.

- Status: Session reading under the owner's delegation, 2026-10-30.
- Cite: [i1040s8812] SSN Required Before the Due Date of Your Return To Claim the CTC and ACTC; TIN Required by Due Date of Your Return To Claim the ODC (2025; printed date 2026-01-23; sha256 bb9788cd)

## amb.2025.div_gain_portions_disjoint

- Text at issue: Form 1099-DIV boxes 2b, 2c and 2d each show "the portion of the amount in box 2a" of one kind of gain; no instruction says whether one amount can be in two of them. div.bad_special refuses when boxes 2b, 2c and 2d together exceed box 2a, as well as when any one of them does.
- Candidate readings: The three portions are disjoint, so their sum cannot exceed box 2a; a larger sum is refused as an inconsistent entry. | The portions may overlap; only each box against box 2a is tested.
- **Chosen:** The first (div.bad_special tests div.special_total, boxes 2b plus 2c plus 2d, against box 2a).
- Reason: The issuer instructions define each box by a different kind of property: box 2b is unrecaptured section 1250 gain "from certain depreciable real property", box 2c section 1202 gain "from certain qualified small business stock", box 2d 28% rate gain "from sales or exchanges of collectibles"; and box 2a must "Include all amounts shown in boxes 2b, 2c, 2d, and 2f". No one gain comes from two of those kinds. Box 2f (section 897 gain from US real property interests) can share an amount with box 2b, and it is not in the sum. The reading can only refuse an entry, never change a computed amount, and any box 2c amount is refused in any case (div.section1202). Recorded under T-006.

- Status: Session reading under the owner's standing delegation (2026-11-03); the encoding is unchanged.
- Cite: [i1099div] p. 4, Box 2a, "Include all amounts shown in boxes 2b, 2c, 2d, and 2f"; Box 2b; Box 2c; Box 2d (January 2024 (continuous-use instructions); sha256 af89ec14)

## amb.2025.f5695_spouse_carryforward

- Text at issue: i5695 p. 1, Purpose of Form: "Also use Form 5695 to take any residential clean energy credit carryforward from 2024"; Form 5695 (2025), line 12: "Credit carryforward from 2024. Enter the amount, if any, from your 2024 Form 5695, line 16." The instructions do not say whether, on a joint 2025 return, line 12 takes a carryforward from a 2024 Form 5695 the spouse filed on a return of their own (a couple who married in 2025, or who filed separately for 2024), or the total when each spouse has one.
- Candidate readings: Count both spouses' carryforwards on a joint return (line 12 is the total of the line 16 amounts of every 2024 Form 5695 either spouse filed). | Count only a carryforward from a 2024 Form 5695 filed on a return of the person who is the taxpayer on the 2025 return.
- **Chosen:** The first (f5695.carry and f5695.carry_in ask about your or, on a joint return, your spouse's 2024 Form 5695, and line 12 takes the total).
- Reason: The general joint-return rule: "A married couple filing jointly report their combined income and deduct their combined allowable expenses on one return" (i1040gi p. 13). The instructions give no exception for this credit, and their joint-occupancy allocation "don't apply to married individuals filing a joint return" (i5695 p. 2). The reading matters only on a joint return where a spouse brings a carryforward from a separate 2024 return; were it wrong, line 12, line 15 and Schedule 3 line 5a would be overstated by that carryforward (BUG-0597).
- Status: Coordinator's decision D15 of the goal-1 round (2026-11-15), following the owner's reading of 2026-11-11; the encoding is unchanged.
- Cite: [i1040gi] p. 13, Married Filing Jointly, "A married couple filing jointly report their combined income and deduct their combined allowable expenses on one return"; i5695 p. 1, Purpose of Form, "Also use Form 5695 to take any residential clean energy credit carryforward from 2024"; i5695 p. 2, Joint occupancy, "These rules don't apply to married individuals filing a joint return." (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.k1p_activity_per_box

- Text at issue: Schedule K-1 (Form 1065) instructions, Box 1: "If the partnership had more than one trade or business activity, it will attach a statement identifying the income or loss from each activity"; boxes 2 and 3 say the same of rental activities. A K-1 without such a statement does not say in words that each box is one activity.
- Candidate readings: Each of boxes 1, 2 and 3 of a K-1 without the statement (boxes 22 and 23 unchecked) is one activity for Form 8582. | The amounts of one K-1 form a single activity.
- **Chosen:** The first (k1p.b1_*, k1p.b2_*, k1p.b3_*); a K-1 with box 22 or 23 checked is refused (k1p.r_b2223).
- Reason: The instructions route each box to a different part (box 2 to Part IV when actively participated, boxes 1 and 3 to Part V) and tie the multi-activity case to an attached statement, which boxes 22 and 23 announce; without it each box is one trade or business, rental real estate or other rental activity.
- Status: Coordinator's decision for lane x2-k1p (scout-k1 amb 1), 2026-11-15.
- Cite: [i1065sk1] p. 14, Box 1. Ordinary Business Income (Loss), "If the partnership had more than one trade or business activity, it will attach a statement identifying the income or loss from each activity" (2025; sha256 659063e0)

## amb.2025.k1p_basis_by_filer

- Text at issue: Schedule K-1 (Form 1065) instructions, Basis Limitations: "It’s the partner’s responsibility to track and maintain the information necessary to figure their adjusted basis in the partnership". The basis and at-risk limits are figured from facts the K-1 does not show (prior-year basis, contributions, loans).
- Candidate readings: The filer states whether the year's losses exceed basis and whether any amount is not at risk; a Yes refuses. | The Worksheet for Adjusting the Basis of a Partner’s Interest is encoded from the prior-year basis.
- **Chosen:** The first (k1p.basis_short, k1p.not_at_risk, asked only when the K-1 shows a loss).
- Reason: Owner decisions D-K2 and D-K3 (settled as the scout recommends). The worksheet needs the prior year's ending basis, which most filers do not hold in a form the tool can check; the refusal covers every case the limit changes.
- Status: Coordinator's decision for lane x2-k1p (D-K2, D-K3), 2026-11-15.
- Cite: [i1065sk1] p. 3, Basis Limitations, "a partner may only claim their share of a partnership loss (including a capital loss) to the extent it doesn’t exceed their adjusted basis in the partnership" (2025; sha256 659063e0)

## amb.2025.k1p_portfolio_no_sche

- Text at issue: Schedule E instructions, Line 28, and the K-1 instructions route boxes 5 to 9 to Schedule B, Form 1040 and Schedule D, not to Schedule E. Whether a K-1 with only portfolio amounts takes a row on Schedule E line 28 is not said.
- Candidate readings: A K-1 with nothing in boxes 1, 2, 3 or 4a and no held-back loss puts no row on Schedule E. | Every K-1 takes a row on line 28.
- **Chosen:** The first (k1p.sche_row).
- Reason: Line 28 columns (g) to (k) hold only passive and nonpassive income and losses; portfolio income "isn’t subject to the passive activity limitations" and is reported elsewhere, so a portfolio-only K-1 has nothing to enter on the row.
- Status: Coordinator's decision for lane x2-k1p (scout-k1 amb 7, D-K13), 2026-11-15.
- Cite: [i1065sk1] p. 15, Portfolio Income, "Portfolio income or loss (shown in boxes 5 through 9b and in box 11, code A) isn’t subject to the passive activity limitations" (2025; sha256 659063e0)

## amb.2025.k1p_box9c_business

- Text at issue: Schedule K-1 (Form 1065) instructions, Box 9c: "If the partnership reports only unrecaptured section 1250 gain from the sale or exchange of its business assets, it’ll enter a dollar amount in box 9c. If it reports the other two types of unrecaptured gain, it’ll provide an attached statement".
- Candidate readings: A dollar amount in box 9c is gain from the partnership's business assets (worksheet line 5); a statement is refused. | The amount may hold other types and must be split from the statement.
- **Chosen:** The first (k1p.box9c, help on the question; the statement case is named in help as outside the tool).
- Reason: The instructions tie the dollar amount to the business-asset type and the other types to an attached statement.
- Status: Coordinator's decision for lane x2-k1p (scout-k1 amb 8), 2026-11-15.
- Cite: [i1065sk1] p. 16, Box 9c. Unrecaptured Section 1250 Gain, "If the partnership reports only unrecaptured section 1250 gain from the sale or exchange of its business assets, it’ll enter a dollar amount in box 9c" (2025; sha256 659063e0)

## amb.2025.k1p_prior_with_activity

- Text at issue: Form 8582 instructions, Part IV and Part V column (c): prior-year unallowed losses are entered for each activity "from Part VII, column (c), of your 2024 Form 8582". An activity can carry such a loss in a year its K-1 box is blank.
- Candidate readings: The held-back loss question is asked of a K-1 with an amount in box 1, 2 or 3. | It is asked of every K-1.
- **Chosen:** The second (k1p.prior_any is asked on every K-1).
- Reason: The instructions enter the prior-year unallowed loss of each activity whether or not this year's box shows an amount; the first reading dropped such a loss (a deduction understated) to save one question on a portfolio-only K-1. To reverse, gate k1p.prior_any again on an amount in box 1, 2 or 3.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane k1), replacing the coordinator's decision for lane x2-k1p of 2026-11-15.
- Cite: [i8582] p. 10, Part IV, "You find these amounts in Part VII, column (c), of your 2024 Form 8582" (2025; sha256 76787e11)

## amb.2025.k1p_llc_member

- Text at issue: Schedule K-1 (Form 1065) item G puts "Limited partner or other LLC member" in one box, and the instructions say "Some members of other entities, such as ... limited liability companies (LLCs) that are classified as partnerships, may be treated as limited partners for certain purposes", without saying when. A limited partner meets material participation only by tests 1, 5 or 6 and cannot actively participate.
- Candidate readings: A member of an LLC who is not a manager is a limited partner for the participation tests (item G decides). | Such a member is not a limited partner, and all seven tests and active participation apply. | Refuse such a member where the tests matter (an amount in box 1 or box 2).
- **Chosen:** The third (k1p.is_llc, k1p.llc_member_active).
- Reason: The archived text leaves the question open ("may be treated"). Either of the first two readings understates tax in some return (the first can leave income passive that is not, the second can allow a loss that is passive), so the member is refused where the tests change an amount; a K-1 with only portfolio boxes is unaffected. To reverse, take out the k1p.llc_member_active refusal on k1p.screened (and the question k1p.is_llc), and item G decides again.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane k1).
- Cite: [i1065sk1] p. 2, Limited Partner, "may be treated as limited partners for certain purposes"; p. 9, Limited partners, "If you’re a limited partner, you must meet item 1, 5, or 6 above to qualify as having materially participated" (2025; sha256 659063e0)

## amb.2025.k1p_material_tests

- Text at issue: Schedule K-1 (Form 1065) instructions, Material participation: seven tests for individuals other than limited partners; "If you’re a limited partner, you must meet item 1, 5, or 6 above". Tests 4, 6 and 7 rest on facts outside the activity (other activities, earlier years, all facts and circumstances).
- Candidate readings: Tests 1, 2, 3 and 5 are asked in turn and decide; a Yes to test 4, 6 or 7 is refused; a partner who meets none is passive. | All seven tests are asked as one question with the tests in help.
- **Chosen:** The first (k1p.material, k1p.t4, k1p.t6, k1p.t7).
- Reason: Owner decision D-K5 (settled as the scout recommends). Item G answers which tests apply; a limited partner is asked tests 1, 5 and 6 only. The spouse's work counts ("any work that you or your spouse does").
- Status: Coordinator's decision for lane x2-k1p (D-K5), 2026-11-15.
- Cite: [i1065sk1] p. 9, Limited partners, "If you’re a limited partner, you must meet item 1, 5, or 6 above to qualify as having materially participated" (2025; sha256 659063e0)

## amb.2025.f7203_capital_lines

- Text at issue: Form 7203 line 3g reads "Net capital gains (enter losses in Part III)" and line 38 "Net capital loss", while Schedule K-1 (Form 1120-S) reports a net short-term amount (box 7) and a net long-term amount (box 8a) separately. The form does not say whether a short-term loss and a long-term gain are netted before the stock basis computation.
- Candidate readings: Enter each box on its own sign, a gain on line 3g and a loss on line 38, without netting box 7 against box 8a. | Net box 7 and box 8a first and enter the net on line 3g or line 38.
- **Chosen:** Each box on its own sign (k1s.gain7, k1s.gain8 on f7203.l3g; k1s.loss7, k1s.loss8 on f7203.a38).
- Reason: The instructions for line 3 say "Enter only positive amounts from Schedule K-1 (Form 1120-S) on line 3. Negative amounts (decreases to stock basis) are entered in Part III", which reads item by item; the order of basis adjustments (income first, losses last) gives the same ending basis either way when no loss is limited, and a capital loss that is limited is refused (f7203.cap_limited).

- Status: Lane x2-k1s reading, for the owner's ruling.
- Cite: [i7203] p. 2, Line 3, "Enter only positive amounts from Schedule K-1 (Form 1120-S) on line 3" (Rev. December 2022 (Instructions for Form 7203; the current irs-pdf edition; no 2025 revision exists); sha256 f2a4a124)

## amb.2025.f7203_prorata_places

- Text at issue: Form 7203 Part III column (c) asks for "the pro rata amount" of each loss when stock basis (line 10) is less than the total of the losses, and says the column (c) total "can't exceed the amount reported on line 10", without saying how the ratio is figured or rounded.
- Candidate readings: Each loss times line 10 divided by the line 47 total, the ratio rounded half-up to six places, the product to the cent; line 11 is the smaller of the column (c) total and line 10. | Keep the ratio exact and give any rounding remainder to one line so the column totals line 10 exactly. | The first, with each line of column (c) also kept within what line 10 leaves after the lines above it, so the column (c) total never exceeds line 10.
- **Chosen:** The third (f7203.c35_p to f7203.c38_p; f7203.c35_k to f7203.c38_k; f7203.room36 to f7203.room38).
- Reason: The instruction caps the column (c) total, line 47, at line 10, and the K-1 reads column (c) line by line (k1s.allowed1 to k1s.allowed3), so capping only line 11 let the allowed loss exceed stock basis by the rounding. Where the six-place ratio rounds up, the cents above line 10 come off the last line they reach, in the form's order; the allowed loss is never more than basis, so no tax is understated. To reverse, point f7203.c35 to f7203.c38 at the f7203.c35_p to f7203.c38_p lines again.

- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane k1), replacing lane x2-k1s's reading.
- Cite: [i7203] p. 4, Part III. Shareholder Allowable Loss and Deduction Items, "enter the pro rata amount on the corresponding line in column (c)" (Rev. December 2022 (Instructions for Form 7203; the current irs-pdf edition; no 2025 revision exists); sha256 f2a4a124)

## amb.2025.f7203_required

- Text at issue: Form 7203 is filed by shareholders who "Are claiming a deduction for their share of an aggregate loss from an S corporation" or "Received a non-dividend distribution". The instructions do not define "aggregate loss" for a K-1 with both income items and loss items.
- Candidate readings: Figure Form 7203 whenever any loss item (box 1, 2, 3, 7 or 8a below zero) or a distribution is reported. | Figure it only when the K-1's items net to a loss, or a distribution is reported.
- **Chosen:** Any loss item or a distribution (k1s.f7203_required).
- Reason: Every loss and deduction item is limited by basis item by item (Part III lists them line by line), so figuring basis whenever any loss item is present never omits a limitation; when basis covers the losses the result equals the K-1 amounts, so the broader reading can change no value, only add the two basis questions.

- Status: Lane x2-k1s reading, for the owner's ruling.
- Cite: [i7203] p. 1, Who Must File, "Are claiming a deduction for their share of an aggregate loss from an S corporation" (Rev. December 2022 (Instructions for Form 7203; the current irs-pdf edition; no 2025 revision exists); sha256 f2a4a124)

## amb.2025.k1s_qbi_basis

- Text at issue: The Schedule K-1 (Form 1120-S) instructions for box 17, code V, say to include in QBI "only those items that are qualified items of income, gain, deduction, and loss included or allowed in determining taxable income for the tax year", without saying how the qualified part of a loss partly suspended by the basis limitation is found.
- Candidate readings: Refuse a qualified business loss on a K-1 whose losses are partly carried forward by the basis limitation. | Scale the statement's QBI loss by the allowed share of the K-1's losses.
- **Chosen:** Refuse (k1s.qbi_cut).
- Reason: The statement reports QBI by business, while Form 7203 limits losses by kind across the whole K-1; no archived text says which part of the QBI loss the allowed loss carries, and the case is rare beside the computed one (basis covering the losses).

- Status: Lane x2-k1s reading, for the owner's ruling.
- Cite: [i1120ssk] p. 17, Code V. Section 199A information, "you must include only those items that are qualified items of income, gain, deduction, and loss included or allowed in determining taxable income for the tax year" (2025; sha256 fb6194da)

## amb.2025.mfs_spouse_qc

- Text at issue: On a separate return the husband or wife is "any other person" for Step 1 (i1040gi p. 17, "a qualifying child of any other person (other than your spouse if filing jointly)"), so a child who lived with both is the qualifying child of both. The tie-breaker rules decide only when the two "don’t file a joint return together but both parents claim the child" (p501 p. 15), and otherwise "you and the other person may be able to choose which of you claims the child" (p501 p. 17). The text does not say how a preparer of one spouse's return learns whether the other will claim, and a non-parent claims only with the higher AGI (i1040gi p. 21).
- Candidate readings: Ask whether the husband or wife is the only other such person and whether they will claim the child. When they will not, and you are the child's parent by birth or adoption, no tie-breaker arises and you claim the child; when they will, or you are not the child's parent, refuse at the tie-breaker gate. | Refuse every separate return on which the child is also the qualifying child of the husband or wife, as for any other person.
- **Chosen:** The first (dependent.other_only_spouse, dependent.spouse_claims, dependent.filer_parent; dependent.spouse_settles clears dependent.qc_tiebreak and dependent.eic_tiebreak only on the computed path).
- Reason: Pub. 501 Example 6 (p. 17) states the case: "You and your spouse will file separate returns. Your spouse agrees to let you treat your child as a qualifying child. This means, if your spouse doesn’t claim your child as a qualifying child, you can claim this child". The spouse's claim is a fact the filer can learn from the spouse, as Example 6 assumes. When the spouse also claims, the IRS rule by time lived and AGI needs the spouse's facts, and a stepparent, foster parent or other non-parent claims only with an AGI higher than the parent's (i1040gi p. 21), so those stay refused. When the spouse settles it but the child is not your qualifying child, the existing test still refuses a child who is the qualifying child of another taxpayer (Step 4). A parent who is refused because the spouse also claims is refused even where the spouse is a stepparent and the filer would win the tie-breaker as the only parent: the tool does not ask whether the spouse is a parent.
- Status: Owner decision D3 of the married-filing-separately round, settled as the design scout recommended (delegated to the coordinator, 2026-11-15); lane mfs-l4.
- Cite: [p501] p. 17, "Subject to these tiebreaker rules, you and the other person may be able to choose which of you claims the child as a qualifying child."; p. 17, Example 6—separated parents, "You and your spouse will file separate returns. Your spouse agrees to let you treat your child as a qualifying child. This means, if your spouse doesn’t claim your child as a qualifying child, you can claim this child as a qualifying child"; i1040gi p. 17, Step 1, "If the child meets the conditions to be a qualifying child of any other person (other than your spouse if filing jointly) for 2025" (2025 returns; PDF created 2026-02-04; sha256 288b62a4)

## amb.2025.rental_activity_per_property

- Text at issue: The instructions let a filer group rental activities into one appropriate economic unit, and do not say how a tool should treat several properties when the filer does not say.
- Candidate readings: Each property listed on Schedule E is one activity. | Ask how activities are grouped and allocate by group.
- **Chosen:** Each property is one activity; a filer who treats two or more rentals as one activity is refused (sche.grouped).
- Reason: Grouping changes the Part IV to VIII allocation; asking is rare and costly, so it is screened out.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [i8582] p. 1, Grouping of Activities (2025; sha256 76787e11)

## amb.2025.f8582_magi_build

- Text at issue: Form 8582 line 6 takes modified adjusted gross income "except don't take into account" any passive activity loss; the tool cannot read Form 1040 line 11 without a cycle (line 11 contains the allowed loss).
- Candidate readings: Build MAGI from the income lines with no Schedule E rental amount at all, adding royalty income (not passive) and subtracting the adjustments other than self-employment tax, IRA and student loan interest. | Start from AGI and add back the allowed passive loss.
- **Chosen:** The first.
- Reason: The two agree whenever line 9 is reached: line 9 is reached only when line 3 is a loss, and then the passive incomes and losses net to that loss, which MAGI leaves out. Taxable social security, the EE bond exclusion and adoption benefits are excluded or refused elsewhere.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [i8582] p. 11, Line 6, "To figure modified adjusted gross income, combine all the amounts used to figure adjusted gross income" (2025; sha256 76787e11)

## amb.2025.f8582_ratio_places

- Text at issue: Parts VI and VII divide each loss by the total of the column and multiply by line 9 (or line C); the instructions say the ratios must total 1.00 and column (c) must equal line 9, but give no number of places.
- Candidate readings: Ratios to six places, each product rounded to the cent; a cent of residue against line 9 is accepted. | Allocate the residue to the largest loss.
- **Chosen:** Ratios to six places, products to the cent (prorate, places 6).
- Reason: A cent of difference has no effect on the tax at whole-dollar rounding.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [i8582] p. 12, Part VI, "The total of all the ratios in column (b) must equal 1.00" (2025; sha256 76787e11)

## amb.2025.rental_use_ratio_places

- Text at issue: Pub. 527 divides expenses by the fraction of rental days over total days of use and shows the fraction as a rounded percent (85/99 (86%)).
- Candidate readings: Divide by the exact fraction, carried to six places. | Round the fraction to a whole percent.
- **Chosen:** Six places.
- Reason: The publication's percent is a display of the fraction; the fraction itself is exact.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [p527] p. 26, Dividing Expenses, "Your rental expenses are 85/99 (86%) of the cottage expenses" (2025; sha256 20c826e9)

## amb.2025.rental_overlap_days

- Text at issue: A day rented at a fair price on which the owner also used the unit counts as a rental day for dividing expenses but as a personal day for the home test.
- Candidate readings: Ask the personal days (all of them) and, beneath, how many were also fair rental days; divide by fair days over fair plus personal less overlap; test the home rule on personal days against fair days less overlap.
- **Chosen:** The reading above.
- Reason: It is the publication's own example (85/99 for division; 16 personal and 83 rental days for the home test).
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [p527] p. 26, Dwelling Unit Used as a Home, "count it as a day of personal use in applying both (1) and (2) above" (2025; sha256 20c826e9)

## amb.2025.rental_direct_expenses

- Text at issue: When a unit with personal use is not used as a home, Pub. 527 says to divide the expenses by days; Worksheet 5-1 (for a home) treats rental-only expenses such as advertising and commissions as undivided.
- Candidate readings: Divide every expense by the days fraction. | Leave rental-only expenses undivided.
- **Chosen:** Leave rental-only expenses undivided. Advertising (line 5) and commissions (line 8) are taken whole; every other expense line, management fees included, is divided by the days fraction.
- Reason: Worksheet 5-1, the stricter regime for a home, deducts in full the expenses "directly related only to the rental activity", naming rental agency fees and advertising, and Renting Part of Property leaves whole the expenses that belong only to the rental; the Schedule E instructions take out "expenses related to days of personal use", which these are not. Management fees, other interest and supplies stay divided because each can also pay for the dwelling's upkeep (Worksheet 5-1 line 4a divides upkeep) and the form does not ask which part is which.
- Status: Owner's ruling C1 (2026-11-16), replacing the coordinator's reading for lane x1-sche; awaiting review.
- Cite: [p527] p. 31, Line 2d, "Enter the total of your rental expenses that are directly related only to the rental activity" and "Also, include rental agency fees, advertising"; p. 29, Worksheet 5-1, line 2e, "Fully deductible rental expenses"; pp. 23-24, Renting Part of Property, "You don't have to divide the expenses that belong only to the rental part of your property"; p. 25, Dividing Expenses, "divide your expenses between the rental use and the personal use based on the number of days used for each purpose" (2025; sha256 20c826e9)

## amb.2025.rental_not_qbi

- Text at issue: A rental real estate activity is a trade or business for the qualified business income deduction if it meets the safe harbor or is a section 162 trade or business. i8995 p. 1: "an activity qualifies as a trade or business if your primary purpose for engaging in the activity is for income or profit and you're involved in the activity with continuity and regularity". Whether an ordinary landlord meets the standard is a question of fact the instructions do not settle.
- Candidate readings: Ask the fact in the instructions' own terms (sche.qbi_business, "run any of your rentals as a business ... regularly and continuously", with the safe harbor as an example), and refuse a Yes. | Ask whether the filer claims the deduction for a rental, or treats it as a business (the earlier wordings), and compute QBI without rentals on a No.
- **Chosen:** The first.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-1148), replacing the reading of 2026-11-15 (a rental is not a trade or business unless the filer says it is). Trade or business status is a fact, not an election, and a rental that is one must be counted in QBI; under the second reading a filer who never claimed it answers No and a rental loss is left out of QBI, overstating the deduction (understating tax). The first refuses more landlords who think of their rental as a business. Rev. Proc. 2019-38 is not archived. To reverse: restore the claim wording of sche.qbi_business's source and bank entry.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-1148).
- Cite: [i8995] p. 1, Trade or business, "an activity qualifies as a trade or business if your primary purpose for engaging in the activity is for income or profit and you’re involved in the activity with continuity and regularity" and "provides a safe harbor under which a rental real estate enterprise will be treated as a trade or business for purposes of the QBI deduction" (2025; printed date 2026-01-26; sha256 875843ba)

## amb.2025.rental_prior_depreciation_tables

- Text at issue: Depreciation of a building placed in service before 2025 is figured from Tables A-6 and A-7a, not taken from the filer's earlier depreciation schedule.
- Candidate readings: Figure it from the tables. | Ask for the amount on the prior schedule.
- **Chosen:** Figure it from the tables.
- Reason: The tables give the deduction the rules require; a schedule prepared another way is screened out (rprop.screen).
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [p946] p. 37, Using the MACRS Percentage Tables (For use in preparing 2025 returns; sha256 07fadfb2)

## amb.2025.f8582_shown

- Text at issue: Form 8582 need not be filed under the exception; the tool computes the same arithmetic either way.
- Candidate readings: Show the form only when it must be filed. | Always show it when there is a passive rental.
- **Chosen:** Show it only when required (f8582.required).
- Reason: Under the exception line 9 equals the total loss, so the allowed losses are the same.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [i8582] p. 1, Exception; p. 2, Coordination With Other Limitations, "If all the above conditions are met, your rental real estate losses are not limited, and you don’t need to complete Form 8582" (2025; sha256 76787e11)

## amb.2025.s1_ebl_rental

- Text at issue: The excess business loss screen counts Schedule C losses; the Schedule E instructions say a Schedule E loss may also be subject to it (Form 461 is not archived).
- Candidate readings: Count rental and royalty losses before the passive limit toward the screen. | Leave them out.
- **Chosen:** Count them (conservative: refuses more).
- Reason: Form 461 is not archived to say which rental losses are business losses.
- Status: Coordinator's decision for lane x1-sche (2026-11-15), as the design scout recommends; awaiting review.
- Cite: [i1040se] p. 1, Reminders, "you may be subject to a business loss limitation" (2025; sha256 ad71de35)

## amb.2025.sa_mfs_spouse_itemizes

- Text at issue: i1040gi p. 33, Line 12b: "If your filing status is married filing separately and your spouse itemizes deductions on their return, check the box on line 12b." Whether the spouse itemizes is the spouse's choice on another return, which the filer may not know when filing; the instructions do not say what a filer who does not know should do.
- Candidate readings: Ask the fact ("Is your husband or wife itemizing deductions on their own 2025 return?"), with help telling the filer to ask the spouse. | Refuse a married filing separately return whose filer does not know the spouse's choice.
- **Chosen:** The first (sa.spouse_itemizes, read through sa.mfs_spouse_itemizes).
- Reason: The line is a fact about the spouse's return, and a filer can find it out by asking; Pub. 504 p. 4: "If you and your spouse file separate returns and one of you itemizes deductions, the other spouse can’t use the standard deduction and should also itemize deductions." A wrong No overstates the standard deduction; the help says to ask.
- Status: Coordinator's decision for lane mfs-l2 (scout-mfs.md 3.7, settled as recommended under the owner's delegation, 2026-11-15).
- Cite: [i1040gi] p. 33, Line 12b, "If your filing status is married filing separately and your spouse itemizes deductions on their return, check the box on line 12b" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.sa_mfs_mortgage_limit

- Text at issue: i1040sca p. 8, Limits on home mortgage interest: "you can only deduct home mortgage interest on up to $750,000 ($375,000 if you are married filing separately) of that debt". The instructions do not say whether a married filing separately filer measures a mortgage owed jointly with the spouse at its whole balance or at a share; Pub. 936, which the instructions send the filer to, is not archived.
- Candidate readings: Count the whole balance of every loan on the home, including one shared with the spouse, against $375,000 ($500,000 for debt taken out on or before December 15, 2017); a filer over it is refused. | Count only the filer's share of a jointly owed loan.
- **Chosen:** The first (sa.mortgage_over_limit_mfs).
- Reason: The limit question only refuses, so counting the whole balance can only refuse a return that the share reading would compute; it cannot produce a wrong deduction. The rule leans to Yes (formal gates design, standing rule 6). The reading is reopened when Pub. 936 is archived.
- Status: Coordinator's decision for lane mfs-l2 (scout-mfs.md 3.3, settled as recommended under the owner's delegation, 2026-11-15).
- Cite: [i1040sca] p. 8, Limits on home mortgage interest, "deduct home mortgage interest on up to $750,000 ($375,000 if you are married filing separately) of that debt" (2025; printed date 2025-12-08; sha256 b0999b12)

## amb.2025.ira_mfs_spouse_covered

- Text at issue: i1040gi p. 96, Married persons filing separately: "If you weren’t covered by a retirement plan but your spouse was, you are considered covered by a plan unless you lived apart from your spouse for all of 2025." i1040gi p. 31, Lines 6a and 6b, Exception: do not use the Social Security Benefits Worksheet if "You made contributions to a traditional IRA for 2025 and you or your spouse were covered by a retirement plan at work or through self-employment." Whether "your spouse were covered" in the exception reaches a married filing separately filer who lived apart from the spouse all year, and whose spouse was covered, is not stated.
- Candidate readings: Ask the spouse's coverage only when it can change the worksheet (married filing separately, a traditional contribution, the filer not covered, and living together at some time in 2025); a filer who lived apart all year is treated as not covered through the spouse, for line 1a and for the social security exception alike. | Ask every married filing separately filer with a traditional contribution and social security benefits whether the spouse was covered, and refuse (ira.cov_gate) when the spouse was, even after living apart all year.
- **Chosen:** The first (ira.mfs_spouse_covered, ira.mfs_spouse_covered_if_asked).
- Reason: Pub. 590-A p. 13 states that a separate filer who lived apart all year has filing status single "for this purpose", and its Table 1-3 (p. 14) gives that filer the full deduction whatever the spouse's coverage; the spouse's coverage has no effect on that return. The readings differ only for a filer who lived apart all year, had social security benefits and a traditional contribution, was not covered and whose spouse was.
- Status: Coordinator's decision for lane mfs-l2 (scout-mfs.md 3.3, settled as recommended under the owner's delegation, 2026-11-15).
- Cite: [p590a] p. 13, Lived apart from spouse, "If you didn’t live with your spouse at any time during the year and you file a separate return, your filing status, for this purpose, is single" (2025; sha256 ca0e4287)

## amb.2025.s1_line20_box

- Text at issue: Schedule 1 (2025), line 20: "If you are married filing separately and lived apart from your spouse for the entire year (see instructions), check here". The box sits on the IRA deduction line; the instructions (i1040gi p. 96) give it under line 20 and do not say whether it is checked on a return that takes no IRA deduction.
- Candidate readings: Check the box when the filer is married filing separately, lived apart from the spouse all year, and made a traditional IRA contribution for 2025 (the IRA Deduction Worksheet is used). | Check it on every married filing separately return of a filer who lived apart all year.
- **Chosen:** The first (s1.line20_box).
- Reason: The box tells the IRS which line 2 amount of the worksheet applies ($89,000 rather than $10,000); i1040gi warns of a math error notice when it is missing, which arises only where an IRA deduction is figured. The first reading asks no MFS filer without an IRA contribution about living arrangements for a box that changes nothing.
- Status: Coordinator's decision for lane mfs-l2 (scout-mfs.md 3.7, amb.2025.mfs_lived_apart_boxes, settled as recommended under the owner's delegation, 2026-11-15).
- Cite: [i1040gi] p. 96, Married persons filing separately, "If you are married filing separately and you lived apart from your spouse for all of 2025, check the box on line 20. If you don’t check the box on line 20, you may get a math error notice from the IRS" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.rec_two_returns

- Text at issue: p525 p. 27, Worksheet 2: "Use information from your tax return for the year the expense was deducted." On a joint 2025 return, the amounts paid back may be for deductions on one 2024 return (a joint one, or one spouse's own) or on two (each spouse filed separately for 2024).
- Candidate readings: Worksheet 2 is completed once, against the one 2024 return the deductions were on; amounts for deductions on two 2024 returns are refused (they need a worksheet for each return, and the split of line 1 and line 8z for each). | Complete Worksheet 2 once against the combined figures of both 2024 returns.
- **Chosen:** The first (rec.two_returns, refused at rec.to_line8z).
- Reason: The worksheet's lines 4, 7 and 10 are figures of one return; combining two returns has no basis in the text, and the refund worksheet already refuses the like case for state refunds (amb.2025.refund_two_returns).
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [p525] p. 27, Worksheet 2, "Use information from your tax return for the year the expense was deducted" (2025; sha256 39b0fa5e)

## amb.2025.rec_mortgage_cap

- Text at issue: p525 p. 27, Worksheet 2, footnote 2 to line 2: "Don’t enter more than the amount deducted for the prior year." A mortgage interest refund (Form 1098 box 4) is asked as one amount.
- Candidate readings: Ask for the refund of mortgage interest deducted, capped in the question at the interest deducted (a refund above it happens only when the 2024 deduction was limited). | Ask the refund and the 2024 mortgage interest deducted separately and take the smaller, as for medical expenses.
- **Chosen:** The first (rec.mortgage).
- Reason: Mortgage interest is deducted in full unless the 2024 home mortgage limit applied; a separate question would be asked of every filer with a mortgage refund to serve that rare case. Medical expenses, deducted only above the 7.5% floor, take the second form (rec.medical_deducted), as in Example 34.
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [p525] p. 27, Worksheet 2, footnote 2, "Don’t enter more than the amount deducted for the prior year"; p. 26, Example 34, "the amount actually deducted" (2025; sha256 39b0fa5e)

## amb.2025.rec_ratio_places

- Text at issue: p525 p. 26, Worksheet 2a, lines 7 and 8: "divide line 1 by line 6. Then multiply by the amount on line 5"; p. 27, Worksheet 2, line A: "Divide the amount on line 1a by the amount on line 3. Enter the percentage". The precision of the ratio is not stated.
- Candidate readings: Round the ratio half-up to six decimal places, then the product half-up to the cent (the prorate atom). | Round the percentage to whole or tenths of a percent.
- **Chosen:** The first (rec.w2a_line7_share, rec.w2a_line8_share, rec.line_b_share).
- Reason: Six places leave the result within a cent of the exact product for any amount under $10,000 and match the precision used elsewhere for an unstated ratio (carloan). When line 11 equals line 3 the worksheet's own first case puts line 1a on Schedule 1 line 1 without a ratio (rec.line_b), and when line 1a or lines 1b and 2 are zero the ratio is exactly 0 or 1.
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [p525] p. 27, Worksheet 2, line A, "Divide the amount on line 1a by the amount on line 3. Enter the percentage" (2025; sha256 39b0fa5e)

## amb.2025.rec_line5

- Text at issue: p525 p. 27, Worksheet 2, line 5: "Enter any amount previously refunded to you (don’t enter an amount from line 1a, 1b, or 2)."
- Candidate readings: Zero for 2024 deductions recovered in 2025; an amount refunded during 2024 reduced the 2024 deduction itself. | Ask the filer for any amount previously refunded.
- **Chosen:** The first (rec.line5).
- Reason: For deductions of 2024 there is no year between the year of the deduction and 2025 in which an amount could have been refunded and included; a refund in 2024 itself reduced the deduction (p. 24, Recovery and expense in same year), so it is already out of line 4. Recoveries for earlier years are refused (rec.before_prior_year).
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [p525] p. 24, Recovery and expense in same year, "If the refund or other recovery and the expense occur in the same year, the recovery reduces the deduction or credit and isn’t reported as income" (2025; sha256 39b0fa5e)

## amb.2025.rec_prior_taxable

- Text at issue: p525 p. 27, Worksheet 2, line 10: "Taxable income for prior year (2024 Form 1040, line 15", with footnote 4: "If taxable income is a negative amount, enter that amount in brackets." Form 1040 line 15 cannot be negative; p. 26 says taxable income is negative when "the sum of lines 12 and 13, was more than line 11".
- Candidate readings: Ask whether 2024 line 15 is more than zero; if it is, line 10 is not negative and line 11 is line 9. Otherwise line 10 is 2024 line 11 less line 14 (lines 12 and 13 added), which can be negative. | Ask line 15 and treat a zero as zero.
- **Chosen:** The first (rec.ti_positive, rec.agi_prior, rec.ded_prior, rec.line10).
- Reason: The footnote forbids entering zero unless taxable income is exactly zero, and the 2024 Form 1040 line 14 is the sum of lines 12 and 13 that p. 26 compares with line 11. A negative 2024 taxable income while a net operating loss is carried into 2025 is refused (rec.nol_negative), since footnote 4 adds that it "will have to be adjusted for any net operating loss carryover".
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [p525] p. 26, Negative taxable income, "You have a negative taxable income for 2024 if your: • Form 1040, the sum of lines 12 and 13, was more than line 11" (2025; sha256 39b0fa5e)

## amb.2025.s1_nol_limit_test

- Text at issue: i172 p. 2: the deduction of NOLs from tax years after 2017 cannot exceed "80% of the excess (if any) of taxable income computed without regard to deductions for NOLs, or Qualified Business Income (QBI), or section 250 deductions". Taxable income figured without the NOL deduction is not on the return.
- Candidate readings: Compute the deduction as the whole carryover N only when N is at most four times T, where T is Form 1040 line 11b less line 14 with the deduction taken (unfloored); refuse otherwise. Sound when T0, taxable income without the NOL and QBI deductions, is at least T + N: then N ≤ 4T gives N ≤ 0.8(T + N) ≤ 0.8 T0. | Refigure taxable income without the deduction (a shadow chain of every AGI-dependent line) and apply the limit exactly.
- **Chosen:** The first (s1.nol_ti, s1.nol_ti4, s1.nol_limit_test, refused at f1040.line15 by s1.nol_limit).
- Reason: Owner decision D3 (lane x2-s1o, scout-s1-other): the sufficiency test is accepted. The premise T0 ≥ T + N holds when no deduction in scope rises with AGI. Checked against the forms (lane x2-s1o, 2026-11-15): the above-the-line deductions with phase-outs (student loan interest, IRA) fall as modified AGI rises; taxable social security benefits rise with other income, so AGI without the NOL is at least AGI with it plus N; the itemized deductions with an AGI floor (medical, casualty) and the SALT limit that falls above $500,000 of modified AGI fall as AGI rises; the larger of itemized and standard deductions keeps that direction; Schedule 1-A deductions (tips, overtime, car loan interest, seniors) phase out with modified AGI; the QBI deduction is left out of T0 and only lowers T. The one deduction that rises with AGI, charitable gifts under the AGI percentage limits, is refused when a limit binds (sa.charity_limited). NOLs from before 2018 (no 80% limit, deducted first) are refused (s1.nol_before_limit_date). The refusal sits on line 15, not on line 8a, because the test reads lines 11b and 14, which read line 8a.
- Status: Owner decision D3 of scout-s1-other, settled as the scout recommends (coordinator delegation, 2026-11-15); premise checked by lane x2-s1o.
- Cite: [i172] p. 2, "80% of the excess (if any) of taxable income computed without regard to deductions for NOLs, or Qualified Business Income (QBI), or section 250 deductions" (Rev. December 2024 (Instructions for Form 172; the current irs-pdf edition; names 2018 through 2025); sha256 15977bb6)

## amb.2025.f8853c_period

- Text at issue: i8853 pp. 8–9, Line 21: "The number of days in your LTC period depends on which method you choose to define the LTC period. Generally, you can choose either the Contract Period method or the Equal Payment Rate method."
- Candidate readings: The equal payment rate method, with one LTC period in 2025 (the days the one payment rate applied); a change of rate, or a second contract starting or stopping, makes more than one period and is refused. | The contract period method (a daily contract makes every day its own period).
- **Chosen:** The first (f8853c.days, f8853c.rate_changed).
- Reason: With one rate, the equal payment rate method gives one period and one Section C, which the form computes as printed; the contract period method for a daily contract would need a Section C per day. The filer may choose either method, so the first is a permitted choice, not a narrowing of the law.
- Status: Authoring agent's reading, lane x2-s1o (2026-11-15), for the owner.
- Cite: [i8853] p. 9, Method 2—Equal Payment Rate, "your LTC period is the period during which the insurance company uses the same payment rate to compute your benefits" (2025 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision); sha256 cefff141)

## amb.2025.f1116_ratio_places

- Text at issue: Form 1116 line 3f says "round off the result to at least four decimal places" and the Worksheet for Home Mortgage Interest line 3 says "rounded to at least four places"; line 19 says only "Divide line 17 by line 18" and states no rounding.
- Candidate readings: Round each ratio half-up to exactly four decimal places, the least precision lines 3f and the worksheet allow. | Keep each ratio at full precision, which also satisfies "at least four". | Round line 19 differently from line 3f (for example six places), since its text states no rounding.
- **Chosen:** Round lines 3f, the worksheet's line 3 and line 19 half-up to four decimal places (the prorate atom with places 4 on f1116col.line3g_figured, f1116col.line4a_figured and f1116.line21_figured).
- Reason: Four places is the least precision lines 3f and the worksheet allow, the instructions' own example ("round off to 0.8757"), and the precedent of amb.2025.sli_ratio_places. Line 19 is taken the same way so that one ratio rule runs through the form. The readings differ by cents: with line 20 of $10,095 a change of 0.00005 in the ratio moves line 21 by about 50 cents.

- Status: Lane x1-f1116 reading (scout readings A2 and D6), settled by the coordinator's delegation.
- Cite: [i1116] p. 18, Line 3f; p. 25, Line 19 (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_interest_threshold

- Text at issue: Lines 4a and 4b say that when gross foreign source income "doesn’t exceed $5,000, you can allocate all of your interest expense to U.S. source income."
- Candidate readings: The allocation is permitted, not required; the tool takes it whenever it is available. | The filer chooses, and may apportion interest even at $5,000 or less.
- **Chosen:** At $5,000 or less no interest expense is entered on lines 4a or 4b (f1116.foreign_over, f1116col.line4a).
- Reason: Allocating interest to U.S. income never lowers the credit limit, so taking the permission is never worse for the filer; asking would add a question no filer gains by answering the other way.

- Status: Lane x1-f1116 reading (scout reading A5), settled by the coordinator's delegation.
- Cite: [i1116] p. 18, Lines 4a and 4b (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_high_taxed

- Text at issue: Reg. 1.904-4(c)(1): income is high-taxed "if, after allocating expenses, losses, and other deductions ... the sum of the foreign income taxes paid ... exceeds the highest rate of tax specified in section 1 ... multiplied by the amount of such income"; (c)(3) groups a U.S. person's passive income received in the year into one item "subject to a withholding tax of fifteen percent or greater" and one "of less than fifteen percent (but greater than zero)"; (c)(2)(i) apportions deductions to the groups under 1.861-8.
- Candidate readings: The withholding rate of an item is the foreign tax on it divided by its income, taken per column and per kind (a column's dividends, a column's interest); deductions are apportioned to each group by its gross income over line 3e; the rate is 37 percent. | The rate of each payment is the rate the foreign law imposes on it, so a column whose payments straddle 15 percent (a fund's mix of countries) is split between the groups. | A lower rate for qualified dividends (20 percent under section 1(h)).
- **Chosen:** The first (f1116col.div_hi, f1116col.int_hi and the group lines; f1116.high_taxed when either group's tax is more than 37 percent of its income after deductions, refused on line 35).
- Reason: The regulation fixes the rate as the highest rate "specified in section 1", 37 percent for 2025, and (c)(2)(iii) makes the test before the section 904(b) adjustments, which is where qualified dividends get their lower rate; so the third reading is rejected. The return holds income and tax per column and kind, not per payment: a fund reports one foreign tax on one foreign income, and a country's treaty rate is normally one rate, so the per column and kind ratio is the payment's rate in the common cases. Every deduction on the returns computed (line 3c and home mortgage interest) is apportioned by gross income, so each group bears the same share of them; a group can be a loss only when all are, so the reallocation of (c)(2)(ii) never moves income between groups here. The residue is a column whose payments straddle 15 percent, classed by its average.

- Status: Lane x1-f1116 second pass, from the archived regulation; replaces the provisional 20 percent screen of scout decision D2.
- Cite: [cfr-26-1-904-4] p. 3, (c) High-taxed income; p. 4, (c)(2) and (c)(3) (26 CFR Ch. I (4-1-25 Edition), section 1.904-4 (GovInfo, GPO); sha256 811fd03e)

## amb.2025.f1116_itemized

- Text at issue: Line 3a lists "Medical expenses (line 4)", "General sales taxes", "Real estate taxes for your home" and "State and local personal property taxes"; state income taxes may need "a special allocation ... See Pub. 514"; Pub. 514 (p. 27) allocates state income tax by the income the state taxes; Reg. 1.861-8(e)(12)(i) apportions the charitable deduction "on the basis of the relative amounts of gross income from sources in the United States in each grouping".
- Candidate readings: Gifts to charity go to U.S. income (a foreign category holds no U.S.-source gross income) and gambling losses to the gambling winnings they offset, which are U.S. income on this path; neither is entered on Form 1116. State or local income tax is refused, since its foreign part needs the income the state taxes. | Gifts to charity are not definitely related and are apportioned with line 3b. | State income tax is apportioned by line 3d over line 3e on line 2.
- **Chosen:** The first (f1116.itemized_unread narrowed to Schedule A line 5a; f1116.line3a_itemized unchanged).
- Reason: The regulation, archived now, places the charitable deduction on U.S. income for every filer whose gift is allowed by section 170; the second reading follows Pub. 514's general list, which the regulation displaces. A gift allowed only by a treaty (to a Canadian, Mexican or Israeli charity) is apportioned by income from that country under (e)(12)(ii), which this reading does not catch; it is recorded here as the residue. Gambling losses are deductible only up to gambling winnings and are incurred in the activity that produces them; a foreign gambling winning is not passive income and refuses at ftc.all_passive. Pub. 514 makes the state tax rule depend on "the total income taxed by the state" against U.S. source income, and on whether the state exempts foreign income; neither is on the return, and the split of a capped line 5e between line 2 and line 3a is not stated, so the third reading is rejected and the refusal stays.

- Status: Lane x1-f1116 second pass, from Pub. 514 and Reg. 1.861-8 now archived; narrows scout decision D5.
- Cite: [p514] p. 27, State income taxes; Deductions not definitely related (2025 (Publication 514 (2025), Catalog Number 15018A, Jan 30, 2026); sha256 35061c2d)

## amb.2025.f1116_3b_items

- Text at issue: Line 3b: "any other deductions that don’t definitely relate to any specific type of income (for example, deductions shown on Schedule 1 (Form 1040), Part II, Adjustments to Income)"; the senior deduction is excluded and the car loan interest deduction goes to line 4b.
- Candidate readings: Every Schedule 1 Part II adjustment except student loan interest (line 4b) goes on line 3b; Schedule 1-A tips, overtime and the qualified business income deduction are left off as related to U.S. income. | An adjustment tied to particular U.S. income (for example educator expenses) is left off line 3b.
- **Chosen:** The first (f1116.line3b = Schedule 1 line 26 less line 21).
- Reason: It follows the example the instructions give. The adjustments that relate to self-employment do not arise on the returns computed, which refuse Schedule C on this path.

- Status: Lane x1-f1116 reading (scout reading A6), settled by the coordinator's delegation.
- Cite: [i1116] p. 17, Lines 3a and 3b (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_exception

- Text at issue: The adjustment exception may be elected ("you can elect not to adjust") when line 5 of the worksheet does not exceed the ceiling and foreign qualified dividends plus foreign capital gain distributions are "less than $20,000".
- Candidate readings: Take the exception whenever it applies, and test the $20,000 against all foreign dividends of the columns, which is never less than the foreign qualified dividends. | Compute both paths and take the larger credit.
- **Chosen:** The first (f1116.exception). A return that must adjust and cannot take the exception is refused (f1116.adjust).
- Reason: Not adjusting is the simple path the instructions describe first; testing all foreign dividends needs no question about which of them are qualified, and can only refuse a return the exact test would let through, never the reverse.

- Status: Lane x1-f1116 reading (scout reading A7 and decision D4), settled by the coordinator's delegation.
- Cite: [i1116] p. 9, Adjustment exception; p. 23, Line 18 (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_gross_income

- Text at issue: Lines 3d and 3e: "gross income means the total of your gross receipts (reduced by cost of goods sold), total capital and ordinary gains (before subtracting any losses), and all other income (before subtracting any deductions)".
- Candidate readings: Capital gains are taken sale entry by sale entry, adding each entry with a gain and leaving out each entry with a loss; an aggregate entry for a Form 8949 box counts as one entry. | Every transaction's gain is added, which for an aggregate entry needs the gross gains behind its net total.
- **Chosen:** The first (f1116.gains, with capital gain distributions from Schedule D line 13 added on line 3e).
- Reason: The entries are what the return holds. An aggregate entry nets gains and losses that the second reading would add separately, so where an aggregate entry hides a loss, line 3e is smaller under the first reading and the credit limit slightly lower.

- Status: Lane x1-f1116 reading (scout reading A1 and decision D6), settled by the coordinator's delegation.
- Cite: [i1116] p. 17, Lines 3d and 3e (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_carry_no_schedule_b

- Text at issue: i1116sb p. 1, Line 1: "Enter on line 1 the amounts from the appropriate columns of line 8 of the prior year Schedule B." i1116 p. 19, Line 10, Restrictions: for an election year, "Don’t reduce the carryback or carryforward by the amount you would have used in the election year", and "The carryback-carryforward period isn’t extended"; p514 p. 37: a year with no foreign income has no excess limit to absorb a carryover. A 2024 return that took the credit without Form 1116, or had no foreign income, has no 2024 Schedule B line 8, and the text does not say where line 1 comes from.
- Candidate readings: Compute the carryover through such a 2024 unreduced, entered from the latest Schedule B (Form 1116) by year of origin (a tax more than ten years old has expired and has no year to choose). | Refuse a carryover brought in through a 2024 election year or a 2024 with no foreign income.
- **Chosen:** The first (f1116sb.carry_through_prior refuses only the answer 'the tax was deducted, or no credit was taken'; the $f1116sbyr help says to use the latest Schedule B and enter each amount under the year it came from).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane L2 itemized). The amounts are fixed by the text: nothing is absorbed in an election year or a year without foreign income, so the latest Schedule B's line 8 columns are the 2025 line 1 amounts by year of origin; neither reading changes the tax on a correctly entered return, and the first computes a credit the law allows. The 'none' answer was already computed this way. To reverse: add the answers 'election' and 'none' to the test of f1116sb.carry_through_prior (forms/2025/f1116sb.yaml) and turn fixture f1116.carry_through_election_year and coverage row ftc1116.carryover_through_election_year into refusals.

- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane L2 itemized).
- Cite: [i1116] p. 19, Line 10, Restrictions (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f1116_carryback

- Text at issue: Pub. 514 p. 37: unused foreign tax "first" is paid in the first preceding year "up to the excess limit in that year"; i1116sb line 7: "Actual or estimated amount of line 6 to be carried back", with a difference corrected on the next year's line 2a.
- Candidate readings: The carryback is not elective; nothing is carried back by the tool, and a return whose 2024 passive limit had room (2024 Form 1116 line 24 less than line 23, or foreign income with no credit taken) is refused. | Enter zero on line 7 as an estimate in every case and let the next year's line 2a correct it. | Figure the carryback from the 2024 Form 1116 lines 23 and 14 and enter it on line 7.
- **Chosen:** The first (f1116sb.l7_xiii zero; f1116sb.prior_year asked when line 6 is above zero or a carryover is claimed; f1116sb.carryback refuses when line 6 is above zero).
- Reason: Coordinator decision D1 settles that the tool never carries back. The second reading would state a carryover to 2026 that the law has already reduced, and leave the filer unaware of a 2024 refund; the third needs an amended 2024 return, outside the tool. A 2024 election year takes no carryback (i1116 p. 19), nor does a year without foreign income (Pub. 514 p. 37, Example 2).

- Status: Lane x1-f1116 second pass under coordinator decision D1.
- Cite: [p514] p. 37, Carryback and Carryover (2025 (Publication 514 (2025), Catalog Number 15018A, Jan 30, 2026); sha256 35061c2d)

## amb.2025.f1116_carryover_election

- Text at issue: i1116 pp. 1-2: with the election, "You can't carry over to or from any other year any foreign taxes paid or accrued in a tax year to which the election applies (but carryovers to and from other years are unaffected)"; p. 19: no carryover is carried "to or from any year for which you made the election".
- Candidate readings: A filer with foreign tax carried into 2025 files Form 1116 (the election is not made), so the carryover is used. | Make the election whenever its conditions are met and leave the carryover for later years. | Figure both and take the larger credit for 2025.
- **Chosen:** The first (ftc.elect false when ftc.carryover_if_asked is true).
- Reason: The carryover can be used only on Form 1116, and each year it is not used brings its oldest column nearer to expiry. The election gives more only when this year's limit is below this year's foreign tax, where the Form 1116 carries the difference forward instead; the third reading would need both computations on every such return and files no Schedule B on the election path. Recorded for the owner.

- Status: Lane x1-f1116 second pass reading, for the owner.
- Cite: [i1116] pp. 1-2, election to claim the foreign tax credit without filing Form 1116; p. 19, Line 10 (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.f4137_reported_over_received

- Text at issue: Form 4137 (2025), line 4: "Subtract line 3 from line 2." Line 2 is the tips received (including the tips reported) and line 3 the tips reported; the form does not say what to enter when the tips reported are more than the tips received, for example tips reported in January 2026 for December 2025 and counted on the 2026 form.
- Candidate readings: Enter zero on line 4 (no unreported tips) when line 3 is more than line 2. | Enter the negative difference on line 4.
- **Chosen:** The first (f4137.line4 subtracts with a floor of zero).
- Reason: Line 4 is "Include as income on Form 1040 ... line 1c", the tips not reported; a negative unreported amount has no meaning there, and column (c) is to "Include all cash and charge tips you received", so it holds at least the tips reported. The reading matters only for inconsistent entries.
- Status: Lane x2-paynow2 (coverage expansion, pay not on a W-2), 2026-11-15.
- Cite: [f4137] p. 1, line 4, "Subtract line 3 from line 2. Include as income on Form 1040, 1040-SR, or 1040-NR, line 1c"; p. 2, Columns (c) and (d), "Include all cash and charge tips you received" (2025; created 2025-03-27 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision); sha256 f2f7a822)

## amb.2025.mw_all_nontaxable

- Text at issue: i1040gi p. 24, Line 1d: "Enter your taxable Medicaid waiver payments that were not reported on Form(s) W-2." Pub. 525 p. 33 treats certain Medicaid waiver payments as difficulty-of-care payments, excluded for care of an eligible individual living in the provider's home, but "to the extent they're received for more than" ten qualified foster individuals under age 19 or five aged 19 or older they are income.
- Candidate readings: Treat every Medicaid waiver payment the filer reports (pay for caring for someone who lives in the filer's home) as nontaxable, with no question on the number of people cared for. | Ask the number of people cared for and refuse when it is over the limits.
- **Chosen:** The first.
- Reason: The interview asks only about pay for care of someone living in the filer's home with them, the case Pub. 525 names; an individual care provider caring for more than five adults or ten children at home is taken to be outside the situations a filer of this tool reports. Were it wrong, line 1a or 1d would be right but Schedule 1 line 8s would exclude too much. Notice 2014-7 is not archived.
- Status: Lane x2-paynow2 (coverage expansion, pay not on a W-2), 2026-11-15.
- Cite: [p525] p. 33, "Certain Medicaid waiver payments are treated as difficulty-of-care payments when received by an individual care provider for caring for an eligible individual (whether related or unrelated) living in the provider’s home", "Ten qualified foster individuals under age 19, or", "Five qualified foster individuals age 19 or older" (2025; sha256 39b0fa5e)

## amb.2025.f4952_no_2024_form

- Text at issue: f4952 p. 1, Part I, line 2: "Disallowed investment interest expense from 2024 Form 4952, line 7". A filer who carried disallowed investment interest into 2024 and filed no 2024 Form 4952 (for example because the standard deduction was taken for 2024) has no 2024 line 7 to read.
- Candidate readings: Ask only for an amount on line 7 of a 2024 Form 4952; such a filer answers No and enters no carryforward. | Use the amount a 2024 Form 4952 would have shown on line 7 had one been completed (the carryforward, treated as 2024 investment interest, less the part the 2024 net investment income could have absorbed). | Use line 7 of the latest Form 4952 filed.
- **Chosen:** The second (f4952.carryover and f4952.prior_7 ask for line 7 of a 2024 Form 4952 or what line 7 of a correct 2024 Form 4952 would show, line 3 less line 6, not below zero), by rewording with no new input, as sd.carryover and clcw.prior_11 ask for a correct 2024 return.
- Reason: Pub. 550: "You can carry over the amount of investment interest you could not deduct because of this limit to the next tax year. The interest carried over is treated as investment interest paid or accrued in that next year." The third reading carries the whole earlier amount past a year whose net investment income could have absorbed it, so it can overstate line 2; it is not used. The second follows the quoted rule but asks the filer to complete a form for a past year. The first can understate the deduction, for a filer whose 2024 net investment income did not absorb the carryforward; it cannot overstate it.
- Status: Decided by owner delegation 2026-11-22, option (a) (the second reading, by rewording); applied in lane adlow (BUG-0833 part 2).
- Cite: [p550] p. 47, Limit on Deduction, "You can carry over the amount of investment interest you could not deduct because of this limit to the next tax year. The interest carried over is treated as investment interest paid or accrued in that next year." (2025 returns; printed date 2026-03-05; sha256 83552968)

## amb.2025.amt_transient

- Text at issue: i6251 p. 8, Line 3: "A qualified dwelling for AMT is a house, apartment, condominium, or mobile home not used on a transient basis." The instructions do not define "used on a transient basis".
- Candidate readings: A house, apartment, condominium or mobile home rented out for short stays is used on a transient basis, so its mortgage interest is a line 3 adjustment; asked in s2.amt_boat, whose Yes refuses. | Only a place run as lodging for passing guests, like a hotel, is meant; a second home that is sometimes rented for short stays is a qualified dwelling.
- **Chosen:** The first.
- Reason: Every Yes to s2.amt_boat refuses (Form 6251), so the broader reading can lose a case but cannot give a wrong value.
- Status: Planning lane plan-med-income (BUG-0900), drafted in lane patch-inc-m34, 2026-11-16; for the owner.
- Cite: [i6251] p. 8, Line 3, Mortgage Interest, "A qualified dwelling for AMT is a house, apartment, condominium, or mobile home not used on a transient basis" (2025 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision); sha256 b130e873)

## amb.2025.f8853c_line24_public

- Text at issue: i8853 p. 9, Line 24: "Enter the reimbursements you received or expect to receive through insurance or otherwise for qualified LTC services provided for the insured for LTC periods in 2025." The instructions do not say whether Medicaid or VA payments made straight to the care provider are reimbursements "through insurance or otherwise".
- Candidate readings: They are; they count on line 24 and lower the cost-based limit on line 25. | They are not; only payments under an insurance contract or a like arrangement count.
- **Chosen:** The first, as worded (the f8853c.line24 question follows i8853's "or otherwise" and names neither program).
- Reason: i8853 places no limit on "otherwise". If the second reading is right, a filer whose costs Medicaid or the VA paid would overstate line 24 and so the taxable amount on line 26. Money family or friends gave toward the care is excluded in the help: it is not a reimbursement of the filer's costs (inferred).
- Status: Planning lane plan-med-income (BUG-0873, owner decision 3), drafted in lane v2-income, 2026-11-16; for the owner.
- Cite: [i8853] p. 9, Line 24, "Enter the reimbursements you received or expect to receive through insurance or otherwise for qualified LTC services provided for the insured for LTC periods in 2025" (2025 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision); sha256 cefff141)

## amb.2025.f8853c_line25_floor

- Text at issue: Form 8853 (2025), Section C, line 25: "Per diem limitation. Subtract line 24 from line 23" (no instruction for a result below zero), and line 26: "Taxable payments. Subtract line 25 from line 20. If zero or less, enter -0-". When the reimbursements on line 24 are more than line 23, the printed subtraction on line 25 is negative.
- Candidate readings: Line 25 is the printed subtraction and may be negative, so line 26 can be more than the payments on line 20. | Line 25 is floored at zero (a limitation of zero), so the taxable payments on line 26 are never more than line 20.
- **Chosen:** The second (f8853c.line25 is subtract_floor0).
- Reason: Line 25 is named a limitation on the payments excluded; a negative limitation would tax, through line 26, more than the per diem payments received on lines 17 to 20, and no text of the form or i8853 says reimbursements are taxed there. The two readings differ only when line 24 is more than line 23 (rare).
- Status: Planning lane lows-inc (BUG-0917), drafted 2026-11-16; for the owner.
- Cite: [f8853] Form 8853 (2025), line 25, "Per diem limitation. Subtract line 24 from line 23" (2025; created 2025-03-27 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision); sha256 5582f813)

## amb.2025.eic_self_only_age

- Text at issue: A filer whose only EIC qualifying children lack a valid SSN may claim the self-only EIC. The Form 1040 flowchart sends any filer with a qualifying child to Step 3 and skips Step 4 (age 25 to 64, a U.S. home for more than half the year, not a dependent or qualifying child of another); Pub. 596 allows the self-only credit only "if you are otherwise eligible" and requires all four rules for the EIC without a qualifying child.
- Candidate readings: The flowchart governs. A filer with a qualifying child, with or without an SSN, skips Step 4, so the self-only credit is allowed whatever the filer's age (Step 3 question 6 tests only whether the filer could be someone's qualifying child). | Pub. 596 governs. A filer whose qualifying children all lack a valid SSN takes the self-only credit only if Rules 11 to 14 (Step 4) are met, so a filer under 25 or 65 or older, or one who is someone else's dependent, gets none.
- **Chosen:** The second (Pub. 596). A filer whose qualifying children all lack a valid SSN passes Step 3 and then Rules 11 to 14 (eic.self_only_qc, eic.step3_self_only through eic.step4_age); a filer with a qualifying child who has a valid SSN skips Step 4 as before.
- Reason: Decided by the owner for Pub. 596. The flowchart is the instruction the return follows line by line; Pub. 596 is the fuller statement and reads as the second. The statute (section 32(c)(1)(F)) is not archived. The readings differ only for a filer whose every qualifying child lacks a valid SSN and who fails one of Rules 11 to 14 (for example a filer of 21 with a child who has only an ITIN): up to $649 of credit.
- Status: decided by the owner 2026-11-23 (scout adversarial-credits M2, recorded in lane advfix; applied in lane advland, BUG-1199).
- Cite: [i1040gi] p. 41, Step 3, question 1, "Do you have at least one child who meets the conditions to be your qualifying child for the purpose of claiming the EIC?", "No. Skip questions 2 through 6; go to Step 4", question 6, "Skip Step 4; go to Step 5"; p596 p. 5, "you may be eligible to claim a self-only EIC if you are otherwise eligible"; p596 p. 17, chapter 3, "You must meet all four of these rules, in addition to the rules in chapters 1 and 4, to qualify for the EIC without a qualifying child" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.eic_hoh_nonresident_spouse

- Text at issue: EIC Step 1 question 4 asks "Were you or your spouse a nonresident alien for any part of 2025?", and a Yes stops the credit unless the filer chose to treat the spouse as a resident (a joint return). A married filer who is considered unmarried and files as head of household may have a spouse who was a nonresident alien; Pub. 596 Rule 4 bars only the filer's own nonresident status.
- Candidate readings: Only the filer's own status counts (Pub. 596 Rule 4). A head of household whose spouse was a nonresident alien may take the EIC. | The spouse's status counts too (the flowchart). A head of household whose spouse was a nonresident alien at any time in 2025 cannot take the EIC.
- **Chosen:** The first (Pub. 596 Rule 4), as the tool stands (eic.step1_resident reads scope.other_income, whose nonresident question is shown on a return not filed jointly as about the filer only; no question asks a head of household about the spouse's residence).
- Reason: Decided by the owner for Pub. 596. The flowchart names the spouse and sends a Yes to "Nonresident aliens", which allows the credit only with the choice to be treated as residents; Pub. 596 Rule 4 says "If you were a nonresident alien for any part of the year, you can't claim the EIC unless your filing status is married filing jointly" and says nothing of a spouse. The statute (section 32(c)(1)(E)) is not archived. If the second reading is adopted, a question on the spouse's residence is needed for a married head of household (household.considered_unmarried) and a Yes refuses or stops the EIC.
- Status: decided by the owner 2026-11-23 (scout adversarial-credits M3, recorded in lane advfix; behaviour unchanged).
- Cite: [i1040gi] p. 40, Step 1, question 4, "Were you or your spouse a nonresident alien for any part of 2025?"; p. 44, Nonresident aliens, "If you checked the box in the Filing Status section to treat a nonresident alien or dual-status alien spouse as a U.S. resident for the entire year, go to Step 2. Otherwise, stop; you can't take the EIC"; p596 p. 6, Rule 4, "If you were a nonresident alien for any part of the year, you can't claim the EIC unless your filing status is married filing jointly" (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.asset_business_pct

- Text at issue: i4562 p. 11, Column (c)—Basis for depreciation, multiplies "the cost or other basis of the property by the percentage of business/investment use", and p. 14, Column (c), "Enter the percentage of business/investment use", with no precision. asset.pct takes a whole number from 1 to 100, so a filer whose use is, for example, 62.5% must round.
- Candidate readings: A whole percent, a fraction of a percent rounded down. | The percentage to six decimal places, as the owner ruled for a vehicle's business miles over its total miles (amb.2025.vehicle_business_pct), or to hundredths. | A whole percent rounded to the nearest.
- **Chosen:** The first (asset.pct, a Count from 1 to 100; its source and question say to round a fraction down).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24. The source is silent on precision, so the reading that does not understate tax is taken: rounding down can only lower the depreciation, by less than one percent of the cost. The 50% test of listed property is asked on its own (asset.qbu_low), so the rounding cannot move an asset across it. The second reading is the exact one, but needs an input that accepts a fraction of a percent. To reverse: make asset.pct a fractional percentage (a type change of asset.pct, asset.pct_c, asset.pct_bad and of the fixtures that answer it), or drop "round a fraction down" from its source and question. Recorded from BUG-1119 item 4.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane business, BUG-1119).
- Cite: [i4562] p. 11, Column (c)—Basis for depreciation (business/investment use only), "multiply the cost or other basis of the property by the percentage of business/investment use" (2025; sha256 5c1c95b7)

## amb.2025.f5695_door_ranking

- Text at issue: i5695 p. 6, "Line 19a. Enter the amount you paid for the most expensive exterior door", and line 19c caps that door's credit at $250, while lines 19d and 19e (the other doors) have only the $500 total of line 19h. Costs are entered net of subsidies and rebates. The line does not say whether "most expensive" ranks the doors by their price or by the amount paid after rebates; when a rebate reorders them, the credit differs.
- Candidate readings: Rank by the amount paid after rebates and subsidies (the amount entered), so the door with the largest credit carries the $250 cap of line 19c. | Rank by the price before rebates.
- **Chosen:** The first (f5695.line19a's source, question and help rank the doors by their cost after rebates and subsidies).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24. The source best supports the first: p. 3 states "A credit limit of $250 for any qualifying exterior door", and only the first reading keeps every door within it (with the second, a door with a large rebate can sit on line 19a while a door on line 19d earns more than $250: a $1,100 door with an $800 rebate ranked first and a $1,000 door second give $390 of credit, against $340 with the first reading). The first is also the smaller credit. To reverse: word f5695.line19a (source, question and help) to rank by the price before rebates. Recorded from BUG-0555.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane business, BUG-0555).
- Cite: [i5695] p. 6, Lines 19a Through 19h, "Line 19a. Enter the amount you paid for the most expensive exterior door that meets the Energy Star program requirements"; p. 3, "A credit limit of $250 for any qualifying exterior door and $500 total for all qualifying exterior doors" (2025; sha256 55113467)

## amb.2025.carloan_rebate

- Text at issue: Proposed § 1.163-16(d)(2)(iii)(B) applies "any down payment (or other consideration provided by the taxpayer at the time of the purchase transaction for an APV)" first against negative equity and other amounts not for the vehicle. It does not say whether a manufacturer's or dealer's rebate applied at the purchase is consideration provided by the taxpayer or a reduction of the price.
- Candidate readings: The rebate reduces the price; it is not applied against the nonqualifying amounts. | The rebate is consideration provided by the taxpayer, applied first against the nonqualifying amounts, so more of the loan is a specified passenger vehicle loan.
- **Chosen:** The first (carloan.down's source and help say not to count a rebate).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24. The archived sources are silent; a rebate is paid by the maker or dealer, not provided by the taxpayer, and the first reading is the one that does not understate tax (the second moves more of the loan, and its interest, into the deduction). The readings differ only when the loan also paid for something other than the vehicle and its usual add-ons (carloan.mixed), by the interest on up to the amount of the rebate. To reverse: word carloan.down (source and help) to count a rebate applied at the purchase. Recorded from BUG-0515 (left open by BUG-0738).
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane business, BUG-0515).
- Cite: [fr-2025-24154] pp. 20–22, Proposed § 1.163-16(d)(2)(iii)(B), "any down payment ... is applied first against any negative equity" (Federal Register Vol. 91, No. 1 (2026-01-02), proposed rules REG-113515-25 (Car Loan Interest Deduction), FR Doc. 2025-24154; sha256 4d243f55)

## amb.2025.carloan_insurance

- Text at issue: The final car loan regulations, which apply to taxable years beginning after December 31, 2024, count "guaranteed asset protection (GAP) waiver or insurance" and "credit insurance products (including credit-related accident, health, and life products)" among the items customarily financed with the vehicle, and exclude indebtedness "to purchase collision and liability insurance that is not a credit insurance product". They do not name other insurance on the vehicle, such as comprehensive (theft, fire, weather) coverage, financed in the purchase. The 2025 Form 1040 instructions, written on the proposed regulations, give "liability insurance" as an example of an item that does not qualify.
- Candidate readings: Any insurance on the vehicle other than GAP and credit insurance products is an amount that does not qualify (carloan.mixed, carloan.nonqualifying, carloan.refi_whole say "collision, liability or other car insurance"). | Only collision and liability insurance is excluded; other insurance on the vehicle is a usual add-on and qualifies.
- **Chosen:** The first.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane fx-final). GAP and credit insurance qualify because the final regulations say so for 2025. For other car insurance the regulations are silent; comprehensive coverage is insurance of the vehicle of the same kind as collision coverage, not a credit product, and the first reading is the one that does not understate tax (the second moves the loan that paid for it, and its interest, into the deduction). To reverse: word carloan.mixed, carloan.nonqualifying and carloan.refi_whole (source, help and prompt) to name only collision and liability insurance.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane fx-final, found by lane ty26b, -01).
- Cite: [fr-2026-18219] p. 24, § 1.163-16(d)(2)(i), "guaranteed asset protection (GAP) waiver or insurance that covers the difference between an APV’s value and the outstanding balance of the indebtedness in the event of a total loss, credit insurance products (including credit-related accident, health, and life products)"; (d)(2)(ii), "to purchase collision and liability insurance that is not a credit insurance product"; p. 28, (i), "This section applies to taxable years beginning after December 31, 2024, and before January 1, 2029." (91 FR 57214, September 8, 2026 (T.D. 10054), final regulations; sha256 9b819aa6)

## amb.2025.vehicle_two_businesses

- Text at issue: Schedule C Part IV (lines 44a to 44c) asks a vehicle's business, commuting and other miles for the business the schedule reports, and line 9 deducts that business's car expenses. Neither i1040sc nor Pub. 463 says how a vehicle used in two of the filer's own businesses is reported: on which schedule, and where the other business's miles go.
- Candidate readings: List the vehicle with each business; each schedule's business miles are that business's, and the other business's miles are counted among its other miles. | List the vehicle with one business only, with the miles of both businesses as its business miles.
- **Chosen:** The first (scveh.miles_other's source and help).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24. The sources are silent. The first keeps each business's expenses on its own schedule (i1040sc requires a separate Schedule C for each business) and its deductions add to the vehicle's whole business use; the test of more than 50% business use is then made on each business alone, which can only refuse a vehicle whose combined use passes it (a refusal, never a larger deduction), so it does not understate tax. To reverse: drop the help and source wording of scveh.miles_other and word scveh.miles_business to count both businesses. Recorded from BUG-0559.
- Status: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane business, BUG-0559).
- Cite: [i1040sc] p. 15, Line 44b (2025; sha256 b5536db9)

## amb.2025.rental_prerental_costs

- Text at issue: p527 p. 5 says expenses of a rental are deductible "from the time you make it available for rent", and p. 9 that depreciation begins when it is ready and available for rent. Neither says what becomes of costs paid in the year before that time (repairs, cleaning, advertising, and the insurance, interest and taxes of a place bought to rent): added to its basis, amortized as section 195 start-up costs (i4562 p. 18) when the rental is a business, or not deducted.
- Candidate readings: Refuse a rental first offered for rent in 2025 for which costs were paid before then (rental.prerental), costs of the filer's own home while lived in excepted. | Let the filer enter every 2025 cost, as before (pre-rental costs deducted in full). | Tell the filer to leave pre-rental costs out, with no refusal.
- **Chosen:** The first.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-1191). The source says pre-rental costs are not deductible as rental expenses of that time, so the second reading understates tax; it is silent on where they go instead, so the third may misstate the return either way (basis or amortization lost). The refusal costs coverage of new rentals with pre-listing costs. To reverse: drop rental.prerental from the rental_use screen and from rental.line21_full's refusals (and its default), or replace it with help on the cost questions once the treatment is encoded.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-1191).
- Cite: [p527] p. 5, Pre-rental expenses, "You can deduct your ordinary and necessary expenses for managing, conserving, or maintaining rental property from the time you make it available for rent"; i4562 p. 18, Startup and organizational costs (2025; sha256 20c826e9)

## amb.2025.rental_points_on_1098_loan

- Text at issue: i1040se p. 7, Lines 12 and 13: points "charged only for the use of money must be deducted over the life of the loan"; line 12 takes interest paid to banks, and "If you paid more mortgage interest than is shown on your Form 1098 ... enter the entire deductible amount on line 12. Attach a statement". Form 1098 box 1 excludes points (i1098, Box 1). Where the yearly share of points on a loan with a Form 1098 goes is not said in so many words.
- Candidate readings: It is mortgage interest beyond the Form 1098 (line 12 with a statement), so rental.mortgage_excess is answered Yes and the return is refused. | It is other interest (line 13), entered in rental.amt13 with no refusal.
- **Chosen:** The first.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-0925). Points paid to the lender are interest paid to it, which the instructions put on line 12 with a statement when beyond the form; the tool does not write the statement, so the case is refused. Total expenses are the same under either reading; the first refuses rentals amortizing points on a reported loan. To reverse: change the help of rental.mortgage_excess and rental.has_other_interest to send the share to other interest.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (lane rentals, BUG-0925).
- Cite: [i1040se] p. 7, Lines 12 and 13, How to report (2025; sha256 ad71de35)

## amb.2025.line4a_several

- Text at issue: i1040gi p. 27, Lines 4a and 4b, "If the distribution from your IRA is fully taxable, enter the total distribution on line 4b; don't make an entry on line 4a", and p. 27, More than one distribution, "figure the taxable amount of each distribution and enter the total of the taxable amounts on line 4b. Enter the total amount of those distributions on line 4a." With one distribution under an exception (a rollover, basis, a qualified charitable distribution) and one fully taxable, "those distributions" can be all of them or only those an exception puts on line 4a.
- Candidate readings: Once any IRA distribution goes on line 4a, line 4a is the total of box 1 of every IRA distribution on the return. | Line 4a holds only the distributions an exception puts there; a fully taxable one stays off line 4a.
- **Chosen:** The first (f1040.line4a takes ira.dist_box1_total whenever ira.dist_4a_sum is above zero).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24. "More than one distribution" speaks of every distribution received and pairs the total of their taxable amounts on line 4b with "the total amount of those distributions" on line 4a, so line 4a mirrors line 4b's set; the fully-taxable rule is written for a single distribution. Line 4b and the tax are the same under either reading; only the printed line 4a differs. To reverse, make f1040.line4a the sum of person.ira_amount_a again (the second reading) and remove ira.dist_box1_total and person.ira_box1.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1118; behaviour changed on line 4a only).
- Cite: [i1040gi] p. 27, More than one distribution, "Enter the total amount of those distributions on line 4a." (2025; printed date 2026-02-25; sha256 482e9c48)

## amb.2025.aoc_form8862_case

- Text at issue: i8863 p. 1, Form 8862 may be required: after a denial or reduction of the American opportunity credit (other than for a math or clerical error) "you must attach a completed Form 8862 ... to your tax return for the next tax year for which you claim the credit". The question f8863.ban asks this together with the 2-year and 10-year bans of p. 3, which bar the credit outright.
- Candidate readings: A filer who answers Yes does not claim the American opportunity credit this year, so the students' expenses go to the lifetime learning credit (Part III line 31). | A filer who needs Form 8862 claims the American opportunity credit with it, which the tool does not prepare, so the return is refused.
- **Chosen:** The first; the notice f8863.ban_notice and the question's help tell a filer after a denial (not a bar) that the credit can be claimed with Form 8862 instead.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1136). Not claiming the American opportunity credit is always allowed, and the lifetime learning credit is never more than the American opportunity credit the filer gives up, so the first reading does not understate tax; it also gives a return to the banned filer, for whom the credit is barred. To reverse it, split f8863.ban into a ban question and a Form 8862 question and restore a refusal of f8863.line7 on the second.

- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1136).
- Cite: [i8863] p. 1, Form 8862 may be required, "you must attach a completed Form 8862, Information To Claim Certain Credits After Disallowance, to your tax return for the next tax year for which you claim the credit" (2025; sha256 195cfd5e)

## amb.2025.pfml_benefits_contributions

- Text at issue: Form 1099-G (Rev. March 2024), the revision for 2025, tells the recipient of benefits from a governmental paid family leave program "If you do not itemize, only include in income the amount that is in excess of your contributions." Rev. Rul. 2025-4, effective for payments from January 1, 2025, holds that family leave benefits a state pays are included in gross income, and that employee contributions withheld from wages are included in wages and deductible only as state income tax by a filer who itemizes; the 2025 Form 1040 instructions say the same of the contributions.
- Candidate readings: Family leave benefits paid in 2025 go on Schedule 1 line 7 in full; contributions are not subtracted (Rev. Rul. 2025-4). | A filer who does not itemize subtracts the contributions from the benefits (Form 1099-G, Rev. March 2024, recipient instructions).
- **Chosen:** The first. s1.uc_any and s1.uc_paid count the benefits in full on line 7, and s1.uc_unsupported does not refuse for paid family leave contributions.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane screens, BUG-1150). Rev. Rul. 2025-4 is the later and more specific statement and governs payments from 2025; the Form 1099-G text predates it, and the 2025 Form 1040 instructions follow the ruling for contributions. The first reading also does not understate tax. To reverse: refuse a non-itemizer with paid family leave contributions (widen s1.uc_unsupported) or subtract the contributions on line 7.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (lane screens, BUG-1150); behaviour unchanged except that the benefits are now named in the question.
- Cite: [rr-2025-4] pp. 26–27, Holdings, "(1) Mandatory employee contributions that the employer withholds from the employee’s wages and remits to the State pursuant to the State’s PFML statute are employee payments of State income tax", "(3) Amounts paid to the employee by the State as family leave benefits pursuant to the State’s PFML statute are included in the Federal gross income of the employee under § 61"; f1099g p. 5, Instructions for Recipient, Box 1; i1040gi p. 6, Contributions to a governmental paid family leave program, "if you made contributions to a governmental paid family leave program, you will now include the full amount of those contributions in your income" (Rev. Rul. 2025-4 (IRB 2025-7); not year-specific; effective for payments made on or after January 1, 2025, with 2025 a transition period for reporting; sha256 141c9d8e)

## amb.2025.state_medical_leave_benefits

- Text at issue: Rev. Rul. 2025-4 holds that medical leave benefits a state pays under a paid family and medical leave statute are excluded to the extent attributable to the employee's contributions and included under section 105 to the extent attributable to the employer's, and that for 2025 a state or employer need not follow the third-party sick pay withholding and reporting rules for that part. Pub. 525 includes sick pay from a state sickness or disability fund. No 2025 instruction says how a filer whose benefits were not reported on a Form W-2 finds the taxable part.
- Candidate readings: Refuse a return with state disability or medical leave benefits not reported on a Form W-2. | Include the whole amount received as wages. | Leave the benefits out (treat them as not reported, so not income).
- **Chosen:** The first. s1.state_disability, a box in the money_b group, refuses at Schedule 1 line 9.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane fx-lows, BUG-1405). The taxable part depends on the split of contributions, which the filer's papers do not show in the transition year; the third reading understates tax and the second can overstate it, so the tool refuses. To reverse: compute the benefits as wages (a new amount input) and drop the refusal on s1.line9.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1405); a new refusal.
- Cite: [rr-2025-4] p. 32, "a State or an employer is not required to follow the income tax withholding and reporting requirements applicable to third-party sick pay"; p525 p. 4, Sick pay, "A state sickness or disability fund." (Rev. Rul. 2025-4 (IRB 2025-7); not year-specific; effective for payments made on or after January 1, 2025, with 2025 a transition period for reporting; sha256 141c9d8e)

## amb.2025.ftc_foreign_payee_statement

- Text at issue: The Form 1116 instructions allow the election without Form 1116 only when all the income and foreign tax were reported on a qualified payee statement: "Form 1099-DIV, Form 1099-INT, Schedule K-1 (Form 1041), Schedule K-3 (Form 1065), Schedule K-3 (Form 1120-S), or similar substitute statements". They do not say whether a statement from a foreign bank or broker is a similar substitute statement.
- Candidate readings: A substitute statement is a substitute for one of the listed forms; a foreign institution's statement is not one. | Any statement showing the income and the tax withheld counts.
- **Chosen:** The first. ftc.statements asks for the listed forms or a substitute for one of them, and its help says a statement from a foreign bank or broker does not count, so such a filer answers No and goes to Form 1116.
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane fx-lows, BUG-1260). The list names U.S. information returns and their substitutes; the narrower reading sends the filer to Form 1116, whose limit can only lower the credit, so it does not understate tax. To reverse: drop the help sentence and say "or a similar statement" in the prompt.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1260); wording only.
- Cite: [i1116] p. 1, Election To Claim the Foreign Tax Credit Without Filing Form 1116, "Qualified payee statements include Form 1099-DIV, Form 1099-INT, Schedule K-1 (Form 1041), Schedule K-3 (Form 1065), Schedule K-3 (Form 1120-S), or similar substitute statements." (2025; printed date 2025-12-23; sha256 6998cf8c)

## amb.2025.household_carer_relative_home

- Text at issue: Pub. 926 defines household work as "work done in or around your home" and says that household work "doesn't include services performed by these workers unless the services are performed in or around your private home". It does not say whether a carer the filer hires and directs for a relative, working in the relative's home, or a worker paid through a self-directed care program's fiscal agent, makes the filer a household employer.
- Candidate readings: Count such a carer as the filer's household worker, so the Schedule H questions are asked (and a Yes to the pay test refuses). | Count only work in or around a home of the filer's own.
- **Chosen:** The first. The help of s2.household_help counts a worker at a second home, a carer the filer directs for a relative in the relative's home, and a worker paid through a care program's agent; the child question s2.household_employee then asks the pay tests and refuses a Yes (Schedule H).
- Reason: Decided by the coordinator under the owner's delegation of 2026-11-24 (lane lows-sz, BUG-1436). Who is the employer turns on who controls the work, which the filer can judge but the tool cannot; the narrower reading could leave household employment taxes off a return, the wider one only refuses a return that might not need Schedule H. To reverse: drop "a carer you direct for a relative in the relative's home" from the help of s2.household_help.
- Status: decided by the coordinator under the owner's delegation of 2026-11-24 (BUG-1436); wording only.
- Cite: [p926] p. 3, Household work, "Household work is work done in or around your home", "unless the services are performed in or around your private home"; pp. 3–4, Workers who aren't your employees, "If an agency provides the worker and controls what work is done and how it is done, the worker isn't your employee" (2025 edition; printed date 2024-12-17 (irs-prior archive copy; current irs-pdf copy is the 2026 edition); sha256 1e25a169)
