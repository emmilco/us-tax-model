#!/usr/bin/env python3
"""Rerun every model review (transcription agreement, render comparison, class M
hand-work) against the current archived text, a few at a time, and report.

Each tool call uses the selected model's fixed-prompt transport with no tools
(curated input, no action surface). Exit status 3 from a tool means disagreements to
rule on, not a failure of the run. Logs and fixtures are written by the tools
themselves; this driver only schedules and summarises.

    rerun_all.py [--kinds transcription,render,classm] [--forms a,b] [--jobs 4] [--model M]

The forms of a kind are those with a log of any model family; each tool writes the log of
the family `--model` names (families.py), so a second family's run leaves the Claude logs as
they are. In a year whose reviews a year carry carried from an earlier year, the forms logged in
that year, required by check_logs in this one, and left with no log (no line carried) are added,
and run whole.

Only callable families (families.json) run. A `--model` of a family that is not callable is refused unless
`--uncallable-family FAMILY --uncallable-family-reason TEXT` names that family; the reason is passed to
each tool and recorded in each paid call's cost-ledger row.

With a qualified family's model, forms another qualified family's log already answers are skipped: they
need no second review to satisfy check_logs.py, so the run buys only the forms that have none. Name them
with --forms to run them anyway. An advisory family's transcription runs only where its log would earn
second-family credit (owner decision 2026-11-04), unless --forms names the form.

A model family's first usage-limit failure (USAGE_LIMIT) opens its breaker: no further job of that
family calls the model in this run (a --resume reuse of a matching saved response still runs, since it
makes no call). Calls already in flight finish. The jobs not run are listed at the end with the command
that reruns them, and recorded in the summary file with "skipped": "usage limit".

Guards, applied before any paid call:

- Fresh rendered text: a run that includes render jobs is refused, --dry-run included, when the build is stale or
  rendered/ is not what it renders to (tools/build_fresh.py). A render log's state and request are read from
  rendered/, so on a rendering from before an edit the plan would call the log current and price nothing.
- Once per form per round: a job whose log already answers the current subject (subjects.log_state is
  None: nothing it judged has changed) is not run. --force-rerun REASON runs it; the reason is recorded
  in the summary row and, through REVIEW_RERUN_REASON, in each paid call's cost-ledger row.
- Line-scoped by default: transcription and render run with --lines auto. A job runs whole when the
  tool reports that line scoping is impossible (no log or no line subjects to merge into, a change
  outside every compared line, a form with partial-input cases), when --whole is given, or for a
  forced rerun of a current log (no stale line to scope to); --lines names the lines explicitly.
- Cost estimate: each job is first run with the tool's --dry-run, which builds the request it would
  send (and refuses line scoping where the tool would); each call the dry run prints a prompt for (class M:
  one per case) is priced from the recent calls of the same tool and model family in the cost ledger
  (.transcription/costs.jsonl): a fixed cost per call plus a cost per prompt character, raised by the drift of
  the latest run where that run cost more than the fit predicted (spend.py).
  The estimate is printed per job (with its calls) and in total, with each drift applied. A job whose saved
  response --resume would reuse is still counted.
- Owner gate: a run whose estimate exceeds COST_GATE_USD, or that includes calls the ledger cannot
  price, is refused unless --approve-cost DOLLARS is at least the estimate.

--dry-run plans and prints the estimate and calls no model.
"""
import argparse, json, os, re, shlex, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
from taxyear import Y, YEAR_ARGS  # noqa: E402
import jurisdiction  # noqa: E402  (--jurisdiction ny: the New York documents; passed on to each tool)
import families  # noqa: E402
TOOLS = {"transcription": ("transcribe.py", "--form"), "render": ("render_compare.py", "--form"), "classm": ("classm.py", "--doc")}
# A transport's report that the account's usage allowance or balance is spent (codex: "You've hit your usage
# limit"; claude -p: "Claude AI usage limit reached", "5-hour limit reached", "You've hit your limit";
# DeepSeek: HTTP 402 "Insufficient Balance"). A rate limit, a timeout or an oversized request is not one.
USAGE_LIMIT = re.compile(r"usage limit|hit your (?:\w+ )?limit|(?:hour|weekly|session) limit reached|"
                         r"insufficient balance|exceeded your (?:current )?quota|deepseek HTTP 402", re.I)
