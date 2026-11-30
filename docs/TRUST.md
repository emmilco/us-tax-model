# Why you can check it: the checks in detail

The [README](../README.md) explains the project and walks its layers from the interview down to the
archived IRS page. This document is the reference behind that walk: each check in the repository,
what it guarantees, what it does not, and where to look. Its figures are written between markers from the committed
reports by `tools/doc_figures.py`, which check-all runs, so a figure that no longer matches its report fails the
suite.

The encoding was written largely by language-model agents, so it cannot be trusted because of who
wrote it. It is built so that what matters can be checked from the repository alone by someone who
trusts none of the authors.

## 1. Forms as data, with a citation on every line

Each form or worksheet is a YAML file under `forms/<year>/`. A line is a record: id, printed line
number, IRS label, type, one expression, and a citation naming the document and the locator on the
page; the build adds the tax year, revision and content hash of the archived source under
`sources/<year>/` from its manifest (`spec/spec.md` section 5, `engine/src/build.ts`). **Guarantees:**
the build fails if any line, parameter, gate or question lacks a complete citation or cites a document
absent from the manifest, and `tools/citations.py` verifies every quote and locator
against the archived text; `reports/2025/citations.md` reports <!-- figures:trust-citations -->7,902 anchors and 8,757 quotes<!-- /figures:trust-citations --> with 0
findings without a recorded ruling, and no computed-line locator too coarse to verify (the check runs
with `--strict`). **Does not guarantee:** that the expression says what the cited page says. A
citation proves a line points at a page, not that it was read correctly.

## 2. A closed atom vocabulary

Every computed line is one application of one atom from the list in `spec/spec.md` section 4.2 (`sum`,
`subtract_floor0`, `smaller_of`, `multiply_rate`, `round`, `table_lookup`, `choose` and the rest);
there are no user-defined functions, loops, variables, strings or recursion. **Guarantees:** the whole
meaning of the data is the meaning of about twenty operations, each small enough to read; the one
escape, `opaque`, a host-language function, is counted and published, and `reports/2025/coverage.md`
reports <!-- figures:trust-opaque -->0 of 6,205 lines<!-- /figures:trust-opaque -->, federal and New York, use it. **Does not guarantee:** that the right atom was chosen for a line.

## 3. The build-time checker

`engine/src/check.ts` fails the build unless every `copy`, operand and `param` reference resolves
within the stated revision; the line graph is acyclic; every expression type-checks (cents, rates,
counts and booleans do not mix); every `choose` has disjoint guards, exhaustive over the range they
declare, decided by enumeration and interval analysis; and the provenance rules of section 1 hold
(`spec/design.md` section 2.3). **Guarantees:** no dangling reference, cycle, unit confusion, or overlap
between guarded alternatives anywhere in the data, and no gap within the range a set of interval guards
declares. **Does not guarantee:** agreement with the IRS text (a wrong operand that type-checks
passes), or that a set of interval guards covers every value its operand can take: the lowest declared
bound is not compared with the operand's domain (the Tax Computation Worksheet rows, for example, start
at the table boundary), and below it the evaluator returns "no guard matched" as an unknown.

## 4. The renderer

Each atom has one English template in IRS worksheet phrasing, and the renderer writes every line's
English beside the IRS label and the citation into `rendered/<year>/`, which is committed.
**Guarantees:** a non-programmer can read any line against the printed form, and a change to the data
appears in review as a readable English diff. **Does not guarantee:** that anyone has done that
reading.

## 5. Integer arithmetic

Money is integer cents, rates are integer pairs, and the evaluator (`engine/`; values held to safe
integers, products in `BigInt`) has no floating point. Rounding happens only where a cited instruction
says to round, by the rule it states, or, where the text is silent, by a reading recorded in the
ambiguity register (`spec/spec.md` section 3, item 10). **Guarantees:** every value is exact and every
rounding is cited or registered.
**Does not guarantee:** that the IRS meant its arithmetic to be exact; where the text leaves rounding
open, the reading chosen is in `ambiguities/<year>.yaml`.

## 6. Lean

