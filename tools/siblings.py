#!/usr/bin/env python3
"""List the fix-sibling set of changed lines, and the ripple of a new input.

A fix-sibling is another line or question that shares the changed rule but was not changed:
a reader of the same input or gate (through helper lines), a predicate testing the same enum
value, a line or question whose citation anchors the same (document, page, heading), or, for
a line the form data states twice (Form 8863 Part III: person.edu* and dependent.edu*), its twin, as
tools/check_twins.py pairs them. The
2026-10-29 root-cause analysis (P3) found nine bugs where the reported instance was fixed and
its siblings were not.

    siblings.py <line id> [<line id> ...]      print the sibling set
    siblings.py --input <input id>              print where a new input must be added
    siblings.py --check                         validate the bug entries' Siblings checked field
    siblings.py --self-test

`--check` requires every new bug entry (BUG-0290 onward, and every pending entry in bug_pending/)
that has a Fix field to name its Fix lines and the generated Siblings checked set; it does not
grandfather older entries. A pending entry is measured from the commit before the one that added
its file on this line of history, or from HEAD while the file is uncommitted.
The review-refresh half of T-150 (fail check-all when a sibling form's logs were not rerun)
is `--reviews-since <rev>`: it reports sibling forms with no review log changed since <rev>. In `--check`, a changed
transcription or render log refreshes a sibling form, and a sibling form whose review logs all answer its current
subject (the once-per-round guard's test) needs no refresh; a changed class M log refreshes the sibling lines the form's
transcription review does not compare (helper lines, which only class M reviews). The review refresh is checked only
for the entries the tree under test adds or changes over HEAD (an inventory entry HEAD lacks, a pending file that is
new or differs from HEAD's), measured from HEAD; an entry already committed keeps the verdict of the commit that
added it, so a later change to another form does not make its sibling forms due again. So does an entry that a merge
being concluded (MERGE_HEAD) assigns from a pending file one of its parents committed. An entry under test is due only
when the tree changes a form of the year that defines one of its Fix lines: another entry's form change in the same
commit does not make its sibling forms due. Changes are those of the tree a check-all green record names (the working
tree, untracked files included: tools/worktree_files.py), so a run before `git add` judges what the commit will hold.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from taxyear import Y  # noqa: E402
import citations  # noqa: E402
import check_twins  # noqa: E402
import worktree_files  # noqa: E402

CANON = ROOT / "canonical" / Y
BUGS = Path(os.environ.get("SIBLINGS_BUGS", ROOT / "BUG_INVENTORY.md"))
PENDING = BUGS.parent / "bug_pending"
ENTRY_RE = re.compile(r"^## (BUG-(\d{4})) — (.*)$", re.M)
PENDING_RE = re.compile(r"^## (BUG-NEW-[a-z0-9-]+) — (.*)$", re.M)
REQUIRED_FROM = 290
TWINS = check_twins.read_config()


def load_docs():
    docs = {}
    for path in sorted(CANON.glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        doc = raw.get("form") or raw.get("def")
        if doc:
            docs[doc["id"]] = doc
    return docs


def walk_strings(value, out):
    if isinstance(value, str):
        out.append(value)
    elif isinstance(value, dict):
        for v in value.values():
            walk_strings(v, out)
    elif isinstance(value, list):
        for v in value:
            walk_strings(v, out)


def line_refs(docs, line):
    """Strings in the line's expression or refusal gates that name a line in these documents."""
    raw = []
    walk_strings(line.get("expr"), raw)
    for refusal in line.get("refuses") or []:
        if refusal.get("when"):
            raw.append(refusal["when"])
    return sorted({r for r in raw if any(r in d.get("_ids", set()) for d in docs.values())})


def index(docs):
    ids = {}
    for doc in docs.values():
        doc["_ids"] = {line["id"] for line in doc.get("lines", [])}
        for line in doc.get("lines", []):
            ids[line["id"]] = (doc, line)
    return ids


def readers(docs, ids):
    out = {}
    for doc in docs.values():
        for line in doc.get("lines", []):
            for ref in line_refs(docs, line):
                out.setdefault(ref, set()).add(line["id"])
    return out


