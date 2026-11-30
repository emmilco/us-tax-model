# Review record 8a07dd636db5 — classm sc

One pass of a review, stored once (tools/transcription/review_store.py); the form's index says which lines it still judges.

```json
{
 "family": "claude",
 "form": "sc",
 "kind": "classm",
 "policies": {
  "prompt policy": "worked-values-request-bound-v3"
 },
 "prompt_sha256": "9929fcb5c5cc45b706e4a7758d3b8edf8fac57d2fa76e3ac8947b846ed1d7f7f",
 "response_sha256": "f53cbb2435448083326937b7ee8c2924adc31fa5be88a8f9b9bbd8d838c43e6a",
 "scope": "whole",
 "subjects": {
  "(document)": "8da434ef4e8a9aeed1c4044d242dc11d0fd5306eb6358ae5ab8aabff8cdafd30"
 }
}
```

<!-- part head -->
# Class M hand-work — sc

`Schedule C (Form 1040) — Profit or Loss From Business, one per business` worked by hand by an isolated model from its archived pages and the amounts flowing into it, for generated returns that together take every reachable branch (spec 6.1, class M; spec 6.5). Agreements are class M fixtures in `fixtures/2025/classm.json`; each disagreement carries a ruling.

| field | value |
| --- | --- |
| date | 2026-11-30 |
| model requested | claude-opus-5-5 |
| model reported | claude-opus-5-5 |
| prompt policy | worked-values-request-bound-v3 |
| system sha256 | 18ff9cfe094eedd0548bba02012b0ebf2a58d0606e834e3633432585b4192cb7 |
| reasoning effort | provider default |
| output token budget | transport default (65536 for DeepSeek) |
| subject sha256 | 8da434ef4e8a9aeed1c4044d242dc11d0fd5306eb6358ae5ab8aabff8cdafd30 |
| cases | 5 |
| worked target scope | printed IRS lines |

## Source pages given to the model

| document | revision | pages | selection | text sha256 | reading-order pages | cols sha256 |
| --- | --- | --- | --- | --- | --- | --- |
| i1040sc | 2025 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 | cited pages | dc6f3ee7c7d3e34e515b9af9c411d94e35dcde16f162b9a07f28ac0a90012c4a | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16 | 616b4ac7b587b39aea0d3295151bd50959103a4b1d2de2355886fd2a18d22918 |
| f1040sse | 2025; created 2025-05-07 | 1, 2 | whole document | d214b41a4e42da1953a1ee216b6f9d263be284a90cf9f7f28dcb87cd0e9913e6 | - | fbeaf5e9b8509f8fe754b52a6b5a643934ae2ff1a6f76e6e69af8be42fcd2cdd |
| f1040sc | 2025; created 2025-04-03 | 1, 2 | whole document | ff225eb24c4b5c837dad07d20c13abedf26000d03bb1fa6f39978de994d90022 | - | 44d2d9cfa2ff0e47f2ade1dd03e972f7c6cb10c7a4e36d882fa5a6ac2fa55376 |
| i1040gi | 2025; printed date 2026-02-25 | 94, 95, 104, 108, 116, 117 | cited pages | 6024dc94dd1f545ed6e2068a42ea11859be546e8fe18ec3082021259f9b45ff1 | 95, 104, 117 | af24119d58f0b99fbe0f83494c36b62e6d043170ab7fe810469f9c5230cf8420 |
| p925 | 2025 | 19, 23 | cited pages | 3b1ff7c5ced72cbd4ae594b07eea50189f0886c32e47a3349a7359f852d0b971 | 19, 23 | 68baa3fca122caa06dfcadad5d675d530287f6d61aa9a18c1659ba11481498e5 |
| p946 | For use in preparing 2025 returns | 17, 18, 19, 34, 37 | cited pages | 18296345e7f2db8e39983267c3e34105e259e807a64a61abe6cdc3790fab64b2 | 17, 18, 19, 34, 37 | da26519fea1cf47d82c185c15ff4f55c7d7749eda83e608cfd4a597cfdb97fc7 |
| f4562 | 2025; created 2025-10-09 | 1, 2, 3 | whole document | 71e2ace527072aaa7293e77897bb4ab8e473fa9c47b6b1ccb977fdc58a93bc2d | - | a1330c49d931e7ecdc867aef2d9e01390fc7b4d7e9321943a21ed0f8e883ed18 |
| i4562 | 2025 | 4, 5, 9, 10, 13, 15, 16 | cited pages | cd46d169c3c1fc12d6f86f25fada33320d63996ab97d142a5202b6ede2c588d2 | 5, 9, 10, 13, 15 | 9466038a0fd7f12850357f7b5b2dd8b3de02e81e83face38fb5bc133ffea15c0 |
| f7206 | 2025; created 2025-10-02 | 1 | whole document | 1f54af11e092a24258ac71f29d2bcfeeda1d6100ca332357d4569eea889e1dbb | - | e3b265efad583dd859c584d4e7e8a17d7b6e927878922ab5f020e2ff79a18d87 |
| i7206 | 2025 | 1, 2 | whole document | 88aebffe01e22b57dadeb703483459075718cb0b2514fe8f00185975cfbeef3a | 1, 2 | 5bfa308e7e4634d4a0162d76b4af6a4182b8539a390109360875303222231cfe |
| i8995 | 2025; printed date 2026-01-26 | 2, 4, 6 | cited pages | 96284eaad2fe5ec324de9fd4335cea9ea3260e66ff1d8b1725c1cff7fbe1ddc2 | 2, 4, 6 | 6671a64ba0011f89e03eb5985954073dcd984b3f346495182916b0ecaa42ec1a |
| p538 | None | 17 | pages named by another document's citation | 4186d7aaa8f711c9a524b87fac1e3df05640b6d66130093b2469480acb06ef6c | 17 | f500211df18a4aafd843e48bbad4b9102c598cf5ccc0fae96c7814a4bef0ae00 |
| p463 | For use in preparing 2025 returns | 12 | pages named by another document's citation | 153efad2a94bcccadf643b0f28f913d74b7d70b727f73eca540a2ce4d32bbfda | 12 | a0b14576fdb49a7ba3e7a90092c1b8f6b8ba33889c8c35da5629156346581326 |
| i1116 | 2025; printed date 2025-12-23 | 5 | pages named by another document's citation | ca3e843c3bead1e7991566852707530b6bb7c2fd6008c1dbda0ac0bbd40c48ff | 5 | 4e9025bfc8a73bcfd687c7f45cb1a037cd39e7445319bbc71c748e12db68a46a |
| i4136 | 2025 (the revision for tax year 2025, archived from irs-prior after irs.gov posted a later revision) | 2, 3 | pages named by another document's citation | f2338a673161989fd24a575b29bd75077fda30429f135592b78c03b3bbdbf571 | 2, 3 | 031aac61c09cba6aadf939df9388eb5665127f2fde52f4b9a2a1bde53ed84ab5 |
| p587 | For use in preparing 2025 returns | 3, 13 | pages named by another document's citation | d501035e2d3d8b211e3c20f990b136d71a3cbb49a5ba726428291dd6e212cbf5 | 3, 13 | 8b9767f8d8128829c4920ebd1bcb38cefe6bb38547f1debc59b652956a77a512 |
| f8995 | 2025; created 2025-09-12 | 1 | whole document | 49922587df3bd093e24470f5b42d0e3382ef8f5210b3cedccb02ccb864f2f65a | - | 8e2e78d7610e1d45e93c10c8b03f9026d46a1166678c6ed93f852569c382f346 |

