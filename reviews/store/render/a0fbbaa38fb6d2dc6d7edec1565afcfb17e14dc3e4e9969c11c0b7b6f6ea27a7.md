# Review record a0fbbaa38fb6 — render household.deepseek

One pass of a review, stored once (tools/transcription/review_store.py); the form's index says which lines it still judges.

```json
{
 "family": "deepseek",
 "form": "household",
 "kind": "render",
 "policies": {
  "prompt policy": "render-source-comparison-v2+lines-v1"
 },
 "prompt_sha256": "43add74104ac70f75e182f8a53913020ba47d143a4ab3c422ed51d224c25579c",
 "response_sha256": "f7e4ea97590e355da7dc189b67dccfb46e46d6b495ebbf4dc7f741decf2c607c",
 "scope": [
  "hsa_step1_sum",
  "hsa_share_sum",
  "unmarried",
  "married",
  "hoh_community_property",
  "eic_disallowed_claim",
  "hoh_absence",
  "hoh_eligible",
  "qss_eligible",
  "qss_fails",
  "cp_marriage_ended",
  "filing_status_conflict"
 ],
 "subjects": {
  "cp_marriage_ended": "1f38f9d3857c80f7634fbda0dfc9d272a23b86d3ee2e7e7ca9b2314c6ee406d8",
  "filing_status_conflict": "7aafae4e2b5bd4d0b53dd7dd2201fe48163cab9a7783da40f948b7452afb2c90",
  "hoh_absence": "9b7aeeec84fb23ac45cddf97cfd71262e74a9beddb97dc2048b54107a24d8e42",
  "hoh_community_property": "e2566e71d47655f6c2406035873f820859bb85fa8082259b0a7545c8f60b3e8f",
  "hoh_eligible": "fe6fd3d53dd4956541b1301a6451b709315b8d019168a6d1e37eff4c2f5f1a9f",
  "hsa_share_sum": "9c9a4e884a80abaac2071c736643ab280c84858829dca3ca13064fa13d715501",
  "hsa_step1_sum": "0a7b2ca32202e8d6bf7f5398eb5afc6aecf9505237540b92b329efa800077a04",
  "married": "2d20e6ac24216b13d34a9e8a4c579dc854b0e47935eed788dabcf90dd9b86fd7",
  "qss_eligible": "a60fbc2d99325bfe450cb0a60b674633604e0387ca4b5c31aa53252d60ec8690",
  "qss_fails": "876bc8582890356064ee02a68759c1f5e14ac51780b4b94dc1a51c90085770cb",
  "unmarried": "b687b58de22b6968b0b213dbadc07b6306c306109730ab10780b098737071212"
 }
}
```

<!-- part block -->
#### Pass 43add74104ac

| field | value |
| --- | --- |
| date | 2026-11-07 |
| review scope | lines hsa_step1_sum, hsa_share_sum, unmarried, married, hoh_community_property, eic_disallowed_claim, hoh_absence, hoh_eligible, qss_eligible, qss_fails, cp_marriage_ended, filing_status_conflict |
| model requested | deepseek-flash |
| model reported | deepseek-flash |
| prompt sha256 | 43add74104ac70f75e182f8a53913020ba47d143a4ab3c422ed51d224c25579c |
| prompt policy | render-source-comparison-v2+lines-v1 |
| system sha256 | 95fdbb6e2ec61299b6c8deeca3dcf777c61b335eedb7c76706029f6ec83081e4 |
| reasoning effort | provider default |
| output token budget | 65536 |
| subject sha256 | 40398c41a62ad93cedca7505d139c57c6bbaeb58f277b14d8b7e78bc6c5f41b2 |
| receipt | reviews/raw/transcription/household.deepseek.render.lines-c756fe33737c |
| lines judged | 12 |
| match / mismatch / unclear / missing | 9 / 3 / 0 / 0 |
| verdicts for lines not in the form | none |

##### Source pages given to the model