def leaves(docs, ids, target, seen=None):
    """The input or gate lines a changed line directly reads.

    A rule input is its own leaf. A computed line contributes the input and gate lines it
    reads; recursing through every computed operand would pull in unrelated inputs and the
    whole return, which is not a sibling set."""
    if target not in ids:
        return {target}
    doc, line = ids[target]
    if (line.get("expr") or {}).get("op") == "input" or line.get("printed") in ("(gate)", "(screen)"):
        return {target}
    out = set()
    for ref in line_refs(docs, line):
        if ref in ids and ids[ref][0] is doc:
            ref_line = ids[ref][1]
            if (ref_line.get("expr") or {}).get("op") == "input" or ref_line.get("printed") in ("(gate)", "(screen)"):
                out.add(ref)
    return out or {target}


def edu_twin(ids, target):
    """The line stated a second time for the other kind of student, if `target` has one: Form 8863 Part III is
    written for a person on the return (person.edu*) and for a dependent (dependent.edu*). The pairing is the one
    tools/check_twins.py compares (reviews/<year>/twins.json), which keeps the two statements in step."""
    twin = check_twins.twin_of(target, TWINS)
    return twin if twin in ids else None


def siblings_of(docs, ids, target, reader_map):
    found = set()
    for leaf in leaves(docs, ids, target):
        found |= reader_map.get(leaf, set())
    twin = edu_twin(ids, target)
    if twin:
        found.add(twin)
    found.discard(target)
    return found


def enum_predicates(docs, ids, target):
    """(line id, compared constant) for every test that compares `target` to a constant."""
    out = []
    def walk(value, owner):
        if isinstance(value, dict):
            if value.get("op") == "test":
                for key in ("eq", "ne", "lt", "le", "gt", "ge"):
                    pair = value.get(key)
                    if isinstance(pair, list) and len(pair) == 2:
                        for a, b in (pair, pair[::-1]):
                            if a == target and isinstance(b, dict) and "const" in b:
                                out.append((owner, str(b["const"])))
            for v in value.values():
                walk(v, owner)
        elif isinstance(value, list):
            for v in value:
                walk(v, owner)
    for doc in docs.values():
        for line in doc.get("lines", []):
            walk(line.get("expr"), line["id"])
            for refusal in line.get("refuses") or []:
                walk(refusal.get("when"), line["id"])
    return sorted(set(out))


def anchors(line):
    out = set()
    cites = [line.get("cite")] + [r.get("cite") for r in line.get("refuses") or []]
    for cite in cites:
        if not cite or not cite.get("doc") or not cite.get("locator"):
            continue
        try:
            for doc, pages, anchor, _quotes, _span in citations.segments(cite["doc"], cite["locator"]):
                if pages and anchor:
                    out.add((doc, tuple(pages), anchor))
        except Exception:
            continue
    return out


def anchor_index(docs):
    out = {}
    for doc in docs.values():
        for line in doc.get("lines", []):
            for key in anchors(line):
                out.setdefault(key, set()).add(line["id"])
    questions = []
    for path in sorted((ROOT / "interview" / Y).glob("questions.yaml")):
        import yaml
        bank = yaml.safe_load(path.read_text(encoding="utf-8"))
        for q in (bank.get("bank") or {}).get("questions") or []:
            cite = q.get("cite")
            if not cite or not cite.get("locator"):
                continue
            try:
                for doc, pages, anchor, _quotes, _span in citations.segments(cite.get("doc", ""), cite["locator"]):
                    if pages and anchor:
                        out.setdefault((doc, tuple(pages), anchor), set()).add(f"question:{q['input']}")
            except Exception:
                continue
    return out


def print_set(title, ids, limit):
    ids = sorted(ids)
    print(f"\n{title} ({len(ids)})")
    for item in ids[:limit]:
        print(f"  {item}")
    if len(ids) > limit:
        print(f"  ... and {len(ids) - limit} more")