<!-- part section case classm.sc.1 -->
case classm.sc.1 — prompt sha256 179a83a87b10d439ff7a4849e2559dd70d714f2a79e2dc03d556f12d2c75e20f; branches: sc.rrta:false, sc.statutory:false, sc.passive:true, sc.spouse_owned:false, sc.method_other:false, sc.special:false, sc.business_credit:false, sc.at_risk_prior:false, sc.fuel_credit:false, sc.screened:false, sc.employees:false, sc.line14_if_employees#1, sc.line19_if_employees#1, sc.travel_meals:false, sc.line24a_if_travel_meals#1, sc.meals_50_if_travel_meals#1, sc.meals_80_if_travel_meals#1, sc.meals_100_if_travel_meals#1, sc.line26_if_employees#1, sc.ho_uses:false, sc.ho_screened:false, sc.ho_multi:false, sc.ho_over:false, sc.ho_line4#0, sc.ho_unlimited:true, sc.ho_no179:true, sc.ho_limited:left, sc.ho_pre179_floor:floor, sc.ho_pre179_floor:positive, sc.ho_both_limits:false, sc.ho_line5_lim#0, sc.ho_line5#0, sc.line30#1, sc.loss:false, sc.at_risk:true, sc.not_at_risk:false, sc.result#0, sc.goods:false, sc.line35_if_goods#1, sc.line36_if_goods#1, sc.line37_if_goods#1, sc.line38_if_goods#1, sc.line39_if_goods#1, sc.line41_if_goods#1, sc.s179_allowed#0, sc.profit_pos:floor, sc.profit_pos:positive, sc.hi_uses:false, sc.hi_uses:true, sc.hi_screen:false, sc.hi_screened:false, sc.f7206_has:false, sc.f7206_has:true, sc.f7206_line7#0, sc.f7206_line7#1, sc.f7206_line8:floor, sc.f7206_line8:positive, sc.f7206_line9#0, sc.f7206_line9#1, sc.f7206_line10:floor, sc.f7206_line10:positive, sc.f7206_min:left, sc.f7206_line14#0, sc.f7206_line14#1, sc.f7206_unused:floor, sc.f7206_unused_if_uses#0, sc.f7206_unused_if_uses#1, sc.qbi_has:false, sc.qbi_has:true, sc.qbi_se#0, sc.qbi_se#1, sc.qbi_plan#0, sc.qbi_plan#1, sc.tips_ot:false

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line3 -->
classm.sc.1 — person[taxpayer].sc[main].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line4 -->
classm.sc.1 — person[taxpayer].sc[main].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line5 -->
classm.sc.1 — person[taxpayer].sc[main].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line7 -->
classm.sc.1 — person[taxpayer].sc[main].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line9 -->
classm.sc.1 — person[taxpayer].sc[main].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line12 -->
classm.sc.1 — person[taxpayer].sc[main].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line13 -->
classm.sc.1 — person[taxpayer].sc[main].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line20a -->
classm.sc.1 — person[taxpayer].sc[main].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line24b -->
classm.sc.1 — person[taxpayer].sc[main].line24b — Deductible meals
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line27a -->
classm.sc.1 — person[taxpayer].sc[main].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line27b -->
classm.sc.1 — person[taxpayer].sc[main].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line28 -->
classm.sc.1 — person[taxpayer].sc[main].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line29 -->
classm.sc.1 — person[taxpayer].sc[main].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].ho_line4 -->
classm.sc.1 — person[taxpayer].sc[main].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].ho_line1 -->
classm.sc.1 — person[taxpayer].sc[main].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].ho_line5 -->
classm.sc.1 — person[taxpayer].sc[main].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line30 -->
classm.sc.1 — person[taxpayer].sc[main].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line31 -->
classm.sc.1 — person[taxpayer].sc[main].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line40 -->
classm.sc.1 — person[taxpayer].sc[main].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].line42 -->
classm.sc.1 — person[taxpayer].sc[main].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].s179_allowed -->
classm.sc.1 — person[taxpayer].sc[main].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line2 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line3 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $5,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line4 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line5 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line7 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $2,119.44

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line8 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $27,880.56

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line9 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line10 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $27,880.56

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line13 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $27,880.56

<!-- part section classm.sc.1 — person[taxpayer].sc[main].f7206_line14 -->
classm.sc.1 — person[taxpayer].sc[main].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $5,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[main].qbi -->
classm.sc.1 — person[taxpayer].sc[main].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $22,880.56

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line3 -->
classm.sc.1 — person[taxpayer].sc[side].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line4 -->
classm.sc.1 — person[taxpayer].sc[side].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line5 -->
classm.sc.1 — person[taxpayer].sc[side].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line7 -->
classm.sc.1 — person[taxpayer].sc[side].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line9 -->
classm.sc.1 — person[taxpayer].sc[side].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line12 -->
classm.sc.1 — person[taxpayer].sc[side].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line13 -->
classm.sc.1 — person[taxpayer].sc[side].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line20a -->
classm.sc.1 — person[taxpayer].sc[side].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line24b -->
classm.sc.1 — person[taxpayer].sc[side].line24b — Deductible meals
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line27a -->
classm.sc.1 — person[taxpayer].sc[side].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line27b -->
classm.sc.1 — person[taxpayer].sc[side].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line28 -->
classm.sc.1 — person[taxpayer].sc[side].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line29 -->
classm.sc.1 — person[taxpayer].sc[side].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].ho_line4 -->
classm.sc.1 — person[taxpayer].sc[side].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].ho_line1 -->
classm.sc.1 — person[taxpayer].sc[side].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].ho_line5 -->
classm.sc.1 — person[taxpayer].sc[side].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line30 -->
classm.sc.1 — person[taxpayer].sc[side].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line31 -->
classm.sc.1 — person[taxpayer].sc[side].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line40 -->
classm.sc.1 — person[taxpayer].sc[side].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].line42 -->
classm.sc.1 — person[taxpayer].sc[side].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].s179_allowed -->
classm.sc.1 — person[taxpayer].sc[side].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line2 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line3 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line4 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line5 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $30,000.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line7 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line8 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line9 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line10 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line13 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].f7206_line14 -->
classm.sc.1 — person[taxpayer].sc[side].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.1 — person[taxpayer].sc[side].qbi -->
classm.sc.1 — person[taxpayer].sc[side].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $0.00

