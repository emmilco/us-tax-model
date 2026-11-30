# Adjudication — sales

Method: `README.md` in this directory. Earlier rulings were made in the logs' sidecars (archived in
`.transcription/archive/before-fix-round2-2026-10-30/`), and no summary was kept for them.

## Fix round 2 (superseded subject)

The subject after BUG-0231 widened the `sales.special` question to cover shares of an exchange-traded fund or trust that
holds gold, silver, platinum or other metals. No sales expression changed. Both families were reviewed. Triage is
`../triage/sales[.deepseek].json` (executable-triage-v2: 1,382 fixtures, 500 generated returns with seed 20261026, 630
partial records from 40 bases, 2,245 comparisons). An uncapped scratch re-run gave the same counts. The rulings are in
`.transcription/proposed/fixr2/` (`transcription.sales[.deepseek].json` and `render.sales[.deepseek].json`).

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | (e) | model error, finding (F1), scope | 70 completed candidate-refuses on h_basis_uncoded (correct basis on a box A/D entry without code B: never asked); 29 completed candidate-unknown (special 28, aggregate_eligible 1) | i8949 p. 8, code B; i1040sd p. 11 | G/J refused by sales.digital; a consistency check on an unasked answer; F1 witnesses. |
| claude | transcription | (g) | model error, finding (F1), scope | as (e), plus 17 completed h_wash_excess (classm.s3.2 s3: wash loss $449 on a gain) | i8949 p. 10, code W | The source states no such limit (observation O1). |
| deepseek | transcription | (e), (g) | scope and finding (F1) | 7 values, all box G/J, refused; 28 completed candidate-unknown on special | f8949 p. 1; i1040sd p. 11 | G/J refused by sales.digital; F1 witnesses. |
| both | render | (e), (g) | scope | MISMATCH | f8949 p. 1; i8949 pp. 7-11 | Boxes G-L and codes other than B/W refused at sales.one (checked to Form 1040). |

Findings (`.transcription/proposed/fixr2/sales.findings.md`): F1 (SCREEN-UNANSWERED-PASSES, medium, predates the round):
when `sales.special` or `sales.aggregate_eligible` is unanswered (withheld or null), `sd.screen` evaluates false through the
engine's Count lower-bound shortcut, and the return completes as if the answer were no. O1 (observation): a wash-sale loss
entered on a gain sale is accepted. The brief's check: the BUG-0231 gloss matches i1040sd p. 11 ("metals"; a trust
"attributable to unrealized appreciation of collectibles"). It is not narrower than the source, and an over-reading can
only refuse.

## Backlog round (superseded subject)

Fresh reviews of 2026-11-03 of the subject after the income package: PENDING-5 adds `sales.wash_over` and the entry-error
gate `sales.wash_bad`, refusing at `sales.w` when a code W loss is larger than the loss after the code B correction (owner's
decision 2026-11-01); PENDING-6 rewords `sales.special` (an interest in a partnership, S corporation or trust, including S
corporation stock, that holds collectibles or section 1250 property). Triage: `../triage/sales[.deepseek].json`, written
by triage.py this round (executable-triage-v2: 1,495 fixtures, 500 generated returns seed 20261026, 510 partial records
from 40 bases; 1,837 comparisons); every witness re-read from an uncapped scratch re-run, same counts. Class M log
(`../../classm/sales.md`, classm.sales.1, 9 lines): all agree, including a code W loss of $45 within a $24,250 loss.
Full ruling text: `.transcription/proposed/bklg/{transcription,render}.sales[.deepseek].json`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | (e) | model error and scope | 1,423 agree; 44 completed candidate-refuses, all h_basis_bad (correct basis on a box A/D entry without code B: never asked; checked on classm.f1040.2 with it withheld) | i8949 p. 8, code B | A consistency check on an unasked answer; G/J refused by `sales.digital`. |
| claude | transcription | (g) | representation | 1,831 agree; 6 project-unknown on partials withholding box, proceeds or correct basis; none completed | i8949 p. 10, code W | The reply's h_wash_bad is the project's new gate within the interview. |
| deepseek | transcription | (e) | scope | 7 values, all box G/J on refused returns; 2 unknowns on a refused partial | f8949 p. 1, box G | G/J refused by `sales.digital`. |
| deepseek | transcription | (g) | scope | 3 project-refuses on `sales.wash_bad` (sales.refuse.wash_over_loss, generated 256, 310), refused by the reply at (h) | i8949 p. 10, code W | Same limit, one line later. |
| claude | render | (e), (g) | scope | MISMATCH; fixtures sales.refuse.digital.G and sales.refuse.code pass | f8949 p. 1; i8949 pp. 7-11 | Boxes G-L and codes other than B/W refused at `sales.one`. |