def report(docs, ids, targets, anchor_map, limit):
    reader_map = readers(docs, ids)
    for target in targets:
        if target not in ids:
            print(f"{target}: not a line in canonical/{Y}")
            continue
        doc, line = ids[target]
        print(f"\n## {target} — {line.get('label', '')}")
        found = {}
        found["readers"] = siblings_of(docs, ids, target, reader_map)
        found["enum values"] = {f"{owner} = {value}" for owner, value in enum_predicates(docs, ids, target)}
        target_anchors = anchors(line)
        anchor_hits = set()
        for key in target_anchors:
            anchor_hits |= anchor_map.get(key, set())
        found["same anchor"] = anchor_hits - {target}
        print_set("(a) lines that read it, through helpers (and its Form 8863 Part III twin)", found["readers"], limit)
        print_set("(c) predicates testing the same enum values", found["enum values"], limit)
        print_set("(b) lines and questions anchored on the same doc/page/heading", found["same anchor"], limit)


def input_ripple(key):
    """Where a new input must be added: forms, questions, fixtures, generators, contracts."""
    stem = key.split("[")[0]
    paths = [
        ("forms", ROOT / "forms" / Y),
        ("interview", ROOT / "interview" / Y),
        ("fixtures", ROOT / "fixtures" / Y),
        ("generator", ROOT / "engine" / "src" / "generate.ts"),
        ("engine cases", ROOT / "tools" / "engines" / "generate_cases.py"),
        ("input contracts", ROOT / "tools" / "transcription" / "input_contracts"),
        ("classm jobs", ROOT / ".classm"),
    ]
    print(f"Ripple for {key!r} (search stem {stem!r}):")
    for label, path in paths:
        hits = []
        files = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file()) if path.exists() else []
        for file in files:
            try:
                text = file.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if stem in text:
                hits.append(str(file.relative_to(ROOT)))
        print(f"  {label:14} {len(hits):4} file(s)" + (": " + ", ".join(hits[:4]) + (" ..." if len(hits) > 4 else "") if hits else ""))
    print("  checklist: form line + input question + interview profile + its default in fixtures/<year>/defaults.json")
    print("             (the build fails without one) + engine/src/generate.ts (drawn unless excluded there) +")
    print("             tools/engines/generate_cases.py + input_contracts + classm jobs")


def entry_fields(body):
    fields = {}
    for field in ("Fix", "Fix lines", "Siblings checked"):
        hit = re.search(rf"^- \*\*{re.escape(field)}:\*\* (.*)$", body, re.M)
        if hit:
            fields[field] = hit.group(1).strip()
    return fields


def bug_entries():
    """(id, number, title, fields) per inventory entry, then per pending entry (number None)."""
    text = BUGS.read_text(encoding="utf-8")
    marks = list(ENTRY_RE.finditer(text))
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        yield m.group(1), int(m.group(2)), m.group(3), entry_fields(text[m.end():end])
    for f in sorted(PENDING.glob("*.md")) if PENDING.is_dir() else []:
        pending = f.read_text(encoding="utf-8")
        m = PENDING_RE.search(pending)
        if m:
            yield m.group(1), None, m.group(2), entry_fields(pending[m.end():])


def checked_ids(text):
    """The line ids a field names, in backquotes or as bare dotted ids. A field that names no id ("None")
    is empty; the word "none" in a field that names ids does not empty it."""
    if not text:
        return set()
    return set(re.findall(r"`([a-zA-Z0-9_.\[\]-]+)`", text)) | set(re.findall(r"\b([a-z][a-zA-Z0-9_]*(?:\.[a-zA-Z0-9_]+)+)\b", text))


def entry_base(bug, head_text):
    """The revision the entry's change is measured from: HEAD for an uncommitted entry,
    else the parent of the commit that added it (for a pending entry, its file). The search follows
    first parents and diffs a merge against its first parent, so an entry is attributed to the commit
    that brought it onto this line of history: the merge that assigned a branch's pending entries,
    rather than the branch commit that recorded them. It matches the heading line itself (-G anchored at the line start), not the
    heading's text anywhere, which a later entry may quote."""
    if bug.startswith("BUG-NEW-"):
        name = bug[len("BUG-NEW-"):]
        rel = str((PENDING / f"{name}.md").relative_to(ROOT))
        if subprocess.run(["git", "cat-file", "-e", f"HEAD:{rel}"], capture_output=True, check=False).returncode:
            return "HEAD"
        out = subprocess.run(["git", "log", "-1", "-s", "--first-parent", "--diff-merges=first-parent",
                              "--diff-filter=A", "--format=%H", "--", rel],
                             capture_output=True, text=True, check=False).stdout.strip()
        return f"{out}^" if out else "HEAD"
    if f"## {bug} " not in head_text:
        return "HEAD"
    out = subprocess.run(["git", "log", "-1", "-s", "--first-parent", "--diff-merges=first-parent",
                          "--format=%H", "-G", f"^## {bug} ", "--",
                          str(BUGS.relative_to(ROOT))], capture_output=True, text=True, check=False).stdout.strip()
    return f"{out}^" if out else "HEAD"