<!-- part section case classm.sc.2 -->
case classm.sc.2 — prompt sha256 5faedbe24651d77c10ec2f586536deb4e103150df12d106f8a7a9f87907acad2; branches: sc.rrta:false, sc.statutory:false, sc.passive:true, sc.spouse_owned:false, sc.method_other:false, sc.special:false, sc.business_credit:false, sc.at_risk_prior:false, sc.fuel_credit:false, sc.screened:false, sc.employees:false, sc.line14_if_employees#1, sc.line19_if_employees#1, sc.travel_meals:true, sc.line24a_if_travel_meals#0, sc.meals_50_if_travel_meals#0, sc.meals_80_if_travel_meals#0, sc.meals_100_if_travel_meals#0, sc.line26_if_employees#1, sc.ho_uses:false, sc.ho_screened:false, sc.ho_multi:false, sc.ho_over:false, sc.ho_line4#0, sc.ho_unlimited:true, sc.ho_no179:true, sc.ho_limited:left, sc.ho_pre179_floor:positive, sc.ho_both_limits:false, sc.ho_line5_lim#0, sc.ho_line5#0, sc.line30#1, sc.loss:false, sc.at_risk:true, sc.not_at_risk:false, sc.result#0, sc.inventory_other:false, sc.goods:true, sc.line35_if_goods#0, sc.line36_if_goods#0, sc.line37_if_goods#0, sc.line38_if_goods#0, sc.line39_if_goods#0, sc.line41_if_goods#0, sc.s179_allowed#0, sc.profit_pos:positive, sc.hi_uses:false, sc.hi_screen:false, sc.hi_screened:false, sc.f7206_has:true, sc.f7206_line7#0, sc.f7206_line8:positive, sc.f7206_line9#0, sc.f7206_line10:positive, sc.f7206_min:left, sc.f7206_line14#1, sc.f7206_unused:floor, sc.f7206_unused_if_uses#1, sc.qbi_has:true, sc.qbi_se#0, sc.qbi_plan#0, sc.tips_ot:false

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line3 -->
classm.sc.2 — person[taxpayer].sc[shop].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $59,000.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line4 -->
classm.sc.2 — person[taxpayer].sc[shop].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $9,000.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line5 -->
classm.sc.2 — person[taxpayer].sc[shop].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $50,000.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line7 -->
classm.sc.2 — person[taxpayer].sc[shop].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $50,500.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line9 -->
classm.sc.2 — person[taxpayer].sc[shop].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line12 -->
classm.sc.2 — person[taxpayer].sc[shop].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line13 -->
classm.sc.2 — person[taxpayer].sc[shop].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line20a -->
classm.sc.2 — person[taxpayer].sc[shop].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line24b -->
classm.sc.2 — person[taxpayer].sc[shop].line24b — Deductible meals
Status: **AGREE**

Value: $1,100.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line27a -->
classm.sc.2 — person[taxpayer].sc[shop].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line27b -->
classm.sc.2 — person[taxpayer].sc[shop].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $250.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line28 -->
classm.sc.2 — person[taxpayer].sc[shop].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $3,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line29 -->
classm.sc.2 — person[taxpayer].sc[shop].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $46,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].ho_line4 -->
classm.sc.2 — person[taxpayer].sc[shop].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].ho_line1 -->
classm.sc.2 — person[taxpayer].sc[shop].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $46,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].ho_line5 -->
classm.sc.2 — person[taxpayer].sc[shop].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line30 -->
classm.sc.2 — person[taxpayer].sc[shop].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line31 -->
classm.sc.2 — person[taxpayer].sc[shop].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $46,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line40 -->
classm.sc.2 — person[taxpayer].sc[shop].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $12,000.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].line42 -->
classm.sc.2 — person[taxpayer].sc[shop].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $9,000.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].s179_allowed -->
classm.sc.2 — person[taxpayer].sc[shop].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line2 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line3 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line4 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $46,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line5 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $46,750.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line7 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $3,302.79

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line8 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $43,447.21

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line9 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line10 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $43,447.21

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line13 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $43,447.21

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].f7206_line14 -->
classm.sc.2 — person[taxpayer].sc[shop].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.2 — person[taxpayer].sc[shop].qbi -->
classm.sc.2 — person[taxpayer].sc[shop].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $43,447.21

<!-- part section case classm.sc.3 -->
case classm.sc.3 — prompt sha256 c4e16c289286f038d4842ffeb441af8a4b6dfdd570ac03eec5f7e64ad6b0cfff; branches: sc.rrta:false, sc.statutory:false, sc.passive:true, sc.spouse_owned:false, sc.method_other:false, sc.special:false, sc.business_credit:false, sc.at_risk_prior:false, sc.fuel_credit:false, sc.screened:false, sc.employees:false, sc.line14_if_employees#1, sc.line19_if_employees#1, sc.travel_meals:false, sc.line24a_if_travel_meals#1, sc.meals_50_if_travel_meals#1, sc.meals_80_if_travel_meals#1, sc.meals_100_if_travel_meals#1, sc.line26_if_employees#1, sc.ho_uses:true, sc.ho_other:false, sc.ho_screened:false, sc.ho_multi:false, sc.ho_over:true, sc.ho_line4#1, sc.ho_unlimited:true, sc.ho_no179:true, sc.ho_limited:left, sc.ho_pre179_floor:positive, sc.ho_both_limits:false, sc.ho_line5_lim#0, sc.ho_line5#0, sc.line30#0, sc.loss:false, sc.at_risk:true, sc.not_at_risk:false, sc.result#0, sc.goods:false, sc.line35_if_goods#1, sc.line36_if_goods#1, sc.line37_if_goods#1, sc.line38_if_goods#1, sc.line39_if_goods#1, sc.line41_if_goods#1, sc.s179_allowed#0, sc.profit_pos:positive, sc.hi_uses:false, sc.hi_screen:false, sc.hi_screened:false, sc.f7206_has:true, sc.f7206_line7#0, sc.f7206_line8:positive, sc.f7206_line9#0, sc.f7206_line10:positive, sc.f7206_min:left, sc.f7206_line14#1, sc.f7206_unused:floor, sc.f7206_unused_if_uses#1, sc.qbi_has:true, sc.qbi_se#0, sc.qbi_plan#0, sc.tips_ot:false

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line3 -->
classm.sc.3 — person[taxpayer].sc[home].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $20,000.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line4 -->
classm.sc.3 — person[taxpayer].sc[home].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line5 -->
classm.sc.3 — person[taxpayer].sc[home].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $20,000.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line7 -->
classm.sc.3 — person[taxpayer].sc[home].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $20,000.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line9 -->
classm.sc.3 — person[taxpayer].sc[home].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line12 -->
classm.sc.3 — person[taxpayer].sc[home].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line13 -->
classm.sc.3 — person[taxpayer].sc[home].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line20a -->
classm.sc.3 — person[taxpayer].sc[home].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line24b -->
classm.sc.3 — person[taxpayer].sc[home].line24b — Deductible meals
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line27a -->
classm.sc.3 — person[taxpayer].sc[home].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line27b -->
classm.sc.3 — person[taxpayer].sc[home].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line28 -->
classm.sc.3 — person[taxpayer].sc[home].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line29 -->
classm.sc.3 — person[taxpayer].sc[home].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $20,000.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].ho_line4 -->
classm.sc.3 — person[taxpayer].sc[home].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $1,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].ho_line1 -->
classm.sc.3 — person[taxpayer].sc[home].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $20,000.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].ho_line5 -->
classm.sc.3 — person[taxpayer].sc[home].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $1,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line30 -->
classm.sc.3 — person[taxpayer].sc[home].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $1,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line31 -->
classm.sc.3 — person[taxpayer].sc[home].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $18,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line40 -->
classm.sc.3 — person[taxpayer].sc[home].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].line42 -->
classm.sc.3 — person[taxpayer].sc[home].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].s179_allowed -->
classm.sc.3 — person[taxpayer].sc[home].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line2 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line3 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line4 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $18,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line5 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $18,500.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line7 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $1,306.99

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line8 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $17,193.01

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line9 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line10 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $17,193.01

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line13 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $17,193.01

<!-- part section classm.sc.3 — person[taxpayer].sc[home].f7206_line14 -->
classm.sc.3 — person[taxpayer].sc[home].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.3 — person[taxpayer].sc[home].qbi -->
classm.sc.3 — person[taxpayer].sc[home].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $17,193.01