| document | revision | pages | selection | text sha256 | reading-order pages | cols sha256 |
| --- | --- | --- | --- | --- | --- | --- |
| i8889 | 2025 | 2, 4, 5, 6, 7 | cited pages | bfbdc8bbe0b85d088325243f176d4c8261b0ca2428f75f4f41e4a339ecb5495c | 2, 4, 5, 7 | 533a42f870f12dc6c1984815eae1a4bf59d6fde28cbc909d9a4e76ff41c6eda7 |
| i1040gi | 2025; printed date 2026-02-25 | 13, 14, 15, 23, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 93, 94, 95, 117 | cited pages | 6024dc94dd1f545ed6e2068a42ea11859be546e8fe18ec3082021259f9b45ff1 | 13, 14, 15, 23, 36, 39, 40, 41, 42, 43, 44, 45, 93, 95, 117 | af24119d58f0b99fbe0f83494c36b62e6d043170ab7fe810469f9c5230cf8420 |
| p501 | 2025 returns; PDF created 2026-02-04 | 6, 8, 9, 11 | cited pages | 6aca9108a08fb6d4725c630023df5e17084d92135c6607cd7c536e8e0c67f19b | 6, 8, 11 | 2e0a281a7d3f73f1334d5f59a39a9fe4c393fd10dd6e6c6b1b8639c5ef038671 |
| f8889 | 2025; created 2025-03-28 | 1 | whole document | f1ae3589453f3dd1d5277a79409bd7d0bf4772715fa8bd11d58126e6f387c0cf | - | 85ba6183eb2c35cf7b6d63eb6fd515be7234f5f938da39d7d000a6a7f2359d4e |
| f1040sa | 2025; created 2025-11-20 | 1 | whole document | 225b3ec4aa83600179f177807a26d8976343af5c2664b8eb6614fb6abcf8fadd | - | bfe55c01a948d1f96bacf363a8b5cbb1bf7273cbc8672598f1a66c31504a59fe |
| f1040 | 2025; created 2025-09-05 | 1, 2 | whole document | ac32f00aed489e0722d0b409c0eb12915801d66f3a2fab05bc8391af61426383 | - | 72926cc2b256a68592e6cf0f2aa384ef8371eec968a0c8c62e050edf5bfea76a |
| f1040s8812 | 2025; created 2025-07-30 | 1, 2 | whole document | 9b38295071c42fe489ec8f93e117b31eda11355b5a95e3fe388eeee69601c8c9 | - | 3525d47f51cb713591081610a862cae77eff08a8aa7e2064a96b15cee4fd5cb9 |
| i1040sc | 2025 | 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 | cited pages | dc6f3ee7c7d3e34e515b9af9c411d94e35dcde16f162b9a07f28ac0a90012c4a | 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15 | 616b4ac7b587b39aea0d3295151bd50959103a4b1d2de2355886fd2a18d22918 |
| i1040s8812 | 2025; printed date 2026-01-23 | 2, 8 | cited pages | fd50a5266cc20aa5a31de0535658793f75c7abbb12fd83b65dc5b21c6ede2765 | 2 | e6ba91f54df679c9c19c23169c369f14bff012ba2fe110c3973bde59676c1d45 |
| i1040sse | 2025 | 1, 2, 3, 4, 5 | whole document | bd4768e77e9087e707701447574c3fd8b1b6ac8deca77fcf2e1bce4c50b7db28 | 1, 2, 3, 4, 5 | 6cb68f929e214450ea7ffa33648d5602e2431f38e91c7a6c83dfbee0ab23f08c |
| f1040sse | 2025; created 2025-05-07 | 1, 2 | whole document | d214b41a4e42da1953a1ee216b6f9d263be284a90cf9f7f28dcb87cd0e9913e6 | - | fbeaf5e9b8509f8fe754b52a6b5a643934ae2ff1a6f76e6e69af8be42fcd2cdd |
| f1040sc | 2025; created 2025-04-03 | 1, 2 | whole document | ff225eb24c4b5c837dad07d20c13abedf26000d03bb1fa6f39978de994d90022 | - | 44d2d9cfa2ff0e47f2ade1dd03e972f7c6cb10c7a4e36d882fa5a6ac2fa55376 |
| iw2w3 | 2025; printed date 2025-02-19 | 18 | cited pages | 27ad850a44d58d9186afcccb33b8a32f4747911e2b1b3138de515f44d4de33f3 | 18 | 3876738db222e8abe6103f29d8a8654a3139b9896f97e325d50e80b87ed5b26a |
| f7206 | 2025; created 2025-10-02 | 1 | whole document | 1f54af11e092a24258ac71f29d2bcfeeda1d6100ca332357d4569eea889e1dbb | - | e3b265efad583dd859c584d4e7e8a17d7b6e927878922ab5f020e2ff79a18d87 |
| i4562 | 2025 | 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 | cited pages | cd46d169c3c1fc12d6f86f25fada33320d63996ab97d142a5202b6ede2c588d2 | 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 | 9466038a0fd7f12850357f7b5b2dd8b3de02e81e83face38fb5bc133ffea15c0 |
| p946 | For use in preparing 2025 returns | 17, 18, 19, 31, 32, 33, 34, 37, 39, 41, 59, 61, 62, 63, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108 | cited pages | 18296345e7f2db8e39983267c3e34105e259e807a64a61abe6cdc3790fab64b2 | 17, 18, 19, 31, 32, 33, 34, 37, 39, 41, 63 | da26519fea1cf47d82c185c15ff4f55c7d7749eda83e608cfd4a597cfdb97fc7 |
| i7206 | 2025 | 1, 2 | whole document | 88aebffe01e22b57dadeb703483459075718cb0b2514fe8f00185975cfbeef3a | 1, 2 | 5bfa308e7e4634d4a0162d76b4af6a4182b8539a390109360875303222231cfe |
| f4562 | 2025; created 2025-10-09 | 1, 2, 3 | whole document | 71e2ace527072aaa7293e77897bb4ab8e473fa9c47b6b1ccb977fdc58a93bc2d | - | a1330c49d931e7ecdc867aef2d9e01390fc7b4d7e9321943a21ed0f8e883ed18 |
| n-25-05 | Notice 2025-5 | 1, 2, 3, 4, 5 | whole document | 394f6b5ffb7c30e745322f0f20d9137608b1e2429fc4c76b06dedd690d4fb6e3 | - | 349e2797f87c588214722bcd22b7ec317c86c90a255ec8496941ac0c09909a8d |
| p560 | For use in preparing 2025 returns | 7, 8, 9, 10, 11, 14, 15, 16, 17, 38, 39, 40 | cited pages | 38bbfa2efb2894e2527d66cd3478f33c6ceae4b777f78674c22bec16db9809aa | 7, 8, 9, 10, 11, 14, 15, 16, 17, 38, 40 | 7ef279c8f34addc2ff13420e35fab4a092bf8027f53907c28a5f46d2c21da737 |
| p575 | None | 35 | pages named by another document's citation | 4d6ee3802a2906a4633dcfc104aa33bb3d9ddedebddc9eadbd0393cfdb61e07b | 35 | 3962801dde168fda9f4ee239245d9746b12e2d60bf358b25186ae4a57aa5b837 |
| i8606 | 2025 | 9 | pages named by another document's citation | 242e712835ef634f3af8f1d0f19435b236e9c54b80921d6017c153b3e6c2aec6 | 9 | 805e59f2458d33a3fc0a1d17ebede2ecd59e18d911069bbe84987e53e297ec79 |
| i8960 | 2025; printed date 2026-02-04 | 22 | pages named by another document's citation | fcae098ebc1ad79343de101a66765d3b3597f664dc744de3a7588be123c900a1 | - | d6dc1f475c511790abb02d6d6cfff554a59b40c0da1c56eb2f26af4e3cb7fa51 |
| p463 | For use in preparing 2025 returns | 25, 26 | pages named by another document's citation | 153efad2a94bcccadf643b0f28f913d74b7d70b727f73eca540a2ce4d32bbfda | 25, 26 | a0b14576fdb49a7ba3e7a90092c1b8f6b8ba33889c8c35da5629156346581326 |
| p538 | None | 17 | pages named by another document's citation | 4186d7aaa8f711c9a524b87fac1e3df05640b6d66130093b2469480acb06ef6c | 17 | f500211df18a4aafd843e48bbad4b9102c598cf5ccc0fae96c7814a4bef0ae00 |

