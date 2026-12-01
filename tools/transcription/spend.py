#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The owner's cost gate for paid review runs, shared by every tool that plans paid calls (rerun_all.py,
completeness_review.py, screen_review.py).

A planned job is a dict with `run` (bool), `usd` (the estimate, or None when the ledger cannot price it), and
`kind` and `form` (named in refusals). A run whose estimate exceeds COST_GATE_USD, or that includes calls the
ledger cannot price, is refused unless --approve-cost DOLLARS is at least the estimate.

The estimate prices each call as a fixed cost plus a cost per prompt character, fitted to the recent calls of the
same tool and model family in the cost ledger (.transcription/costs.jsonl). A call's characters are its prompt and
system prompt, with prompt-cache reads and writes weighed as they are billed (billed_chars for a ledger row,
request_chars for a planned request, which classm.py prints in its dry run); a job of several calls (class M: one per
case) is the sum of its calls. The fit is then checked against the latest run in the ledger (that tool and family's
most recent calls with no gap over RUN_GAP_S): where that run cost more than a fit over the calls before it predicted,
the price is raised by that factor (the drift), so a price that moved (a peak rate, longer replies) is quoted at the
level last paid. A run that cost less never lowers the price.
"""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import families  # noqa: E402

COST_GATE_USD = 3.00     # an estimated run above this needs --approve-cost
PRICE_SAMPLE = 30        # recent ledger calls per (tool, family) the price is fitted to
REASON_ENV = "REVIEW_RERUN_REASON"   # transcribe.record_cost writes it into the ledger row
CALL_REASON_ENV = "REVIEW_CALL_REASON"  # transcribe.CALL_REASON_ENV: why a tool's calls are made (the ledger `reason`)
RUN_GAP_S = 1800         # calls of a tool and family further apart than this belong to different runs
DRIFT_MIN_PRIOR = 10     # calls before a run needed to fit what the run should have cost
DRIFT_MIN_USD = 0.05     # a run that cost less than this is too small to measure a drift on
# Prompt-cache tokens as multiples of an uncached input token, as claude -p's reported costs bill them.
CACHE_READ = 0.05
CACHE_WRITE_1H = 2.0
CACHE_WRITE_5M = 1.25


def request_chars(prompt_chars, system_chars=0, cache=None):
    """The characters a request is priced as: its prompt and system prompt, weighed as they are billed. `cache` is
    None (caching off), "write" (the call writes the whole request to the one-hour cache) or "read" (the system
    prompt is read from the cache and the prompt written to it)."""
    if cache is None:
        return prompt_chars + system_chars
    if cache == "write":
        return round(CACHE_WRITE_1H * (prompt_chars + system_chars))
    if cache == "read":
        return round(CACHE_READ * system_chars + CACHE_WRITE_1H * prompt_chars)
    raise ValueError(f"unknown cache use {cache!r}")


def billed_chars(row):
    """A ledger row's prompt and system characters, weighed by the prompt-cache tokens its usage reports (the claude
    transport's per-model usage); a row with no cache tokens is its plain characters."""
    chars = row["prompt_chars"] + (row.get("system_chars") or 0)
    usage = row.get("usage") or {}
    per_model = [u for u in usage.values() if isinstance(u, dict)] if isinstance(usage, dict) else []
    plain = read = w1h = w5m = written = 0
    for u in per_model:
        plain += u.get("inputTokens") or 0
        read += u.get("cacheReadInputTokens") or 0
        w1h += u.get("cacheCreationEphemeral1hInputTokens") or 0
        w5m += u.get("cacheCreationEphemeral5mInputTokens") or 0
        written += u.get("cacheCreationInputTokens") or 0
    if not (read or written):
        return chars
    w1h += max(0, written - w1h - w5m)  # creation not split by lifetime is priced as the dearer one
    total = plain + read + w1h + w5m
    return chars * (plain + CACHE_READ * read + CACHE_WRITE_1H * w1h + CACHE_WRITE_5M * w5m) / total


def fit(rows):
    """(fixed USD per call, USD per prompt character): least squares over the rows' billed_chars. A call costs more than its prompt
    (the reply), so a rate per character alone underprices small prompts; a fit that would be negative falls back to
    the mean rate per character with no fixed part."""
    x = [billed_chars(r) for r in rows]
    y = [r["estimated_cost_usd"] for r in rows]
    rate = sum(y) / sum(x)
    mx, my = sum(x) / len(x), sum(y) / len(y)
    vx = sum((a - mx) ** 2 for a in x)
    if not vx:
        return 0.0, rate
    per = sum((a - mx) * (b - my) for a, b in zip(x, y)) / vx
    fixed = my - per * mx
    return (0.0, rate) if fixed < 0 or per < 0 else (fixed, per)