<!-- part section case classm.sc.4 -->
case classm.sc.4 — prompt sha256 e85843fa541e70332504a3a3d6af7e471f8a13f9bed110a48942685c32d14f8d; branches: sc.rrta:false, sc.statutory:false, sc.passive:true, sc.spouse_owned:false, sc.method_other:false, sc.special:false, sc.business_credit:false, sc.at_risk_prior:false, sc.fuel_credit:false, sc.screened:false, sc.employees:false, sc.line14_if_employees#1, sc.line19_if_employees#1, sc.travel_meals:false, sc.line24a_if_travel_meals#1, sc.meals_50_if_travel_meals#1, sc.meals_80_if_travel_meals#1, sc.meals_100_if_travel_meals#1, sc.line26_if_employees#1, sc.ho_uses:false, sc.ho_screened:false, sc.ho_multi:false, sc.ho_over:false, sc.ho_line4#0, sc.ho_unlimited:true, sc.ho_no179:false, sc.ho_limited:left, sc.ho_pre179_floor:positive, sc.ho_both_limits:false, sc.ho_line5_lim#1, sc.ho_line5#0, sc.line30#1, sc.loss:false, sc.at_risk:true, sc.not_at_risk:false, sc.result#0, sc.goods:false, sc.line35_if_goods#1, sc.line36_if_goods#1, sc.line37_if_goods#1, sc.line38_if_goods#1, sc.line39_if_goods#1, sc.line41_if_goods#1, sc.s179_allowed#0, sc.profit_pos:positive, sc.hi_uses:false, sc.hi_screen:false, sc.hi_screened:false, sc.f7206_has:true, sc.f7206_line7#0, sc.f7206_line8:positive, sc.f7206_line9#0, sc.f7206_line10:positive, sc.f7206_min:left, sc.f7206_line14#1, sc.f7206_unused:floor, sc.f7206_unused_if_uses#1, sc.qbi_has:true, sc.qbi_se#0, sc.qbi_plan#0, sc.tips_ot:false

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line3 -->
classm.sc.4 — person[taxpayer].sc[d].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $50,000.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line4 -->
classm.sc.4 — person[taxpayer].sc[d].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line5 -->
classm.sc.4 — person[taxpayer].sc[d].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $50,000.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line7 -->
classm.sc.4 — person[taxpayer].sc[d].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $50,000.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line9 -->
classm.sc.4 — person[taxpayer].sc[d].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line12 -->
classm.sc.4 — person[taxpayer].sc[d].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line13 -->
classm.sc.4 — person[taxpayer].sc[d].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $4,400.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line20a -->
classm.sc.4 — person[taxpayer].sc[d].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line24b -->
classm.sc.4 — person[taxpayer].sc[d].line24b — Deductible meals
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line27a -->
classm.sc.4 — person[taxpayer].sc[d].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line27b -->
classm.sc.4 — person[taxpayer].sc[d].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line28 -->
classm.sc.4 — person[taxpayer].sc[d].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $4,400.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line29 -->
classm.sc.4 — person[taxpayer].sc[d].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $45,600.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].ho_line4 -->
classm.sc.4 — person[taxpayer].sc[d].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].ho_line1 -->
classm.sc.4 — person[taxpayer].sc[d].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $45,600.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].ho_line5 -->
classm.sc.4 — person[taxpayer].sc[d].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line30 -->
classm.sc.4 — person[taxpayer].sc[d].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line31 -->
classm.sc.4 — person[taxpayer].sc[d].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $45,600.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line40 -->
classm.sc.4 — person[taxpayer].sc[d].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].line42 -->
classm.sc.4 — person[taxpayer].sc[d].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].s179_allowed -->
classm.sc.4 — person[taxpayer].sc[d].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $900.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line2 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line3 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line4 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $45,600.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line5 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $45,600.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line7 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $3,221.54

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line8 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $42,378.46

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line9 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line10 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $42,378.46

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line13 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $42,378.46

<!-- part section classm.sc.4 — person[taxpayer].sc[d].f7206_line14 -->
classm.sc.4 — person[taxpayer].sc[d].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.4 — person[taxpayer].sc[d].qbi -->
classm.sc.4 — person[taxpayer].sc[d].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $42,378.46

<!-- part section case classm.sc.5 -->
case classm.sc.5 — prompt sha256 1f5d8b7420519a98ff1984cf0fdcdc8ab0a43ef62e9c6197d7a68ec853bd2888; branches: sc.rrta:false, sc.statutory:false, sc.passive:true, sc.spouse_owned:false, sc.method_other:false, sc.special:false, sc.business_credit:false, sc.at_risk_prior:false, sc.fuel_credit:false, sc.screened:false, sc.employees:false, sc.line14_if_employees#1, sc.line19_if_employees#1, sc.travel_meals:false, sc.line24a_if_travel_meals#1, sc.meals_50_if_travel_meals#1, sc.meals_80_if_travel_meals#1, sc.meals_100_if_travel_meals#1, sc.line26_if_employees#1, sc.ho_uses:false, sc.ho_screened:false, sc.ho_multi:false, sc.ho_over:false, sc.ho_line4#0, sc.ho_unlimited:true, sc.ho_no179:true, sc.ho_limited:left, sc.ho_pre179_floor:positive, sc.ho_both_limits:false, sc.ho_line5_lim#0, sc.ho_line5#0, sc.line30#1, sc.loss:false, sc.at_risk:true, sc.not_at_risk:false, sc.result#0, sc.goods:false, sc.line35_if_goods#1, sc.line36_if_goods#1, sc.line37_if_goods#1, sc.line38_if_goods#1, sc.line39_if_goods#1, sc.line41_if_goods#1, sc.s179_allowed#0, sc.profit_pos:positive, sc.hi_uses:true, sc.hi_screen:false, sc.hi_screened:false, sc.f7206_has:true, sc.f7206_line7#0, sc.f7206_line8:positive, sc.f7206_line9#0, sc.f7206_line10:positive, sc.f7206_min:right, sc.f7206_line14#0, sc.f7206_unused:positive, sc.f7206_unused_if_uses#0, sc.qbi_has:true, sc.qbi_se#0, sc.qbi_plan#0, sc.tips_ot:false

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line3 -->
classm.sc.5 — person[taxpayer].sc[firm].line3 — Subtract line 2 from line 1
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line4 -->
classm.sc.5 — person[taxpayer].sc[firm].line4 — Cost of goods sold (from line 42)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line5 -->
classm.sc.5 — person[taxpayer].sc[firm].line5 — Gross profit. Subtract line 4 from line 3
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line7 -->
classm.sc.5 — person[taxpayer].sc[firm].line7 — Gross income. Add lines 5 and 6
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line9 -->
classm.sc.5 — person[taxpayer].sc[firm].line9 — Car and truck expenses
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line12 -->
classm.sc.5 — person[taxpayer].sc[firm].line12 — Depletion
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line13 -->
classm.sc.5 — person[taxpayer].sc[firm].line13 — Depreciation and section 179 expense deduction (not included in Part III)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line20a -->
classm.sc.5 — person[taxpayer].sc[firm].line20a — Rent or lease: vehicles, machinery, and equipment
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line24b -->
classm.sc.5 — person[taxpayer].sc[firm].line24b — Deductible meals
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line27a -->
classm.sc.5 — person[taxpayer].sc[firm].line27a — Energy efficient commercial buildings deduction (attach Form 7205)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line27b -->
classm.sc.5 — person[taxpayer].sc[firm].line27b — Other expenses (from line 48)
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line28 -->
classm.sc.5 — person[taxpayer].sc[firm].line28 — Total expenses before expenses for business use of home. Add lines 8 through 27b
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line29 -->
classm.sc.5 — person[taxpayer].sc[firm].line29 — Tentative profit or (loss). Subtract line 28 from line 7
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].ho_line4 -->
classm.sc.5 — person[taxpayer].sc[firm].ho_line4 — Multiply line 2 by line 3c
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].ho_line1 -->
classm.sc.5 — person[taxpayer].sc[firm].ho_line1 — Gross income limitation (Schedule C, line 29)
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].ho_line5 -->
classm.sc.5 — person[taxpayer].sc[firm].ho_line5 — Allowable expenses using the simplified method. Enter the smaller of line 1 or l
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line30 -->
classm.sc.5 — person[taxpayer].sc[firm].line30 — Expenses for business use of your home
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line31 -->
classm.sc.5 — person[taxpayer].sc[firm].line31 — Net profit or (loss). Subtract line 30 from line 29
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line40 -->
classm.sc.5 — person[taxpayer].sc[firm].line40 — Add lines 35 through 39
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].line42 -->
classm.sc.5 — person[taxpayer].sc[firm].line42 — Cost of goods sold. Subtract line 41 from line 40
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].s179_allowed -->
classm.sc.5 — person[taxpayer].sc[firm].s179_allowed — Section 179 expense deduction for this business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line2 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line2 — Qualified long-term care insurance (the smaller of payments or the age limit, fo
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line3 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line3 — Add lines 1 and 2
Status: **AGREE**

Value: $6,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line4 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line4 — Net profit from the trade or business under which the insurance plan is establis
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line5 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line5 — Total of all net profits from Schedule C, line 31
Status: **AGREE**

Value: $3,000.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line7 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line7 — Multiply Schedule 1 (Form 1040), line 15, deductible part of self-employment tax
Status: **AGREE**

Value: $211.94

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line8 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line8 — Subtract line 7 from line 4
Status: **AGREE**

Value: $2,788.06

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line9 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line9 — Schedule 1, line 16, attributable to the same trade or business
Status: **AGREE**

Value: $0.00

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line10 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line10 — Subtract line 9 from line 8
Status: **AGREE**

Value: $2,788.06

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line13 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line13 — Subtract line 12 from line 10
Status: **AGREE**

Value: $2,788.06

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].f7206_line14 -->
classm.sc.5 — person[taxpayer].sc[firm].f7206_line14 — Self-employed health insurance deduction
Status: **AGREE**

