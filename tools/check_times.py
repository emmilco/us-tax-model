#!/usr/bin/env python3
"""Where a check-all run spent its time: a summary of the times tools/check_all_steps.sh records.

    check_times.py [FILE] [--top N]     FILE: .git/check-all-times of this worktree by default
    check_times.py --tier T [--top N]   the last run of tier T (light, full or docs) in this worktree, from
                                        .git/check-all-times-T (kept by each run, so a full run does not
                                        replace the light tier's); --top defaults to 10
    check_times.py --ledger [FILE] [--tier T] [--last N] [--summary] [--top N]
                                        the runs kept in the ledger (below), oldest first, or with --summary each
                                        step's median and maximum across them; --tier keeps one tier's runs,
                                        --last N the newest N of those
    check_times.py --record TIMES --tier T --exit RC [--year Y] [--scope S] [--load L] [--info FILE]
                                        append the run whose times are in TIMES to the ledger (check_all_steps.sh
                                        does this when a run ends)
    check_times.py --self-test

FILE holds one line per timed thing, wall time in whole seconds first, in the order each finished:

    <seconds> <step>                       a step
    <seconds> self_tests/<name>            a self-test, run inside the step self_tests or bookkeeping_self_tests
    <seconds> stage:<label> <step>,...     a stage and the steps it ran, in the order they were declared
    <seconds> run:<tier>                   the whole run of the steps script

Stages run one after another (compile, build, then the waves). The steps of a stage run side by side, so a stage
lasts as long as its slowest step and the times of its steps do not add up to wall time. The summary therefore
gives, per stage, its wall time, its slowest step and the next slowest (shortening the slowest step saves at most
the difference between the two), and then every step by wall time with its stage beside it. A step with no stage
line belongs to a stage that did not finish (a run that was interrupted). --top N lists the N slowest steps and
self-tests (default: all).

The ledger keeps every run, of every tier and worktree, since the per-worktree files are rewritten by each run and
deleted with a lane's worktree. It is `<git common dir>/check-times/runs.jsonl` (not tracked; shared by the clone's
worktrees), one JSON object per line, appended when the steps end, passed or failed: date (local, ISO 8601), tier,
year, only (the steps of an --only rerun, or null), release (CHECK_ALL_RELEASE=1), tree (the tested tree, from the
--info file of tools/check_all.sh, key=value lines: tree, only, preflight_s, slot_t0; null when the steps script ran
alone), head, branch (null when
detached), worktree (its top-level path), changed (the change the tree makes to HEAD: count, a count per path prefix
in `top`, and the first 200 paths; null without a tree), scope (the light tier's interview scope), load (the
one-minute load average when the steps started), total_s, stages and steps and self_tests (wall seconds by name),
exit (the steps script's status) and result (passed when it is 0, else failed); preflight_s (the
preflight's seconds) and slot_wait_s (from asking for a check-all slot to the steps' start, the worktree-GC check and
the agent-run fold included), each null when tools/check_all.sh did not time it. None of this passes through the
environment, which the build and step caches key on (engine/src/build-cache.ts). A passed run is green only if
tools/check_all.sh then writes the marker (nothing outside the run's outputs changed, the default year). --summary
gives, per step, the runs that timed it, their median and maximum, and the share of the runs' median total.
"""
import json
import os
import statistics
import subprocess
import sys
from datetime import datetime


def parse(text):
    """{"steps": {name: s}, "tests": {name: s}, "stages": [(label, s, [step])], "run": (tier, s) or None}."""
    out = {"steps": {}, "tests": {}, "stages": [], "run": None}
    for n, line in enumerate(text.splitlines(), 1):
        parts = line.split()
        if not parts:
            continue
        if len(parts) < 2 or not parts[0].isdigit():
            raise ValueError(f"line {n}: expected '<seconds> <name>', got {line!r}")
        secs, name = int(parts[0]), parts[1]
        if name.startswith("stage:"):
            out["stages"].append((name[6:], secs, parts[2].split(",") if len(parts) > 2 else []))
        elif name.startswith("run:"):
            out["run"] = (name[4:], secs)
        elif name.startswith("self_tests/"):
            out["tests"][name[11:]] = secs
        else:
            out["steps"][name] = secs
    return out


def _ranked(names, steps):
    """The timed steps among `names`, slowest first; equal times in the order given."""
    return sorted((n for n in names if n in steps), key=lambda n: -steps[n])


