# Lane irs-watch: a no-inference watcher for IRS and New York publications (T-322)

claude-opus-5-5, judgment, year 2026, jurisdiction us, 2026-12-15. Worktree `.claude/worktrees/irs-watch`, branch
`irs-watch` from `next` 5b974d92. Brief: `.claude/wave-2026-12-15/brief-A-irs-watch.md` (wave 2026-12-15b, lower the
cost of maintenance). No forms, no tax law, no paid review calls.

## 1. What was built

- `tools/irs_watch.py`: the weekly "has anything posted?" check of T-322 as a plain script (stdlib, curl and
  pdftotext in subprocesses). It reads the catalog, the manifest, `years.json` and its gating list from `next` by
  default (`--ref`); the year defaults to one past the newest adopted (2026 today). It HEADs, in parallel, the final
  and draft address of every catalogued draft row, both addresses of each gating id not yet catalogued, and the New
  York 2025 catalog's addresses with the year substituted; it downloads into a fresh temporary directory only what
  may be news and reads the first three pages with pdftotext. Classification rules, state and exit codes: the
  script's header and `tools/README.md`, "Watching for posted publications".
- Gating list: a small tracked config, `tools/irs_watch.json` (by year: i8949, i4562, p463, p501, p526, p946, p970
  for 2026), not parsed from ADOPTION.md or T-328 prose. An id that enters the catalog is watched from its catalog row
  instead, so the list needs no pruning; f1040s3a is a catalogued draft row and is covered that way.
- State: `<git common dir>/irs-watch/state.json` (untracked): the headers and classification of every address (an
  unchanged address is not downloaded again) and what `--notify` has mailed (by SHA-256; an item is mailed again only
  when its bytes change). A run without `--notify` caches headers but does not mark news as reported. `--dry-run`
  writes nothing.
- A year with no catalog on the ref (2027 before its catalog exists) is a warning, not a failure, so the weekly job
  does not fail-mail every week between adoption and the next year's catalog.
- `--self-test` (canned headers and texts, no network, under a second) is in `tools/self_tests.py`, code group
  (light tier). Mutation check by hand: inverting the draft hash comparison, widening the date rule, dropping the
  reported record, disabling the cover-page skip and writing state on a dry run each make it fail.
- `tools/launchd/com.emmilco.tax-irs-watch.plist`: a template (Mondays 09:17, main checkout, pyenv 3.13.6, PATH
  with /opt/homebrew/bin and /usr/local/bin for pdftotext and notify, log `.git/irs-watch.log`). Not installed or
  loaded. `plutil -lint` OK.
- Docs: `tools/README.md` section and hand-run row; ADOPTION.md step 1 (the watcher detects, the refresh lane
  archives); T-322 status, one appended line.

## 2. Measured

Real `--dry-run` against `next` 5b974d92 on 2026-12-15, no state: 50.9 s wall, 2.6 s user CPU. Report:

