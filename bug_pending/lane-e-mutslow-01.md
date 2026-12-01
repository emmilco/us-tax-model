## BUG-NEW-lane-e-mutslow-01 — evaluate rebuilds the whole input table on every call (validateInputs)

- **Caught by:** lane e-mutslow (claude-opus-5-5, judgment), 2026-12-01: CPU profiles of mutate's judging and sampled check.
- **Symptom:** engine/src/eval.ts evaluate calls validateInputs(data, inputs) on every call, which walks every line of every document to build the table of legal input keys and, for each document visited, filters all of data.forms for its child collections. In mutate it is 14 to 22% of the judging CPU and 8% of the sampled check's; every evaluate-heavy step (interview_rules, interview_length, compare, the fixtures) pays it on every evaluation. No result is wrong.
- **Where:** engine/src/eval.ts validateInputs.
- **Proposed fix:** Build the per-document input lines and the children of each collection once per data object (a WeakMap keyed on the data, as interview.ts does for its indexes), or check each input key against its own document instead of building the whole table; the errors thrown must stay the same.
- **Severity:** low
- **Tags:** performance, eval, tools, open