Value: $2,788.06

<!-- part section classm.sc.5 — person[taxpayer].sc[firm].qbi -->
classm.sc.5 — person[taxpayer].sc[firm].qbi — Qualified business income or (loss) of this business
Status: **AGREE**

Value: $0.00

<!-- part raw -->

## Raw responses

### classm.sc.1

```yaml
```yaml
lines:
  - printed: "person[taxpayer].sc[main].line3"
    value: "30000.00"
    work: "Line 1 30,000.00 - line 2 0.00"
  - printed: "person[taxpayer].sc[main].line4"
    value: "0.00"
    work: "From line 42; no goods sold and no inventory"
  - printed: "person[taxpayer].sc[main].line5"
    value: "30000.00"
    work: "Line 3 30,000.00 - line 4 0.00"
  - printed: "person[taxpayer].sc[main].line7"
    value: "30000.00"
    work: "Line 5 30,000.00 + line 6 0.00"
  - printed: "person[taxpayer].sc[main].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[main].line12"
    value: "0.00"
    work: "No depletion for this business"
  - printed: "person[taxpayer].sc[main].line13"
    value: "0.00"
    work: "No depreciation; section 179 allowed is 0"
  - printed: "person[taxpayer].sc[main].line20a"
    value: "0.00"
    work: "Rent or lease of machinery, equipment and vehicles is 0"
  - printed: "person[taxpayer].sc[main].line24b"
    value: "0.00"
    work: "No meal expenses"
  - printed: "person[taxpayer].sc[main].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[main].line27b"
    value: "0.00"
    work: "Line 48 other expenses 0"
  - printed: "person[taxpayer].sc[main].line28"
    value: "0.00"
    work: "Sum of lines 8 through 27b; all 0"
  - printed: "person[taxpayer].sc[main].line29"
    value: "30000.00"
    work: "Line 7 30,000.00 - line 28 0.00"
  - printed: "person[taxpayer].sc[main].ho_line4"
    value: "0.00"
    work: "0 square feet x $5.00"
  - printed: "person[taxpayer].sc[main].ho_line1"
    value: "30000.00"
    work: "Schedule C line 29"
  - printed: "person[taxpayer].sc[main].ho_line5"
    value: "0.00"
    work: "Smaller of line 1 30,000.00 or line 4 0.00"
  - printed: "person[taxpayer].sc[main].line30"
    value: "0.00"
    work: "No business use of home claimed"
  - printed: "person[taxpayer].sc[main].line31"
    value: "30000.00"
    work: "Line 29 30,000.00 - line 30 0.00"
  - printed: "person[taxpayer].sc[main].line40"
    value: "0.00"
    work: "Lines 35 through 39 are all 0"
  - printed: "person[taxpayer].sc[main].line42"
    value: "0.00"
    work: "Line 40 0.00 - line 41 0.00"
  - printed: "person[taxpayer].sc[main].s179_allowed"
    value: "0.00"
    work: "Form 4562 summary line 12 is 0"
  - printed: "person[taxpayer].sc[main].f7206_line2"
    value: "0.00"
    work: "No long-term care insurance"
  - printed: "person[taxpayer].sc[main].f7206_line3"
    value: "5000.00"
    work: "Line 1 5,000.00 + line 2 0.00"
  - printed: "person[taxpayer].sc[main].f7206_line4"
    value: "30000.00"
    work: "Net profit of this business (line 31)"
  - printed: "person[taxpayer].sc[main].f7206_line5"
    value: "30000.00"
    work: "Total of all net profits, as given"
  - printed: "person[taxpayer].sc[main].f7206_line7"
    value: "2119.44"
    work: "2,119.44 x (30,000 / 30,000 = 1.0)"
  - printed: "person[taxpayer].sc[main].f7206_line8"
    value: "27880.56"
    work: "30,000.00 - 2,119.44"
  - printed: "person[taxpayer].sc[main].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 is 0"
  - printed: "person[taxpayer].sc[main].f7206_line10"
    value: "27880.56"
    work: "27,880.56 - 0.00"
  - printed: "person[taxpayer].sc[main].f7206_line13"
    value: "27880.56"
    work: "Line 10 27,880.56 - line 12 0.00"
  - printed: "person[taxpayer].sc[main].f7206_line14"
    value: "5000.00"
    work: "Smaller of line 3 5,000.00 or line 13 27,880.56"
  - printed: "person[taxpayer].sc[main].qbi"
    value: "22880.56"
    work: "30,000.00 - SE tax deduction 2,119.44 - SE health insurance 5,000.00"
  - printed: "person[taxpayer].sc[side].line3"
    value: "0.00"
    work: "Line 1 0.00 - line 2 0.00"
  - printed: "person[taxpayer].sc[side].line4"
    value: "0.00"
    work: "From line 42; no goods sold"
  - printed: "person[taxpayer].sc[side].line5"
    value: "0.00"
    work: "Line 3 0.00 - line 4 0.00"
  - printed: "person[taxpayer].sc[side].line7"
    value: "0.00"
    work: "Line 5 0.00 + line 6 0.00"
  - printed: "person[taxpayer].sc[side].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[side].line12"
    value: "0.00"
    work: "No depletion"
  - printed: "person[taxpayer].sc[side].line13"
    value: "0.00"
    work: "No depreciation or section 179"
  - printed: "person[taxpayer].sc[side].line20a"
    value: "0.00"
    work: "Rent or lease of machinery, equipment and vehicles is 0"
  - printed: "person[taxpayer].sc[side].line24b"
    value: "0.00"
    work: "No meal expenses"
  - printed: "person[taxpayer].sc[side].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[side].line27b"
    value: "0.00"
    work: "Line 48 other expenses 0"
  - printed: "person[taxpayer].sc[side].line28"
    value: "0.00"
    work: "Sum of lines 8 through 27b; all 0"
  - printed: "person[taxpayer].sc[side].line29"
    value: "0.00"
    work: "Line 7 0.00 - line 28 0.00"
  - printed: "person[taxpayer].sc[side].ho_line4"
    value: "0.00"
    work: "0 square feet x $5.00"
  - printed: "person[taxpayer].sc[side].ho_line1"
    value: "0.00"
    work: "Schedule C line 29"
  - printed: "person[taxpayer].sc[side].ho_line5"
    value: "0.00"
    work: "Smaller of line 1 or line 4; result is 0"
  - printed: "person[taxpayer].sc[side].line30"
    value: "0.00"
    work: "No business use of home claimed"
  - printed: "person[taxpayer].sc[side].line31"
    value: "0.00"
    work: "Line 29 0.00 - line 30 0.00"
  - printed: "person[taxpayer].sc[side].line40"
    value: "0.00"
    work: "Lines 35 through 39 are all 0"
  - printed: "person[taxpayer].sc[side].line42"
    value: "0.00"
    work: "Line 40 0.00 - line 41 0.00"
  - printed: "person[taxpayer].sc[side].s179_allowed"
    value: "0.00"
    work: "Form 4562 summary line 12 is 0"
  - printed: "person[taxpayer].sc[side].f7206_line2"
    value: "0.00"
    work: "No long-term care insurance"
  - printed: "person[taxpayer].sc[side].f7206_line3"
    value: "0.00"
    work: "No health insurance under this business"
  - printed: "person[taxpayer].sc[side].f7206_line4"
    value: "0.00"
    work: "Net profit of this business is 0"
  - printed: "person[taxpayer].sc[side].f7206_line5"
    value: "30000.00"
    work: "Total of all net profits, as given"
  - printed: "person[taxpayer].sc[side].f7206_line7"
    value: "0.00"
    work: "2,119.44 x (0 / 30,000 = 0)"
  - printed: "person[taxpayer].sc[side].f7206_line8"
    value: "0.00"
    work: "0.00 - 0.00"
  - printed: "person[taxpayer].sc[side].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 is 0"
  - printed: "person[taxpayer].sc[side].f7206_line10"
    value: "0.00"
    work: "0.00 - 0.00"
  - printed: "person[taxpayer].sc[side].f7206_line13"
    value: "0.00"
    work: "Line 10 0.00 - line 12 0.00"
  - printed: "person[taxpayer].sc[side].f7206_line14"
    value: "0.00"
    work: "Smaller of line 3 0.00 or line 13 0.00"
  - printed: "person[taxpayer].sc[side].qbi"
    value: "0.00"
    work: "Net profit 0.00; no SE tax or health insurance deductions allocated"