def merge_verdicts():
    """The ids a merge being concluded in this worktree (MERGE_HEAD) assigns to pending entries its parents committed:
    each such entry already had the verdict of the commit that added its file, as a committed entry keeps it. Empty
    unless the working inventory is exactly what tools/new_bug.py --assign appends for those entries."""
    import check_bug_inventory as inventory
    if BUGS.resolve() != (ROOT / "BUG_INVENTORY.md").resolve():
        return set()
    heads = inventory.merge_heads()
    if not heads:
        return set()
    parents = [inventory.state_at(p) for p in ["HEAD", *heads]]
    return merge_assigned(BUGS.read_text(encoding="utf-8"), parents, inventory.working_pending())


def merge_assigned(inv, parents, working):
    """The ids `inv` gives the pending entries of `parents` (each (inventory text, {name: text})) that `working`
    (the tree's pending files) no longer holds, when `inv` is exactly their assignment; else none."""
    import check_bug_inventory as inventory
    offered = {}
    for _, pending in parents:
        offered.update(pending)
    longest = max((p_inv or "" for p_inv, _ in parents), key=len)
    want, mapping = inventory.assign(longest, {n: t for n, t in offered.items() if n not in working})
    return set(mapping.values()) if inv == want else set()


def under_test(bug, base):
    """Whether the tree under test adds or changes the entry over HEAD: an entry measured from HEAD (not committed),
    or a committed pending entry whose file the working tree changes."""
    if base == "HEAD":
        return True
    if not bug.startswith("BUG-NEW-"):
        return False  # the inventory is append-only: a committed entry is unchanged
    rel = str((PENDING / f"{bug[len('BUG-NEW-'):]}.md").relative_to(ROOT))
    return bool(changed_paths("HEAD", rel))


def missing_siblings(fix, siblings, checked):
    """The generated siblings a Siblings checked field omits. A fix's own lines are not siblings of one
    another: a fix of two lines that read each other need not list either."""
    return siblings - fix - checked


def review_logs_due(siblings, logged_forms, year_forms_changed, ids=None, classm_forms=frozenset(),
                    transcribed=lambda line: True, current=lambda form: False):
    """The sibling forms whose review log is due but did not change since the entry's base. None is due
    when the change since the base touched no form of the year that defines one of the entry's Fix lines
    (`year_forms_changed` false; the fix is written, for example, as next year's operations in changes/<year>/,
    or another entry of the same commit changed another form): no line the entry's fix names has changed. A line's form is the document
    that defines it (`ids`, from index()), which a line id's prefix need not name (tcw defines mfj.*). A form's
    changed transcription or render log refreshes all its sibling lines; its changed class M log refreshes the
    sibling lines its transcription review does not compare (`transcribed` is false: helper lines, whose only line
    review is class M). A form whose review logs all answer its current subject (`current`, reviews_current) is not
    due: the change left what its reviews read unchanged, so a refresh would send the same requests again."""
    if not year_forms_changed:
        return []
    def form(target):
        return ids[target][0]["id"] if ids and target in ids else target.split(".")[0]
    due = {form(t) for t in siblings if form(t) not in logged_forms
           and not (form(t) in classm_forms and not transcribed(t))}
    return sorted(f for f in due if not current(f))


REFRESH_KINDS = ("transcription", "render", "classm")