Package check: `sales.wash_over` equals column (h), so `sales.wash_bad` refuses exactly when (h) would exceed zero; a loss
equal to the wash amount is accepted (sales.adjust.A.W.equal_loss, (h) $0.00) and the code B correction counts
(sales.adjust.D.BW.wash_within_corrected_loss, (h) −$500.00), both evaluated. It refuses no allowable entry. The
`sales.special` wording matches i1040sd pp. 11-12 and can only refuse. The fix-round-2 finding F1 is fixed (BUG-0257): no
candidate-unknown is on a completed return now (29 before). O1 (a wash loss on a gain sale) is closed by `sales.wash_bad`.
Findings: none.

## Refresh round

Fresh reviews of 2026-11-03 under prompt policy source-only-computation-v3 (claude-opus-5-5 and deepseek-flash), after the refresh-round fixes (BUG-0395: holding periods, correct proceeds, the Form 8971 limit on sales.correct_basis, sales.special "directly or through another entity"). Triage: `../triage/sales[.deepseek].json`, written by triage.py this round (executable-triage-v2: 1,565 fixtures, 500 generated returns seed 20261026, partial records from 40 bases). Triage applies only the project's shown_when, so a reply's own shown_when was compared by reading. Full ruling text: `.transcription/proposed/rf/{transcription,render}.sales[.deepseek].json`.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| both | transcription | (e) | scope | 7 values, all box G/J on refused returns | f8949 box G; i8949 p. 8 | sales.digital refuses G-L (sales.refuse.digital.G checked). |
| claude | transcription | (g) | representation and scope | no value differs; refused/incomplete only | i8949 pp. 8, 10 | Same net adjustment. |
| deepseek | transcription | (g) | scope | sales.wash_bad, refused/incomplete only | i8949 p. 10 | As bklg. |
| both | render | (e), (g) | scope | sales.digital, sales.bad_code checked | i8949 pp. 6-11 | Digital boxes and other codes refused. |

Fix check: the new sales.correct_basis wording matches i8949 p. 6 ("first use an amount that is equal to or less than the final estate tax value"). Findings: none.

## Landing round (2026-11-14)

The interview redraft's line-scoped Claude review (pass 446b4cbc7cad) of `sales.route_if_chosen`, ruled by the
land3-adj5 lane against `reviews/raw/transcription/triage/2025/sales.json` (executable-triage-v2; 1,933 comparisons; not
rebuilt). Rulings in `/tmp/land3-adj5/sales.json`, applied with rule.py.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | sales.route_if_chosen | representation | 1,898/1,933 agree; no value; candidate-unknown (`sales.route` unasked with `sd.route_each` No), candidate-refuses 6 completed (its own Exception 1 refusal, which the project makes at `sales.one`) | i1040sd p. 10, lines 1a and 8a, "You can report on line 1a ... If you choose to report these transactions on lines 1a and 8a, don't report them on Form 8949" | Aggregation is optional; with the parent question No every sale is listed (`sales.detail`). The reply ignores the parent question; its claim that choose cannot yield an enum is mistaken. |

