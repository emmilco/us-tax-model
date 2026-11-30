#!/usr/bin/env python3
"""Move the raw review files the review records name from scratch into the tracked reviews/raw/, and rewrite the
names (tools/transcription/raw_evidence.py describes the layout and what counts as a reference).

    raw_move.py [--check] [--prefer-scratch PATH...] [--prefer-evidence PATH...]
    raw_move.py --self-test

For every raw file a review record names, by its scratch path (`.transcription/<p>`, `.classm/<p>`), by its
reviews/raw/ path, or by an index's stem (the whole-form receipt), the file is copied from scratch to its place
under reviews/raw/ when that copy is missing. The scratch copy is left where it is (scratch may be deleted at any
time). Then every scratch-path name of a file that is now under reviews/raw/ is rewritten to the reviews/raw/ path
in the files under reviews/ (the records and the adjudication notes and findings beside them), never in the raw
files themselves, which are byte-exact records of what was sent and returned. Files outside reviews/ are left as
they are: the bookkeeping (the bug inventory is append-only) and the dated records are testimony of what was
written at the time, and their scratch paths keep naming the scratch copies. A name of a file that is in neither place is reported as lost and left as
it is (raw_evidence.py then fails on it).

When both copies exist and differ (a review run by a tool that still wrote to scratch, after the file was first
moved), the copy the record answers is taken: for a receipt base, the one whose prompt's sha256 is among the hashes
the naming records hold (an index together with the store records it names); for a single file, none can be told
apart, so it is a conflict. A conflict refuses the whole run before anything is written, unless the file (or receipt
base) is named after --prefer-scratch or --prefer-evidence (repository-relative, either path form).

Idempotent: a second run finds nothing to copy and nothing to rewrite. Safe on a partial tree: a reference whose
files are in neither place is only reported; nothing is deleted.

--check: write nothing; exit 1 when anything would be copied or rewritten, or a conflict or lost file is found.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import raw_evidence as E  # noqa: E402

ROOT = E.ROOT
TEXT = (".md", ".json", ".jsonl", ".txt", ".yaml", ".yml", ".tsv", ".csv")
HEX = re.compile(r"\b[0-9a-f]{64}\b")


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expected_hashes(root, recs):
    """Every 64-hex string in the naming records and in the store records an index among them names."""
    out, seen = set(), set()
    todo = list(recs)
    while todo:
        rel = todo.pop()
        if rel in seen:
            continue
        seen.add(rel)
        p = root / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        out |= set(HEX.findall(text))
        if rel.endswith(".index.json"):
            kind = rel.split("/")[-2]
            try:
                index = json.loads(text)
            except ValueError:
                continue
            shas = {index.get("base")} | {l.get("record") for l in index.get("lines") or [] if isinstance(l, dict)}
            todo += [f"reviews/store/{kind}/{s}.md" for s in shas if isinstance(s, str)]
    return out


def plan(root=ROOT, prefer_scratch=(), prefer_evidence=()):
    """{copies: [(src, dst)], rewrites: {rel: new text}, conflicts: [str], lost: [str], moved: set of scratch refs}."""
    root = Path(root)
    norm = lambda xs: {E.to_evidence(x) or x for x in (os.path.normpath(p) for p in xs)}
    pref_s, pref_e = norm(prefer_scratch), norm(prefer_evidence)
    both = sorted(pref_s & pref_e)
    if both:
        raise SystemExit("raw_move: named in both --prefer-scratch and --prefer-evidence: " + ", ".join(both))
    records = [f for f in E.tree_files(root, "reviews") if E.is_record(f)]
    new, old = E.references(root, records)
    naming = {}
    for rel in records:
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        for regex, conv in ((E.NEW_REF, lambda m: m), (E.OLD_REF, E.to_evidence)):
            for m in regex.findall(text):
                naming.setdefault(conv(m.rstrip(".")), set()).add(rel)
        stem = E.implicit(rel)
        if stem:
            naming.setdefault(stem, set()).add(rel)
    wanted = set(new) | {E.to_evidence(r) for r in old}
    copies, conflicts, lost, present = [], [], [], set()
    for ev in sorted(wanted):
        sc = E.to_scratch(ev)
        in_ev = E.members(ev, lambda p: (root / p).is_file())
        in_sc = E.members(sc, lambda p: (root / p).is_file())
        if in_ev is None and in_sc is None:
            lost.append(f"{ev} (named by {sorted(naming.get(ev, {'?'}))[0]}): in neither reviews/raw/ nor scratch")
            continue
        present.add(ev)
        if in_sc is None:
            continue
        pairs = [(root / s, root / (E.to_evidence(s))) for s in in_sc]
        if in_ev is None or len(in_ev) != len(in_sc):
            copies += [(s, d) for s, d in pairs if not d.is_file() or d.read_bytes() != s.read_bytes()]
            continue
        differ = [(s, d) for s, d in pairs if s.read_bytes() != d.read_bytes()]
        if not differ:
            continue
        take = "scratch" if ev in pref_s else "evidence" if ev in pref_e else None
        if take is None and len(pairs) == 3:
            hashes = expected_hashes(root, naming.get(ev, ()))
            prompt = [p for p in pairs if p[0].name.endswith(".prompt.txt")][0]
            s_ok, e_ok = _sha(prompt[0]) in hashes, _sha(prompt[1]) in hashes
            take = "scratch" if s_ok and not e_ok else "evidence" if e_ok and not s_ok else None
        if take == "scratch":
            copies += differ
        elif take is None:
            conflicts.append(f"{ev}: the scratch and reviews/raw/ copies differ and the records do not tell which they "
                             "answer (--prefer-scratch or --prefer-evidence)")
    copies = list(dict.fromkeys(copies))
    moved_scratch = set()
    for ev in present:
        sc = E.to_scratch(ev)
        moved_scratch.add(sc)
        if not (root / ev).is_file() and not (root / sc).is_file():
            moved_scratch |= {sc + s for s in E.SUFFIXES}

    def rewrite(text):
        def sub(m):
            tok = m.group(1)
            key = tok.rstrip(".")
            if key in moved_scratch:
                return E.to_evidence(key) + tok[len(key):]
            return tok
        return E.OLD_REF.sub(sub, text)

    rewrites = {}
    candidates = set(records)
    for rel in E.tree_files(root, "reviews"):
        if rel.endswith(TEXT) and not rel.startswith(E.EVIDENCE + "/"):
            candidates.add(rel)
    for rel in sorted(candidates):
        p = root / rel
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if b".transcription/" not in data and b".classm/" not in data:
            continue
        text = data.decode("utf-8", "surrogateescape")
        out = rewrite(text)
        if out != text:
            rewrites[rel] = out
    return {"copies": copies, "rewrites": rewrites, "conflicts": conflicts, "lost": lost, "moved": moved_scratch}


def run(root=ROOT, check=False, prefer_scratch=(), prefer_evidence=(), out=sys.stdout):
    root = Path(root)
    p = plan(root, prefer_scratch, prefer_evidence)
    size = sum(s.stat().st_size for s, _ in p["copies"])
    for c in p["conflicts"]:
        print(f"raw_move: conflict: {c}", file=out)
    for c in p["lost"]:
        print(f"raw_move: lost: {c}", file=out)
    verb = "would copy" if check else "copied"
    if p["conflicts"]:
        print(f"raw_move: refused, {len(p['conflicts'])} conflict(s); nothing written", file=out)
        return 1
    if not check:
        for s, d in p["copies"]:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, d)
        for rel, text in p["rewrites"].items():
            (root / rel).write_bytes(text.encode("utf-8", "surrogateescape"))
    print(f"raw_move: {verb} {len(p['copies'])} file(s) ({size / 1e6:.1f} MB) into {E.EVIDENCE}/; "
          f"{'would rewrite' if check else 'rewrote'} names in {len(p['rewrites'])} file(s); {len(p['lost'])} lost", file=out)
    if check:
        for rel in sorted(p["rewrites"])[:20]:
            print(f"  rewrite {rel}", file=out)
        return 1 if (p["copies"] or p["rewrites"] or p["lost"]) else 0
    return 0


# --- self-test -----------------------------------------------------------------------------------------

def self_test():
    with tempfile.TemporaryDirectory() as t, open(os.devnull, "w") as sink:
        root = Path(t)

        def write(rel, text="x"):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text)

        def read(rel):
            return (root / rel).read_text()
        prompt = "PROMPT"
        psha = hashlib.sha256(prompt.encode()).hexdigest()
        write("reviews/store/transcription/r1.md", f"| prompt sha256 | {psha} |\n| receipt | .transcription/f1.lines-1 |\n")
        write("reviews/2025/transcription/f1.index.json", json.dumps({"base": "r1", "lines": []}))
        write("reviews/2025/questions/f1.json", json.dumps({"response": ".transcription/questions/f1.a.1.response.txt",
                                                            "kept": ".transcription/archive/old/"}))
        write("reviews/2025/classm/f1.rulings.json", '{"note": "see .classm/classm.f1.1.prompt.txt."}')
        write("reviews/2025/transcription/adjudication/f1.md", "prose: .transcription/f1.lines-1 and .transcription/proposed/x.md\n")
        write("docs/note.md", "receipt /abs/repo/.transcription/f1.lines-1.response.txt; ledger .transcription/costs.jsonl\n")
        write("tools/t.py", "X = '.transcription/f1.prompt.txt'\n")
        for s, v in ((".prompt.txt", prompt), (".response.txt", "R"), (".meta.json", "{}")):
            write(".transcription/f1" + s, v)
            write(".transcription/f1.lines-1" + s, v)
        write(".transcription/questions/f1.a.1.response.txt", "Q")
        write(".transcription/f1.lines-1.response.txt", "R")
        write(".transcription/questions/f1.a.1.response.txt.bak", "not named")
        assert run(root, check=True, out=sink) == 1, "work to do"
        assert not (root / "reviews/raw").exists(), "--check writes nothing"
        assert run(root, out=sink) == 0
        for rel in ("reviews/raw/transcription/f1.prompt.txt", "reviews/raw/transcription/f1.lines-1.meta.json",
                    "reviews/raw/transcription/questions/f1.a.1.response.txt"):
            assert (root / rel).is_file(), rel
        assert not (root / "reviews/raw/transcription/questions/f1.a.1.response.txt.bak").exists(), "unnamed files stay"
        assert (root / ".transcription/f1.prompt.txt").is_file(), "the scratch copy is left"
        assert "| receipt | reviews/raw/transcription/f1.lines-1 |" in read("reviews/store/transcription/r1.md")
        assert '"reviews/raw/transcription/questions/f1.a.1.response.txt"' in read("reviews/2025/questions/f1.json")
        assert ".transcription/archive/old/" in read("reviews/2025/questions/f1.json"), "a folder name is left"
        assert ".classm/classm.f1.1.prompt.txt" in read("reviews/2025/classm/f1.rulings.json"), "lost: left as it is"
        assert "reviews/raw/transcription/f1.lines-1 and .transcription/proposed/x.md" in read(
            "reviews/2025/transcription/adjudication/f1.md"), "prose: evidence names rewritten, scratch names left"
        assert read("docs/note.md") == ("receipt /abs/repo/.transcription/f1.lines-1.response.txt; "
                                        "ledger .transcription/costs.jsonl\n"), "files outside reviews/ are left"
        assert read("tools/t.py") == "X = '.transcription/f1.prompt.txt'\n", "code is not rewritten"
        # Idempotent; the lost class M request keeps --check failing until it is found.
        assert plan(root)["copies"] == [] and plan(root)["rewrites"] == {}
        assert len(plan(root)["lost"]) == 1
        write(".classm/classm.f1.1.prompt.txt", "C")
        assert run(root, out=sink) == 0 and run(root, check=True, out=sink) == 0, "nothing left to do"
        assert E.check(root, out=sink) == 0
        # A lane's review written to scratch after the move: the receipt whose prompt the records answer is taken.
        prompt2 = "PROMPT2"
        write(".transcription/f1.prompt.txt", prompt2)
        write(".transcription/f1.response.txt", "R2")
        write("reviews/store/transcription/r2.md", f"| prompt sha256 | {hashlib.sha256(prompt2.encode()).hexdigest()} |\n")
        write("reviews/2025/transcription/f1.index.json", json.dumps({"base": "r2", "lines": []}))
        assert run(root, out=sink) == 0
        assert read("reviews/raw/transcription/f1.prompt.txt") == prompt2 and read("reviews/raw/transcription/f1.response.txt") == "R2"
        # A newer review written to reviews/raw/ leaves the stale scratch copy alone.
        write("reviews/raw/transcription/f1.prompt.txt", "PROMPT3")
        write("reviews/store/transcription/r2.md", f"| prompt sha256 | {hashlib.sha256(b'PROMPT3').hexdigest()} |\n")
        assert run(root, out=sink) == 0 and read("reviews/raw/transcription/f1.prompt.txt") == "PROMPT3"
        # A single file differing in both places is a conflict, refused unless a side is preferred.
        write(".transcription/questions/f1.a.1.response.txt", "Q-other")
        before = read("reviews/raw/transcription/questions/f1.a.1.response.txt")
        assert run(root, out=sink) == 1 and read("reviews/raw/transcription/questions/f1.a.1.response.txt") == before
        assert run(root, prefer_evidence=[".transcription/questions/f1.a.1.response.txt"], out=sink) == 0
        assert read("reviews/raw/transcription/questions/f1.a.1.response.txt") == before
        assert run(root, prefer_scratch=["reviews/raw/transcription/questions/f1.a.1.response.txt"], out=sink) == 0
        assert read("reviews/raw/transcription/questions/f1.a.1.response.txt") == "Q-other"
        try:
            plan(root, ["x"], ["./x"])
            raise AssertionError("a path in both lists was accepted")
        except SystemExit:
            pass
    print("raw_move self-test: copy (receipts, files, unnamed files left, scratch kept), rewrite (records, prose; folders, "
          "scratch-only names, code and files outside reviews/ left), check, idempotent, lost, a later scratch review "
          "taken by its prompt hash, a later reviews/raw review kept, single-file conflict and the prefer flags ok")
    return 0


def main(argv):
    if argv[:1] == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--prefer-scratch", nargs="+", default=[], metavar="PATH")
    ap.add_argument("--prefer-evidence", nargs="+", default=[], metavar="PATH")
    a = ap.parse_args(argv)
    return run(ROOT, a.check, a.prefer_scratch, a.prefer_evidence)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