```
```

### classm.sc.2

```yaml
```yaml
lines:
  - printed: "person[taxpayer].sc[shop].line3"
    value: "59000.00"
    work: "Line 1 minus line 2: 60,000.00 - 1,000.00"
  - printed: "person[taxpayer].sc[shop].line4"
    value: "9000.00"
    work: "Cost of goods sold, from line 42"
  - printed: "person[taxpayer].sc[shop].line5"
    value: "50000.00"
    work: "Line 3 minus line 4: 59,000.00 - 9,000.00"
  - printed: "person[taxpayer].sc[shop].line7"
    value: "50500.00"
    work: "Line 5 plus line 6: 50,000.00 + 500.00"
  - printed: "person[taxpayer].sc[shop].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[shop].line12"
    value: "0.00"
    work: "No depletion (special item answered no)"
  - printed: "person[taxpayer].sc[shop].line13"
    value: "0.00"
    work: "No depreciation given; section 179 allowed is 0"
  - printed: "person[taxpayer].sc[shop].line20a"
    value: "0.00"
    work: "Rent or lease of machinery, equipment and vehicles is 0"
  - printed: "person[taxpayer].sc[shop].line24b"
    value: "1100.00"
    work: "Meals: 600 x 50% = 300, plus DOT hours-of-service meals 1,000 x 80% = 800"
  - printed: "person[taxpayer].sc[shop].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[shop].line27b"
    value: "250.00"
    work: "Other expenses, from line 48"
  - printed: "person[taxpayer].sc[shop].line28"
    value: "3750.00"
    work: "Lines 8-27b: 1,200 + 800 + 1,100 + 400 + 250"
  - printed: "person[taxpayer].sc[shop].line29"
    value: "46750.00"
    work: "Line 7 minus line 28: 50,500.00 - 3,750.00"
  - printed: "person[taxpayer].sc[shop].ho_line4"
    value: "0.00"
    work: "Line 2 (0 sq ft) x line 3c ($5.00) = 0"
  - printed: "person[taxpayer].sc[shop].ho_line1"
    value: "46750.00"
    work: "Gross income limitation: Schedule C line 29; no gains or losses from Form 8949 or 4797"
  - printed: "person[taxpayer].sc[shop].ho_line5"
    value: "0.00"
    work: "Smaller of line 1 (46,750.00) or line 4 (0) = 0"
  - printed: "person[taxpayer].sc[shop].line30"
    value: "0.00"
    work: "No business use of home claimed"
  - printed: "person[taxpayer].sc[shop].line31"
    value: "46750.00"
    work: "Line 29 minus line 30: 46,750.00 - 0"
  - printed: "person[taxpayer].sc[shop].line40"
    value: "12000.00"
    work: "Lines 35-39: 2,000 + 10,000 + 0 + 0 + 0"
  - printed: "person[taxpayer].sc[shop].line42"
    value: "9000.00"
    work: "Line 40 minus line 41: 12,000.00 - 3,000.00"
  - printed: "person[taxpayer].sc[shop].s179_allowed"
    value: "0.00"
    work: "Form 4562 Summary line 12 = 0"
  - printed: "person[taxpayer].sc[shop].f7206_line2"
    value: "0.00"
    work: "No long-term care insurance"
  - printed: "person[taxpayer].sc[shop].f7206_line3"
    value: "0.00"
    work: "Line 1 (0) plus line 2 (0)"
  - printed: "person[taxpayer].sc[shop].f7206_line4"
    value: "46750.00"
    work: "Net profit of this business, Schedule C line 31"
  - printed: "person[taxpayer].sc[shop].f7206_line5"
    value: "46750.00"
    work: "Total of all net profits (given)"
  - printed: "person[taxpayer].sc[shop].f7206_line7"
    value: "3302.79"
    work: "3,302.79 x (46,750 / 46,750 = 1.0)"
  - printed: "person[taxpayer].sc[shop].f7206_line8"
    value: "43447.21"
    work: "Line 4 minus line 7: 46,750.00 - 3,302.79"
  - printed: "person[taxpayer].sc[shop].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 = 0"
  - printed: "person[taxpayer].sc[shop].f7206_line10"
    value: "43447.21"
    work: "Line 8 minus line 9: 43,447.21 - 0"
  - printed: "person[taxpayer].sc[shop].f7206_line13"
    value: "43447.21"
    work: "Line 10 minus line 12 (0)"
  - printed: "person[taxpayer].sc[shop].f7206_line14"
    value: "0.00"
    work: "Smaller of line 3 (0) or line 13 (43,447.21) = 0"
  - printed: "person[taxpayer].sc[shop].qbi"
    value: "43447.21"
    work: "Net profit 46,750.00 minus deductible SE tax 3,302.79, minus SE health insurance 0, minus retirement contributions 0"