def summary(data, top=None):
    steps, stages = data["steps"], list(data["stages"])
    staged = {s for _, _, names in stages for s in names}
    loose = [s for s in steps if s not in staged]
    stage_of = {s: label for label, _, names in stages for s in names}
    in_stages = sum(secs for _, secs, _ in stages)
    out = []
    if data["run"]:
        tier, total = data["run"]
        out.append(f"check-all times ({tier} tier): {total} s for the steps, {in_stages} s of it in the stages below")
    else:
        total = in_stages
        out.append(f"check-all times (run not finished): {in_stages} s in the finished stages")
    out += ["Stages run one after another. The steps of a stage run side by side: a stage lasts as long as its slowest",
            "step, and step times within a stage do not add up to wall time.", "",
            f"{'stage':10s} {'wall s':>6s} {'share':>6s} {'steps':>5s} {'sum s':>6s}  slowest step, then the next slowest"]
    for label, secs, names in stages:
        ranked = _ranked(names, steps)
        lead = ", then ".join(f"{n} {steps[n]}" for n in ranked[:2]) or "-"
        share = f"{100 * secs / total:.0f}%" if total else "-"
        out.append(f"{label:10s} {secs:6d} {share:>6s} {len(names):5d} {sum(steps.get(n, 0) for n in names):6d}  {lead}")
    if loose:
        out.append(f"{'(no stage)':10s} {'-':>6s} {'-':>6s} {len(loose):5d} {sum(steps[s] for s in loose):6d}  "
                   "steps of a stage that did not finish")
    out += ["", "Steps by wall time" + (f" (the {top} slowest of {len(steps)})" if top and top < len(steps) else "") + ":",
            f"{'s':>6s}  {'stage':10s} step"]
    # The slowest step of a stage sets its wall time; the note says how far shortening it alone can help.
    limit = {}
    for label, _, names in stages:
        ranked = _ranked(names, steps)
        if len(ranked) > 1:
            limit[ranked[0]] = f"sets the stage's time; alone it can save at most {steps[ranked[0]] - steps[ranked[1]]} s (next: {ranked[1]})"
        elif ranked:
            limit[ranked[0]] = "the stage's only step"
    for name in _ranked(steps, steps)[:top]:
        note = f"   {limit[name]}" if name in limit else ""
        out.append(f"{steps[name]:6d}  {stage_of.get(name, '(no stage)'):10s} {name}{note}")
    if data["tests"]:
        tests = data["tests"]
        out += ["", "Self-tests, run in a worker pool inside the steps self_tests and bookkeeping_self_tests"
                + (f" (the {top} slowest of {len(tests)})" if top and top < len(tests) else "") + ":"]
        out += [f"{tests[n]:6d}  {n}" for n in _ranked(tests, tests)[:top]]
    return "\n".join(out) + "\n"


LEDGER = os.path.join("check-times", "runs.jsonl")
MAX_PATHS = 200