def reviews_current(form, kinds=REFRESH_KINDS):
    """True when `form` has a review log of at least one of `kinds` and every such log answers the form's current
    subject (the once-per-round guard's test, rerun_all.answered); False when any is stale, unreadable or none exists."""
    sys.path.insert(0, str(ROOT / "tools" / "transcription"))
    import families
    import review_store
    import rulings
    import subjects
    have = 0
    for kind in kinds:
        try:
            if not rulings.has_log(kind, form, families.DEFAULT):
                continue
            have += 1
            state = review_store.state(kind, form, families.DEFAULT, Y)
            if state is review_store.NO_INDEX:
                state = subjects.log_state(kind, form, Y, rulings.read_log(kind, form, families.DEFAULT))
        except Exception:  # a log or document the subject code cannot read is treated as stale
            return False
        if state is not None:
            return False
    return have > 0


def transcribed_lines(form):
    """The line ids the transcription review of `form` compares as the form is now (transcribe.line_keys)."""
    sys.path.insert(0, str(ROOT / "tools" / "transcription"))
    import transcribe
    return {i for _, i in transcribe.line_keys(transcribe.load_form(form))}


def line_ids_at(rev):
    """Line ids declared in the year's forms at revision `rev`."""
    out = subprocess.run(["git", "grep", "-h", "-o", "-E", r"- id: [A-Za-z0-9_.]+", rev, "--", f"forms/{Y}"],
                         capture_output=True, text=True, check=False).stdout
    return {line.split("id: ", 1)[1] for line in out.splitlines() if "id: " in line}


_TREE = []


def changed_paths(rev, *pathspecs):
    """The paths under `pathspecs` that differ between `rev` and the tree a green record names (the working tree,
    untracked files included, ignored files excluded)."""
    if not _TREE:
        _TREE.append(worktree_files.tree(cwd=ROOT))
    out = subprocess.run(["git", "diff-tree", "-r", "--no-renames", "--name-only", rev, _TREE[0], "--", *pathspecs],
                         cwd=ROOT, capture_output=True, text=True, check=False).stdout
    return [p for p in out.splitlines() if p]


def changed_year_forms(rev, ids):
    """The documents of the year whose form file (forms/<year>/<doc>.yaml) changed since `rev`, or None when a
    changed path there names no document now defined (a removed or renamed file): then every entry is due."""
    out = set()
    known = {doc["id"] for doc, _ in ids.values()}
    for path in changed_paths(rev, f"forms/{Y}"):
        p = Path(path)
        if p.suffix != ".yaml" or p.parent.as_posix() != f"forms/{Y}" or p.stem not in known:
            return None
        out.add(p.stem)
    return out


def entry_touched(fix, changed_forms, ids):
    """Whether the change touches a form of the year defining one of the entry's Fix lines (`changed_forms` from
    changed_year_forms; None, an unattributable change, touches every entry)."""
    if changed_forms is None:
        return True
    return any((ids[t][0]["id"] if ids and t in ids else t.split(".")[0]) in changed_forms for t in fix)


def changed_logs(base, kinds=("transcription", "render")):
    """The forms with a review log of one of `kinds` changed since `base` (working tree included)."""
    forms = set()
    for path in changed_paths(base, *(f"reviews/{y}{k}" for k in kinds for y in (f"{Y}/", f"ny/{Y}/"))):
        name = Path(path).name
        if name.endswith(".index.json"):  # a review in the review store (tools/transcription/review_store.py)
            stem = name[:-len(".index.json")]
        elif name.endswith(".md"):  # a review log committed before the store
            stem = name[:-3]
        else:
            continue
        if stem.endswith(".deepseek"):
            stem = stem[: -len(".deepseek")]
        forms.add(stem.split(".")[0])
    return forms


def renamed():
    """A name as it is now, through the map of ids renamed since an entry was written (tools/year_free_names.json):
    the inventory is append-only, so an entry keeps the names its lines had when it was written, and review logs keep
    the names of the documents they reviewed. Returns the translation of a set of line ids and of a set of documents."""
    path = ROOT / "tools" / "year_free_names.json"
    renames = json.loads(path.read_text())["renames"] if path.exists() else {}
    lines = {old: r["to"] for old, r in renames.items() if r.get("kind") != "document"}
    documents = {old: r["to"] for old, r in renames.items() if r.get("kind") == "document"}

    def now(name):
        if name in lines:
            return lines[name]
        doc, dot, rest = name.partition(".")
        return f"{documents[doc]}.{rest}" if dot and doc in documents else name
    return (lambda names: {now(n) for n in names}), (lambda docs: {documents.get(d, d) for d in docs})


