#!/usr/bin/env python3
"""The raw review evidence: the model requests and replies the review records rest on, tracked under reviews/raw/.

    raw_evidence.py              check (the check-all step raw_evidence): exit 1, naming each fault, when a review
                                 record names a raw file by its scratch path (.transcription/..., .classm/...), or
                                 names one under reviews/raw/ that is not in the tree a commit would hold
    raw_evidence.py --list       print every referenced raw path (a file, or a receipt base taking SUFFIXES), the
                                 record naming it first, and whether it is present, one per line; exit 0
    raw_evidence.py --self-test

Layout. A review tool writes the raw files its record names under reviews/raw/, at the path the file had below its
scratch folder: `.transcription/<p>` is `reviews/raw/transcription/<p>`, `.classm/<p>` is `reviews/raw/classm/<p>`
(EVIDENCE). The scratch folders, .transcription/ and .classm/, hold only what no record names (cost ledger, caches,
generated views, archives, dry-run previews); no check reads them. tools/transcription/raw_move.py moves the files a
record still names by a scratch path and rewrites those names.

What counts as a reference. The review records are the tracked (or untracked, not ignored) .md and .json files
under reviews/, except reviews/raw/ itself, adjudication notes (any adjudication/ folder) and findings files
(*.findings.md), which are prose. A path ending in "/" names a folder (as an archive kept in scratch), not a raw
file, and is left out. A record names a raw file by path (REF), and a transcription or render index
(<stem>.index.json under a transcription/ or render/ folder) names its whole-form receipt by its stem:
reviews/raw/transcription/<stem> (with `.render` for a render index). A receipt base is present when all three of
its files are (SUFFIXES).
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

EVIDENCE = "reviews/raw"
# scratch prefix -> evidence prefix
MAP = {".transcription/": f"{EVIDENCE}/transcription/", ".classm/": f"{EVIDENCE}/classm/"}
OLD_REF = re.compile(r"(\.(?:transcription|classm)/[A-Za-z0-9_./-]+)")
NEW_REF = re.compile(r"(reviews/raw/(?:transcription|classm)/[A-Za-z0-9_./-]+)")
SUFFIXES = (".prompt.txt", ".response.txt", ".meta.json")


def to_evidence(old):
    """`.transcription/<p>` -> `reviews/raw/transcription/<p>` (and .classm); None for any other path."""
    for a, b in MAP.items():
        if old.startswith(a):
            return b + old[len(a):]
    return None


def to_scratch(new):
    """The inverse of to_evidence: the scratch path a reviews/raw/ path had."""
    for a, b in MAP.items():
        if new.startswith(b):
            return a + new[len(b):]
    return None


def scratch_of(path, root=ROOT):
    """The absolute scratch counterpart of an absolute path under reviews/raw/ (for files that are not evidence, as
    dry-run previews, written beside where the evidence would go); any other path unchanged."""
    rel = os.path.relpath(os.path.abspath(path), os.path.abspath(root))
    old = to_scratch(rel.replace(os.sep, "/"))
    return os.path.join(root, old) if old else path


def is_record(rel):
    parts = rel.split("/")
    return (parts[0] == "reviews" and rel.endswith((".md", ".json")) and not rel.startswith(EVIDENCE + "/")
            and "adjudication" not in parts[:-1] and not rel.endswith(".findings.md"))


def tree_files(root, *pathspecs):
    """Paths, tracked or untracked and not ignored, that exist in root's working tree (tools/worktree_files.py);
    outside a git checkout (a self-test's folder), every file under the pathspecs."""
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True)
    if r.returncode == 0 and os.path.realpath(r.stdout.strip()) == os.path.realpath(root):
        import worktree_files
        return worktree_files.files(*pathspecs, cwd=root)
    out = []
    for spec in pathspecs or (".",):
        for dirpath, _, names in os.walk(Path(root) / spec):
            out += [os.path.normpath(os.path.relpath(os.path.join(dirpath, n), root)).replace(os.sep, "/") for n in names]
    return sorted(out)


def implicit(rel):
    """The whole-form receipt an index names by its stem, or None."""
    parts = rel.split("/")
    if len(parts) >= 2 and parts[-2] in ("transcription", "render") and parts[-1].endswith(".index.json") \
            and "store" not in parts:
        stem = parts[-1][:-len(".index.json")]
        return f"{EVIDENCE}/transcription/{stem}" + (".render" if parts[-2] == "render" else "")
    return None


def references(root=ROOT, records=None):
    """(new, old): {reviews/raw path: first record naming it} and {scratch path: first record naming it}."""
    root = Path(root)
    new, old = {}, {}
    for rel in records if records is not None else [f for f in tree_files(root, "reviews") if is_record(f)]:
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        for found, into in ((NEW_REF.findall(text), new), (OLD_REF.findall(text), old)):
            for m in found:
                m = m.rstrip(".")
                if not m.endswith("/"):
                    into.setdefault(m, rel)
        stem = implicit(rel)
        if stem:
            new.setdefault(stem, rel)
    return new, old