def git_out(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def ledger_path(cwd=None):
    common = git_out("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=cwd)
    if not common:
        raise OSError("not in a git repository")
    return os.path.join(common, LEDGER)


def prefix(path):
    """The first two segments of a path with three or more, else its first: tools/x.py -> tools,
    sources/2026/f1040.pdf -> sources/2026."""
    parts = path.split("/")
    return "/".join(parts[:2]) if len(parts) > 2 else parts[0]


def changed_summary(paths):
    top = {}
    for p in paths:
        top[prefix(p)] = top.get(prefix(p), 0) + 1
    return {"count": len(paths), "top": dict(sorted(top.items(), key=lambda kv: (-kv[1], kv[0]))),
            "paths": paths[:MAX_PATHS]}


def run_record(data, *, tier, exit_code, year=None, scope=None, load=None, only=None, release=False, tree=None,
               head=None, branch=None, worktree=None, changed=None, date=None):
    total = data["run"][1] if data["run"] else None
    return {"date": date or datetime.now().astimezone().isoformat(timespec="seconds"), "tier": tier, "year": year,
            "only": only or None, "release": release, "tree": tree, "head": head, "branch": branch,
            "worktree": worktree, "changed": changed, "scope": scope, "load": load, "total_s": total,
            "stages": {label: secs for label, secs, _ in data["stages"]}, "steps": data["steps"],
            "self_tests": data["tests"], "exit": exit_code, "result": "passed" if exit_code == 0 else "failed"}


def record(times, tier, exit_code, year=None, scope=None, load=None, cwd=None, ledger=None, info_file=None):
    """Append the run whose times file is `times` to the ledger; returns the record."""
    with open(times, encoding="utf-8") as f:
        data = parse(f.read())
    info = {}
    if info_file:
        with open(info_file, encoding="utf-8") as f:
            info = dict(line.rstrip("\n").split("=", 1) for line in f if "=" in line)
    tree = info.get("tree") or None
    head = git_out("rev-parse", "HEAD", cwd=cwd)
    changed = None
    if tree and head:
        out = git_out("diff-tree", "-r", "--name-only", "--no-renames", head, tree, cwd=cwd)
        if out is not None:
            changed = changed_summary([p for p in out.splitlines() if p])
    t0, pre = info.get("slot_t0", ""), info.get("preflight_s", "")
    started = data["run"] and int(datetime.now().timestamp()) - data["run"][1]
    rec = run_record(data, tier=tier, exit_code=exit_code, year=year, scope=scope,
                     load=float(load) if load not in (None, "") else None,
                     only=info.get("only") or None, release=os.environ.get("CHECK_ALL_RELEASE") == "1",
                     tree=tree, head=head, branch=git_out("symbolic-ref", "--short", "-q", "HEAD", cwd=cwd) or None,
                     worktree=git_out("rev-parse", "--show-toplevel", cwd=cwd), changed=changed)
    rec["preflight_s"] = int(pre) if pre.isdigit() else None
    rec["slot_wait_s"] = max(0, started - int(t0)) if t0.isdigit() and started else None
    path = ledger or ledger_path(cwd)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # One write of one line in append mode, so runs in two worktrees that end together do not interleave.
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, (json.dumps(rec, sort_keys=True) + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    return rec


def read_ledger(path):
    """The ledger's runs, oldest first, and the number of lines that are not a run (skipped)."""
    runs, bad = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                run = json.loads(line)
            except ValueError:
                bad += 1
                continue
            if isinstance(run, dict) and isinstance(run.get("steps"), dict):
                runs.append(run)
            else:
                bad += 1
    return runs, bad


def _secs(v):
    return "-" if v is None else f"{v:.0f}" if isinstance(v, float) else str(v)


def ledger_list(runs):
    out = [f"{'date':25s} {'tier':5s} {'result':6s} {'wall s':>6s} {'load':>5s} {'tree':8s} {'branch':16s} changed"]
    for r in runs:
        ch = r.get("changed")
        what = "-" if ch is None else f"{ch['count']}: " + ", ".join(f"{k} {v}" for k, v in list(ch["top"].items())[:4])
        if ch and len(ch["top"]) > 4:
            what += ", ..."
        if r.get("only"):
            what += f" (--only {r['only']})"
        out.append(f"{r.get('date', '-'):25s} {r.get('tier', '-'):5s} {r.get('result', '-'):6s} "
                   f"{_secs(r.get('total_s')):>6s} {_secs(r.get('load')):>5s} {(r.get('tree') or '-')[:8]:8s} "
                   f"{(r.get('branch') or '-')[:16]:16s} {what}")
    return "\n".join(out) + "\n"


def ledger_summary(runs, top=None):
    totals = [r["total_s"] for r in runs if isinstance(r.get("total_s"), int)]
    times = {}
    for r in runs:
        for name, secs in r["steps"].items():
            times.setdefault(name, []).append(secs)
    med_total = statistics.median(totals) if totals else None
    tiers = sorted({r.get("tier") or "-" for r in runs})
    out = [f"{len(runs)} runs ({', '.join(tiers)}); run wall s: median {_secs(med_total)}, max {_secs(max(totals) if totals else None)}"
           f" over the {len(totals)} that finished",
           "Steps of one stage run side by side: a step's time is not a share of wall time, only an upper bound on what",
           "skipping it alone could save (the stage still lasts as long as its next slowest step).", "",
           f"{'median':>6s} {'max':>6s} {'runs':>4s} {'of med':>6s}  step"]
    ranked = sorted(times, key=lambda n: (-statistics.median(times[n]), n))
    for name in ranked[:top]:
        m = statistics.median(times[name])
        share = f"{100 * m / med_total:.0f}%" if med_total else "-"
        out.append(f"{_secs(m):>6s} {max(times[name]):6d} {len(times[name]):4d} {share:>6s}  {name}")
    return "\n".join(out) + "\n"


def self_test():
    text = "\n".join(["20 compile", "20 stage:compile compile", "9 check_self_test", "70 build", "30 lean_build",
                      "70 stage:build build,check_self_test,lean_build", "4 self_tests/quick", "40 self_tests/slow",
                      "41 self_tests", "100 mutate", "60 compare", "100 stage:wave2 self_tests,mutate,compare",
                      "195 run:full", ""])
    data = parse(text)
    got = summary(data)
    bad = []
    for want in ("check-all times (full tier): 195 s for the steps, 190 s of it in the stages below",
                 "build          70    36%     3    109  build 70, then lean_build 30",
                 "wave2         100    51%     3    201  mutate 100, then compare 60",
                 "   100  wave2      mutate   sets the stage's time; alone it can save at most 40 s (next: compare)",
                 "    20  compile    compile   the stage's only step",
                 "    30  build      lean_build\n",
                 "    40  slow\n     4  quick\n"):
        if want not in got:
            bad.append(f"missing {want!r}")
    order = [l.split()[2] for l in got.split("Steps by wall time:\n")[1].split("\n\n")[0].splitlines()[1:]]
    if order != ["mutate", "build", "compare", "self_tests", "lean_build", "compile", "check_self_test"]:
        bad.append(f"steps not sorted by time: {order}")
    # An interrupted run: a step finished but its stage and the run did not.
    cut = summary(parse("20 compile\n20 stage:compile compile\n7 fetch_sources\n"))
    for want in ("check-all times (run not finished): 20 s in the finished stages",
                 "(no stage)      -      -     1      7  steps of a stage that did not finish",
                 "     7  (no stage) fetch_sources"):
        if want not in cut:
            bad.append(f"interrupted run: missing {want!r}")
    if "the 2 slowest of 7" not in summary(data, top=2) or "  compare\n" in summary(data, top=2):
        bad.append("--top does not cut the list")
    try:
        parse("fast compile\n")
        bad.append("a malformed line was accepted")
    except ValueError:
        pass
    bad += ledger_self_test(data)
    if bad:
        print("check_times self-test FAILED:\n  " + "\n  ".join(bad) + "\n" + got)
        return 1
    print("check_times self-test: ok")
    return 0


def ledger_self_test(data):
    import tempfile
    bad = []
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@t")
        for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
            env.pop(k, None)
        sh = lambda *a: subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True, text=True).stdout.strip()
        sh("init", "-q", "-b", "lane")
        os.makedirs(os.path.join(d, "tools"))
        open(os.path.join(d, "tools", "a.py"), "w").close()
        sh("add", "-A"); sh("commit", "-q", "-m", "init")
        os.makedirs(os.path.join(d, "sources", "2026"))
        for name in ("x.pdf", "y.pdf"):
            open(os.path.join(d, "sources", "2026", name), "w").close()
        with open(os.path.join(d, "tools", "a.py"), "w") as f:
            f.write("x\n")
        sh("add", "-A")
        tree = sh("write-tree")
        times = os.path.join(d, "times")
        with open(times, "w") as f:
            f.write("20 compile\n20 stage:compile compile\n9 build\n9 stage:build build\n29 run:light\n")
        info = os.path.join(d, "info")
        with open(info, "w") as f:
            f.write(f"tree={tree}\nonly=\npreflight_s=12\nslot_t0=\n")
        ledger = ledger_path(d)
        if not ledger.endswith(os.path.join(".git", "check-times", "runs.jsonl")):
            bad.append(f"ledger not in the common dir: {ledger}")
        rec = record(times, "light", 0, year="2025", scope="none", load="3.5", cwd=d, info_file=info)
        with open(times, "w") as f:
            f.write("31 compile\n31 stage:compile compile\n4 build\n")  # an interrupted run
        alone = record(times, "full", 1, cwd=d)
        if alone["tree"] is not None or alone["changed"] is not None or alone["preflight_s"] is not None:
            bad.append(f"a run with no --info records a tree: {alone}")
        if rec["changed"] != {"count": 3, "top": {"sources/2026": 2, "tools": 1},
                              "paths": ["sources/2026/x.pdf", "sources/2026/y.pdf", "tools/a.py"]}:
            bad.append(f"changed paths: {rec['changed']}")
        for k, v in (("branch", "lane"), ("tree", tree), ("total_s", 29), ("result", "passed"), ("load", 3.5),
                     ("preflight_s", 12), ("slot_wait_s", None), ("only", None),
                     ("steps", {"compile": 20, "build": 9}), ("stages", {"compile": 20, "build": 9})):
            if rec.get(k) != v:
                bad.append(f"record {k}: {rec.get(k)!r}, expected {v!r}")
        with open(ledger, "a") as f:
            f.write("not json\n")
        runs, skipped = read_ledger(ledger)
        if len(runs) != 2 or skipped != 1 or runs[1]["result"] != "failed" or runs[1]["total_s"] is not None:
            bad.append(f"ledger read back: {len(runs)} runs, {skipped} skipped, {runs[-1:]}")
        listing = ledger_list(runs)
        if "light passed     29" not in listing or "3: sources/2026 2, tools 1" not in listing:
            bad.append(f"ledger listing:\n{listing}")
        summ = ledger_summary(runs)
        for want in ("2 runs (full, light); run wall s: median 29, max 29 over the 1 that finished",
                     "    26     31    2    88%  compile", "     6      9    2    22%  build"):
            if want not in summ:
                bad.append(f"ledger summary: missing {want!r}\n{summ}")
        if main(["--ledger", ledger, "--tier", "light", "--summary"], out=lambda t: None) != 0:
            bad.append("--ledger --tier light --summary failed")
    return bad


def main(argv, out=sys.stdout.write):
    if "--self-test" in argv:
        return self_test()
    top, paths, i, tier = None, [], 0, None
    ledger = rec = summ = last = None
    opts = {}
    while i < len(argv):
        if argv[i] == "--tier" and i + 1 < len(argv) and argv[i + 1] in ("light", "full", "docs"):
            tier = argv[i + 1]; i += 2
        elif argv[i] == "--ledger":
            ledger = ""; i += 1
            if i < len(argv) and not argv[i].startswith("-"):
                ledger = argv[i]; i += 1
        elif argv[i] == "--record" and i + 1 < len(argv):
            rec = argv[i + 1]; i += 2
        elif argv[i] in ("--exit", "--year", "--scope", "--load", "--info") and i + 1 < len(argv):
            opts[argv[i][2:]] = argv[i + 1]; i += 2
        elif argv[i] == "--summary":
            summ = True; i += 1
        elif argv[i] == "--last" and i + 1 < len(argv) and argv[i + 1].isdigit():
            last = int(argv[i + 1]); i += 2
        elif argv[i] == "--top" and i + 1 < len(argv) and argv[i + 1].isdigit():
            top = int(argv[i + 1]); i += 2
        elif argv[i].startswith("-"):
            sys.exit(f"check_times: unknown argument {argv[i]!r}\n{__doc__}")
        else:
            paths.append(argv[i]); i += 1
    if rec is not None:
        if not tier or not opts.get("exit", "").lstrip("-").isdigit() or paths or ledger is not None:
            sys.exit(f"check_times: --record TIMES needs --tier and --exit RC\n{__doc__}")
        record(rec, tier, int(opts["exit"]), year=opts.get("year"), scope=opts.get("scope"), load=opts.get("load"),
               info_file=opts.get("info"))
        return 0
    if ledger is not None:
        if paths:
            sys.exit(f"check_times: --ledger takes one file at most\n{__doc__}")
        try:
            path = ledger or ledger_path()
            runs, skipped = read_ledger(path)
        except OSError as ex:
            sys.exit(f"check_times: ledger: {ex}")
        runs = [r for r in runs if not tier or r.get("tier") == tier]
        if last:
            runs = runs[-last:]
        if not runs:
            out(f"check_times: no {tier + ' ' if tier else ''}runs in {path}\n")
            return 0
        out(ledger_summary(runs, top) if summ else ledger_list(runs))
        if skipped:
            out(f"({skipped} lines of {path} are not runs and were skipped)\n")
        return 0
    if summ or last or opts:
        sys.exit(f"check_times: --summary, --last, --exit, --year, --scope and --load go with --ledger or --record\n{__doc__}")
    if len(paths) > 1 or (paths and tier):
        sys.exit(f"check_times: one file at most, and not with --tier\n{__doc__}")
    if tier and top is None:
        top = 10
    name = "check-all-times" + (f"-{tier}" if tier else "")
    path = paths[0] if paths else subprocess.run(["git", "rev-parse", "--git-path", name], capture_output=True,
                                                 text=True, check=True).stdout.strip()
    try:
        with open(path, encoding="utf-8") as f:
            data = parse(f.read())
    except (OSError, ValueError) as ex:
        sys.exit(f"check_times: {path}: {ex}")
    out(summary(data, top))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
