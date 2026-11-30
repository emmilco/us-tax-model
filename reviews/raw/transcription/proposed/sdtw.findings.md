# Proposed findings — sdtw (Claude family log)

One defect. Nothing has been applied.

## sdtw line 41 is completed when Schedule D line 18 is zero

**Line.** `sdtw.line41`, through the helper `sdtw.use28` in `forms/2025/sdtw.yaml` (label "Follow
printed flow to lines 41–43").

**Source.** i1040sd p. 16, Schedule D Tax Worksheet:
- after line 34: "If Schedule D, line 19, is zero or blank, skip lines 35 through 40 and go to line
  41. Otherwise, go to line 35."
- after line 40: "If Schedule D, line 18, is zero or blank, skip lines 41 through 43 and go to line
  44. Otherwise, go to line 41."

**Witnesses (triage/sdtw.json, executable-triage-v1).** These are value differences, project against
candidate. All 309 have Schedule D line 18 zero and `sdtw.use28` true. Examples: classm.f8889.2.deepseek
($324,872.80 against $0) and classm.asset.1 ($112,457.26 against $0).

A read-only evaluation of the project over the same bank finds 12 of these on returns where
`f1040.gate.sdtw` selects the worksheet (the Form 4952 branch, with Schedule D lines 18 and 19 both
zero):
- fixture `sales.select.sdtw.election`: line 41 $50,000
- `stage4.interest.election`: $83,250
- `classm.retirement.4`: $385,426.74
- `classm.f1040.2`: $495,285.85

**Why the project is wrong.** `sdtw.use28` is `after32 and (sd.line19 = 0 or sd.line18 > 0)`. It
treats "go to line 41" after line 34 as landing past the line 18 test. That test is printed directly
before line 41 and says to skip lines 41–43 whenever Schedule D line 18 is zero or blank. With lines
18 and 19 both zero, the project therefore enters line 41 = line 1 on a skipped line:
- line 12 and line 39 are 0, so line 41 = line 21 + line 23 = line 1;
- lines 42 and 43 come out 0, and line 47 is unchanged.

Under the README skipped-line policy, a nonzero amount on a skipped line on a reachable return is a
project defect even when nothing later changes.

**Other skip instructions checked.** I evaluated every project line 23–43 on the bank (1,083
fixtures, 500 generated returns) against the four printed skips (lines 1 = 16; lines 1 = 32; Schedule
D line 19 zero; Schedule D line 18 zero). Line 41 is the only project line with a nonzero amount on a
skipped line. Lines 42 and 43 are completed in the same case but are always 0.

**Proposed minimal fix (not applied).**

```yaml
    - id: sdtw.use28
      label: Compute lines 41–43 when Schedule D line 18 is positive
      expr:
        op: test
        all:
          - op: test
            eq: [sdtw.after32, {const: true}]
          - op: test
            gt: [sd.line18, {const: 0}]
```

Lines 41–43 then enter zero when Schedule D line 18 is zero. Line 45 is unchanged, because line 43
was already 0.

**Regression.** Use `sales.select.sdtw.election` and `stage4.interest.election`. Expect line 41 = 0
(their recorded expectations for line 41, if any, would change from $50,000 and $83,250) and lines
42, 43 and 47 unchanged. Cite i1040sd p. 16, the instruction after line 40.