import spend  # noqa: E402
import build_fresh  # noqa: E402
from spend import COST_GATE_USD, PRICE_SAMPLE, REASON_ENV, prices, gate  # noqa: E402,F401  (the owner's cost gate)
CALL_REASON_ENV = "REVIEW_CALL_REASON"  # transcribe.CALL_REASON_ENV: why each call of a job is made
LINE_SCOPED = ("transcription", "render")
PROMPT = re.compile(r"prompt ([\d,]+) chars")
# A tool's refusal of a line-scoped review: the review must run whole.
WHOLE_NEEDED = re.compile(r"run the whole review|is reviewed whole|records no line subjects")


class Breaker:
    """Per model family: the job whose usage-limit failure opened it, or nothing while closed."""

    def __init__(self):
        self.lock, self.opened = threading.Lock(), {}

    def open_for(self, family):
        with self.lock:
            return self.opened.get(family)

    def trip(self, family, job):
        with self.lock:
            self.opened.setdefault(family, job)


def logged_forms(reviews_dir, kind):
    """The forms with a log of the kind (any family) under a year's reviews directory, as rulings.forms_with_logs
    reads them."""
    d = os.path.join(str(reviews_dir), kind)
    names = os.listdir(d) if os.path.isdir(d) else []
    stems = {n[:-len(".index.json")] for n in names if n.endswith(".index.json")} | {n[:-3] for n in names if n.endswith(".md")}
    return {families.split_stem(s)[0] for s in stems}


def earlier_review_year(kind, year=None):
    """The latest year before `year` (default this one) with logs of the kind, or None: the year a year carry
    (year_carry.py) carried this year's reviews from."""
    year = int(year or Y)
    have = [int(n) for n in os.listdir(os.path.dirname(str(jurisdiction.ypath("reviews", year))))
            if n.isdigit() and int(n) < year and logged_forms(jurisdiction.ypath("reviews", n), kind)] \
        if os.path.isdir(os.path.dirname(str(jurisdiction.ypath("reviews", year)))) else []
    return max(have) if have else None


def carried_due(logged, earlier, expected):
    """The forms a year carry left with no log of the kind: logged in the earlier year (`earlier`), expected by
    check_logs in this year (`expected`), and not logged in this year. year_carry writes a log only for a form
    with a carried line, so these are the forms whose every line is due; their review runs whole."""
    return sorted((set(earlier) & set(expected)) - set(logged))


def expected_forms(kind):
    """The forms check_logs requires a log of the kind for in this year (the same lists, so its 'missing' and
    this plan agree)."""
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):  # its "not expected" notes are check_logs' to print
        import check_logs
        return {"transcription": check_logs.transcription_forms, "classm": check_logs.classm_forms}.get(kind, lambda: check_logs.forms)()


def forms_for(kind):
    """The forms with a log of the kind; after a year carry also the forms logged in the earlier year that the
    carry left with no log here (carried_due), so the forms that changed most are planned; in New York mode
    also the New York documents whose first review is pending (pending.py), so the first run reviews them."""
    import rulings
    logged = {form for form, _ in rulings.forms_with_logs(kind)}
    earlier = earlier_review_year(kind)
    if earlier is not None:
        due = carried_due(logged, logged_forms(jurisdiction.ypath("reviews", earlier), kind), expected_forms(kind))
        if due:
            print(f"{kind}: {len(due)} form(s) with a {earlier} log and none for {Y} (no line carried; reviewed whole): "
                  + ", ".join(due), flush=True)
        logged |= set(due)
    if jurisdiction.NY:
        import pending
        logged |= pending.listed(kind)
    return sorted(logged)


def tool_cmd(kind, form, model):
    script, flag = TOOLS[kind]
    return [sys.executable, os.path.join(HERE, script), flag, form, *YEAR_ARGS, *jurisdiction.J_ARGS] + (["--model", model] if model else [])