Counts: 1 representation. Findings: none.

## Goal-1 round (2026-11-15)

Lane b1-adj-a (claude-opus-5-5, judgment, tax year 2025, jurisdiction us), in the B1 integration worktree. Open lines of the Claude transcription log (pass b91cbaa4b1d2; triage `reviews/raw/transcription/triage/2025/sales.json`) and render log (pass 66a0168a22ff). Full ruling text is in the logs and sidecars; rulings files `/tmp/b1-adj-a/<form>.json` (transcription) and `/tmp/b1-adj-a/render/<form>.json` (render), applied with rule.py. The deepseek family is dormant and not ruled.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | (g) | model error | 1,616/1,951 agree; no value; 316 candidate-unknown (sales.route), 6 candidate-refuses (3 completed: sales.adjust.A.W, D.W, A.W.equal_loss) | i8949 p. 8 code B; p. 10 code W | The reply's sales.h_wash_excess figures the loss from sales.correct_basis ($0 under code W alone) and refuses returns the project computes; boxes G/J and other codes are refused (scope). |
| claude | render | (g) | scope | MISMATCH; boxes G/J and other codes give $0 | i8949 p. 8, code B | sales.digital and sales.bad_code refuse those rows at sales.one. |

Counts: claude transcription: model error 1; claude render: scope 1. Findings: none. No line left open.

## Goal-1 coverage-expansion round (2026-11-15)

Lane xadj-f (claude-opus-5-5, judgment, tax year 2025, jurisdiction us), in the coverage-expansion merge worktree (xint). Claude transcription log, line-scoped pass 60bd5eac256b (sales.digital, sales.one, (e), (g), (h); triage `reviews/raw/transcription/triage/2025/sales.json`, 2,223 comparisons); render log, line-scoped ((e), (g), (h)). Rulings files `/tmp/xadj/f/sales.transcription.json`, `/tmp/xadj/f/sales.render.json`. What changed (x1-digital): the sales.digital refusal left sales.one; boxes G and J joined A and D wherever basis was reported (sales.covered, (e), (g)); box text and cites for Form 1099-DA.

| family | kind | line | class | evidence | deciding source | reason |
| --- | --- | --- | --- | --- | --- | --- |
| claude | transcription | (e) | representation | 1,864/2,223; no value difference; 77 candidate-hides-shown (aggregate entries); 278 candidate-unknown (sales.route unasked); 4 project-unknown | i1040sd p. 10, Lines 1a and 8a; i8949 p. 3, Box A or Box G | Same value; the reply hides the column on the aggregate route, which Schedule D 1a/8a total (sd 1a(e) sums sales.e). |
| claude | transcription | (g) | model error | 2,065/2,223; no value difference; 8 candidate-refuses (6 completed, all its own h_wash_excess); 139 candidate-unknown; 11 project-unknown | i8949 p. 10, code W | As in the goal-1 ruling: an invented wash-sale refusal on entries the project computes. |
| claude | transcription | (h) | model error | 1,824/2,223; no value difference; 9 candidate-refuses (h_wash_excess through (g)); 82 candidate-hides-shown; 300 candidate-unknown; 8 project-unknown | i8949 p. 10; i1040sd p. 10 | Differs only through its (g) and its hiding on the aggregate route. |
| claude | render | (g) | scope | MISMATCH: other codes (E, D, O, N, L) add nothing to (g) | i8949 pp. 7-11; sales.bad_code | Code 'other' is refused at sales.one, so (g) never stands for an entry that needs another code. |

Counts: claude transcription: representation 1, model error 2; claude render: scope 1 ((e) and (h) render match). Findings: none. No line left open.

## Goal-1 coverage-expansion round (2026-11-15), class M

Lane xadj-f. Claude class M log (whole): agree 18, disagree 0, skipped 0. Nothing to rule.
