#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""The volatile figures of the entry documents, generated between markers from the files that hold them.

    doc_figures.py              write every block
    doc_figures.py --check      fail, naming each block, when a block is not what the tool would write
    doc_figures.py --blocks-changed TREE
                                print each of the files below whose text differs from its text in TREE only between
                                figure markers (tools/check_all.sh: such a change is the run's own)
    doc_figures.py --self-test

A block is the text between `<!-- figures:NAME -->` and `<!-- /figures:NAME -->` in one of the files below; the
prose around it is written by hand. The blocks: the State figures of HANDOFF-NEXT-SESSION.md, and every figure of
README.md and docs/TRUST.md that a report or register holds (the ambiguity register, the citation check, the opaque
count, the scoreboard, the bug inventory, the filer coverage estimate and the refusal gates, mutation testing, the
evaluator agreement, the engine differential, the properties, the interview walks, the second-family comparison and
the completeness review). Each figure is read from the tree:

- the bug inventory: its entries and highest id (BUG_INVENTORY.md); the open entries, from the first lines of
  reports/bug_status.md when that report exists (tools/bug_status.py writes it), else not counted;
- the task register: its rows whose status is not done or closed (TASKS.md);
- the scoreboard and its sub-counts (reports/<year>/evidence.md), the estimated filer coverage and its range
  (reports/<year>/filer_coverage.md) and the refusal gates it measures (reports/<year>/filer_coverage.json), the
  citation anchors and quotes (reports/<year>/citations.md), the lines using `opaque` (reports/<year>/coverage.md);
- the refusal gates and the situations among them (docs/COVERAGE.md, written by tools/coverage/tree.py);
- mutation testing, federal and New York (reports/<year>/mutation.md, reports/ny/<year>/mutation.md; New York is
  left out of the sentence when its report for the year does not exist); the evaluator agreement
  (reports/<year>/evaluator_agreement.md); the engine differential's returns and engine versions
  (reports/<year>/engine_differential.md); the properties (reports/<year>/properties.md); the coverage rows
  (reports/<year>/interview_coverage.md); the whole returns the full profile walks (fixtures/<year>/returns.json);
  the second-family comparison, with the date the report states (reports/<year>/second_family.md); the forms with
  a completeness review record (reviews/<year>/completeness/completeness.json);
- the ambiguity register's entries (ambiguities/<year>.yaml) and those an `ambiguity:` field of a line in
  forms/<year>/ links, as engine/src/check.ts counts them.

The one figure not read from the tree is the last release: the newest tag r<YYYY>.<MM>.<DD>.<n> reachable from
HEAD. A file cannot name the commit that holds it, so the block names the release and points to
`git describe` for the commits after it. --check also accepts the release before the newest when the newest
tag is on HEAD and the tracked files equal HEAD's: that is the release commit itself, tagged after its run.
The first commit after a release must therefore refresh the block.

check-all runs it in its last wave, after the steps that rewrite the reports it reads: it writes the blocks from
those reports, then checks them (--check). The blocks of a green run are therefore those of the reports the same run
wrote, and tools/check_all.sh accepts the run's change to these files when it lies only between the markers.
"""
import json
import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from taxyear import Y  # noqa: E402
import worktree_files  # noqa: E402

HANDOFF = Path("HANDOFF-NEXT-SESSION.md")
README = Path("README.md")
TRUST = Path("docs") / "TRUST.md"
INVENTORY = Path("BUG_INVENTORY.md")
TASKS = Path("TASKS.md")
BUG_REPORT = Path("reports") / "bug_status.md"
EVIDENCE = Path("reports") / Y / "evidence.md"
FILER = Path("reports") / Y / "filer_coverage.md"
CITATIONS = Path("reports") / Y / "citations.md"
COVERAGE = Path("reports") / Y / "coverage.md"
FILER_JSON = Path("reports") / Y / "filer_coverage.json"
COVERAGE_PAGE = Path("docs") / "COVERAGE.md"
MUTATION = Path("reports") / Y / "mutation.md"
NY_MUTATION = Path("reports") / "ny" / Y / "mutation.md"
AGREEMENT = Path("reports") / Y / "evaluator_agreement.md"
ENGINES = Path("reports") / Y / "engine_differential.md"
PROPERTIES = Path("reports") / Y / "properties.md"
ROWS = Path("reports") / Y / "interview_coverage.md"
RETURNS = Path("fixtures") / Y / "returns.json"
SECOND = Path("reports") / Y / "second_family.md"
COMPLETENESS = Path("reviews") / Y / "completeness" / "completeness.json"
ENGINE_NAMES = ("PolicyEngine-US", "Tax-Calculator", "OpenTaxSolver", "UsTaxes")
REGISTER = Path("ambiguities") / f"{Y}.yaml"
FORMS = Path("forms") / Y
GENERATED = "<!-- Generated by tools/doc_figures.py (check-all runs it with --check); do not edit between these markers. -->"
WIDTH = 118
TAG = re.compile(r"^r(\d{4})\.(\d{2})\.(\d{2})\.(\d+)$")


def start(name):
    return f"<!-- figures:{name} -->"


def end(name):
    return f"<!-- /figures:{name} -->"


def need(pattern, text, what):
    m = re.search(pattern, text, re.M)
    if not m:
        raise SystemExit(f"doc_figures: {what}: no line matches {pattern!r}; the report's format changed")
    return m


def n(x):
    return f"{int(x):,}"


# --- the figures --------------------------------------------------------------------------------------------

def bugs(text):
    ids = [int(i) for i in re.findall(r"^## BUG-(\d{4}) ", text, re.M)]
    if not ids:
        raise SystemExit(f"doc_figures: {INVENTORY}: no entries")
    return {"bugs": len(ids), "bug_max": max(ids)}


def bug_open(text):
    """The open entries and how many a task row covers, from the report's first lines; None without the report."""
    if text is None:
        return None
    m = need(r"^Open: (\d+), of which (\d+) are covered by a row of `TASKS\.md` and (\d+) by none\.$", text, BUG_REPORT)
    return {"open": int(m.group(1)), "covered": int(m.group(2))}


def tasks_open(text):
    rows = re.findall(r"^\| T-\d{3} \|.*\| ([^|]*?) \|\s*$", text, re.M)
    if not rows:
        raise SystemExit(f"doc_figures: {TASKS}: no task rows")
    return sum(1 for status in rows if not re.match(r"(done|closed)\b", status.strip()))


def scoreboard(text):
    m = need(r"Share of computed lines with at least one outside-family assertion: (\d+) of (\d+) \(([\d.]+)%\)\. "
             r"H \(human source reading\): (\d+), B \(human worked values\): (\d+), second-family M: (\d+), E: (\d+)\.",
             text, EVIDENCE)
    keys = ("lines", "computed", "pct", "h", "b", "m", "e")
    return {k: (v if k == "pct" else int(v)) for k, v in zip(keys, m.groups())}


def filer(text, report):
    """The central estimate and its range (the report), and the gates measured of all gates (its JSON)."""
    central = need(r"^\*\*Estimated coverage: ([\d.]+)%\*\* of returns\.", text, FILER).group(1)
    m = need(r"^completely the figure would be ([\d.]+)%; if they overlapped nothing, ([\d.]+)%\.$", text, FILER)
    mapped, unmeasured = len(report["gates_mapped"]), len(report["gates_unmeasured"])
    return {"central": central, "high": m.group(1), "low": m.group(2), "unmeasured": unmeasured,
            "gates": mapped + unmeasured}


def coverage_gates(text):
    m = need(r"The data holds \*\*(\d+) refusal gates\*\*: (\d+) tax situations", text, COVERAGE_PAGE)
    return {"gates": int(m.group(1)), "situations": int(m.group(2))}


def table_value(text, metric, where):
    return need(rf"^\| {re.escape(metric)} \| ([^|]+?) \|\s*$", text, where).group(1)


def mutation(text, where):
    """Mutants, survivors, those explained by an open defect, and the two scores; None without the report."""
    if text is None:
        return None
    defect, section = 0, False
    for line in text.splitlines():
        if line.startswith("## "):
            section = "explained by an open defect" in line
        elif section and line.startswith("- "):
            defect += 1
    return {"mutants": int(table_value(text, "Mutants", where)),
            "surviving": int(need(r"^\| Surviving \| (\d+) ", text, where).group(1)), "defect": defect,
            "raw": table_value(text, "Mutation score (raw)", where),
            "equiv": table_value(text, "Mutation score (mutants provably equivalent on every input excluded)", where)}


def agreement(text):
    return {k: int(table_value(text, label, AGREEMENT)) for k, label in
            (("cases", "Cases"), ("generated", "Generated returns"), ("values", "Line values compared"),
             ("differing", "Cases with differences"))}


def engines(text):
    returns = int(need(r"^Cases: (\d+) generated returns", text, ENGINES).group(1))
    line = need(r"^Cases: .*?versions: (.*)$", text, ENGINES).group(1)
    versions = []
    for name in ENGINE_NAMES:
        m = re.search(rf"{re.escape(name)} (\d[\w.]*\d)", line)
        if not m:
            raise SystemExit(f"doc_figures: {ENGINES}: no version of {name}; the report's format changed")
        versions.append(f"{name} {m.group(1)}")
    return {"returns": returns, "versions": versions}


def properties(text):
    corpus = int(need(r"checked over (\d+) generated returns", text, PROPERTIES).group(1))
    results = re.findall(r"^\| [a-z_0-9]+ \| .* \| \d+ \| \d+ \| (\w+) \|\s*$", text, re.M)
    if not results:
        raise SystemExit(f"doc_figures: {PROPERTIES}: no property rows; the report's format changed")
    return {"corpus": corpus, "count": len(results), "holding": sum(1 for r in results if r == "holds")}


def coverage_rows(text):
    m = need(r"^(\d+) rows: (\d+) pass, (\d+) fail\.$", text, ROWS)
    return {"rows": int(m.group(1)), "pass": int(m.group(2))}


def walked_returns(data):
    cases = data["cases"] if isinstance(data, dict) else data
    return sum(1 for c in cases if c.get("walk") == "full")


def second_family(text):
    m = need(r"^Summary: (\d+) form-kind pair\(s\) with logs from Claude and (\w+); ruled model-error noise "
             r"([\d.]+)% .*?; (\d+) eligible, (\d+) pending;", text, SECOND)
    date = need(r"^Written by `tools/transcription/compare_families\.py` on (\d{4}-\d{2}-\d{2})", text, SECOND).group(1)
    return {"pairs": int(m.group(1)), "family": m.group(2), "noise": m.group(3), "eligible": int(m.group(4)),
            "pending": int(m.group(5)), "date": date}


def completeness_forms(records):
    return len({r["form"] for r in records})


def citations(text):
    return {k: int(need(rf"^- {k}: (\d+)$", text, CITATIONS).group(1)) for k in ("anchors", "quotes")}


def opaque(text):
    m = need(r"^(\d+) of (\d+) lines use `opaque`", text, COVERAGE)
    return {"opaque": int(m.group(1)), "lines": int(m.group(2))}


def ambiguities(register_text, form_texts):
    """(entries in the register, entries some line links by an `ambiguity:` field)."""
    ids = set(re.findall(r"^\s*- id: (\S+)\s*$", register_text, re.M))
    if not ids:
        raise SystemExit(f"doc_figures: {REGISTER}: no entries")
    linked = set()
    for text in form_texts:
        linked |= {v.strip("'\"") for v in re.findall(r"^\s*ambiguity:\s*(\S+)\s*$", text, re.M)}
    return len(ids), len(ids & linked)


def release_tags(names):
    """The release tags among `names`, newest first."""
    tags = [(tuple(int(g) for g in TAG.match(t).groups()), t) for t in names if TAG.match(t)]
    return [t for _, t in sorted(tags, reverse=True)]


def tag_date(tag):
    y, mo, d, _ = TAG.match(tag).groups()
    return f"{y}-{mo}-{d}"


# --- the blocks ---------------------------------------------------------------------------------------------

def release_line(tag):
    if tag is None:
        return "- **Last release:** no release tag (`r<YYYY>.<MM>.<DD>.<n>`) is reachable from this commit."
    return (f"- **Last release:** `{tag}` ({tag_date(tag)}), the newest release tag before this commit; "
            "`git describe --tags --match 'r*'` gives the commits after it (a file cannot name the commit that holds it).")


def survivors(m):
    """'N survive: A with a written argument ..., and D explained by an open defect' for a mutation report."""
    argued = m["surviving"] - m["defect"]
    text = f"{n(m['surviving'])} survive"
    if m["defect"]:
        return (f"{text}: {n(argued)} with a written argument that the mutant computes the same thing as the original, "
                f"and {n(m['defect'])} explained by an open defect")
    return f"{text}, each with a written argument that the mutant computes the same thing as the original"


def readme_mutation(fed, ny):
    text = f"Of {n(fed['mutants'])} federal mutants, {survivors(fed)}"
    if ny is not None:
        text += f"; of New York's {n(ny['mutants'])}, {survivors(ny)}"
    return text + "."


def trust_mutation(m, where):
    argued = m["surviving"] - m["defect"]
    held = f"{n(argued)} with a written argument of equivalence"
    if m["defect"]:
        held += f", {n(m['defect'])} explained by an open defect"
    return (f"`{where.as_posix()}` reports {n(m['mutants'])} mutants, {n(m['surviving'])} surviving ({held}), so "
            f"{m['raw']} raw and {m['equiv']} with the mutants provably equivalent on every input excluded")


def held(p, noun):
    if p["holding"] == p["count"]:
        return f"{n(p['count'])} {noun}, all holding"
    return f"{n(p['count'])} {noun}, {n(p['holding'])} holding"


def blocks(f, tag):
    """{(file, name): text between the markers} for the figures `f` and the release `tag`."""
    s = f["score"]
    amb, linked = f["amb"]
    if f["bug_open"] is None:
        open_bugs = "open entries not counted here (no `reports/bug_status.md`)"
    else:
        open_bugs = (f"{f['bug_open']['open']} open, {f['bug_open']['covered']} of them covered by a `TASKS.md` row "
                     "(`reports/bug_status.md`)")
    unlinked = "; each of the others says why it stands unlinked" if linked < amb else ""
    score = f"**{n(s['lines'])} of {n(s['computed'])} ({s['pct']}%)**"
    bullets = [
        release_line(tag),
        f"- **Figures**, read from this tree: `BUG_INVENTORY.md` {n(f['bugs'])} entries (highest BUG-{f['bug_max']:04d}), "
        f"{open_bugs}; `TASKS.md` {n(f['tasks'])} rows not done; scoreboard {n(s['lines'])} of {n(s['computed'])} "
        f"computed lines ({s['pct']}%, `{EVIDENCE.as_posix()}`); estimated filer coverage {f['filer']['central']}% of returns "
        f"(`{FILER.as_posix()}`); {n(amb)} ambiguity entries, {n(linked)} linked to a line (`{REGISTER.as_posix()}`).",
    ]
    wrapped = [textwrap.fill(b, WIDTH, subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)
               for b in bullets]
    state = "\n".join(["", GENERATED, "", *wrapped, ""])
    cites = f"{n(f['cite']['anchors'])} anchors and {n(f['cite']['quotes'])} quotes"
    return {
        (HANDOFF, "handoff-state"): state,
        (README, "readme-ambiguities"): f"{n(amb)} so far",
        (README, "readme-ambiguities-linked"): f"{n(linked)} of the {n(amb)} entries are linked that way{unlinked}",
        (README, "readme-citations"): cites,
        (README, "readme-opaque"): f"{n(f['opaque']['opaque'])} of {n(f['opaque']['lines'])} lines use it",
        (README, "readme-scoreboard"):
            f"In the report committed with this page it reads {score}: {n(s['m'])} lines backed by second-family "
            f"hand-work (counting lines credited through exact copies of a worked line) and {n(s['e'])} by an outside "
            "engine, with overlap.",
        (README, "readme-bugs"): f"{n(f['bugs'])} so far",
        (TRUST, "trust-citations"): cites,
        (TRUST, "trust-opaque"): f"{n(f['opaque']['opaque'])} of {n(f['opaque']['lines'])} lines",
        (TRUST, "trust-scoreboard"):
            f"{score}, with H {n(s['h'])}, B {n(s['b'])}, second-family M {n(s['m'])} and E {n(s['e'])}",
        (TRUST, "trust-ambiguities"):
            f"{n(linked)} of the {n(amb)} entries for {Y} are linked that way{unlinked}",
        **figure_blocks(f),
    }


def figure_blocks(f):
    """The blocks of the reports beyond the State figures: coverage, mutation, agreement, engines, walks, reviews."""
    fc, g, a, e, p, sf = f["filer"], f["gates"], f["agree"], f["engines"], f["props"], f["second"]
    differences = "no difference" if a["differing"] == 0 else f"differences in {n(a['differing'])} cases"
    versions = ", ".join(e["versions"][:-1]) + " and " + e["versions"][-1]
    ny = "" if f["ny_mutation"] is None else "; " + trust_mutation(f["ny_mutation"], NY_MUTATION)
    return {
        (README, "readme-filer-share"): f"{fc['central']}%",
        (README, "readme-coverage"):
            f"The tool fully covers an estimated **{fc['central']}% of individual returns** "
            f"(range {fc['low']}% to {fc['high']}%)",
        (README, "readme-gates"):
            f"{n(fc['unmeasured'])} of the {n(fc['gates'])} refusal gates in the forms; {n(g['situations'])} of the "
            f"{n(g['gates'])} gates are situations the tool refuses, the rest checks of the figures entered",
        (README, "readme-walk-returns"): n(f["walked"]),
        (README, "readme-coverage-rows"): n(f["rows"]["rows"]),
        (README, "readme-agreement-corpus"): n(a["generated"]),
        (README, "readme-agreement"):
            f"compares {n(a['values'])} line values across {n(a['cases'])} cases and finds {differences}",
        (README, "readme-engines"): f"{n(e['returns'])} generated returns",
        (README, "readme-second-family"):
            f"{n(sf['eligible'])} of {n(sf['pairs'])} paired reviews qualified when the families were last compared "
            f"({sf['date']})",
        (README, "readme-mutation"): readme_mutation(f["mutation"], f["ny_mutation"]),
        (README, "readme-properties"):
            (f"{n(p['count'])} stated invariants hold" if p["holding"] == p["count"]
             else f"{n(p['holding'])} of {n(p['count'])} stated invariants hold") + f" over {n(p['corpus'])} generated returns",
        (TRUST, "trust-agreement-corpus"): n(a["generated"]),
        (TRUST, "trust-agreement"):
            f"{n(a['cases'])} cases, {n(a['values'])} line values compared, {n(a['differing'])} cases with differences",
        (TRUST, "trust-second-family"):
            f"the copy committed records {n(sf['pairs'])} form-and-kind pairs, {n(sf['eligible'])} eligible and "
            f"{n(sf['pending'])} pending, ruled second-family model error {sf['noise']}% in aggregate, written on {sf['date']}",
        (TRUST, "trust-engine-versions"): versions,
        (TRUST, "trust-engine-returns"): f"{n(e['returns'])} returns",
        (TRUST, "trust-mutation"): trust_mutation(f["mutation"], MUTATION) + ny,
        (TRUST, "trust-properties"): held(p, "properties"),
        (TRUST, "trust-walk-returns"): n(f["walked"]),
        (TRUST, "trust-completeness"): n(f["completeness"]),
    }


def splice(text, name, body, where):
    """`text` with the block `name` replaced by `body`; exits when the markers are missing or repeated."""
    s, e = start(name), end(name)
    if text.count(s) != 1 or text.count(e) != 1 or text.find(s) > text.find(e):
        raise SystemExit(f"doc_figures: {where}: needs exactly one {s} followed by one {e}")
    i, j = text.find(s) + len(s), text.find(e)
    return text[:i] + body + text[j:]


def current(text, name):
    s, e = start(name), end(name)
    i, j = text.find(s), text.find(e)
    return None if i < 0 or j < i else text[i + len(s):j]


def stale_blocks(texts, want):
    """[(file, name)] whose text in `texts` ({file: text}) differs from `want`, in `want`'s order."""
    return [(path, name) for (path, name), body in want.items() if current(texts[path], name) != body]


# --- reading the tree ---------------------------------------------------------------------------------------

def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def optional(rel):
    path = ROOT / rel
    return path.read_text(encoding="utf-8") if path.exists() else None


def figures():
    report = ROOT / BUG_REPORT
    return {
        **bugs(read(INVENTORY)),
        "bug_open": bug_open(report.read_text(encoding="utf-8") if report.exists() else None),
        "tasks": tasks_open(read(TASKS)),
        "score": scoreboard(read(EVIDENCE)),
        "filer": filer(read(FILER), json.loads(read(FILER_JSON))),
        "gates": coverage_gates(read(COVERAGE_PAGE)),
        "mutation": mutation(read(MUTATION), MUTATION),
        "ny_mutation": mutation(optional(NY_MUTATION), NY_MUTATION),
        "agree": agreement(read(AGREEMENT)),
        "engines": engines(read(ENGINES)),
        "props": properties(read(PROPERTIES)),
        "rows": coverage_rows(read(ROWS)),
        "walked": walked_returns(json.loads(read(RETURNS))),
        "second": second_family(read(SECOND)),
        "completeness": completeness_forms(json.loads(read(COMPLETENESS))),
        "cite": citations(read(CITATIONS)),
        "opaque": opaque(read(COVERAGE)),
        "amb": ambiguities(read(REGISTER), [p.read_text(encoding="utf-8") for p in sorted((ROOT / FORMS).glob("*.yaml"))]),
    }


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def releases():
    """(the release tags reachable from HEAD, newest first; whether the newest is on HEAD and the tree a green record
    names, untracked files included (tools/worktree_files.py), is HEAD's)."""
    tags = release_tags((git("tag", "--merged", "HEAD", "--list", "r*") or "").splitlines())
    on_head = bool(tags) and git("rev-parse", f"{tags[0]}^{{commit}}") == git("rev-parse", "HEAD")
    return tags, on_head and worktree_files.tree(cwd=ROOT) == git("rev-parse", "HEAD^{tree}")


def accepted_tags(tags, release_commit):
    """The release tags a block may name: the newest, and on the release commit itself the one before it."""
    newest = tags[0] if tags else None
    if release_commit:
        return [newest, tags[1] if len(tags) > 1 else None]
    return [newest]


BLOCK = re.compile(r"(<!-- figures:([\w-]+) -->).*?(<!-- /figures:\2 -->)", re.S)


def outside_blocks(text):
    """`text` with the body of every figure block removed (the markers kept)."""
    return BLOCK.sub(r"\1\3", text)


def blocks_changed(tree):
    """The files of the blocks whose working text differs from their text in `tree` only inside figure blocks."""
    out = []
    for p in (HANDOFF, README, TRUST):
        old = git("show", f"{tree}:{p.as_posix()}")
        if old is None or not (ROOT / p).exists():
            continue
        new = read(p)
        if new.rstrip("\n") != old.rstrip("\n") and outside_blocks(new).rstrip("\n") == outside_blocks(old).rstrip("\n"):
            out.append(p.as_posix())
    return out


def main(argv):
    if "--self-test" in argv:
        return self_test()
    if "--blocks-changed" in argv:
        i = argv.index("--blocks-changed")
        if i + 1 >= len(argv):
            print("doc_figures: --blocks-changed needs a tree", file=sys.stderr)
            return 2
        for p in blocks_changed(argv[i + 1]):
            print(p)
        return 0
    f = figures()
    tags, release_commit = releases()
    candidates = [blocks(f, t) for t in accepted_tags(tags, release_commit)]
    paths = [HANDOFF, README, TRUST]
    texts = {p: read(p) for p in paths}
    for (path, name) in candidates[0]:
        splice(texts[path], name, "", path)  # the markers are present, once each
    if "--check" in argv:
        stale = min((stale_blocks(texts, want) for want in candidates), key=len)
        if stale:
            print("doc_figures: out of date: " + ", ".join(f"{p.as_posix()} ({name})" for p, name in stale)
                  + "; run python3 tools/doc_figures.py", file=sys.stderr)
            return 1
        print(f"doc_figures: {len(candidates[0])} blocks current in {', '.join(p.as_posix() for p in paths)}")
        return 0
    out = dict(texts)
    for (path, name), body in candidates[0].items():
        out[path] = splice(out[path], name, body, path)
    changed = [p for p in paths if out[p] != texts[p]]
    for p in changed:
        (ROOT / p).write_text(out[p], encoding="utf-8")
    print(f"doc_figures: wrote {len(candidates[0])} blocks; changed: {', '.join(p.as_posix() for p in changed) or 'none'}")
    return 0


# --- self-test ----------------------------------------------------------------------------------------------

def self_test():
    """Plant a stale block, a missing marker and a release tagged after its commit; check the parsers on samples."""
    mut = {"mutants": 10536, "surviving": 468, "defect": 8, "raw": "95.6%", "equiv": "99.8%"}
    sample = {
        "bugs": 12, "bug_max": 12, "bug_open": None, "tasks": 3,
        "filer": {"central": "78.4", "low": "77.0", "high": "80.1", "unmeasured": 390, "gates": 407},
        "score": {"lines": 559, "computed": 2915, "pct": "19.2", "h": 0, "b": 0, "m": 446, "e": 223},
        "cite": {"anchors": 5772, "quotes": 6386}, "opaque": {"opaque": 0, "lines": 4504}, "amb": (93, 92),
        "gates": {"gates": 407, "situations": 354}, "mutation": mut,
        "ny_mutation": {"mutants": 970, "surviving": 54, "defect": 0, "raw": "94.4%", "equiv": "100.0%"},
        "agree": {"cases": 3224, "generated": 400, "values": 13724592, "differing": 0},
        "engines": {"returns": 1700, "versions": ["PolicyEngine-US 2.49.4", "Tax-Calculator 6.8.5",
                                                  "OpenTaxSolver 23.06", "UsTaxes 0.1.23"]},
        "props": {"corpus": 400, "count": 9, "holding": 9}, "rows": {"rows": 731, "pass": 731}, "walked": 11,
        "second": {"pairs": 133, "family": "deepseek", "noise": "7.4", "eligible": 16, "pending": 117,
                   "date": "2026-11-17"},
        "completeness": 83,
    }
    want = blocks(sample, "r2026.11.09.1")
    texts = {p: "" for p in (HANDOFF, README, TRUST)}
    for (path, name), body in want.items():
        texts[path] += f"prose {start(name)}{body}{end(name)} prose\n"
    assert stale_blocks(texts, want) == [], stale_blocks(texts, want)
    planted = dict(texts)
    planted[README] = planted[README].replace("12 so far", "11 so far")
    assert stale_blocks(planted, want) == [(README, "readme-bugs")], stale_blocks(planted, want)
    newer = blocks({**sample, "score": {**sample["score"], "lines": 560}}, "r2026.11.09.1")
    assert [k[1] for k in stale_blocks(texts, newer)] == ["handoff-state", "readme-scoreboard", "trust-scoreboard"]
    assert "**559 of 2,915 (19.2%)**" in want[(TRUST, "trust-scoreboard")]
    assert "each of the others says why" in want[(README, "readme-ambiguities-linked")]
    assert "says why" not in blocks({**sample, "amb": (5, 5)}, None)[(TRUST, "trust-ambiguities")]
    assert "no release tag" in blocks(sample, None)[(HANDOFF, "handoff-state")]
    assert "(2026-11-09)" in want[(HANDOFF, "handoff-state")]
    assert "open entries not counted" in want[(HANDOFF, "handoff-state")]
    counted = blocks({**sample, "bug_open": {"open": 70, "covered": 50}}, None)[(HANDOFF, "handoff-state")]
    assert "70 open, 50 of them covered" in counted, counted
    # The report figures: survivors split by their explanation, New York left out without its report.
    assert want[(README, "readme-mutation")] == (
        "Of 10,536 federal mutants, 468 survive: 460 with a written argument that the mutant computes the same thing "
        "as the original, and 8 explained by an open defect; of New York's 970, 54 survive, each with a written "
        "argument that the mutant computes the same thing as the original."), want[(README, "readme-mutation")]
    no_ny = blocks({**sample, "ny_mutation": None}, None)
    assert "New York" not in no_ny[(README, "readme-mutation")] and "ny/" not in no_ny[(TRUST, "trust-mutation")]
    assert "460 with a written argument of equivalence, 8 explained by an open defect" in want[(TRUST, "trust-mutation")]
    assert want[(README, "readme-coverage")].endswith("**78.4% of individual returns** (range 77.0% to 80.1%)")
    assert want[(README, "readme-gates")].startswith("390 of the 407 refusal gates")
    assert want[(README, "readme-agreement")] == "compares 13,724,592 line values across 3,224 cases and finds no difference"
    assert "differences in 2 cases" in blocks({**sample, "agree": {**sample["agree"], "differing": 2}}, None)[(README, "readme-agreement")]
    assert want[(TRUST, "trust-engine-versions")].endswith("OpenTaxSolver 23.06 and UsTaxes 0.1.23")
    assert want[(README, "readme-properties")] == "9 stated invariants hold over 400 generated returns"
    assert blocks({**sample, "props": {"corpus": 400, "count": 9, "holding": 8}}, None)[(TRUST, "trust-properties")] \
        == "9 properties, 8 holding"
    assert "(2026-11-17)" in want[(README, "readme-second-family")]
    # The splice replaces only between the markers, and refuses missing or repeated markers.
    assert splice(f"a {start('x')}old{end('x')} b", "x", "new", "t") == f"a {start('x')}new{end('x')} b"
    for bad in ("no markers", f"{start('x')}{end('x')}{start('x')}{end('x')}", f"{end('x')}{start('x')}"):
        try:
            splice(bad, "x", "new", "t")
            raise AssertionError(f"splice accepted {bad!r}")
        except SystemExit:
            pass
    # Only the blocks' bodies are removed for the comparison of a run's change; the prose around them stays.
    a = f"x {start('n')}1{end('n')} y {start('m')}2{end('m')}"
    assert outside_blocks(a) == f"x {start('n')}{end('n')} y {start('m')}{end('m')}"
    assert outside_blocks(a) == outside_blocks(a.replace("1", "9"))
    assert outside_blocks(a) != outside_blocks(a.replace("y", "z"))
    # Releases: newest first by date and number, not by name order; the release commit may name the one before.
    tags = release_tags(["r2026.11.09.1", "draft-v2", "r2026.11.10.1", "r2026.11.09.2", "rx"])
    assert tags == ["r2026.11.10.1", "r2026.11.09.2", "r2026.11.09.1"], tags
    assert accepted_tags(tags, False) == ["r2026.11.10.1"]
    assert accepted_tags(tags, True) == ["r2026.11.10.1", "r2026.11.09.2"]
    assert accepted_tags([], False) == [None]
    # The parsers, on lines in the reports' formats.
    assert bugs("## BUG-0001 — a\n\n## BUG-0002 — b\n") == {"bugs": 2, "bug_max": 2}
    assert bug_open("Open: 70, of which 50 are covered by a row of `TASKS.md` and 20 by none.\n") == {"open": 70, "covered": 50}
    table = "| Id | Task | Source | Due when | Status |\n| --- |\n| T-001 | a | s | d | open |\n" \
            "| T-002 | b | s | d | done 2026-11-01 (abc) |\n| T-003 | c | s | d | in progress |\n"
    assert tasks_open(table) == 2
    ev = ("**Scoreboard.** Share of computed lines with at least one outside-family assertion: 559 of 2915 (19.2%). "
          "H (human source reading): 0, B (human worked values): 0, second-family M: 446, E: 223.")
    assert scoreboard(ev) == sample["score"], scoreboard(ev)
    fc = filer("**Estimated coverage: 78.4%** of returns. If the IRS-only categories overlapped the rest\n"
               "completely the figure would be 80.1%; if they overlapped nothing, 77.0%.\n",
               {"gates_mapped": ["a", "b"], "gates_unmeasured": ["c"]})
    assert fc == {"central": "78.4", "high": "80.1", "low": "77.0", "unmeasured": 1, "gates": 3}, fc
    assert coverage_gates("The data holds **407 refusal gates**: 354 tax situations the tool") == sample["gates"]
    report = ("| Metric | Value |\n| --- | --- |\n| Mutants | 10536 |\n| Surviving | 468 (450 provably) |\n"
              "| Mutation score (raw) | 95.6% |\n"
              "| Mutation score (mutants provably equivalent on every input excluded) | 99.8% |\n"
              "## Surviving — classified equivalent\n\n- `a` (x): y\n\n## Surviving — explained by an open defect\n\n"
              + "".join(f"- `m{i}` (x): BUG-0001\n" for i in range(8)) + "\n## Later\n\n- `z`\n")
    assert mutation(report, MUTATION) == mut, mutation(report, MUTATION)
    assert mutation(None, NY_MUTATION) is None
    agree = "| Cases | 3224 |\n| Fixture cases | 2824 |\n| Generated returns | 400 |\n| Line values compared | 13724592 |\n" \
            "| Cases with differences | 0 |\n"
    assert agreement(agree) == sample["agree"]
    eng = ("Cases: 1700 generated returns, single (x). Engines run locally; versions: PolicyEngine-US 2.49.4, "
           "Tax-Calculator 6.8.5, OpenTaxSolver 23.06 (package; v23.05), UsTaxes 0.1.23 (git d276c7241dc8, src).\n")
    assert engines(eng) == sample["engines"], engines(eng)
    props = ("Properties of spec 6.3 checked over 400 generated returns (fast-check).\n\n"
             "| Property | Statement | Cases | Applicable | Result |\n| --- | --- | --- | --- | --- |\n"
             "| tax_bounds | Line 16 is at most x | 400 | 65 | holds |\n| edu | y | 400 | 63 | fails |\n")
    assert properties(props) == {"corpus": 400, "count": 2, "holding": 1}, properties(props)
    assert coverage_rows("731 rows: 731 pass, 0 fail.\n") == sample["rows"]
    assert walked_returns({"cases": [{"walk": "full"}, {"walk": "full"}, {}]}) == 2
    sf = ("Summary: 133 form-kind pair(s) with logs from Claude and deepseek; ruled model-error noise 7.4% (277/3734 "
          "lines); 16 eligible, 117 pending; raw agreement 79.6%\n\nWritten by `tools/transcription/compare_families.py` "
          "on 2026-11-17 from the logs.\n")
    assert second_family(sf) == sample["second"], second_family(sf)
    assert completeness_forms([{"form": "a"}, {"form": "b"}, {"form": "a"}]) == 2
    assert citations("- anchors: 5772\n- anchors ruled: 53\n- quotes: 6386\n") == sample["cite"]
    assert opaque("0 of 4504 lines use `opaque` (share 0.0000)") == sample["opaque"]
    reg = "register:\n  entries:\n    - id: amb.a\n      x: 1\n    - id: amb.b\n    - id: amb.c\n"
    assert ambiguities(reg, ["  - id: l1\n    ambiguity: amb.a\n", "    ambiguity: 'amb.b'\n    ambiguity: amb.z\n"]) == (3, 2)
    try:
        scoreboard("Scoreboard: changed wording")
        raise AssertionError("scoreboard accepted a changed format")
    except SystemExit:
        pass
    print("doc_figures self-test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
