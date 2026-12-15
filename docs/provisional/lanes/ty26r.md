# Lane ty26r: 2026 archive refresh of 2026-12-15 (T-322) and the permanent work it allows

claude-opus-5-5, judgment, year 2026, jurisdiction us, 2026-12-15. Worktree `.claude/worktrees/ty26-refresh`, branch
`ty26-refresh` from `next` 01daedd9. Brief: `.claude/wave-2026-12-15/brief-ty26r.md`. Owner's scope: do no work that
would have to be repeated when more finals post; work resting on a final is in scope, draft-resting work is not.
No paid reviews, no year-diff rerun, no New York work.

## 1. Archive

Checked at irs.gov on 2026-12-15 (HEAD of every catalogued draft address and its irs-pdf/ counterpart; the
coordinator's list was re-verified, not taken on trust).

- **24 finals** archived (catalog rows moved to irs-pdf/, draft fields dropped, the draft's manifest entry and files
  removed; manifest revision fields from the printed footer or header date): f1040, f1040s1, f1040s1a, f1040s2, f1040s3,
  f1040se, f1040sf, f8959, i8959, f8960, f8582, f5695, f461, f1065sk1, f1120ssk, f1041sk1, i1041sk1, i5329, i8606,
  i7206, i1040sc, i1040se, i1040sf, i1099int. i1099int is "(Rev. December 2026)", the revision the catalog's draft
  row expected (`draft_edition: Dec 2026`).
- **i8582** at irs-pdf/ is an IRS placeholder page ("This page has been posted as a placeholder"): its row stays draft.
- **Reposted drafts with changed bytes**, re-archived: f1040sa (posted 2026-12-10), i8960 (12-14), p525 (12-09).
  i1062 also shows a newer Last-Modified (11-23) but the same SHA-256: not re-archived.
- **New drafts** (all "2026", catalog rows with descriptions as p969's): i1040gi (11-24, 134 pp.), i1040sca (12-08),
  i1040sd (12-03), i8995a (11-25), p560 (12-04).
- Still nothing for 2026: f1040s3a (404), i8949, i4562, p463, p501, p526, p946, p970 (the irs-pdf/ files are the 2025
  editions, Last-Modified January to March 2026).
- `fetch_sources.py --year 2026 --fetch`, `--derive`, verify: 128 documents, 48 IRS drafts. `--derive` also restamped
  the `tool_version` (0.10 to 0.11) of 15 other documents' `pages.json`; their reading-order text is unchanged.

## 2. Pages and locators

A draft's cover is page 1, so a quote moves back one page at the final (the forms' and instructions' content otherwise
kept its pages: a word diff of each draft against its final found only layout changes in the forms).

- Evidence: 185 evidence pages in `changes/2026` moved to where the quote prints (the 24 finals; also the reposted
  i8960's own moves, 19 to 20, 20 to 22, 23 to 24, which `year_changes.py --check` in check-all requires).
- Operation locators: the `to` locators and added lines' citations relocated with `citations.plan` from the
  pre-refresh archive to the refreshed one (116 segments), then audited: two heading-only segments of `sc.special`
  ("Line 23", "Lines 26 and 27a") had been 2025 pages carried unchanged, already right for the final, and were put
  back. " (draft)" removed from 149 locator segments citing the 24 finals. Every locator segment citing them passes the
  citation check except five carried `i8959 pp. 1–3` pointers (no anchor or quote, as in 2025), one `p. 19, Box 5`
  segment that is iw2w3's (the parser gives it the cite's doc), and two Schedule 2 form-line anchors in the 2025 style.
- `research/ty2026/changes.md`: 86 page references moved, 71 "(draft)" marks dropped, on 2026 bullets citing the finals.
- `research/ty2026/build_params.py` (15 `put` pages) and `params_auto.json` (9 pages); the mechanical entries' `source`
  now follows the current manifest (`MAN`) rather than the proposal's evidence, so a final turns `source: final`
  without a rerun of `propose_params.py`.

## 3. Draft to final

- **Changed rule, from the final** (C-BUS-08): the final Schedule C instructions (i1040sc p. 10, Line 26) list
  "Empowerment Zone Employment Credit (Form 8844)" among the credits that reduce wages; the 2026-10-08 draft had
  dropped it and the operations removed Form 8844 from `sc.special`'s label and source and from its question's prompt.
  Restored in all three (they now keep the 2025 list); evidence quote added; note and changes.md corrected. The
  per-quote evidence check could not see this: each listed credit was quoted separately and each still prints.
- **Wording only, requoted** (finals): i1040sc What's New, sound recording productions ("commences before January 1,
  2026, and in a tax year ending after July 4, 2025", p. 1), in the evidence, the `sc.special` locator and changes.md.
- **Other draft-to-final differences read** (word diff of the 24): i1041sk1 adds a What's New on section 1062
  qualified farmland gain (box 14 code ZZ) and cites section 67(h) for 67(g) (not encoded: K-1s from estates are refused
  through `scope.schedule1`); i5329 drops "(unless withdrawn-discussed below)" from Line 59 (Trump accounts) and "for
  2026" from one limit sentence; i1040sc Line 48 now says the section 181 election ends for productions commencing after
  2025 (the screen still refuses those costs); i8606 and i1040sf: cross-reference and boilerplate changes. None changes
  an encoded rule or amount.
- **Reposted drafts, required by check-all** (`year_changes.py --check`): i8960 C-SCHED-27 and C-SCHED-28 evidence and
  their two locators requoted (wording: "with itemized deductions added back"; "In addition to this income being
  reported on Schedule 1 (Form 1040), line 8j, also report the income on Form 8960, line 7, as a modification"), the
  line 9b locator to p. 20.
- **Schedule A draft of 2026-12-10 (C-PRI-15), for the coordinator.** The repost reserves line 13 and enters on line 15
  the Charitable Contribution Limitation Worksheet's line 7 (i1040sca draft p. 14), which applies the 0.5% floor to
  lines 11, 12 and 14 together (the third reading of `amb.2026.gift_floor_base`). The operations encode the June draft
  (line 13 the floored amount, line 15 = 13 + 14). Amounts agree for every return the tool prepares
  (`sa.gift_carryover_amount` is zero; a carryover is refused). Done: the evidence requoted from the new draft (so
  check-all passes) and the entry's note states the difference. Not done: re-encoding printed numbers, labels, locators
  and the ambiguity's chosen reading; that is draft-resting work, left for the final Schedule A and i1040sca.
- `check_quotes.py`: 835 quotes, 10 not printed, all in reposted drafts (not run by check-all; listed, not requoted):
  changes.md:230 f1040sa p. 3 (2: line 13, line 15, as above); :363 i8960 p. 22 (3, now p. 23); :873 i8960 p. 19 and
  p. 20 (3: the section 68 wording, one now p. 20); :889 i8960 p. 6 (the line 8j wording); :906 i8960 p. 20 (now p. 22).
- `check_params.py`: pass.

## 4. Parameters

351 staged values: 201 final, 53 draft, 16 derived, 81 none (before: 172, 80, 16, 83). Re-cited draft to final (27):
`medicare.threshold`, `medicare.additional_rate`, `medicare.regular_rate` (f8959 p. 1); `s1a.tips_max`,
`s1a.base_other`, `s1a.base_joint`, `s1a.hundred_per_thousand`, `s1a.ot_max_other`, `s1a.ot_max_joint`, `s1a.car_max`,
`s1a.car_base_other`, `s1a.car_base_joint`, `s1a.two_hundred_per_thousand`, `s1a.senior_amount`,
`s1a.senior_base_other`, `s1a.senior_base_joint`, `s1a.senior_rate` (f1040s1a pp. 1 to 3); `sc.one`, `sc.meals_rate`,
`sc.meals_rate_dot`, `sc.ho_rate`, `sc.ho_max_sqft` (i1040sc); `ira.kbh_none`, `ira.kbh_one`, `ira.kbh_both` (i8606
p. 5); `rental.min_rental_days` (i1040se p. 6); `f8582.rate` (f8582 p. 1). Values unchanged. Filled (2): `person.one`
(final f1040 p. 1) and `rental.one` (final i1040se p. 6, Line 1a), structural counts whose 2025 citations quote
nothing. Left: everything waiting on i1040gi (`refund.std_*`, `refund.box_*`, the `smw.*`, `eic.*`, `qdcg.*` and
other i1040gi-cited values) and other drafts. The notes saying the Form 1040 instructions are "not posted" now mean
"not final" (a draft is archived); left with the i1040gi work.

## 5. Entries flipped

169 entries, 1,423 operations, all apply. 54 entries (448 operations) flipped to `verified: final`, every one that
`year_changes.py --check` named as resting only on finals, after the evidence and locator checks of section 2: 91
entries (624 operations) final, 78 entries (799 operations) on drafts. Flipped (file, change, operations): carloan.s1a
C-SCHED-01 (3), C-SCHED-06 (4); carloan.sc C-BUS-02 (1); carloan.wording C-SCHED-07 (1); f1040.page1 C-PRI-06 (5);
f1040.x1-digital C-X1-F1040-01 (1); f1040 C-PRI-01 (4), C-PRI-02 (5), C-PRI-08 (2), C-PRI-03 (7), C-PRI-07 (1),
C-PRI-05 (7); f5329 C-SCHED-11+C-PEOP-03 (10), C-PEOP-04 (4), C-PEOP-05 (1); f8959 C-SCHED-13 (22), C-SCHED-15 (1);
household.wording C-PEOP-01 (5); ira C-PEOP-08 (8); otjob C-SCHED-05 (5); person.page1 C-PRI-06 (2); person.retirement
C-PEOP-04 (1), C-PEOP-05 (4), C-PEOP-08 (9), C-PEOP-11 (2); person.s1a C-SCHED-03 (8), C-SCHED-05 (3); person.wording
C-PEOP-01 (1), C-PEOP-10 (4); rental C-X1SCHE-RENTAL-01 (2); retirement.wording C-PEOP-07 (2); retirement C-PEOP-05
(8), C-PEOP-04+C-PEOP-11+C-PEOP-05 (3); s1a C-SCHED-01 (131), C-SCHED-02 (12), C-SCHED-03 (20), C-SCHED-04 (5),
C-SCHED-05 (14), C-SCHED-08 (10); s2.x2-paynow2 C-X2-S2-01 (9); s2 C-SCHED-11+C-PEOP-03 (9), C-SCHED-13 (4); s3
C-SCHED-12 (7); sc.wording C-BUS-03 (2), C-BUS-05 (3); sc C-BUS-02 (10), C-BUS-04 (10), C-BUS-06 (4); scope.credits
C-SCHED-39 (1); scope.moving C-PRI-11 (5); scveh.wording C-BUS-03 (8); scveh C-BUS-01 (17), C-BUS-02 (2); tipjob
C-SCHED-03 (19).
Stale " (draft)" marks left on documents final before this refresh (one f8962 locator) and on documents still draft.

## 6. Lists for a later lane (not read)

From `research/ty2026/worklist.json` (made 2026-11-04 against the archive of that day):

- **Kind (b) items whose document is now final: 0.** Kind (b) means "no 2026 edition archived"; the 24 finals were all
  archived as drafts before the worklist was made, so none of their items is kind (b). The nearest list: 173 kind (a)
  items carry a finding on one of the 24, read against its draft: f5695 60, i5329 26, i1040sc 23, f1040s1a 19, f1040
  14, f1040s1 12, f8959 6, i8959 6, i8606 4, f1040s2 3, i7206 3, f1040s3 2, f8960 1.
- **T-328: kind (b) items the new drafts now allow** (1,135 distinct items):
  - i1040gi: 937 (884 waiting on it alone): eic 112, person 105, s1a 79, dependent 63, retirement 61, (unread) 59,
    ira 55, refund 53, ssb 50, tcw 44, household 33, f1040 31, s1 29, sli 28, qdcg 27, ambiguities 20, sa 15, otjob 13,
    carloan 12, tipjob 10, oi8z 8, tax_on_amount 6, w2 5, sd 3, params 3, s3 3, sc 3, sdtw 2, f8889 2, interest 1, the
    EIC and tax tables 5.
  - i1040sd: 183 (177 alone): sdtw 80, clcw 36, u1250 20, clcw26 18, g28 9, sales 8, sd 5, ambiguities 4, f1040 1,
    div 1, params 1.
  - p560: 60 (58 alone): person 53, params 3, ambiguities 2, s1 1, simple_catchup table 1.
  - i1040sca: 23 (20 alone): sa 19, ambiguities 2, refund 2.
  - i8995a: 1 (qbi).
  The item ids: `python3 -c "import json; w=json.load(open('research/ty2026/worklist.json')); print([i['id'] for i in
w['b'] if 'i1040gi' in i.get('missing_docs', [])])"` (and so on per document).

## 7. Not done, or unsure

- No year-diff, `propose_params.py` or `split_worklist.py` rerun; no report regenerated.
- `changes.md` What's New table rows still label the 24 documents "(draft)"; only the 2026 bullets' citations were
  moved. `changes/2026/README.md`'s header counts (168 entries, 1,421 operations) were already behind the tree (169,
  1,423) before this lane; not edited.
- C-PRI-15 (section 3) is the one place the operations knowingly follow a superseded draft.
