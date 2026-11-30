# Proposed findings — sd (Claude family log)

Two defects (three lines). Nothing has been applied.

## sd.line18 and sd.line19 keep worksheet results when Schedule D line 17 is No

**Lines.** `sd.line18` (copy of `g28.line7`) and `sd.line19` (copy of `u1250.line18`) in
`forms/2025/sd.yaml`.

**Source.**
- f1040sd p. 2, line 17: "Are lines 15 and 16 both gains? Yes. Go to line 18. No. Skip lines 18
  through 21, and go to line 22." Line 16: "If line 16 is a loss, skip lines 17 through 20 below."
- i1040sd p. 11, Line 18: "If you checked “Yes” on line 17, complete the 28% Rate Gain Worksheet …";
  Line 19: "If you checked “Yes” on line 17, complete the Unrecaptured Section 1250 Gain Worksheet …".
- i1040sd p. 15, Schedule D Tax Worksheet line 11: "Add lines 18 and 19 of Schedule D". The worksheet
  also applies "if you file Form 4952 and you have an amount on line 4g, even if you don’t need to
  file Schedule D".

**Witnesses (triage/sd.json, executable-triage-v1).** These are value differences, project against
candidate, all with line 17 No:
- sd.line18: generated 76 ($4,391.65 against $0), generated 196 ($401.39), generated 205
  ($17,486.98); 5 in all.
- sd.line19: fixture classm.sli.2 ($145.00 against $0), generated 162 ($6,330.85), generated 188
  ($9,215.81); 10 in all.

**Why the project is wrong.** When line 17 is No, Schedule D lines 18 and 19 are skipped (blank), but
the project carries the worksheet results anyway. Most consumers are safe: `f1040.gate.sdtw` uses the
lines only together with `sd.line17` true, and `sd.filed` is true on those returns because sales
exist. The gate's Form 4952 branch (`sd.filing4952` and `sd.investment_election > 0`) does not test
line 17, though, and the Schedule D Tax Worksheet then reads the nonzero values in `sdtw.line11`,
`sdtw.use1250` and `sdtw.use28`.

Demonstration: the project was evaluated read-only on generated return 493 (seed 20261026), which
already uses the worksheet through Form 4952, with these inputs changed:
`sales[s1].correct_basis` 6,000,000 cents, `sd.distributions` 100,000, `f4952.line4g` 15,000, and
`div.box2b` 50,000 (or `div.box2d` 50,000).
- Schedule D line 15 is −$10,396.14, line 16 is $6,246.46, line 17 is false, and the gate is true.
- With box 2b: `sdtw.line11` is $500 (the source gives 0), and lines 36 and 37 are $117,390.26 on lines
  the source skips.
- With box 2d: `sdtw.line11` is $500 and line 41 is $117,390.26 on a skipped line.
- Line 47 and Form 1040 line 16 are $21,016.82 with or without the box amount. Worksheet line 9 is 0
  whenever line 17 is No, so lines 12, 35, 39 and 42 stay 0.

This is a printed worksheet error on a reachable return. No tax error was found.

**Proposed minimal fix (not applied).** Gate both helpers on line 17, using the form's existing
skip zero:

```yaml
    - id: sd.line18
      expr:
        op: choose
        alternatives:
          - guard: {op: test, eq: [sd.line17, {const: true}]}
            then: g28.line7
          - guard: {op: test, eq: [sd.line17, {const: false}]}
            then: sd.zero
    - id: sd.line19   # same, with u1250.line18
```

`sd.line17` already evaluates to false when line 16 is zero or a loss, so this covers the line 16
skip too. Check `sd.filed`: with no sales, a positive box 2b/2d always makes line 17 Yes, because
line 15 is box 2a and is at least those portions under `div.bad_special`. Its value is therefore
unchanged, but it would be clearer to test the raw boxes, as T-003 already proposes.

**Regression.** Use the return above as a fixture: line 17 No, a Form 4952 election, box 2b (and a
second case with box 2d). Expect `sd.line19` (`sd.line18`) = 0, `sdtw.line11` = 0, lines 35–43 = 0,
and line 47 = $21,016.82. Cite f1040sd p. 2, line 17 and i1040sd p. 15, line 11.

## sd.line20 answers Yes on a skipped line — WITHDRAWN

Coordinator decision: the skipped-line rule applies to amounts; `forms/2025/sd.yaml` documents that
Boolean flow predicates are shown even when skipped. Ruled representation. Kept below for the record.

**Line.** `sd.line20` ("Are lines 18 and 19 zero and are you not filing Form 4952?").

**Source.** f1040sd p. 2, line 17: "No. Skip lines 18 through 21, and go to line 22." Line 16: "If
line 16 is a loss, skip lines 17 through 20 below."

**Witnesses (triage/sd.json).** 963 value differences, all with line 17 false; the project answers
true and the candidate false. Examples: classm.f2441.1.deepseek, classm.f2441.2.deepseek. A read-only
evaluation of the project over the triage bank finds 650 returns (fixtures and generated) with line 17
false and line 20 true.

**Why the project is wrong.** Line 20 is skipped whenever line 17 is No or is itself skipped, yet
the project answers Yes there. The README policy covers a nonzero amount on a skipped line; reading
false as the Boolean counterpart of zero, a Yes on a skipped line is the same defect. No line reads
`sd.line20`, so no amount changes. **This applies the amount policy to a checkbox by analogy.** It
conflicts with the form note "Boolean flow predicates are shown even when their printed line is
skipped", so the owner should confirm it. The same convention gives `sd.line22` a value when line 20
is reached: the line 20 Yes/No branches say "Don’t complete lines 21 and 22 below", and the bank has
72 returns with line 17 Yes and line 22 true. Line 22 is not an open section, so it is not ruled here.

**Proposed minimal fix (not applied).** Add the conjunct `sd.line17 == true` to `sd.line20`, which
is the candidate's reading, or drop the form-note convention for printed Boolean lines generally.

**Regression.** classm.f2441.1.deepseek (line 17 No): expect `sd.line20` false/blank. Cite f1040sd
p. 2, line 17.