def run(kind, form, model, resume=False, reasoning_effort=None, max_output_tokens=None, case_jobs=1, carry=True, lines=None,
        breaker=None, reason=None, state=None):
    family = families.family_of(model) if model else families.DEFAULT
    cmd = tool_cmd(kind, form, model)
    env = {**os.environ, REASON_ENV: reason} if reason else dict(os.environ)
    # The ledger reason of the job's calls, unless the caller names one (REVIEW_CALL_REASON="sibling refresh: BUG-...").
    env.setdefault(CALL_REASON_ENV, "first review" if state == "no log" else "content change")
    if reasoning_effort:
        cmd += ["--reasoning-effort", reasoning_effort]
    if max_output_tokens is not None:
        cmd += ["--max-output-tokens", str(max_output_tokens)]
    if lines and kind in ('transcription', 'render'):
        cmd += ['--lines', lines]  # T-219: review only the lines whose subject changed, merged into the log
    if kind == 'classm' and case_jobs != 1:
        cmd += ['--case-jobs', str(case_jobs)]
    t0 = time.time()
    reused = False
    if resume:
        r = subprocess.run([*cmd, "--from-response"], capture_output=True, text=True, cwd=ROOT)
        reused = r.returncode in (0, 3)
    if not reused:
        tripped = breaker.open_for(family) if breaker else None
        if tripped:
            return {"kind": kind, "form": form, "exit": None, "seconds": round(time.time() - t0), "reused": False,
                    "last": f"not run: the {family} family hit its usage limit ({tripped})", "stderr": "",
                    "skipped": "usage limit", "family": family}
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env)
        if r.returncode not in (0, 3) and USAGE_LIMIT.search(r.stderr + "\n" + r.stdout) and breaker:
            breaker.trip(family, f"{kind} {form}")
    last = (r.stdout.strip().splitlines() or [""])[-1]
    if r.returncode == 3 and carry:
        # T-218: carry earlier rulings over to repeat disagreements (same line, same content, line unchanged)
        fam = families.family_of(model) if model else families.DEFAULT
        fam_args = ["--family", fam] if fam != families.DEFAULT else []
        if kind == "transcription":
            # executable triage of the new reply first: carry.py rules the disagreements it shows equivalent
            t = subprocess.run([sys.executable, os.path.join(HERE, "triage.py"), "--form", form, *fam_args,
                                *YEAR_ARGS, *jurisdiction.J_ARGS], capture_output=True, text=True, cwd=ROOT)
            if t.returncode:
                last = f"{last} | triage failed: {(t.stderr.strip().splitlines() or [''])[-1][:200]}"
        ccmd = [sys.executable, os.path.join(HERE, "carry.py"), "--kind", kind, "--form", form, *jurisdiction.J_ARGS, *fam_args]
        c = subprocess.run(ccmd, capture_output=True, text=True, cwd=ROOT)
        cl = (c.stdout.strip().splitlines() or [""])[-1]
        last = f"{last} | carry: {cl}"
    out = {"kind": kind, "form": form, "exit": r.returncode, "seconds": round(time.time() - t0), "reused": reused,
           "last": last, "stderr": r.stderr[-400:] if r.returncode not in (0, 3) else ""}
    if r.returncode not in (0, 3) and USAGE_LIMIT.search(r.stderr + "\n" + r.stdout):
        out["usage_limit"], out["family"] = True, family
    if lines and kind in LINE_SCOPED:
        out["lines"] = lines
    if reason:
        out["forced"] = reason
    return out


# ---------------------------------------------------------------- guards

def answered(kind, form, family):
    """The log's reason to rerun (subjects.log_state), None when it already answers the current subject,
    or "no log" when there is none."""
    import rulings
    import subjects
    import review_store
    if not rulings.has_log(kind, form, family):
        return "no log"
    try:
        state = review_store.state(kind, form, family, Y)
        return subjects.log_state(kind, form, Y, rulings.read_log(kind, form, family)) if state is review_store.NO_INDEX else state
    except Exception as ex:  # a log or document the subject code cannot read is treated as stale
        return f"state unreadable ({type(ex).__name__}: {ex})"


