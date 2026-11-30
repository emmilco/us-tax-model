# scveh — refresh round findings (2026-11-03)

No medium-or-higher findings. No error introduced by BUG-0398 (`scveh.on_auto_limits` visibility) or BUG-0400 (`scveh.screen` excepted use).

## Low

- **Line (i), `scveh.s179_elect` (render.scveh).** The printed column (i) is the election as answered. i4562 p. 16, Column (i): "Enter the amount you elect to expense for section 179 property used more than 50% in a qualified business use (subject to the limits for passenger automobiles)"; p946 pp. 61-62, worksheet line 10, "Section 179 deduction claimed this year (not more than line 9)". Witness (constructed, not in the bank): a 2025 passenger automobile on actual expenses whose election exceeds worksheet line 9 shows the full election in column (i), while `scveh.line10` and `scveh.s179_2025` deduct only the line 9 amount. No tax amount differs; `scveh.s179_bad` refuses only an election above the business cost or the SUV limit. Minimal fix (not applied): refuse an election above line 9 for a passenger automobile in `scveh.s179_bad`, or print `scveh.line10` in column (i).
