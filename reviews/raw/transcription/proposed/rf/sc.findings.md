# sc — refresh round findings (2026-11-03)

No medium-or-higher findings. No error introduced by the refresh fixes (BUG-0398 `sc.line23` wording).

## Low

- **Line 24a, `sc.line24a` question (render.sc.deepseek).** The question defines incidental expenses as excluding "laundry, lodging taxes or telephone calls"; p463 p. 7 (Incidental expenses): "Incidental expenses don’t include expenses for laundry, cleaning and pressing of clothing, lodging taxes, costs of telegrams or telephone calls". The list omits cleaning and pressing and telegrams, so a filer could count them as incidental expenses (for example alongside the $5 optional method). Effect on Schedule C line 28 is small: dry cleaning and laundry are themselves deductible travel expenses (p463 Table 1-1), so the main risk is line placement and the $5 method. Minimal fix (not applied): add "cleaning and pressing of clothing" and "telegrams" to the exclusion in `forms/2025/sc.yaml` line 24a.
