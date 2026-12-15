## BUG-NEW-light-times-02 — The light tier skips the interview checks when only their baselines change: change_scope.py ignores tools/, which holds interview_rules_baseline.json and spouse_phrase_baseline.json

- **Caught by:** lane light-times (claude-opus-5-5, judgment), 2026-12-15, reading the step cache's records of a light run: interview-coverage and tick-groups each read tools/interview_rules_baseline.json (a probe of their stored runs); engine/src/interview-rules.ts and spouse-phrase.ts read tools/interview_rules_baseline.json and tools/spouse_phrase_baseline.json.
- **Symptom:** tools/change_scope.py classifies every path under tools/ as not read by the interview checks (IGNORED). A change to only tools/interview_rules_baseline.json or tools/spouse_phrase_baseline.json gives scope none, so the light tier skips interview_rules, interview_coverage, tick_groups and spouse_phrase, and a tree whose baseline no longer matches (an entry removed, a stale hold left) records light green; the release's full run is the first to fail. The same shape as f09d00dc (light green, full red). Not observed; found by reading.
- **Where:** tools/change_scope.py IGNORED and classify().
- **Proposed fix:** Classify the two baseline files as all (or as the forms their entries name) before the tools/ prefix is ignored, and add a case to change_scope.py --self-test. More generally, derive the set from what the steps read (the step cache records it) rather than from a hand list.
- **Severity:** low
- **Tags:** check-all, light tier, scoping, tools, open