def dry_run(kind, form, model, lines):
    """(the prompt characters of each call the tool would make, or None when it refuses; its last output line)."""
    cmd = tool_cmd(kind, form, model) + ["--dry-run"] + (["--lines", lines] if lines else [])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    text = r.stdout + "\n" + r.stderr
    last = (text.strip().splitlines() or [""])[-1]
    if r.returncode != 0:
        return None, last
    return [int(n.replace(",", "")) for n in PROMPT.findall(r.stdout)], last


def plan_job(kind, form, model, lines=None, whole=False, force=None, price=None):
    """What a job would do, from the guards: {kind, form, family, state, run, lines, chars, usd, note}.
    `run` is False for a job refused by the once-per-round guard or one whose request cannot be built."""
    family = families.family_of(model) if model else families.DEFAULT
    state = answered(kind, form, family)
    job = {"kind": kind, "form": form, "family": family, "state": state or "current", "run": True,
           "lines": None, "chars": 0, "calls": [], "usd": 0.0, "note": "", "answered": False}
    if state is None and not force:
        job.update(run=False, answered=True, note="its log already answers the current subject; --force-rerun REASON to run it")
        return job
    # A forced rerun of a log that answers its subject has no stale line to scope to: it runs whole
    # unless lines are named.
    if kind in LINE_SCOPED and not whole and state != "no log" and (state is not None or lines):
        asked = lines or "auto"
        calls, last = dry_run(kind, form, model, asked)
        if calls is not None:
            job.update(lines=asked, calls=calls, chars=sum(calls), note=last if not sum(calls) else "line-scoped")
        elif lines or not WHOLE_NEEDED.search(last):
            job.update(run=False, note=f"line-scoped request not built: {last}")
            return job
        else:
            job["note"] = f"whole: {last}"
    if job["lines"] is None:
        calls, last = dry_run(kind, form, model, None)
        if calls is None:
            job.update(run=False, note=f"request not built: {last}")
            return job
        job.update(calls=calls, chars=sum(calls))
        job["note"] = job["note"] or ("whole (asked)" if whole and kind in LINE_SCOPED else "whole")
    job["usd"] = spend.estimate(job["calls"], os.path.basename(TOOLS[kind][0]), model or families.DEFAULT, price or {})
    return job


def estimate_report(planned, quoted=None):
    """The per-job estimate and total; `quoted` (spend.quote) names each drift the prices were raised by."""
    out = ["Cost estimate (each call the dry run prints: fixed cost per call + recent ledger cost per prompt character):"]
    for j in sorted(planned, key=lambda j: (j["kind"], j["form"])):
        usd = "unpriced" if j["usd"] is None else f"${j['usd']:.2f}"
        what = "not run" if not j["run"] else f"--lines {j['lines']}" if j["lines"] else "whole"
        n = len(j.get("calls") or [])
        out.append(f"  {j['kind']:13s} {j['form']:16s} {j['family']:9s} {what:20s} {j['chars']:>10,} chars "
                   f"{n:>3d} call{'s' if n != 1 else ' '}  {usd:>9s}  {j['note'][:90]}")
    for kind, family in sorted({(j["kind"], j["family"]) for j in planned if j["run"]}):
        d = (quoted or {}).get((TOOLS[kind][0], family), {}).get("drift")
        if d and d > 1:
            out.append(f"  {TOOLS[kind][0]} ({family}): its latest run cost {d:.2f}x the fit; priced up by that factor")
    total = sum(j["usd"] or 0 for j in planned if j["run"])
    calls = sum(len(j.get("calls") or []) for j in planned if j["run"])
    out.append(f"  total ${total:.2f} for {sum(j['run'] for j in planned)} job(s), {calls} calls; gate ${COST_GATE_USD:.2f}")
    return "\n".join(out) + "\n"


def eligible(kind, form, family):
    """A second family's log of this form would qualify for second-family credit once current
    (compare_families.eligible_when_current): staleness alone does not disqualify it, so a stale log that would
    earn credit is rerun, as check_logs requires."""
    import compare_families
    try:
        return compare_families.eligible_when_current(compare_families.compare(kind, form, family)["quality"])[0]
    except Exception:
        return False