`lean/TaxFormalization/` defines the arithmetic atoms over the integers (`Atoms.lean`, including the banded table lookup `tableBand`;
tests and `choose` are defined in the evaluator, `Eval.lean`), proves properties from `spec/spec.md`
section 6.3 (`Lemmas.lean`: non-negativity, rounding idempotence and bounds, proration bounds,
the direction of each atom in each ordered argument, with proved counterexamples where it is neither,
and correctness of the keyed, rate and banded table lookups), and has a reference evaluator over the same canonical JSON as the TypeScript one. That
evaluator computes each arithmetic atom with the `Atoms.lean` function the lemmas are about (the list is in spec
section 6.3), so the lemmas are about the functions that run; nothing is proved about the dispatch that reads
their operands. It reads the JSON untyped and defaults
a missing field; the build's schema validation rejects data with a missing required field first. It is total by construction: each call spends from a step budget, so it always returns, and an
exhausted budget is an error value, never a number. `EvalProps.lean` states termination and
determinism, but as its own docstring says, their force comes from the definition being accepted as
total, not from the proofs, and they say nothing about acyclicity (a cycle gives an error value at evaluation time). Both evaluators run over every fixture and over <!-- figures:trust-agreement-corpus -->400<!-- /figures:trust-agreement-corpus --> generated whole returns (the
generator and corpus of the properties check, `engine/src/generate.ts`);
`reports/2025/evaluator_agreement.md` reports <!-- figures:trust-agreement -->3,224 cases, 13,724,592 line values compared, 0 cases with differences<!-- /figures:trust-agreement -->, and counts the values by kind (an unknown is compared on the missing input it names, the lower bound of a partial count and whether it awaits a refusal gate's answer, the parts the interview reads; not on its reason). That is the federal run: its cases give no New York answers, so the New York documents' lines it compares are mostly unknown; `reports/ny/2025/evaluator_agreement.md` is the run on New York fixtures and on the same generated returns with New York answers, and each report counts the New York lines apart. **Guarantees:** the proved atom properties hold, and two independently written evaluators
of the same data compute the same values. **Does not guarantee:** that the TypeScript evaluator is
formally verified (it is not), or anything about whether
the data matches the IRS text. Both evaluators read the same files, so agreement shows the evaluators
agree, not that the data is right. `BUG_INVENTORY.md` entry BUG-0001 is the canonical case: Form 1040
line 9 summed line 3a as well as 3b; every fixture and both evaluators agreed with the wrong sum; an
outside engine caught it.

## 7. Independent constructions

No comprehensive human line-by-line reading is claimed, so the project relies on constructions that
are made independently of the encoding from the archived pages (`spec/spec.md` section 6.5): a second
transcription of each worksheet by an isolated model given only the pages, the schema and the form's
published input interface (`tools/transcription/input_contracts/`), compared atom by atom with the
project's; a render comparison, in which an isolated model that has not seen the YAML
reads each line's English against the page; class M hand-work, in which an isolated model works
branch-covering inputs on the printed worksheet; and blind predictions of whole-return values made
before the encoding was run. Every model runs with no repository access and no network
(`tools/transcription/README.md`). Review families are tiered in `tools/transcription/families.json`: a current log
from any **qualified** family satisfies a form, and an **advisory** family's review is usable only beside one of
those. Claude is qualified and callable and makes the review calls; DeepSeek is qualified and not callable, so its
current logs stand as the evidence for the forms they cover; GPT is advisory and not callable. `callable` governs
calls, not standing: a family that is not called keeps its logs. Earlier logs stay in `reviews/2025/` as history,
integrity-checked, and their class M fixtures still run as evidence cases. `reports/2025/second_family.md`, which
compares Claude's logs with the second family's, is written by `compare_families.py` only while a second family is
callable; <!-- figures:trust-second-family -->the copy committed records 133 form-and-kind pairs, 16 eligible and 117 pending, ruled second-family model error 7.4% in aggregate, written on 2026-11-17<!-- /figures:trust-second-family -->. Every disagreement must be ruled against the source with the page and quote
recorded, and the logs are committed under `reviews/2025/`. The raw model requests and replies the logs are written from
are tracked under `reviews/raw/`, and a light-tier check (`raw_evidence`) fails when a log cites one the tree does not hold.
**Guarantees:** for each review, an independent reading of the same page produced the same structure,
or the difference is on record with its ruling. **Does not guarantee:** independence of the readers;
two models reading the same English can share a misreading.

## 8. Engines

`tools/engines/` generates whole returns and runs them through four engines, <!-- figures:trust-engine-versions -->PolicyEngine-US 2.49.4, Tax-Calculator 6.8.5, OpenTaxSolver 23.06 and UsTaxes 0.1.23<!-- /figures:trust-engine-versions -->,
comparing line for line where the engine computes a line; `reports/2025/engine_differential.md` covers
<!-- figures:trust-engine-returns -->1,700 returns<!-- /figures:trust-engine-returns -->. Every difference must be
explained to a cited cause or the run fails. No unexplained margin is accepted: the report's bounded
categories (`float`, within two units in the last place; `table-adjusted`, the engine computing from the
rate schedule where the form prescribes the Tax Table; `unrounded`) are each tied to a stated engine
cause, and the current report lists no unexplained difference. **Guarantees:** the lines the engines
reach agree with code written by other people from the rules. **Does not guarantee:** anything about
lines the engines do not compute, or about inputs the project's adapters figure for an engine rather
than the engine's own arithmetic (listed in the header of `reports/2025/evidence.md`); PolicyEngine-US
and Tax-Calculator reach mainly summary lines and a few form lines, while OpenTaxSolver and UsTaxes also
reach some worksheet lines.

## 9. The evidence report and the scoreboard

`reports/2025/evidence.md` lists every line with the classes of evidence that assert it (A, an
official IRS example; B, human hand-work; C, a named outside calculator; M, isolated model hand-work;
H, human source reading; E, an engine; R, the project's own regression; `spec/spec.md` section 6.1).
Its first line is the scoreboard, the share of computed lines with at least one assertion from outside
the Claude model family: <!-- figures:trust-scoreboard -->**693 of 4,114 (16.8%)**, with H 0, B 0, second-family M 584 and E 223<!-- /figures:trust-scoreboard --> (the sub-counts overlap, and include lines credited through exact copies of an asserted line). H credits a source reading only with a current receipt and the exact log
committed by its named reader; it supplies no worked values and never fills B. Human packets are
optional under the [2026-10-24 policy amendment](2026-10-24_validation_policy.md), and the reading
packets are retired: no tool issues receipts, so H stays 0 and the recorded readings are listed as
pending with their verdicts. **Guarantees:** the
evidence behind any line can be looked up, and the one number the project is moving is printed first.
**Does not guarantee:** that a line with only A, Claude-family M or R assertions has been checked by
anyone but one model family.

## 10. Mutation testing, properties, interview checks

The mutation tool applies single-atom mutations to the data (swap `smaller_of` for `larger_of`, drop a
floor, change an operand) and asks whether the checker or a fixture notices; <!-- figures:trust-mutation -->`reports/2025/mutation.md` reports 10,536 mutants, 468 surviving (460 with a written argument of equivalence, 8 explained by an open defect), so 95.6% raw and 99.8% with the mutants provably equivalent on every input excluded; `reports/ny/2025/mutation.md` reports 970 mutants, 54 surviving (54 with a written argument of equivalence), so 94.4% raw and 100.0% with the mutants provably equivalent on every input excluded<!-- /figures:trust-mutation -->. A
survivor explained by an open defect stays until that defect is fixed. Property tests check the data-level properties
of spec 6.3 over generated returns; `reports/2025/properties.md` reports <!-- figures:trust-properties -->9 properties, all holding<!-- /figures:trust-properties -->. The interview checks
(`engine/src/interview-check.ts`, `spec/spec.md` section 6.4) enumerate every finite answer for the
default profile (the Social Security credit slice, over the fixture cases marked `walk: social-security`) and walk
the cases each other profile marks, among them the <!-- figures:trust-walk-returns -->11<!-- /figures:trust-walk-returns --> whole returns of `fixtures/2025/returns.json` for the full
profile: every walk ends in a complete form set or a cited refusal, and reversing the answer order does not change
the return. The full-profile walk is representative, not exhaustive; fixture cases with no `walk` are not walked
through the interview. `interview-rules` replays the walked paths and generated returns reversed, shuffled and in a
seeded random order, and fails on a return complete while a reachable input is unanswered. Two
more walks run in check-all: `interview-coverage` walks each coverage row of `interview/2025/coverage/` (a
situation stated as the answers a filer gives, with the end the interview must come to) and fails when the
walk ends elsewhere, and `tick-groups` checks that each tick-box group is shown whole and that its answers,
given on one screen or one at a time, end the return the same way. Both test where answers lead, not whether
a filer in the situation would give them (`interview/README.md`, "Coverage rows" and "Tick-box groups"). **Guarantees:** the fixtures are sensitive to the data they
claim to test, the stated invariants hold, and the interview has no dead end on the paths walked.
**Does not guarantee:** anything a mutation cannot express or a fixture already encodes wrongly
(BUG-0001 again), or that a question's wording asks what the source asks.

## 11. The bug inventory and the commit guard

`BUG_INVENTORY.md` records every defect caught by any check or reading, before or with its fix: how it
was caught, the symptom, the root cause, why the existing checks missed it, the fix and its commit. It
is append-only; `check-all` fails if the committed prefix changes or the ids are not sequential.
check-all runs in three tiers: full (every step; a release runs it), light (the steps of seconds to minutes:
compile and build, the fixtures, the bookkeeping and generated-report checks, the static guards, and the interview
checks scoped to the forms a change touches) and docs (the build and the checks that read the bookkeeping files of
`tools/docs_paths.txt`); `tools/check_all_steps.sh` lists each tier's steps. `tools/hooks/pre-commit` refuses a
commit on `main`, and any other commit whose tree is not a tree a green run of the tier the commit needs tested (in
the working tree, or on a snapshot in a separate worktree): docs when it changes bookkeeping files only, light
otherwise (`tools/tier_paths.py`). `main` moves only when `tools/release.sh` fast-forwards it to a commit of `next`
whose exact tree passed a release-mode full run, and tags it `r<year>.<month>.<day>.<n>`. `tools/hooks/pre-push`
applies the commit rule to every pushed commit (git runs no pre-commit hook on a merge), refuses `main` at any commit
no release-mode full run tested, and refuses a release tag whose tree is not full-green; a run is green only if
nothing outside its own outputs changed while it ran (`tools/README.md`, "Commit guard").
**Guarantees:** a change to the committed defect record fails the suite, and in a clone with the hooks
enabled (`git config core.hooksPath tools/hooks`): every commit on `main` and every release tag is on a tree the
whole suite passed; every commit pushed between releases passed the light tier on its exact tree, or changed only
bookkeeping files that no light-tier check outside the docs tier reads, and passed the docs tier. **Does not
guarantee:** mutation adequacy, agreement with the independent evaluators or the properties on a commit after the
latest release (its `mutation.md`, `evaluator_agreement.md`, `engine_differential.{md,json}`, `properties.md` and the
E column of `evidence.md` can predate its tree; `evidence.md` then names the release they come from),
that the suite catches what it does not test for (the "why it survived" field exists to turn each such
miss into a new check), or anything in a clone without the hook, or a commit made with `--no-verify`.

## 12. Source-coverage checks and standing reviews

A root-cause analysis of the recorded bugs (`docs/2026-10-29_bug_root_cause_analysis.md`, tested in
`docs/2026-10-30_mitigation_strategy_pressure_test.md`) found that wrong amounts came mostly from the
gap between the source text and the encoding, which the evaluator, mutation and engine checks cannot
see. Six checks in `check-all` look at that gap directly: every printed line cites the instruction page
with its "Line N" section; printed arithmetic ("Add lines 1 through 3") matches the line's operands;
rate products of amounts that can go negative are floored or ruled; an input read under another page's
rule carries a verdict that the definitions agree; limit sentences ("can't be more than", "per calendar
year") are tied to the line that enforces them; and quotes outside computed lines are verified. Two
model reviews are held to the same standard, though `check-all` runs no model: it checks offline that
each review is current and every finding ruled (`tools/transcription/check_screens.py`,
`check_completeness.py`). Every scope screen has been reviewed against the lines it gates, with all
findings ruled. The completeness review, which reads a form's instruction sections for operative rules
nothing encodes, asks or refuses, has a record for each of <!-- figures:trust-completeness -->83<!-- /figures:trust-completeness --> forms (`reviews/2025/completeness/completeness.json`,
`reports/2025/completeness.md`).
Both are sampled per release: a form whose review subject (its prompt) changed is listed as due between releases,
and the release gate (`tools/release_reviews.sh`) fails while any is due (`tools/README.md`, "Sampled
completeness, screen, false-no and question reviews"). Findings that existed when a check was introduced are recorded in a baseline that
comes due when the line, question or sentence it concerns changes (`TASKS.md` T-094). **Guarantees:**
new gaps of the six checked kinds are caught when they are written, and recorded reviews cannot
silently go stale. **Does not guarantee:** that a question's wording or a rule's reading is right; those are
still judged by review and adjudication.

## What this does not establish

From `spec/spec.md` section 3, item 11: *human source-reading coverage is limited to the per-line
evidence records; independent constructions and their recorded disagreements provide the broader
verification.* The evidence report identifies qualifying outside-family assertions and the source of
each. Unfinished verification is reported as a gap; adopting a requirement does not establish its
completion. Online tax commentary is recorded as non-authoritative corroboration under
`research/secondary/`; it earns no scoreboard credit and stays out of the blind source-only reviews.

The IRS forms and instructions are not the law. They embed judgments about the Internal Revenue Code
that are not announced, and this project encodes the published procedure, judgments included; where the
text is ambiguous or silent, the reading chosen is recorded in `ambiguities/<year>.yaml` and shown to
the user when the entry is linked to a line that affects their return
(<!-- figures:trust-ambiguities -->165 of the 170 entries for 2025 are linked that way; each of the others says why it stands unlinked<!-- /figures:trust-ambiguities -->). No lawyer has reviewed the legal position the project operates
under (`spec/spec.md` section 9).
