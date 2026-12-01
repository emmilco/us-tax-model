# e-classm: class M sends a form's IRS text once per run (efficiency item R6)

Model claude-opus-5-5, class judgment, year 2025, jurisdiction us. Worktree `.claude/worktrees/e-classm`, branch
`lane-e-classm` from `next` 43e8adcf.

## Probe: does `claude -p` cache a shared prefix across calls? (2026-11-30)

Two cases of f8863 (`reviews/raw/classm/classm.f8863.{1,3}.prompt.txt`), split at the IRS-text heading; 50,447
characters of IRS text, about 7,500 of case. `claude -p` with `DISABLE_PROMPT_CACHING` unset, claude-opus-5-5.
Ledger rows: kind `transport-check`, subjects `classm-cache-probe:*`.

| layout | call | cache write (1h) | cache read | cost |
| --- | --- | --- | --- | --- |
| IRS text in `--system-prompt`, case as prompt | case 1 | 19,293 | 0 | $0.1776 |
| | case 3 | 3,581 | 15,565 | $0.0590 |
| IRS text first in the prompt, case after | case 1 | 19,293 | 0 | $0.1777 |
| | case 3 | 19,146 | 0 | $0.1828 |

Observed: the system prompt is cached and read by the next call that sends it; a shared start of the prompt is not
(the transport marks the cache at the end of the message). Writes are one-hour, billed at 2x the input price; a
read is billed at 0.05x (solved from the two system-prompt rows with output at $20/M and input at $4/M; one pair of
calls). Without caching the same call is about $0.10. `--system-prompt-file` works (one call, $0.004, not in the
ledger). Probe spend about $0.60.

## Design

IRS text in the system prompt for every case (all families), caching on for Claude runs of three cases or more,
first case alone, and the dry run prints billed-equivalent characters so `rerun_all.py` prices the cache. Not
batched: one call per case keeps each case's work independent and its verdicts recorded as before.