def satisfying(kind, form, family):
    """Another qualified family's log that answers this form now, or None. A log answers a form when it
    covers its current subject (answered); an open ruling is adjudicated, not rerun, so it does not stop a
    log satisfying the form here."""
    for fam in families.load(kind)["qualified"]:
        if fam != family and answered(kind, form, fam) is None:
            return fam
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kinds", default="transcription,render,classm")
    ap.add_argument("--forms", help="restrict to these forms (comma-separated)")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--model")
    ap.add_argument("--reasoning-effort", choices=("low", "high", "max"))
    ap.add_argument("--max-output-tokens", type=int)
    ap.add_argument("--case-jobs", type=int, default=1)
    ap.add_argument("--resume", action="store_true", help="reuse only responses whose recorded request exactly matches the current prompt/model/system/policy")
    ap.add_argument("--lines", help="the lines of line-scoped transcription and render reviews (default auto: the lines whose "
                                    "subject changed)")
    ap.add_argument("--whole", action="store_true", help="review transcription and render whole, not line-scoped")
    ap.add_argument("--force-rerun", metavar="REASON", help="also run jobs whose log already answers the current subject; "
                    "the reason is recorded in the summary and the cost ledger")
    ap.add_argument("--approve-cost", metavar="DOLLARS", type=float, help="run although the estimate exceeds the "
                    f"${COST_GATE_USD:.2f} gate or includes unpriced calls; must be at least the estimate")
    ap.add_argument("--dry-run", action="store_true", help="plan and print the cost estimate; call no model")
    ap.add_argument("--ledger", help="cost ledger that prices the estimate (default .transcription/costs.jsonl)")
    ap.add_argument("--no-carry", action="store_true", help="do not carry earlier rulings over to repeat disagreements (carry.py)")
    ap.add_argument("--summary", default=os.path.join(ROOT, ".transcription", "rerun_summary.json"))
    families.add_override_args(ap)
    a = ap.parse_args()
    families.apply_override(ap, a)  # refuses a --model of a family that is not callable unless the override names it
    if a.jobs < 1:
        ap.error("--jobs must be positive")
    if a.force_rerun is not None and not a.force_rerun.strip():
        ap.error("--force-rerun needs a reason")
    if a.whole and a.lines:
        ap.error("--whole and --lines exclude each other")
    if set(a.kinds.split(",")) - set(TOOLS):
        ap.error("unknown review kind")
    if "render" in a.kinds.split(","):
        # A render log's state and request are read from rendered/, which the build does not write.
        found = build_fresh.rendered_stale()
        if found:
            print(f"refused: stale {found[0]}: {found[1]}", flush=True)
            sys.exit(2)
    jobs = []
    fam = families.family_of(a.model) if a.model else families.DEFAULT
    skipped, satisfied = [], []
    for kind in a.kinds.split(","):
        tiers = families.load(kind)
        for form in forms_for(kind):
            if a.forms and form not in a.forms.split(","):
                continue
            if not a.forms and fam in tiers["qualified"]:
                other = satisfying(kind, form, fam)
                if other:
                    satisfied.append(f"{kind}:{form} ({other})")
                    continue
            if kind == "transcription" and fam != families.DEFAULT and not a.forms and not eligible(kind, form, fam):
                skipped.append(form)  # owner decision 2026-11-04: a second transcription reading only where it can earn credit
                continue
            jobs.append((kind, form))
    if satisfied:
        print(f"skipped {len(satisfied)} job(s) a qualified family already answers "
              f"(name them with --forms to run anyway): {', '.join(satisfied)}", flush=True)
    if skipped:
        print(f"skipped {len(skipped)} second-family transcription form(s) not eligible for credit "
              f"(name them with --forms to run anyway): {', '.join(skipped)}", flush=True)
    # classm.py rebuilds its own document's jobs under a lock. A redundant
    # all-document corpus here can exhaust the heap before any review starts.
    quoted = spend.quote(a.ledger)
    price = prices(a.ledger, quoted)
    print(f"planning {len(jobs)} job(s): dry runs build each request, {a.jobs} at a time", flush=True)
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        planned = list(ex.map(lambda j: plan_job(*j, a.model, a.lines, a.whole, a.force_rerun, price), jobs))
    print(estimate_report(planned, quoted), end="", flush=True)
    current = [j for j in planned if j["answered"]]
    unbuilt = [j for j in planned if not j["run"] and not j["answered"]]
    if current:
        print(f"not run, once per form per round: {len(current)} job(s) whose log already answers the current subject "
              f"({', '.join(j['kind'] + ' ' + j['form'] for j in current)}); --force-rerun REASON runs them", flush=True)
    if unbuilt:
        print(f"not run: {len(unbuilt)} job(s) whose request could not be built: "
              + "; ".join(f"{j['kind']} {j['form']}: {j['note']}" for j in unbuilt), flush=True)
    if a.dry_run:
        print("dry run: no model called")
        sys.exit(0)
    refusal = gate(planned, a.approve_cost)
    if refusal:
        print("refused: " + refusal, flush=True)
        sys.exit(2)
    todo = [j for j in planned if j["run"]]
    print(f"{len(todo)} runs, {a.jobs} at a time", flush=True)
    results = []
    os.makedirs(os.path.dirname(a.summary), exist_ok=True)
    breaker = Breaker()
    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        pending = [ex.submit(run, j["kind"], j["form"], a.model, a.resume, a.reasoning_effort, a.max_output_tokens, a.case_jobs,
                             not a.no_carry, j["lines"], breaker, a.force_rerun if j["state"] == "current" else None,
                             j["state"])
                   for j in todo]
        for future in as_completed(pending):
            res = future.result()
            results.append(res)
            tag = ("ok" if res["exit"] == 0 else "rule" if res["exit"] == 3 else "skip" if res.get("skipped")
                   else "LIMIT" if res.get("usage_limit") else f"EXIT {res['exit']}")
            print(f"[{tag:6s}] {res['kind']:13s} {res['form']:16s} {res['seconds']:4d}s  {res['last'][:110]}", flush=True)
            if res["stderr"]:
                print("         " + res["stderr"].replace("\n", "\n         "), flush=True)
            with open(a.summary + ".tmp", "w", encoding="utf-8") as f:
                json.dump(results, f, indent=1)
            os.replace(a.summary + ".tmp", a.summary)
    skipped_jobs = [r for r in results if r.get("skipped")]
    bad = [r for r in results if r["exit"] not in (0, 3) and not r.get("skipped")]
    open_rulings = [r for r in results if r["exit"] == 3]
    print(f"\ndone: {len(results)} runs; {len(open_rulings)} with disagreements to rule on; {len(bad)} failed"
          + (f"; {len(skipped_jobs)} not run after a usage limit" if skipped_jobs else ""))
    print(skipped_report(results, a), end="")
    sys.exit(1 if bad or skipped_jobs or unbuilt else 0)