```
```

### classm.sc.3

```yaml
```yaml
lines:
  - printed: "person[taxpayer].sc[home].line3"
    value: "20000.00"
    work: "Line 1 20,000.00 - line 2 0.00"
  - printed: "person[taxpayer].sc[home].line4"
    value: "0.00"
    work: "From line 42; no inventory or cost of goods sold"
  - printed: "person[taxpayer].sc[home].line5"
    value: "20000.00"
    work: "Line 3 20,000.00 - line 4 0.00"
  - printed: "person[taxpayer].sc[home].line7"
    value: "20000.00"
    work: "Line 5 20,000.00 + line 6 0.00"
  - printed: "person[taxpayer].sc[home].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[home].line12"
    value: "0.00"
    work: "No depletion (special items answered no)"
  - printed: "person[taxpayer].sc[home].line13"
    value: "0.00"
    work: "Section 179 deduction 0.00; no depreciation given"
  - printed: "person[taxpayer].sc[home].line20a"
    value: "0.00"
    work: "Rent or lease of machinery, equipment and vehicles 0.00"
  - printed: "person[taxpayer].sc[home].line24b"
    value: "0.00"
    work: "No meals expenses"
  - printed: "person[taxpayer].sc[home].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[home].line27b"
    value: "0.00"
    work: "Total other expenses (line 48) 0.00"
  - printed: "person[taxpayer].sc[home].line28"
    value: "0.00"
    work: "Sum of lines 8 through 27b; all are 0.00"
  - printed: "person[taxpayer].sc[home].line29"
    value: "20000.00"
    work: "Line 7 20,000.00 - line 28 0.00"
  - printed: "person[taxpayer].sc[home].ho_line4"
    value: "1500.00"
    work: "Line 2 = smaller of 400 or 300 = 300 sq ft; line 3c = 5 x 1.0 = 5.00; 300 x 5.00"
  - printed: "person[taxpayer].sc[home].ho_line1"
    value: "20000.00"
    work: "Schedule C line 29; no home-related gains or losses"
  - printed: "person[taxpayer].sc[home].ho_line5"
    value: "1500.00"
    work: "Smaller of line 1 20,000.00 or line 4 1,500.00"
  - printed: "person[taxpayer].sc[home].line30"
    value: "1500.00"
    work: "Simplified Method Worksheet line 5"
  - printed: "person[taxpayer].sc[home].line31"
    value: "18500.00"
    work: "Line 29 20,000.00 - line 30 1,500.00"
  - printed: "person[taxpayer].sc[home].line40"
    value: "0.00"
    work: "No inventory; lines 35-39 are 0.00"
  - printed: "person[taxpayer].sc[home].line42"
    value: "0.00"
    work: "Line 40 0.00 - line 41 0.00"
  - printed: "person[taxpayer].sc[home].s179_allowed"
    value: "0.00"
    work: "Form 4562 line 12 is 0.00"
  - printed: "person[taxpayer].sc[home].f7206_line2"
    value: "0.00"
    work: "No long-term care insurance"
  - printed: "person[taxpayer].sc[home].f7206_line3"
    value: "0.00"
    work: "Line 1 0.00 + line 2 0.00"
  - printed: "person[taxpayer].sc[home].f7206_line4"
    value: "18500.00"
    work: "Net profit, Schedule C line 31"
  - printed: "person[taxpayer].sc[home].f7206_line5"
    value: "18500.00"
    work: "Total of all net profits given"
  - printed: "person[taxpayer].sc[home].f7206_line7"
    value: "1306.99"
    work: "1,306.99 x (18,500 / 18,500 = 1.0)"
  - printed: "person[taxpayer].sc[home].f7206_line8"
    value: "17193.01"
    work: "Line 4 18,500.00 - line 7 1,306.99"
  - printed: "person[taxpayer].sc[home].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 is 0.00"
  - printed: "person[taxpayer].sc[home].f7206_line10"
    value: "17193.01"
    work: "Line 8 17,193.01 - line 9 0.00"
  - printed: "person[taxpayer].sc[home].f7206_line13"
    value: "17193.01"
    work: "Line 10 17,193.01 - line 12 0.00"
  - printed: "person[taxpayer].sc[home].f7206_line14"
    value: "0.00"
    work: "Smaller of line 3 0.00 or line 13 17,193.01"
  - printed: "person[taxpayer].sc[home].qbi"
    value: "17193.01"
    work: "Net profit 18,500.00 - deductible SE tax 1,306.99 - SEHI 0.00 - retirement 0.00"
```
```

### classm.sc.4

