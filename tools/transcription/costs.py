#!/usr/bin/env python3
"""Summarize the paid-call cost ledger (.transcription/costs.jsonl, written by transcribe.call_model).

Usage: costs.py [--by year,jurisdiction,day,family,kind,form,model,reason,scope] [--since YYYY-MM-DD] [--ledger PATH] [--json]
       costs.py --yield [--ledger PATH] [--out PATH]   (cost against rulings and bugs; see review_yield.py)

Each group shows calls, failures, prompt characters, the reported cost (Claude) and the
estimated cost (prices.json; reported cost where the transport reports one). A call whose
model has no cited price counts in "unpriced" and adds nothing to the estimate.

Every row written since the ledger gained them carries "year" (int) and "jurisdiction" ("us" or
"ny"). A row without them predates the fields; for those the reader INFERS year 2025 (the only
year reviewed then) and the jurisdiction from the subject: New York when any dot- or
colon-separated part of the subject begins "ny_" (ny_it201, classm.ny_it201.3), else federal.
The ledger history is not rewritten; the inference is a reading rule, not a recorded fact.

`reason` groups calls by why they were made (transcribe.CALL_REASONS; the part before any colon): "reused" rows are
stored replies returned without a call and cost nothing. A row without the field is "force-rerun" when it records a
rerun_reason, else "unrecorded". `scope` is "whole" or "lines" ("unrecorded" on older rows).
"""
import argparse, json, os, re, sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import families  # noqa: E402
import transcribe  # noqa: E402

LEGACY_YEAR = 2025


def row_year(r):
    """The row's tax year; LEGACY_YEAR (inferred) for a row written before the field existed."""
    return r["year"] if r.get("year") is not None else LEGACY_YEAR


def row_jurisdiction(r):
    """The row's jurisdiction; inferred from the subject (see the module docstring) for a row written
    before the field existed."""
    if r.get("jurisdiction"):
        return r["jurisdiction"]
    parts = re.split(r"[.:]", r.get("subject") or "")
    return "ny" if any(p.startswith("ny_") for p in parts) else "us"


def row_reason(r):
    """Why the row's call was made, without the case named after a colon; see the module docstring for older rows."""
    if r.get("reason"):
        return r["reason"].split(":", 1)[0].strip()
    return "force-rerun" if r.get("rerun_reason") else "unrecorded"


KEYS = {"year": lambda r: str(row_year(r)),
        "jurisdiction": row_jurisdiction,
        "day": lambda r: r.get("timestamp", "")[:10],
        "family": lambda r: families.family_of(r.get("model_requested") or "-"),
        "kind": lambda r: r.get("kind") or "-",
        "form": lambda r: r.get("subject") or "-",
        "model": lambda r: r.get("model_requested") or "-",
        "reason": row_reason,
        "scope": lambda r: r.get("scope") or "unrecorded"}


def read(path):
    rows, bad = [], 0
    if not os.path.exists(path):
        return rows, bad
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                bad += 1   # a torn last line from an interrupted writer
    return rows, bad


def summarize(rows, by):
    groups = defaultdict(lambda: {"calls": 0, "failed": 0, "prompt_chars": 0, "reported_usd": 0.0,
                                  "estimated_usd": 0.0, "unpriced": 0, "seconds": 0.0})
    for r in rows:
        g = groups[tuple(KEYS[k](r) for k in by)]
        g["calls"] += 1
        g["failed"] += r.get("outcome") != "ok"
        g["prompt_chars"] += r.get("prompt_chars") or 0
        g["reported_usd"] += r.get("cost_usd") or 0
        if r.get("estimated_cost_usd") is None:
            g["unpriced"] += 1
        else:
            g["estimated_usd"] += r["estimated_cost_usd"]
        g["seconds"] += r.get("duration_s") or 0
    return dict(sorted(groups.items()))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--by", default="year,jurisdiction,family,kind", help="comma-separated: " + ", ".join(KEYS))
    ap.add_argument("--since", help="only calls on or after this UTC date")
    ap.add_argument("--ledger", default=transcribe.ledger_path())
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--yield", dest="yield_report", action="store_true", help="print the review-yield report")
    ap.add_argument("--out", help="with --yield: write the report here")
    a = ap.parse_args()
    if a.yield_report:
        import review_yield
        review_yield.main(["--ledger", a.ledger] + (["--out", a.out] if a.out else []))
        return
    by = [k.strip() for k in a.by.split(",") if k.strip()]
    unknown = [k for k in by if k not in KEYS]
    if unknown:
        ap.error("unknown grouping: " + ", ".join(unknown))
    rows, bad = read(a.ledger)
    if a.since:
        rows = [r for r in rows if r.get("timestamp", "")[:10] >= a.since]
    groups = summarize(rows, by)
    if a.json:
        print(json.dumps([{**dict(zip(by, k)), **v} for k, v in groups.items()], indent=1))
        return
    head = (by or ["group"]) + ["calls", "failed", "prompt chars", "reported $", "estimated $", "unpriced", "minutes"]
    print("| " + " | ".join(head) + " |")
    print("|" + " --- |" * len(head))
    total = summarize(rows, []).get(())
    lines = list(groups.items()) if by else []
    if total:
        lines.append((("total",) + ("",) * (len(by) - 1) if by else ("total",), total))
    for key, g in lines:
        print("| " + " | ".join(list(key) + [str(g["calls"]), str(g["failed"]), f"{g['prompt_chars']:,}",
                                          f"{g['reported_usd']:.2f}", f"{g['estimated_usd']:.2f}", str(g["unpriced"]),
                                          f"{g['seconds'] / 60:.1f}"]) + " |")
    if bad:
        print(f"\n{bad} unreadable ledger line(s) skipped", file=sys.stderr)


if __name__ == "__main__":
    main()