def skipped_report(results, a):
    """The jobs a usage limit stopped (the failed call and those never run), per family and kind, each
    group with the command that reruns it; '' when none."""
    groups = {}
    for r in results:
        if r.get("skipped") or r.get("usage_limit"):
            groups.setdefault((r["family"], r["kind"]), []).append(r["form"])
    if not groups:
        return ""
    out = ["", "Usage limit: these jobs did not complete; rerun them when the allowance resets:"]
    for (family, kind), forms in sorted(groups.items()):
        cmd = ["python3", "tools/transcription/rerun_all.py", "--kinds", kind, "--forms", ",".join(sorted(forms)),
               *YEAR_ARGS, *jurisdiction.J_ARGS, *(["--model", a.model] if a.model else []),
               *(["--lines", a.lines] if a.lines and kind in ("transcription", "render") else []),
               *(["--reasoning-effort", a.reasoning_effort] if a.reasoning_effort else []),
               *(["--max-output-tokens", str(a.max_output_tokens)] if a.max_output_tokens is not None else []),
               *(["--case-jobs", str(a.case_jobs)] if kind == "classm" and a.case_jobs != 1 else []),
               *(["--uncallable-family", a.uncallable_family, "--uncallable-family-reason", shlex.quote(a.uncallable_family_reason)]
                 if a.uncallable_family else [])]
        out += [f"  {family} {kind} ({len(forms)}): {', '.join(sorted(forms))}", "    " + " ".join(cmd)]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