##### Raw response

```yaml
lines:
  - key: "hsa_step1_sum"
    status: MISMATCH
    reason: "IRS line 6 Step 2 says 'Divide the refigured contribution limit from Step 1 equally between you and your spouse' and Step 3 subtracts the spouse's part; no step adds both spouses' Step 1 limits together."
  - key: "hsa_share_sum"
    status: MISMATCH
    reason: "IRS line 6 Step 3 says 'Subtract the part of the contribution limit allocated to your spouse in Step 2 from the amount determined in Step 1'; line 6 is one spouse's share, not the sum of both spouses' shares."
  - key: "unmarried"
    status: MATCH
    reason: "The restatement tracks the head of household considered-unmarried rules in the Form 1040 instructions and Pub. 501, including legal separation, living apart, nonresident alien spouse, and temporary absences."
  - key: "married"
    status: MATCH
    reason: "The restatement matches Pub. 501 marital status rules: state or territory recognition, common law marriage, final divorce, legal separation, annulment, interlocutory decrees, and domestic partnerships not being marriages."
  - key: "hoh_community_property"
    status: MATCH
    reason: "Pub. 501 says special community-property rules may apply if you were considered married for part of the year and lived in a community property state; the helper captures a married HOH filer in such a state."
  - key: "eic_disallowed_claim"
    status: MATCH
    reason: "The Form 8862 who-must-file rules use an earlier EIC reduction or disallowance other than math or clerical error, or a 2- or 10-year period, plus a current credit; the helper matches that condition with a positive Worksheet A line 6."
  - key: "hoh_absence"
    status: MATCH
    reason: "Pub. 501 temporary absences count as time lived in the home only if it was reasonable to assume the absent person would return and the home was kept up; the helper flags HOH qualification depending on an absence HOH does not count."
  - key: "hoh_eligible"
    status: MATCH
    reason: "The Form 1040 HOH instructions say check HOH only if unmarried or considered unmarried and either Test 1 or Test 2 applies; the refusal gates name the excluded temporary-absence and community-property cases."
  - key: "qss_eligible"
    status: MATCH
    reason: "The five tests match the qualifying surviving spouse rules in Pub. 501 and the Form 1040 instructions; the kidnapped-child exception is expressly noted as outside the tool."
  - key: "qss_fails"
    status: MATCH
    reason: "Pub. 501 and the Form 1040 instructions allow QSS only if all five tests apply, so checking QSS when qss_eligible is false is a conflict."
  - key: "cp_marriage_ended"
    status: MATCH
    reason: "Pub. 501 says special community-property rules may apply when you were considered married for part of the year and lived in a community property state; the helper captures not-MFJ, CP, not married at year end, but married during 2025."
  - key: "filing_status_conflict"
    status: MISMATCH
    reason: "The helper omits a married-filing-separately return when the filer was not married at year end, although the IRS says 'Check the Married filing separately box ... if you are married at the end of 2025'; it also does not flag single when the spouse died in 2025, whom the IRS treats as married for the whole year."
```
<!-- part section hsa_step1_sum -->
hsa_step1_sum — Both spouses Step 1 limits added together
Status: **MISMATCH**