```
IRS and New York watch, tax year 2026, catalog at next, 2026-12-15

New York 2026 documents posted:
  ny_it201i-html  https://www.tax.ny.gov/forms/current-forms/it/it201i.htm  (Last-Modified none)
  ny_it201att  https://www.tax.ny.gov/pdf/2026/inc/it201att_2026_fill_in.pdf  (Last-Modified Mon, 21 Sep 2026 14:48:19 GMT)
  ny_it2  https://www.tax.ny.gov/pdf/2026/inc/it2_2026_fill_in.pdf  (Last-Modified Thu, 24 Sep 2026 17:37:52 GMT)
  ny_it112r  https://www.tax.ny.gov/pdf/2026/inc/it112r_2026_fill_in.pdf  (Last-Modified Fri, 16 Oct 2026 20:48:11 GMT)
  ny_it195  https://www.tax.ny.gov/pdf/2026/inc/it195_2026_fill_in.pdf  (Last-Modified Tue, 20 Oct 2026 15:18:18 GMT)
  ny_it209  https://www.tax.ny.gov/pdf/2026/inc/it209_2026_fill_in.pdf  (Last-Modified Fri, 30 Oct 2026 14:23:11 GMT)
  ny_it216  https://www.tax.ny.gov/pdf/2026/inc/it216_2026_fill_in.pdf  (Last-Modified Tue, 01 Dec 2026 20:56:17 GMT)
  ny_it225  https://www.tax.ny.gov/pdf/2026/inc/it225_2026_fill_in.pdf  (Last-Modified Mon, 30 Nov 2026 15:50:57 GMT)
  ny_it227  https://www.tax.ny.gov/pdf/2026/inc/it227_2026_fill_in.pdf  (Last-Modified Thu, 08 Oct 2026 14:39:41 GMT)
  ny_it230  https://www.tax.ny.gov/pdf/2026/inc/it230_2026_fill_in.pdf  (Last-Modified Tue, 06 Oct 2026 16:31:59 GMT)
  ny_it272  https://www.tax.ny.gov/pdf/2026/inc/it272_2026_fill_in.pdf  (Last-Modified Tue, 24 Nov 2026 17:20:41 GMT)
  ny_it360_1  https://www.tax.ny.gov/pdf/2026/inc/it360_1_2026_fill_in.pdf  (Last-Modified Thu, 22 Oct 2026 20:14:48 GMT)

Next step (New York): archive them in the New York catalog for 2026 (tools/sources/ny/2026.json),
as the New York year handling (ny/2026-11-14_ny_year_handling.md) describes. This watcher only detects.
```

- IRS: nothing new, as expected (the 24 finals of today are archived on `next`; i8582 at irs-pdf/, a placeholder
  page, and the drafts reposted today (archived on `next`) are not reported; their per-address classification is not printed).
- New York: the brief expected all 2026 addresses to 404. They do not: 11 New York 2026 PDFs (IT-201-ATT, IT-2,
  IT-112-R, IT-195, IT-209, IT-216, IT-225, IT-227, IT-230, IT-272, IT-360.1, posted 2026-09-21 to 12-01) and the
  HTML IT-201-I page (title "2026 Form IT-201-I") are up. Checked by hand: it2, it216 and it201att print 2026 and
  are real forms, not placeholders. IT-201 itself answers 200 with the "This form is not yet available for the 2026
  tax year" page (classified placeholder); the PDF instructions (it201i_2026.pdf etc.) are 404. This is genuine news
  for New York 2026, not a false positive.

## 3. The one real `--notify` test

Run once, after the dry run: it failed before sending, `notify: unknown source 'tax-formalization'`. The notify
service accepts only sources registered in `/private/var/notify/user/sources.json`, outside this tree, which a lane
may not change. No mail was sent, no state was written, exit 1: the watcher's own-failure path worked (its failure
mail failed for the same reason). Not retried. Before the LaunchAgent is installed, the owner or coordinator
registers the source, for example:

    "tax-formalization": {"description": "tax-formalization tools/irs_watch.py: weekly, only when IRS or New York publications posted, or the watcher failed", "max_per_hour": 2}

(no `expect`: the watcher is silent when nothing posted). The first `--notify` run after that will mail the 12 New
York items above, once.

## 4. Decisions

- Download rule without state: a catalogued draft row's address is fetched only when its Last-Modified is later than
  the row's `draft_posted` date (the 2025 finals at irs-pdf/ predate every 2026 draft, so none is fetched); gating
  and New York addresses are fetched whenever they answer 200. With state, only a changed status, Last-Modified or
  length triggers a download.
- Edition = the first 20xx year printed in the first pages, after the IRS draft cover page. A downloaded PDF with no
  year is reported (unreadable) rather than dropped.
- New York next step named separately from the IRS one (the T-322 refresh is IRS work).

## 5. Left, or unsure

- Register the notify source (above); install the LaunchAgent after a release puts the script on `main`.
- First-year heuristic: a final whose first pages print an earlier year before its edition year (for example a
  "Future Developments" note) would be classified as an earlier edition and not reported. Not seen on the samples
  read (f1040, i1040sc, p946, f1040sd, the i1040gi and f1040sd drafts); a weakness to know.
- Catalog final rows are not watched (a final reposted with corrections is not detected); out of the brief's scope.
- New York rows whose address names no year and has no edition marker (ST-141, the Tax Law) are not watched.