def members(ref, have):
    """The files a reference stands for, given `have` (a set of paths, or a predicate): the file itself, or the three
    files of a receipt base; None when neither is complete."""
    has = have if callable(have) else have.__contains__
    if has(ref):
        return [ref]
    files = [ref + s for s in SUFFIXES]
    return files if all(has(f) for f in files) else None


def check(root=ROOT, out=sys.stderr):
    root = Path(root)
    new, old = references(root)
    tree = set(tree_files(root, EVIDENCE))
    faults = []
    for ref, rec in sorted(old.items()):
        faults.append(f"{ref} (named by {rec}) is a scratch path: run tools/transcription/raw_move.py")
    for ref, rec in sorted(new.items()):
        if members(ref, tree) is None:
            on_disk = members(ref, lambda p: (root / p).is_file())
            why = ("is on disk but git-ignored or not in the tree" if on_disk else "is missing")
            faults.append(f"{ref} (named by {rec}) {why}")
    if faults:
        print(f"raw_evidence: {len(faults)} raw review file reference(s) the tree does not hold:", file=out)
        for f in faults[:40]:
            print(f"  {f}", file=out)
        if len(faults) > 40:
            print(f"  ... and {len(faults) - 40} more (raw_evidence.py --list)", file=out)
        return 1
    files = len({f for r in new for f in members(r, tree) or []})
    print(f"raw_evidence: {len(new)} raw references in the review records, {files} files, every one in the tree "
          f"under {EVIDENCE}/", file=out if out is not sys.stderr else sys.stdout)
    return 0


def listing(root=ROOT):
    root = Path(root)
    new, old = references(root)
    tree = set(tree_files(root, EVIDENCE))
    for ref, rec in sorted({**new, **old}.items()):
        state = "present" if members(ref, tree) else "scratch-path" if ref in old else "missing"
        print(f"{ref}\t{rec}\t{state}")
    return 0


# --- self-test -----------------------------------------------------------------------------------------

def self_test():
    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        sink = open(os.devnull, "w")
        def write(rel, text="x"):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text)
        write("reviews/2025/transcription/f1.index.json", '{"lines": []}')
        write("reviews/2025/questions/f1.json", '{"response": "reviews/raw/transcription/questions/f1.a.1.response.txt"}')
        write("reviews/2025/transcription/adjudication/f1.md", ".transcription/prose.txt\n")
        write("reviews/2025/completeness/r1.findings.md", ".transcription/prose2.txt\n")
        write("reviews/store/transcription/abc.md", "| receipt | reviews/raw/transcription/f1.lines-1 |\n"
              "kept in .transcription/archive/before-x/ and reviews/raw/transcription/questions/.\n")
        for s in SUFFIXES:
            write("reviews/raw/transcription/f1" + s)
            write("reviews/raw/transcription/f1.lines-1" + s)
        write("reviews/raw/transcription/questions/f1.a.1.response.txt")
        new, old = references(root)
        assert set(new) == {"reviews/raw/transcription/f1", "reviews/raw/transcription/questions/f1.a.1.response.txt",
                            "reviews/raw/transcription/f1.lines-1"}, new
        assert not old, "prose is not a record, and a folder is not a raw file: " + str(old)
        assert check(root, out=sink) == 0, "everything present"
        (root / "reviews/raw/transcription/f1.lines-1.meta.json").unlink()
        assert check(root, out=sink) == 1, "a receipt base missing one of its three files"
        write("reviews/raw/transcription/f1.lines-1.meta.json")
        write("reviews/2025/classm/f1.rulings.json", '{"note": "see .classm/classm.f1.1.prompt.txt."}')
        assert check(root, out=sink) == 1, "a scratch path in a record"
        assert references(root)[1] == {".classm/classm.f1.1.prompt.txt": "reviews/2025/classm/f1.rulings.json"}
        assert to_evidence(".classm/a/b.txt") == "reviews/raw/classm/a/b.txt" and to_evidence("x/.y") is None
        assert to_scratch("reviews/raw/transcription/ny/q.txt") == ".transcription/ny/q.txt"
        assert scratch_of(str(root / "reviews/raw/classm/c.1"), root) == str(root / ".classm/c.1")
        assert implicit("reviews/ny/2025/render/ny_it201.index.json") == "reviews/raw/transcription/ny_it201.render"
        assert implicit("reviews/store/render/x.index.json") is None
        sink.close()
    print("raw_evidence self-test: references (records, implicit receipts, prose and folders left out), check (present, a receipt "
          "missing a file, a scratch path), path mapping ok")
    return 0


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if argv == ["--list"]:
        return listing()
    if argv:
        raise SystemExit(__doc__)
    return check()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
