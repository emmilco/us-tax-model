#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Agent and coordinator inference cost from Claude Code transcripts, at list price.

    agent_costs.py recount [--since DATE]       the agent ledger recomputed from transcripts still on disk: old and corrected
    agent_costs.py coordinator [--since DATE]   the main sessions' usage (no ledger row exists for it)
    agent_costs.py report [--since DATE] [--out PATH]
                                                agent and coordinator $ by week, agent $ by run type, and waits
    agent_costs.py --self-test

Usage is counted once per API response (tools/claude_hooks/agents.py `read_messages`) and priced from
tools/claude_hooks/agent_prices.json (`usd_est`; the prices are fitted or assumed, see that file's price_source). The
ledger research/costs/agent_runs.jsonl is append-only and is never rewritten: rows written before the response-once
count carry usage summed once per transcript line, which overstates every token field of a multi-block response (the
median row by about 1.7x); `recount` shows each such row beside its corrected value, and a row whose transcript is gone
keeps its ledger figures (listed as uncorrected). Transcripts are read from ~/.claude/projects (override with
--projects); agent transcripts are <session>/subagents/agent-<agent_id>.jsonl, coordinator transcripts <session>.jsonl
in every project directory whose name starts with this repository's (worktrees included).

A wait is a gap of more than 5 minutes between consecutive assistant responses of one transcript: the prompt cache
(5-minute lifetime) has expired, so the next response writes its context again; the report counts the waits and the
cache-write tokens of the responses that follow them. Run type is the row's `class` and model family.
"""
import argparse
import collections
import datetime
import glob
import json
import os
import statistics
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "claude_hooks"))
import agents  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "research", "costs", "agent_runs.jsonl")
PROJECTS = os.path.expanduser("~/.claude/projects")
WAIT_SECONDS = 300
SLUG = "-Users-elliotmilco-Documents-GitHub-tax-formalization"


def when(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None


def week(day):
    """ISO week start (Monday) of a YYYY-MM-DD date."""
    d = datetime.date.fromisoformat(day[:10])
    return (d - datetime.timedelta(days=d.weekday())).isoformat()


def agent_transcripts(projects):
    """{agent_id: path} of the subagent transcripts of this repository's projects."""
    out = {}
    for p in glob.glob(os.path.join(projects, SLUG + "*", "*", "subagents", "agent-*.jsonl")):
        out[os.path.basename(p)[len("agent-"):-len(".jsonl")]] = p
    return out


def session_transcripts(projects):
    return sorted(glob.glob(os.path.join(projects, SLUG + "*", "*.jsonl")))


def waits(messages):
    """(count, cache-write tokens of the responses after the waits) over a transcript's responses."""
    n = tokens = 0
    for a, b in zip(messages, messages[1:]):
        if a["ts"] and b["ts"] and (when(b["ts"]) - when(a["ts"])).total_seconds() > WAIT_SECONDS:
            n += 1
            tokens += b["usage"].get("cache_creation_input_tokens", 0)
    return n, tokens


def priced(messages, default_model=None):
    """Total USD of a transcript's responses, each at its own model's price (unpriced ones add nothing)."""
    return sum(agents.usd_est(m["usage"], m.get("model") or default_model) or 0.0 for m in messages)


def agent_rows(ledger, projects, since=None):
    """One dict per ledger row with an agent: row, old and new USD, old and new tool uses, and whether its transcript
    was found. A row without a transcript has new == old."""
    paths = agent_transcripts(projects)
    out = []
    for line in open(ledger, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        if since and r.get("date", "") < since:
            continue
        old = agents.usd_est(r.get("usage") or {}, r.get("model")) if r.get("usage") else None
        rec = {"row": r, "old": old, "new": old, "old_tools": r.get("tool_uses"), "new_tools": r.get("tool_uses"),
               "found": False, "waits": (0, 0)}
        path = paths.get(r.get("agent_id") or "")
        if path:
            msgs = agents.read_messages(path)
            rec.update(found=True, new=priced(msgs, r.get("model")), new_tools=sum(len(m["tools"]) for m in msgs),
                       waits=waits(msgs), requests=len(msgs))
        out.append(rec)
    return out


def fmt(x):
    return "n/a" if x is None else f"{x:,.2f}"


def recount(ledger, projects, since=None):
    rows = agent_rows(ledger, projects, since)
    priced_rows = [r for r in rows if r["old"] is not None]
    found = [r for r in priced_rows if r["found"] and r["old"] > 0]
    ratios = [r["old"] / r["new"] for r in found if r["new"] > 0]
    lines = ["| date | agent | model | tool uses old | tool uses new | $ old | $ corrected |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for r in found:
        x = r["row"]
        lines.append(f"| {x['date']} | {x.get('package', '')[:40]} | {x.get('model', '')} | {r['old_tools']} | {r['new_tools']} "
                     f"| {fmt(r['old'])} | {fmt(r['new'])} |")
    old, new = sum(r["old"] for r in found), sum(r["new"] for r in found)
    lines += ["", f"Rows with usage: {len(priced_rows)}; transcript found: {len(found)}; no transcript (ledger figures kept, "
                  f"uncorrected): {len(priced_rows) - len(found)}.",
              f"Rows recounted: ledger-count ${old:,.2f}, corrected ${new:,.2f}"
              + (f", median ratio {statistics.median(ratios):.2f}." if ratios else ".")]
    return "\n".join(lines)


def coordinator(projects, since=None):
    """[(session id, first date, requests, usd, waits, wait cache-write tokens)] over the main-session transcripts."""
    out = []
    for p in session_transcripts(projects):
        msgs = agents.read_messages(p)
        if not msgs or (since and (msgs[0]["ts"] or "")[:10] < since):
            continue
        w = waits(msgs)
        out.append((os.path.basename(p)[:-6], (msgs[0]["ts"] or "")[:10], len(msgs), priced(msgs), *w))
    return out


def coordinator_text(projects, since=None):
    rows = coordinator(projects, since)
    lines = ["| session | first date | requests | $ | waits | cache-write tokens after waits |", "| --- | --- | --- | --- | --- | --- |"]
    for s, d, n, usd, wn, wt in sorted(rows, key=lambda r: r[1]):
        lines.append(f"| {s[:8]} | {d} | {n:,} | {usd:,.2f} | {wn} | {wt:,} |")
    lines.append(f"\nTotal ${sum(r[3] for r in rows):,.2f} over {sum(r[2] for r in rows):,} requests in {len(rows)} sessions.")
    return "\n".join(lines)


def report(ledger, projects, since=None):
    rows = agent_rows(ledger, projects, since)
    by_week, by_type = collections.defaultdict(float), collections.defaultdict(lambda: [0, 0.0])
    unc = 0
    wn = wt = 0
    for r in rows:
        if r["new"] is None:
            continue
        x = r["row"]
        by_week[week(x["date"])] += r["new"]
        t = by_type[(x.get("class") or "unrecorded", agents.price_for(x.get("model"))[0] or "other")]
        t[0] += 1
        t[1] += r["new"]
        unc += not r["found"]
        wn += r["waits"][0]
        wt += r["waits"][1]
    coord = collections.defaultdict(float)
    cw = [0, 0]
    for p in session_transcripts(projects):
        msgs = agents.read_messages(p)
        for m in msgs:
            if m["ts"] and (not since or m["ts"][:10] >= since):
                coord[week(m["ts"])] += agents.usd_est(m["usage"], m.get("model")) or 0.0
        n, t = waits(msgs)
        cw[0] += n
        cw[1] += t
    weeks = sorted(set(by_week) | set(coord))
    lines = ["## Agent and coordinator list-price USD by week (week of Monday)", "",
             "| week | agents $ | coordinator $ |", "| --- | --- | --- |"]
    lines += [f"| {w} | {by_week.get(w, 0):,.2f} | {coord.get(w, 0):,.2f} |" for w in weeks]
    lines += [f"| total | {sum(by_week.values()):,.2f} | {sum(coord.values()):,.2f} |", "",
              f"Agent rows with no transcript on disk keep their ledger usage, which overstates by the median 1.7x where the "
              f"row predates the response-once count: {unc} of {len(rows)} rows.", "",
              "## Agent $ by run type", "", "| class | model | runs | $ | $ per run |", "| --- | --- | --- | --- | --- |"]
    for (c, f), (n, usd) in sorted(by_type.items(), key=lambda kv: -kv[1][1]):
        lines.append(f"| {c} | {f} | {n} | {usd:,.2f} | {usd / n:,.2f} |")
    lines += ["", "## Waits (gaps over 5 minutes between consecutive responses)", "", "| who | waits | cache-write tokens after waits |",
              "| --- | --- | --- |", f"| agents (transcripts found) | {wn} | {wt:,} |", f"| coordinator sessions | {cw[0]} | {cw[1]:,} |"]
    return "\n".join(lines)


def self_test():
    bad = []
    with tempfile.TemporaryDirectory() as d:
        sub = os.path.join(d, SLUG + "-x", "sess", "subagents")
        os.makedirs(sub)

        def line(ts, mid, block, model="claude-opus-5-5", cw=100):
            return json.dumps({"type": "assistant", "timestamp": ts, "message": {"id": mid, "model": model, "content": [block],
                               "usage": {"input_tokens": 10, "cache_creation_input_tokens": cw, "output_tokens": 5}}}) + "\n"
        with open(os.path.join(sub, "agent-a1.jsonl"), "w") as f:
            f.write(line("2026-11-23T10:00:00Z", "m1", {"type": "thinking"}))
            f.write(line("2026-11-23T10:00:01Z", "m1", {"type": "tool_use", "id": "t1"}))
            f.write(line("2026-11-23T10:10:00Z", "m2", {"type": "text"}, cw=700))  # a wait of ~10 minutes
        with open(os.path.join(d, SLUG + "-x", "sess.jsonl"), "w") as f:
            f.write(line("2026-11-24T10:00:00Z", "c1", {"type": "text"}))
        ledger = os.path.join(d, "l.jsonl")
        old_usage = {"input_tokens": 30, "cache_creation_input_tokens": 900, "output_tokens": 15}  # three lines counted
        with open(ledger, "w") as f:
            f.write(json.dumps({"date": "2026-11-23", "package": "p", "model": "claude-opus-5-5", "class": "judgment",
                                "agent_id": "a1", "usage": old_usage, "tool_uses": 3}) + "\n")
            f.write(json.dumps({"date": "2026-11-23", "package": "q", "model": "claude-opus-5-5", "class": "judgment",
                                "agent_id": "gone", "usage": old_usage, "tool_uses": 3}) + "\n")
        rows = agent_rows(ledger, d)
        want_new = agents.usd_est({"input_tokens": 20, "cache_creation_input_tokens": 800, "output_tokens": 10}, "opus")
        if not (rows[0]["found"] and abs(rows[0]["new"] - want_new) < 1e-9 and rows[0]["new_tools"] == 1
                and rows[0]["old"] > rows[0]["new"] and rows[0]["waits"] == (1, 700)):
            bad.append(("recount", rows[0]))
        if rows[1]["found"] or rows[1]["new"] != rows[1]["old"]:
            bad.append(("missing transcript keeps ledger", rows[1]))
        text = report(ledger, d)
        if "| 2026-11-23 |" not in text or "| agents (transcripts found) | 1 | 700 |" not in text or "| coordinator sessions | 0 | 0 |" not in text:
            bad.append(("report", text))
        if len(coordinator(d)) != 1 or "1 requests" not in coordinator_text(d):
            bad.append(("coordinator", coordinator_text(d)))
        if "median ratio" not in recount(ledger, d):
            bad.append(("recount text", recount(ledger, d)))
    print("agent_costs self-test: " + ("ok" if not bad else f"FAILED: {bad}"))
    return 1 if bad else 0


def main():
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["recount", "coordinator", "report"])
    ap.add_argument("--since")
    ap.add_argument("--ledger", default=LEDGER)
    ap.add_argument("--projects", default=PROJECTS)
    ap.add_argument("--out")
    a = ap.parse_args()
    text = {"recount": lambda: recount(a.ledger, a.projects, a.since), "coordinator": lambda: coordinator_text(a.projects, a.since),
            "report": lambda: report(a.ledger, a.projects, a.since)}[a.cmd]()
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text + "\n")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