```yaml
```yaml
lines:
  - printed: "person[taxpayer].sc[d].line3"
    value: "50000.00"
    work: "Line 1 $50,000.00 - line 2 $0.00"
  - printed: "person[taxpayer].sc[d].line4"
    value: "0.00"
    work: "No goods sold and no inventory, so line 42 is $0.00"
  - printed: "person[taxpayer].sc[d].line5"
    value: "50000.00"
    work: "Line 3 $50,000.00 - line 4 $0.00"
  - printed: "person[taxpayer].sc[d].line7"
    value: "50000.00"
    work: "Line 5 $50,000.00 + line 6 $0.00"
  - printed: "person[taxpayer].sc[d].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[d].line12"
    value: "0.00"
    work: "Filer answered no to depletion"
  - printed: "person[taxpayer].sc[d].line13"
    value: "4400.00"
    work: "Form 4562 line 22: section 179 $900 + line 14 special allowance (pc) $1,500 + line 21 listed (cam) special allowance $2,000 + MACRS $0"
  - printed: "person[taxpayer].sc[d].line20a"
    value: "0.00"
    work: "Rent or lease of machinery, equipment and vehicles is $0.00"
  - printed: "person[taxpayer].sc[d].line24b"
    value: "0.00"
    work: "Filer answered no to meals"
  - printed: "person[taxpayer].sc[d].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[d].line27b"
    value: "0.00"
    work: "Line 48 total other expenses is $0.00"
  - printed: "person[taxpayer].sc[d].line28"
    value: "4400.00"
    work: "Lines 8-27b: only line 13 $4,400.00 is nonzero"
  - printed: "person[taxpayer].sc[d].line29"
    value: "45600.00"
    work: "Line 7 $50,000.00 - line 28 $4,400.00"
  - printed: "person[taxpayer].sc[d].ho_line4"
    value: "0.00"
    work: "0 sq ft x $5.00"
  - printed: "person[taxpayer].sc[d].ho_line1"
    value: "45600.00"
    work: "Schedule C line 29"
  - printed: "person[taxpayer].sc[d].ho_line5"
    value: "0.00"
    work: "Smaller of line 1 $45,600.00 or line 4 $0.00"
  - printed: "person[taxpayer].sc[d].line30"
    value: "0.00"
    work: "Filer claims no business use of home"
  - printed: "person[taxpayer].sc[d].line31"
    value: "45600.00"
    work: "Line 29 $45,600.00 - line 30 $0.00"
  - printed: "person[taxpayer].sc[d].line40"
    value: "0.00"
    work: "No inventory or COGS, so lines 35-39 total $0.00"
  - printed: "person[taxpayer].sc[d].line42"
    value: "0.00"
    work: "Line 40 $0.00 - line 41 $0.00"
  - printed: "person[taxpayer].sc[d].s179_allowed"
    value: "900.00"
    work: "Summary Form 4562 line 12 $900; only business, so all of it is allocated here ($400 cam + $500 pc)"
  - printed: "person[taxpayer].sc[d].f7206_line2"
    value: "0.00"
    work: "No long-term care premiums"
  - printed: "person[taxpayer].sc[d].f7206_line3"
    value: "0.00"
    work: "Line 1 $0.00 + line 2 $0.00"
  - printed: "person[taxpayer].sc[d].f7206_line4"
    value: "45600.00"
    work: "Net profit of this business, Schedule C line 31"
  - printed: "person[taxpayer].sc[d].f7206_line5"
    value: "45600.00"
    work: "Given total of all net profits"
  - printed: "person[taxpayer].sc[d].f7206_line7"
    value: "3221.54"
    work: "$3,221.54 x (45,600/45,600 = 1.0)"
  - printed: "person[taxpayer].sc[d].f7206_line8"
    value: "42378.46"
    work: "Line 4 $45,600.00 - line 7 $3,221.54"
  - printed: "person[taxpayer].sc[d].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 is $0.00"
  - printed: "person[taxpayer].sc[d].f7206_line10"
    value: "42378.46"
    work: "Line 8 $42,378.46 - line 9 $0.00"
  - printed: "person[taxpayer].sc[d].f7206_line13"
    value: "42378.46"
    work: "Line 10 $42,378.46 - line 12 $0.00"
  - printed: "person[taxpayer].sc[d].f7206_line14"
    value: "0.00"
    work: "Smaller of line 3 $0.00 or line 13 $42,378.46"
  - printed: "person[taxpayer].sc[d].qbi"
    value: "42378.46"
    work: "Line 31 $45,600.00 - deductible SE tax $3,221.54 - SE health $0.00 - retirement $0.00"
```
```

### classm.sc.5

```yaml
```yaml
lines:
  - printed: "person[taxpayer].sc[firm].line3"
    value: "3000.00"
    work: "Line 1 3,000.00 - line 2 0.00"
  - printed: "person[taxpayer].sc[firm].line4"
    value: "0.00"
    work: "From line 42; no goods sold and no inventory"
  - printed: "person[taxpayer].sc[firm].line5"
    value: "3000.00"
    work: "Line 3 3,000.00 - line 4 0.00"
  - printed: "person[taxpayer].sc[firm].line7"
    value: "3000.00"
    work: "Line 5 3,000.00 + line 6 0.00"
  - printed: "person[taxpayer].sc[firm].line9"
    value: "0.00"
    work: "No car or truck expenses given"
  - printed: "person[taxpayer].sc[firm].line12"
    value: "0.00"
    work: "No depletion (special item 1 answered no)"
  - printed: "person[taxpayer].sc[firm].line13"
    value: "0.00"
    work: "Section 179 allowed 0.00; no depreciation given"
  - printed: "person[taxpayer].sc[firm].line20a"
    value: "0.00"
    work: "Rent of machinery, equipment and vehicles given as 0.00"
  - printed: "person[taxpayer].sc[firm].line24b"
    value: "0.00"
    work: "No travel or meal expenses"
  - printed: "person[taxpayer].sc[firm].line27a"
    value: "0.00"
    work: "No Form 7205 deduction"
  - printed: "person[taxpayer].sc[firm].line27b"
    value: "0.00"
    work: "Line 48 other expenses 0.00"
  - printed: "person[taxpayer].sc[firm].line28"
    value: "0.00"
    work: "Sum of lines 8 through 27b; all are 0.00"
  - printed: "person[taxpayer].sc[firm].line29"
    value: "3000.00"
    work: "Line 7 3,000.00 - line 28 0.00"
  - printed: "person[taxpayer].sc[firm].ho_line4"
    value: "0.00"
    work: "0 sq ft x $5.00"
  - printed: "person[taxpayer].sc[firm].ho_line1"
    value: "3000.00"
    work: "Schedule C line 29 3,000.00; no Form 8949 or 4797 gains or losses"
  - printed: "person[taxpayer].sc[firm].ho_line5"
    value: "0.00"
    work: "Smaller of line 1 (3,000.00) or line 4 (0.00)"
  - printed: "person[taxpayer].sc[firm].line30"
    value: "0.00"
    work: "No business use of home claimed"
  - printed: "person[taxpayer].sc[firm].line31"
    value: "3000.00"
    work: "Line 29 3,000.00 - line 30 0.00"
  - printed: "person[taxpayer].sc[firm].line40"
    value: "0.00"
    work: "Lines 35 through 39 are all 0.00"
  - printed: "person[taxpayer].sc[firm].line42"
    value: "0.00"
    work: "Line 40 0.00 - line 41 0.00"
  - printed: "person[taxpayer].sc[firm].s179_allowed"
    value: "0.00"
    work: "Form 4562 line 12 is 0.00"
  - printed: "person[taxpayer].sc[firm].f7206_line2"
    value: "0.00"
    work: "No long-term care insurance"
  - printed: "person[taxpayer].sc[firm].f7206_line3"
    value: "6000.00"
    work: "Line 1 6,000.00 + line 2 0.00"
  - printed: "person[taxpayer].sc[firm].f7206_line4"
    value: "3000.00"
    work: "Net profit from Schedule C line 31"
  - printed: "person[taxpayer].sc[firm].f7206_line5"
    value: "3000.00"
    work: "Total of all net profits, as given"
  - printed: "person[taxpayer].sc[firm].f7206_line7"
    value: "211.94"
    work: "211.94 x (3,000 / 3,000 = 1.0)"
  - printed: "person[taxpayer].sc[firm].f7206_line8"
    value: "2788.06"
    work: "3,000.00 - 211.94"
  - printed: "person[taxpayer].sc[firm].f7206_line9"
    value: "0.00"
    work: "Schedule 1 line 16 is 0.00"
  - printed: "person[taxpayer].sc[firm].f7206_line10"
    value: "2788.06"
    work: "2,788.06 - 0.00"
  - printed: "person[taxpayer].sc[firm].f7206_line13"
    value: "2788.06"
    work: "Line 10 2,788.06 - line 12 0.00"
  - printed: "person[taxpayer].sc[firm].f7206_line14"
    value: "2788.06"
    work: "Smaller of line 3 (6,000.00) or line 13 (2,788.06)"
  - printed: "person[taxpayer].sc[firm].qbi"
    value: "0.00"
    work: "3,000.00 - SE tax deduction 211.94 - SEHI deduction 2,788.06 - retirement plan 0.00"
```
```

<!-- end -->