def ever_declared(line_id):
    """Whether some revision of the year's forms or defs declared `line_id` (a line since removed, not a typo)."""
    out = subprocess.run(["git", "log", "-1", "--format=%H", "-S", f"id: {line_id}", "--", "forms", "defs"],
                         capture_output=True, text=True, check=False).stdout.strip()
    return bool(out)


def unknown_siblings(checked, ids, existed_then):
    """Split the Siblings checked ids that name no line of the year now into those removed since the entry was
    written (they were lines at its base: a committed entry, `existed_then` the ids at its base) and those unknown.
    A removed line cannot regress, so it is reported, not failed; a pending entry (no base) has none removed."""
    gone = checked - ids
    removed = gone & existed_then if existed_then is not None else set()
    return removed, gone - removed


def check(docs, ids):
    reader_map = readers(docs, ids)
    current, current_docs = renamed()
    problems = []
    notes = []
    head_text = subprocess.run(["git", "show", "HEAD:BUG_INVENTORY.md"], capture_output=True, text=True, check=False).stdout
    logged = {}
    classm_logged = {}
    transcribed = {}

    def is_transcribed(line):
        form = ids[line][0]["id"] if line in ids else line.split(".")[0]
        if form not in transcribed:
            try:
                transcribed[form] = transcribed_lines(form)
            except Exception:  # a form the transcription tools cannot load: its class M log refreshes nothing
                transcribed[form] = None
        return transcribed[form] is None or line in transcribed[form]
    existed = {}
    year_forms_changed = {}
    current_forms = {}

    def is_current(form):
        if form not in current_forms:
            current_forms[form] = reviews_current(form)
        return current_forms[form]
    assigned_by_merge = merge_verdicts()
    for bug, number, title, fields in bug_entries():
        if (number is not None and number < REQUIRED_FROM) or "Fix" not in fields:
            continue
        if "Fix lines" not in fields:
            problems.append(f"{bug}: has a Fix field but no '- **Fix lines:**' list")
            continue
        if "Siblings checked" not in fields:
            problems.append(f"{bug}: has a Fix field but no '- **Siblings checked:**' field")
            continue
        fix = current(checked_ids(fields["Fix lines"])) & set(ids)
        if not fix:
            problems.append(f"{bug}: Fix lines names no line in canonical/{Y}")
            continue
        siblings = set()
        for target in fix:
            siblings |= siblings_of(docs, ids, target, reader_map)
        checked = current(checked_ids(fields["Siblings checked"]))
        base = entry_base(bug, head_text)
        if base != "HEAD" and base not in existed:
            existed[base] = current(line_ids_at(base[:-1]))
        removed, unknown = unknown_siblings(checked, set(ids), None if base == "HEAD" else
                                            {i for i in checked - set(ids) if ever_declared(i)})
        if removed:
            notes.append(f"{bug}: Siblings checked names line(s) removed since the fix: {', '.join(sorted(removed))}")
        if unknown:
            problems.append(f"{bug}: Siblings checked names unknown line(s): {', '.join(sorted(unknown))}")
        missing = missing_siblings(fix, siblings, checked)
        if base != "HEAD":
            # A committed entry cannot be edited (the inventory is append-only), so a sibling
            # line added after it was written is not counted against it.
            missing &= existed[base]
        if missing:
            problems.append(f"{bug}: Siblings checked omits {len(missing)} generated sibling(s): "
                            f"{', '.join(sorted(missing)[:8])}{' ...' if len(missing) > 8 else ''}")
        if not under_test(bug, base) or bug in assigned_by_merge:
            continue
        base = "HEAD"
        if base not in logged:
            logged[base] = current_docs(changed_logs(base))
        if base not in year_forms_changed:
            year_forms_changed[base] = changed_year_forms(base, ids)
        if base not in classm_logged:
            classm_logged[base] = current_docs(changed_logs(base, ("classm",)))
        unrefreshed = review_logs_due(siblings, logged[base], entry_touched(fix, year_forms_changed[base], ids), ids,
                                      classm_logged[base], is_transcribed, is_current)
        if unrefreshed:
            problems.append(f"{bug}: no review log changed since {base} for sibling form(s): "
                            f"{', '.join(unrefreshed)}")
    for n in notes:
        print(f"siblings: {n} (a deleted line cannot regress; not a failure)")
    if problems:
        print("siblings: bug-entry problems", file=sys.stderr)
        for p in problems:
            print(f"  {p}", file=sys.stderr)
        return 1
    print(f"siblings: bug entries from BUG-{REQUIRED_FROM:04d} with a Fix field name their generated siblings")
    return 0