Restated: Add person.hsa_step1 over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.

Model: IRS line 6 Step 2 says 'Divide the refigured contribution limit from Step 1 equally between you and your spouse' and Step 3 subtracts the spouse's part; no step adds both spouses' Step 1 limits together.

Ruling: open
Reviewed in: pass 43add74104ac

<!-- part section hsa_share_sum -->
hsa_share_sum — Both spouses parts of the Step 1 limit added together
Status: **MISMATCH**

Restated: Add person.hsa_share over every confirmed person entry, within the current person when parent-bound. An unanswered roster is unknown.

Model: IRS line 6 Step 3 says 'Subtract the part of the contribution limit allocated to your spouse in Step 2 from the amount determined in Step 1'; line 6 is one spouse's share, not the sum of both spouses' shares.

Ruling: open
Reviewed in: pass 43add74104ac

<!-- part section unmarried -->
unmarried — Were you unmarried, or considered unmarried under the head of household rules, at the end
Status: **MATCH**

Model: The restatement tracks the head of household considered-unmarried rules in the Form 1040 instructions and Pub. 501, including legal separation, living apart, nonresident alien spouse, and temporary absences.
Reviewed in: pass 43add74104ac

<!-- part section married -->
married — Were you married at the end of 2025?
Status: **MATCH**