def _when(row):
    try:
        return datetime.fromisoformat(row.get("timestamp", "")).timestamp()
    except ValueError:
        return None


def drift(rows):
    """The latest measurable run's actual cost over what a fit to the PRICE_SAMPLE calls before it predicted, or None.
    `rows` are one tool and family's priced calls in time order. A run is a stretch of calls no more than RUN_GAP_S
    apart; it is measurable when it cost at least DRIFT_MIN_USD and at least DRIFT_MIN_PRIOR calls precede it. The
    latest run that is not measurable is passed over for the one before it."""
    end = len(rows)
    while end > 0:
        start = end - 1
        while start > 0:
            a, b = _when(rows[start - 1]), _when(rows[start])
            if a is None or b is None or b - a > RUN_GAP_S:
                break
            start -= 1
        run, prior = rows[start:end], rows[:start]
        actual = sum(r["estimated_cost_usd"] for r in run)
        if len(prior) >= DRIFT_MIN_PRIOR and actual >= DRIFT_MIN_USD:
            fixed, per = fit(prior[-PRICE_SAMPLE:])
            predicted = sum(fixed + per * billed_chars(r) for r in run)
            return actual / predicted if predicted > 0 else None
        end = start
    return None


def quote(ledger=None):
    """{(tool, family): {"fixed", "per", "drift"}}: the fit over the most recent PRICE_SAMPLE priced, successful calls
    of each tool and family in the cost ledger (a reused reply, which made no call, is not one), and the drift of its latest run (None when none is measurable)."""
    import costs
    import transcribe
    rows, _ = costs.read(ledger or transcribe.ledger_path())
    groups = {}
    for r in rows:
        if (r.get("outcome") == "ok" and r.get("estimated_cost_usd") is not None and (r.get("prompt_chars") or 0) > 0
                and r.get("reason") != "reused"):
            groups.setdefault((r.get("tool"), families.family_of(r.get("model_requested") or "-")), []).append(r)
    out = {}
    for key, rs in groups.items():
        rs = sorted(rs, key=lambda r: r.get("timestamp", ""))
        fixed, per = fit(rs[-PRICE_SAMPLE:])
        out[key] = {"fixed": fixed, "per": per, "drift": drift(rs)}
    return out


def prices(ledger=None, quoted=None):
    """{(tool, family): (fixed USD per call, USD per prompt character)}: quote()'s fit, raised by its drift where the
    latest run cost more than the fit predicted."""
    quoted = quote(ledger) if quoted is None else quoted
    out = {}
    for key, q in quoted.items():
        up = max(1.0, q["drift"] or 1.0)
        out[key] = (q["fixed"] * up, q["per"] * up)
    return out


def estimate(chars, tool, model, price):
    """USD for a request of `chars` prompt characters, or for a list of calls of those sizes (each call priced with
    its fixed part), or None when the ledger has no price for the tool and family. A request that is not built (no
    characters, no calls) costs nothing."""
    calls = [c for c in (chars if isinstance(chars, (list, tuple)) else [chars]) if c]
    if not calls:
        return 0.0
    p = price.get((tool, families.family_of(model)))
    return None if p is None else sum(p[0] + p[1] * c for c in calls)


def gate(planned, approve):
    """None when the run may proceed, else the refusal: an estimate above COST_GATE_USD, or calls the
    ledger cannot price, need --approve-cost of at least the estimate."""
    total = sum(j["usd"] or 0 for j in planned if j["run"])
    unpriced = [j for j in planned if j["run"] and j["usd"] is None]
    if unpriced and approve is None:
        return (f"{len(unpriced)} job(s) have no ledger price for their tool and family "
                f"({', '.join(j['kind'] + ' ' + j['form'] for j in unpriced)}); pass --approve-cost DOLLARS to run them")
    if total > COST_GATE_USD and (approve is None or approve < total):
        return (f"estimated ${total:.2f} exceeds the ${COST_GATE_USD:.2f} gate; pass --approve-cost {total:.2f} "
                "(or more) to run it")
    return None