def reviews_since(docs, ids, rev):
    """Report sibling forms whose transcription or render logs did not change since `rev`."""
    reader_map = readers(docs, ids)
    forms = set()
    for target in ids:
        forms.add(target.split(".")[0])
    changed = "\n".join(changed_paths(rev))
    refreshed = set(re.findall(r"reviews/\d+/(?:transcription|render)/[^/]*?([a-z0-9_]+)(?:\.deepseek)?(?:\.index\.json|\.md)", changed))
    missing = sorted(f for f in forms if f not in refreshed)
    if missing:
        print(f"siblings: no review log changed since {rev} for: {', '.join(missing)}", file=sys.stderr)
        return 1
    print(f"siblings: every sibling form has a review log changed since {rev}")
    return 0


def self_test(docs, ids):
    reader_map = readers(docs, ids)
    eic = siblings_of(docs, ids, "sa.dependent", reader_map)
    assert "eic.step4_dependent" in eic, "sa.dependent should reach eic.step4_dependent"
    assert "sa.standard_amount" in eic, "sa.dependent should reach sa.standard_amount"
    assert "dependent.edu_line31" in siblings_of(docs, ids, "person.edu_line31", reader_map), "person.edu_line31's twin"
    assert "person.edu" in siblings_of(docs, ids, "dependent.edu", reader_map), "dependent.edu's twin"
    assert edu_twin(ids, "person.educator_expenses") is None and edu_twin(ids, "person.edu_kid") is None, "no twin"
    assert any(q for q in anchor_index(docs).values() if any(x.startswith("question:") for x in q)), "question anchors"
    assert "household.community_property" in anchor_index(docs).get(
        ("i1040gi", (23,), "Community Property States"), set()), "f1040.line1a's community-property anchor"
    assert checked_ids("None") == set() and checked_ids("None generated (generated by the sibling tool)") == set(), "an empty field"
    assert checked_ids("`a.b` (reads none of c.d's inputs)") == {"a.b", "c.d"}, "the word none does not empty a field"
    assert missing_siblings({"a.x", "a.y"}, {"a.y", "b.z"}, {"b.z"}) == set(), "a fix's own lines are not siblings to list"
    assert missing_siblings({"a.x"}, {"a.y", "b.z"}, {"b.z"}) == {"a.y"}, "an omitted sibling"
    assert review_logs_due({"a.x", "b.y"}, {"a"}, True) == ["b"], "a sibling form's log is due after a form change"
    assert review_logs_due({"a.x", "b.y"}, set(), False) == [], "no log is due when no form of the year changed"
    tcw = {"mfj.result": ({"id": "tcw"}, {}), "hoh.result": ({"id": "tcw"}, {})}
    assert review_logs_due({"mfj.result", "hoh.result", "b.y"}, {"tcw"}, True, tcw) == ["b"], \
        "a line whose id prefix is not a form is due under the document that defines it"
    assert review_logs_due({"mfj.result"}, set(), True, tcw) == ["tcw"], "its document's log is the one due"
    helper = lambda line: line != "b.helper"  # noqa: E731  (b.helper is reviewed by class M only)
    assert review_logs_due({"a.x", "b.helper"}, {"a"}, True, None, {"b"}, helper) == [], \
        "a changed class M log refreshes a sibling line only class M reviews"
    assert review_logs_due({"a.x", "b.y"}, {"a"}, True, None, {"b"}, helper) == ["b"], \
        "a changed class M log does not refresh a sibling line the transcription review compares"
    assert review_logs_due({"b.helper", "b.y"}, set(), True, None, {"b"}, helper) == ["b"], \
        "a form is due while any of its sibling lines is not refreshed"
    assert review_logs_due({"b.helper"}, set(), True, None, set(), helper) == ["b"], "no changed log refreshes nothing"
    assert review_logs_due({"a.x", "b.y", "c.z"}, set(), True, current=lambda form: form == "b") == ["a", "c"], \
        "a sibling form whose logs answer its current subject is not due: a refresh would repeat the same requests"
    assert "person.one" in transcribed_lines("person") and "person.bonus_all" not in transcribed_lines("person"), \
        "person.bonus_all is a helper the transcription review does not compare"
    assert entry_touched({"a.x"}, {"a"}, None) and not entry_touched({"a.x"}, {"b"}, None), \
        "an entry is due only when a form defining one of its Fix lines changed, not another entry's form"
    assert entry_touched({"mfj.result"}, {"tcw"}, tcw), "a Fix line's form is the document that defines it"
    assert entry_touched({"a.x"}, None, None), "an unattributable form change makes every entry due"
    assert not entry_touched({"a.x"}, set(), None), "no form changed"
    assert unknown_siblings({"a.x", "a.gone", "a.typo"}, {"a.x"}, {"a.x", "a.gone"}) == ({"a.gone"}, {"a.typo"}), \
        "a sibling line removed since a committed entry was written is reported, not failed; an unknown one fails"
    assert unknown_siblings({"a.gone"}, {"a.x"}, None) == (set(), {"a.gone"}), "a pending entry's unknown line fails"
    assert under_test("BUG-0001", "HEAD") and under_test("BUG-NEW-" + "x-01", "HEAD"), "an uncommitted entry is under test"
    assert not under_test("BUG-0001", "abc^"), "a committed inventory entry keeps its commit's verdict"
    assert not under_test("BUG-NEW-" + "no-such-entry-99", "abc^"), "a committed pending file the tree leaves unchanged"
    import check_bug_inventory as inventory
    n_ = "BUG-" + "NEW-"
    base = "# Bug inventory\n\n---\n\n## BUG-0001 — one\n\n- **Fix:** x\n"
    lane = {"lane-a-01": f"## {n_}lane-a-01 — from a\n\n- **Symptom:** s\n"}
    merged, _ = inventory.assign(base, lane)
    assert merge_assigned(merged, [(base, {}), (base, lane)], {}) == {"BUG-0002"}, \
        "an entry a merge assigns from a parent's committed pending file keeps that commit's verdict"
    assert merge_assigned(merged + "\n## BUG-0003 — mine\n", [(base, {}), (base, lane)], {}) == set(), \
        "an inventory that is not exactly the assignment exempts nothing"
    assert merge_assigned(base, [(base, {}), (base, lane)], lane) == set(), "a pending entry kept is not assigned"
    if check(docs, ids) != 0:
        raise SystemExit("siblings self-test: bug-entry check failed")
    print("siblings self-test: ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("lines", nargs="*", help="line ids whose sibling set to list")
    ap.add_argument("--input", help="input id whose ripple to list")
    ap.add_argument("--check", action="store_true", help="validate the bug entries' Siblings checked field")
    ap.add_argument("--reviews-since", metavar="REV", help="report sibling forms with no review log changed since REV")
    ap.add_argument("--limit", type=int, default=40, help="maximum ids printed per section (default 40)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    docs = load_docs()
    ids = index(docs)
    if a.self_test:
        self_test(docs, ids)
        return
    if a.input:
        input_ripple(a.input)
        return
    if a.check:
        raise SystemExit(check(docs, ids))
    if a.reviews_since:
        raise SystemExit(reviews_since(docs, ids, a.reviews_since))
    if not a.lines:
        ap.error("give at least one line id, or --input, --check or --self-test")
    report(docs, ids, a.lines, anchor_index(docs), a.limit)


if __name__ == "__main__":
    main()