Model: The restatement matches Pub. 501 marital status rules: state or territory recognition, common law marriage, final divorce, legal separation, annulment, interlocutory decrees, and domestic partnerships not being marriages.
Reviewed in: pass 43add74104ac

<!-- part section hoh_community_property -->
hoh_community_property — Married, filing as head of household, and living in a community property state
Status: **MATCH**

Model: Pub. 501 says special community-property rules may apply if you were considered married for part of the year and lived in a community property state; the helper captures a married HOH filer in such a state.
Reviewed in: pass 43add74104ac

<!-- part section hoh_absence -->
hoh_absence — Head of household turns on a person who lived with you more than half the year only by cou
Status: **MATCH**

Model: Pub. 501 temporary absences count as time lived in the home only if it was reasonable to assume the absent person would return and the home was kept up; the helper flags HOH qualification depending on an absence HOH does not count.
Reviewed in: pass 43add74104ac

<!-- part section hoh_eligible -->
hoh_eligible — Unmarried or considered unmarried, and Test 1 or Test 2 applies
Status: **MATCH**

Model: The Form 1040 HOH instructions say check HOH only if unmarried or considered unmarried and either Test 1 or Test 2 applies; the refusal gates name the excluded temporary-absence and community-property cases.
Reviewed in: pass 43add74104ac

<!-- part section qss_eligible -->
qss_eligible — Do all five qualifying surviving spouse tests apply to you?
Status: **MATCH**

Model: The five tests match the qualifying surviving spouse rules in Pub. 501 and the Form 1040 instructions; the kidnapped-child exception is expressly noted as outside the tool.
Reviewed in: pass 43add74104ac

<!-- part section qss_fails -->
qss_fails — Qualifying surviving spouse checked without meeting its tests
Status: **MATCH**

Model: Pub. 501 and the Form 1040 instructions allow QSS only if all five tests apply, so checking QSS when qss_eligible is false is a conflict.
Reviewed in: pass 43add74104ac

<!-- part section cp_marriage_ended -->
cp_marriage_ended — Not filing jointly, and married for part of 2025 while living in a community property stat
Status: **MATCH**

Model: Pub. 501 says special community-property rules may apply when you were considered married for part of the year and lived in a community property state; the helper captures not-MFJ, CP, not married at year end, but married during 2025.
Reviewed in: pass 43add74104ac

<!-- part section filing_status_conflict -->
filing_status_conflict — The filing status conflicts with the marriage facts entered
Status: **MISMATCH**

Restated: (f1040 line Filing Status = 'single' and helper "Were you married at the end of 2025?" = true or f1040 line Filing Status = 'mfj' and helper "Were you married at the end of 2025?" = false and helper "Did your spouse die in 2025?" = false)

Model: The helper omits a married-filing-separately return when the filer was not married at year end, although the IRS says 'Check the Married filing separately box ... if you are married at the end of 2025'; it also does not flag single when the spouse died in 2025, whom the IRS treats as married for the whole year.

Ruling: open
Reviewed in: pass 43add74104ac

<!-- end -->
