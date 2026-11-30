# Stage 21 findings — retirement

The Stage 21 block agrees with i5329 pp. 1, 3 and 5 and f1099r box 7 on every return triage computed. That block is
`early`, the screens `early_screen` and `code_screen` with `screen_refused`, `exception`, `exc_amount`, `wrong_kind`,
and the per-entry line 1, line 2, `l2_eNN` and code S shares. Every transcription disagreement (32 sections) is a model
error, a scope point or a representation. The changed lines outside the block are as D2 and Settled 3 say:
- `retirement.special` loses only "an early distribution with no known exception (code 1, J or S);", in both the label
  and the question (diff of `forms/2025/retirement.yaml`).
- `retirement.bad_code` adds only code S off `traditional_ira` and code 3 off an IRA. Both remedy texts list the new
  codes.

The concern about the exception amounts is F1 (EXC-LIMITS) in `f5329.findings.md`, since it reaches line 2 there. Two
findings are this form's.

## F2. EXC-NUMBER: the exception question numbers terminal illness 21 (severity: low; no amount)

- Line: `retirement.exception` (question text).
- Question: "... (for example 02 substantially equal periodic payments, 03 disability, 05 medical expenses, 08 higher
  education expenses, 09 first home, 12 incorrectly coded as early, 19 birth or adoption, 21 terminal illness), or none."
- Source: i5329 p. 5, exception table. Number 20 is "Distributions due to terminal illness". Number 21 is "Corrective
  distributions of the income on excess contributions distributed before the due date of the tax return". The two-column
  text `sources/2025/i5329.txt` l. 268 to 275 reads "20 Distributions due to terminal illness" and "21 Corrective
  distributions of the income on excess". D3(a) and the screen's repayment list count terminal illness as 20.
- No amount changes. e20 and e21 have no limit and no account rule in the project, and the exception number is not
  printed. But a filer follows the prompt and records the wrong exception.
- Proposed minimal fix (not applied): change "21 terminal illness" to "20 terminal illness" in the question.

## F3. SMW-SHOWN: Simplified Method Worksheet lines shown for entries that never use the worksheet (severity: low; display only; pre-existing)

- Lines: `retirement.smw1` to `retirement.smw11` (ten printed "(SMW n)" lines). None has `shown_when`, and since T-030
  every collection entry's lines go on the values sheet.
- Witness: classm.retirement.1, entry r2. It is a traditional IRA, code 7, box 1 $28,224.00, rolled over $22,801.00,
  `retirement.annuity` false. Its line 4b amount is $5,423.00 (agreed). The project shows (SMW 1) $28,224.00 and (SMW 9)
  $28,224.00 (eval run). Both class M models gave $0.00, the worksheet not being used.
- Source: i1040gi p. 28, Partially Taxable Pensions and Annuities: "But if your annuity starting date (defined later) was
  after July 1, 1986, see Simplified Method, later, to find out if you must use that method to figure the taxable
  part". p. 29: "Simplified Method Worksheet—Lines 5a and 5b". An IRA distribution, or a plan distribution outside the
  Simplified Method, never reaches the worksheet. Under the skipped-line rule (README; owner's decision 2026-10-26), a
  worksheet line the filer never reaches must not show an amount.
- Proposed minimal fix (not applied): add a helper `retirement.smw_used` (account is plan and `retirement.annuity` is
  true) and give each of the ten SMW lines `shown_when: retirement.smw_used`. Then re-run the classm.retirement
  expectations (the model's $0.00 then agrees, so no drop is needed).
