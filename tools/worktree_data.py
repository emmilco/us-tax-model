#!/usr/bin/env python3
"""The git-ignored data of a checkout: clone what a linked worktree (an agent's) needs from the main worktree,
and carry back what the worktree added.

    worktree_data.py clone <worktree> [--main DIR] [--scratch]
        replace the worktree's copies of the scratch folders (DATA) and the installs (INSTALLS) with copy-on-write
        clones of the main worktree's (cp -cR; never links), and write the clone's base: the hash of every untracked
        file cloned into DATA, and each ledger's length and hash. By default DATA receives only the cost ledgers
        (LEDGER) and the small working files the review tools read (WORKING); --scratch clones the scratch folders
        whole. .engines/work (the engine differential's intermediates) is never cloned. Refused when a tracked file
        under DATA has uncommitted changes in the worktree
    worktree_data.py carry-back <worktree> [--main DIR] [--dry-run] [--prefer-worktree PATH...] [--keep-main PATH...]
        bring back into the main worktree what the worktree changed since its clone:
          ledgers (costs.jsonl): the rows the worktree appended after the clone point are appended to the
            main ledger, but for a row main already holds (the same line, as when the rows came back through
            another worktree first). Refused unless the worktree's ledger still begins with the ledger as
            cloned or last carried, and every row of main's ledger as cloned or last carried is still in
            main's, in its order (rows other worktrees appended may now sit between them). Nothing in the
            main ledger is rewritten or dropped
          other scratch files: a file the worktree changed or added since the base is copied into the main
            worktree when the main copy is still the base's (or absent in both base and main) or already
            equal to the worktree's; a file both changed differently is a conflict, and any conflict refuses
            the whole carry-back before anything is written. After a default (partial) clone, a file the clone
            did not bring that main holds differently is not a conflict: main's copy is kept and the file is
            reported (scratch is disposable; no check reads it). A file the worktree deleted is reported, not
            deleted. Files git tracks travel with the worktree's commits and are left out, as is the raw
            review evidence under reviews/raw/, which is tracked (tools/transcription/raw_evidence.py)
        --prefer-worktree PATH...: repo-relative paths (globs the shell expands are fine). Each named
          non-ledger file that is a both-changed conflict is copied from the worktree over main's instead
          of refusing, and reported as such; a named file not in conflict is reported and handled as
          usual; a ledger path is an error. Every other conflict still refuses
        --keep-main PATH...: the same for main's copy: each named both-changed conflict is left as main
          has it, nothing copied, and recorded as carried (the base takes the worktree's copy, so a later
          carry-back does not raise it again unless the worktree changes it). A path in both lists or a
          ledger path is an error
        The base then moves to what was carried, so a second carry-back brings only what came after.
    worktree_data.py fill <worktree> [--main DIR] [--dry-run]
        copy into the worktree each untracked scratch file the main worktree has and the worktree lacks.
        Add-only: an existing worktree file is never overwritten or deleted, ledgers (costs.jsonl) are
        never touched, and uncommitted tracked files do not matter. Each filled file is recorded in the
        base at the hash of main's copy, so a later carry-back treats it as unchanged unless the worktree
        edits it. Without a base the files are copied and nothing is recorded (carry-back is refused
        for such a worktree anyway)
    worktree_data.py --self-test

No check reads the scratch folders: the raw review files the review records name are tracked under reviews/raw/
(tools/transcription/raw_evidence.py, the check-all step raw_evidence), so a worktree needs from the main one only
the installs, the cost ledger the paid tools append to and price their estimates from, and the working files of
WORKING.

The base lives in the worktree's git directory (`git rev-parse --git-path data-clone-base.json`), outside
every data folder. The main worktree is the clone's first (`git worktree list`). clone writes only the
worktree; carry-back writes only the main worktree's data folders and the base.
"""
import argparse
import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = (".transcription", ".classm", ".extraction-review", ".direct-file")
INSTALLS = ("node_modules", ".engines", "lean/.lake")
# Never cloned: the engine differential's intermediates (tools/engines/run.sh clears them after each run).
NOT_CLONED = (".engines/work",)
LEDGER = "costs.jsonl"
# The scratch files a default clone brings beside the ledgers: the class M jobs (classm.py, rule.py) and the
# adjudication rubrics and batches.
WORKING = (".classm/jobs.json", ".transcription/adjudication")


# --- clone and carry-back ------------------------------------------------------------------------------

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tracked(root):
    """Paths git tracks under DATA in root (empty outside a git checkout)."""
    r = subprocess.run(["git", "ls-files", "-z", "--", *DATA], cwd=root, capture_output=True)
    if r.returncode != 0:
        return set()
    return {p for p in r.stdout.decode("utf-8", "surrogateescape").split("\0") if p}


def files(root, skip=frozenset()):
    """Relative path -> absolute path of every regular file under root's review data folders, but `skip`."""
    out = {}
    for d in DATA:
        base = root / d
        if not base.is_dir():
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            for f in filenames:
                p = Path(dirpath) / f
                rel = str(p.relative_to(root))
                if rel not in skip and p.is_file() and not p.is_symlink():
                    out[rel] = p
    return out


def is_ledger(rel):
    return os.path.basename(rel) == LEDGER


def prefix(data):
    return {"length": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def rows(data):
    """The ledger's rows, each with its newline (a last row without one is kept as it is)."""
    return data.splitlines(keepends=True)


def row_hashes(data):
    return [hashlib.sha256(r).hexdigest() for r in rows(data)]


def base_of(worktree, main, skip):
    """The base record: the hash of each untracked review file of the worktree, and for each ledger the
    prefix carried so far in the worktree's copy and the prefix the main copy must still begin with."""
    out = {"files": {}, "ledgers": {}}
    mn = files(main, skip)
    for rel, p in files(worktree, skip).items():
        if is_ledger(rel):
            m = mn[rel].read_bytes() if rel in mn else b""
            out["ledgers"][rel] = {"worktree": prefix(p.read_bytes()), "main": prefix(m),
                                   "main_rows": row_hashes(m)}
        else:
            out["files"][rel] = sha(p)
    return out


def begins(data, p):
    return len(data) >= p["length"] and hashlib.sha256(data[: p["length"]]).hexdigest() == p["sha256"]


def base_main_rows(b, w):
    """The hashes of main's ledger rows as cloned or last carried, or None when the base cannot say: the
    base's own list, or, for a base without one whose main and worktree prefixes are the same bytes (a
    clone not yet carried), the rows of the worktree's prefix."""
    if "main_rows" in b:
        return b["main_rows"]
    if b["main"] == b["worktree"] and begins(w, b["worktree"]):
        return row_hashes(w[: b["worktree"]["length"]])
    return None


def keeps_in_order(m, base_rows):
    """Whether every base row is in main's ledger m, in the base's order (other rows may sit between)."""
    i = 0
    for h in row_hashes(m):
        if i < len(base_rows) and h == base_rows[i]:
            i += 1
    return i == len(base_rows)


def new_rows(added, m, base_rows):
    """The rows of `added` not already in main: a row counts as present while main holds more copies of
    the same line than the base rows and the earlier rows of `added` account for."""
    spare = {}
    for r in rows(m):
        spare[r] = spare.get(r, 0) + 1
    by_hash = {hashlib.sha256(r).hexdigest(): r for r in spare}
    for h in base_rows:
        r = by_hash.get(h)
        if r is not None:
            spare[r] -= 1
    out = []
    for r in rows(added):
        if spare.get(r, 0) > 0:
            spare[r] -= 1
        else:
            out.append(r)
    return b"".join(out)


def dirty_tracked(worktree):
    """Tracked files under DATA with uncommitted changes in the worktree (a clone would replace them)."""
    r = subprocess.run(["git", "status", "--porcelain", "-z", "--", *DATA], cwd=worktree, capture_output=True)
    if r.returncode != 0:
        return []
    return [e[3:] for e in r.stdout.decode("utf-8", "surrogateescape").split("\0") if e[:2].strip() and e[:2] != "??"]


def ledgers(root):
    """Relative paths of the cost ledgers under root's scratch folders."""
    return sorted(rel for rel in files(root) if is_ledger(rel))


def clone(main, worktree, manifest, run=subprocess.run, scratch=False):
    if main.resolve() == worktree.resolve():
        raise SystemExit("worktree_data: the worktree is the main worktree")
    dirty = dirty_tracked(worktree)
    if dirty:
        raise SystemExit("worktree_data: tracked files under the data folders have uncommitted changes in the "
                         "worktree, which a clone would replace; commit or restore them first:\n  " + "\n  ".join(dirty))
    for d in DATA + INSTALLS:
        dst = worktree / d
        if dst.is_symlink() or dst.is_file():
            dst.unlink()
        elif dst.exists():
            shutil.rmtree(dst)
    copies = []
    if scratch:
        copies += [d for d in DATA if (main / d).exists()]
    else:
        copies += ledgers(main) + [w for w in WORKING if (main / w).exists()]
    for d in INSTALLS:
        src = main / d
        if not src.is_dir():
            continue
        skipped = [n for n in NOT_CLONED if n.startswith(d + "/")]
        if not skipped:
            copies.append(d)
            continue
        (worktree / d).mkdir(parents=True, exist_ok=True)
        copies += [f"{d}/{n}" for n in sorted(os.listdir(src)) if f"{d}/{n}" not in skipped]
    for rel in copies:
        src, dst = main / rel, worktree / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        run(["cp", "-cR", str(src), str(dst)], check=True)
    skip = tracked(worktree) | tracked(main)
    base = base_of(worktree, main, skip)
    base["scope"] = "scratch" if scratch else "partial"
    manifest.write_text(json.dumps(base, indent=0, sort_keys=True))
    what = "the scratch folders" if scratch else "the ledgers and " + ", ".join(w for w in WORKING if (main / w).exists())
    print(f"worktree_data: cloned {what} and the installs ({', '.join(d for d in INSTALLS if (main / d).exists())}; "
          f"not {', '.join(NOT_CLONED)}) into {worktree}; base in {manifest}")
    changed = dirty_tracked(worktree)
    if changed:
        print("worktree_data: tracked files under the data folders now differ from the worktree's HEAD (the main "
              "worktree's copies differ from them):\n  " + "\n  ".join(changed))


def plan(main, worktree, base, skip, kept=None):
    """(ledger appends {rel: bytes}, copies [rel], conflicts [str], deleted [rel]). After a partial clone, a file
    the base does not hold that main holds differently is appended to `kept` (main's copy stays), not a conflict."""
    appends, copies, conflicts = {}, [], []
    partial = base.get("scope") == "partial"
    kept = [] if kept is None else kept
    wt, mn = files(worktree, skip), files(main, skip)
    for rel, b in base["ledgers"].items():
        if rel not in wt:
            conflicts.append(f"{rel}: the worktree's ledger is gone")
            continue
        w = wt[rel].read_bytes()
        m = mn[rel].read_bytes() if rel in mn else b""
        if not begins(w, b["worktree"]):
            conflicts.append(f"{rel}: the worktree's ledger no longer begins with the ledger as cloned or last carried")
            continue
        base_rows = base_main_rows(b, w)
        if base_rows is None:
            if not begins(m, b["main"]):
                conflicts.append(f"{rel}: the main ledger no longer begins with the ledger as cloned or last carried "
                                 "(and the base does not record its rows)")
                continue
            base_rows = row_hashes(m[: b["main"]["length"]])
        elif not begins(m, b["main"]) and not keeps_in_order(m, base_rows):
            conflicts.append(f"{rel}: the main ledger no longer holds every row of the ledger as cloned or last "
                             "carried, in order")
            continue
        added = w[b["worktree"]["length"]:]
        if added:
            if not added.endswith(b"\n"):
                conflicts.append(f"{rel}: the worktree's ledger does not end with a newline (a row is half written)")
                continue
            if m and not m.endswith(b"\n"):
                conflicts.append(f"{rel}: the main ledger does not end with a newline")
                continue
            added = new_rows(added, m, base_rows)
            if added:
                appends[rel] = added
    for rel, p in sorted(wt.items()):
        if is_ledger(rel):
            if rel not in base["ledgers"]:
                if rel in mn:
                    conflicts.append(f"{rel}: a new ledger in the worktree, and the main worktree has one too")
                else:
                    copies.append(rel)
            continue
        w = sha(p)
        b = base["files"].get(rel)
        if w == b:
            continue
        m = sha(mn[rel]) if rel in mn else None
        if m == w:
            continue
        if m == b:
            copies.append(rel)
        elif partial and b is None:
            kept.append(rel)
        else:
            conflicts.append(f"{rel}: changed in both the worktree and the main worktree since the clone")
    deleted = sorted(rel for rel in base["files"] if rel not in wt)
    return appends, copies, conflicts, deleted


def carry_back(main, worktree, manifest, dry_run=False, skip=None, prefer=(), keep=()):
    if not manifest.is_file():
        raise SystemExit(f"worktree_data: no clone base for {worktree} ({manifest}); a worktree whose data was not "
                         "cloned with `worktree_data.py clone` cannot be carried back exactly")
    prefer = [os.path.normpath(x) for x in prefer]
    keep = [os.path.normpath(x) for x in keep]
    for flag, rels in (("--prefer-worktree", prefer), ("--keep-main", keep)):
        for rel in rels:
            if is_ledger(rel):
                raise SystemExit(f"worktree_data: {flag} does not apply to a ledger: {rel}")
    both_named = sorted(set(prefer) & set(keep))
    if both_named:
        raise SystemExit("worktree_data: named in both --prefer-worktree and --keep-main: " + ", ".join(both_named))
    if skip is None:
        skip = tracked(worktree) | tracked(main)
    base = json.loads(manifest.read_text())
    kept = []
    appends, copies, conflicts, deleted = plan(main, worktree, base, skip, kept)
    for rel in kept:
        print(f"worktree_data: {rel}: not cloned, and main holds another copy; main's kept")
    for rel in dict.fromkeys(prefer):
        both = f"{rel}: changed in both the worktree and the main worktree since the clone"
        if both in conflicts:
            conflicts.remove(both)
            copies.append(rel)
            print(f"worktree_data: {rel}: changed in both; worktree copy kept (--prefer-worktree)")
        else:
            print(f"worktree_data: {rel}: not in conflict; --prefer-worktree has no effect on it")
    for rel in dict.fromkeys(keep):
        both = f"{rel}: changed in both the worktree and the main worktree since the clone"
        if both in conflicts:
            conflicts.remove(both)
            print(f"worktree_data: {rel}: changed in both; main copy kept (--keep-main)")
        else:
            print(f"worktree_data: {rel}: not in conflict; --keep-main has no effect on it")
    for rel in deleted:
        print(f"worktree_data: {rel} was deleted in the worktree; left in the main worktree")
    if conflicts:
        print("worktree_data: refused; nothing written:", file=sys.stderr)
        for c in conflicts:
            print(f"  {c}", file=sys.stderr)
        return 1
    for rel, added in sorted(appends.items()):
        rows = added.count(b"\n")
        print(f"worktree_data: {rel}: {'would append' if dry_run else 'appended'} {rows} row(s)")
        if not dry_run:
            with open(main / rel, "ab") as f:
                f.write(added)
    for rel in copies:
        print(f"worktree_data: {rel}: {'would copy' if dry_run else 'copied'}")
        if not dry_run:
            (main / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(worktree / rel, main / rel)
    if not dry_run:
        after = base_of(worktree, main, skip)
        after["scope"] = base.get("scope", "scratch")
        manifest.write_text(json.dumps(after, indent=0, sort_keys=True))
    print(f"worktree_data: {len(appends)} ledger(s), {len(copies)} file(s), {len(deleted)} deleted in the worktree"
          f"{' (dry run; nothing written)' if dry_run else ''}")
    return 0


def fill(main, worktree, manifest, dry_run=False, skip=None):
    """Copy each untracked, non-ledger review file main has and the worktree lacks; record it in the base."""
    if main.resolve() == worktree.resolve():
        raise SystemExit("worktree_data: the worktree is the main worktree")
    if skip is None:
        skip = tracked(worktree) | tracked(main)
    copies = [rel for rel in sorted(files(main, skip))
              if not is_ledger(rel) and not os.path.lexists(worktree / rel)]
    base = json.loads(manifest.read_text()) if manifest.is_file() else None
    for rel in copies:
        print(f"worktree_data: {rel}: {'would copy' if dry_run else 'filled'}")
        if not dry_run:
            (worktree / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(main / rel, worktree / rel)
            if base is not None:
                base["files"][rel] = sha(worktree / rel)
    if base is not None and copies and not dry_run:
        manifest.write_text(json.dumps(base, indent=0, sort_keys=True))
    print(f"worktree_data: {len(copies)} file(s) {'to fill' if dry_run else 'filled'}"
          f"{' (dry run; nothing written)' if dry_run else ''}"
          f"{'' if base is not None else '; no clone base, so none recorded'}")
    return 0


def git(args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"worktree_data: git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def main_worktree(root):
    """The clone's main worktree (the first `git worktree list` names), or None."""
    r = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("worktree "):
            return Path(line[len("worktree "):])
    return None


def locate(worktree, main):
    wt = Path(git(["rev-parse", "--show-toplevel"], worktree))
    main = Path(main) if main is not None else main_worktree(wt)
    if main is None:
        raise SystemExit("worktree_data: cannot find the main worktree (git worktree list)")
    manifest = Path(git(["rev-parse", "--path-format=absolute", "--git-path", "data-clone-base.json"], wt))
    return wt, main, manifest


# --- self-test -----------------------------------------------------------------------------------------

def self_test():
    with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet), contextlib.redirect_stderr(quiet):
        _self_test()
    print("worktree_data self-test: clone (whole scratch; partial: ledgers, working files, installs but .engines/work), "
          "carry-back (a file not cloned keeps main's copy, "
          "ledger rows with rows on both sides, changed files, tracked files left out, both-changed refusal, "
          "rewritten ledgers, repeated carry, no base, --prefer-worktree, --keep-main, interleaved main ledger accepted, missing or "
          "reordered base row refused, rows already in main not duplicated), fill (adds missing, never overwrites, skips ledgers, "
          "dry run, carry-back after) ok")
    return 0


def copy_run(argv, check):
    """`cp -cR SRC DST` for the self-test, without copy-on-write."""
    (shutil.copytree if Path(argv[2]).is_dir() else shutil.copy2)(argv[2], argv[3])


def _self_test():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        sink = open(os.devnull, "w")
        main, wt, manifest = t / "main", t / "wt", t / "base.json"
        (main / ".transcription").mkdir(parents=True)
        (main / ".classm").mkdir()
        (main / "node_modules").mkdir()
        (main / ".transcription" / "a.prompt.txt").write_text("a")
        (main / ".transcription" / "b.prompt.txt").write_text("b")
        (main / ".transcription" / "t.prompt.txt").write_text("tracked")
        (main / ".transcription" / LEDGER).write_text('{"n": 1}\n')
        (main / ".classm" / "c.txt").write_text("c")
        wt.mkdir()
        (wt / ".transcription").mkdir()
        (wt / ".transcription" / "partial.txt").write_text("partial")
        clone(main, wt, manifest, run=copy_run, scratch=True)
        assert not (wt / ".transcription" / "partial.txt").exists(), "clone replaces the partial copy"
        assert (wt / "node_modules").is_dir() and (wt / ".transcription" / "b.prompt.txt").is_file()
        skip = {".transcription/t.prompt.txt"}
        manifest.write_text(json.dumps(base_of(wt, main, skip)))
        # Work in both: the worktree reviews a, adds d and two ledger rows and changes a tracked file;
        # main adds a row and changes b.
        (wt / ".transcription" / "a.prompt.txt").write_text("a2")
        (wt / ".transcription" / "d.prompt.txt").write_text("d")
        (wt / ".transcription" / "t.prompt.txt").write_text("tracked2")
        with open(wt / ".transcription" / LEDGER, "a") as f:
            f.write('{"n": "w1"}\n{"n": "w2"}\n')
        with open(main / ".transcription" / LEDGER, "a") as f:
            f.write('{"n": "m1"}\n')
        (main / ".transcription" / "b.prompt.txt").write_text("b-main")
        assert carry_back(main, wt, manifest, dry_run=True, skip=skip) == 0
        assert (main / ".transcription" / "a.prompt.txt").read_text() == "a", "a dry run writes nothing"
        assert (main / ".transcription" / LEDGER).read_text() == '{"n": 1}\n{"n": "m1"}\n', "a dry run appends nothing"
        assert carry_back(main, wt, manifest, skip=skip) == 0
        assert (main / ".transcription" / "a.prompt.txt").read_text() == "a2"
        assert (main / ".transcription" / "d.prompt.txt").read_text() == "d"
        assert (main / ".transcription" / "b.prompt.txt").read_text() == "b-main", "a file only main changed is kept"
        assert (main / ".transcription" / "t.prompt.txt").read_text() == "tracked", "a tracked file is not carried"
        assert (main / ".transcription" / LEDGER).read_text() == '{"n": 1}\n{"n": "m1"}\n{"n": "w1"}\n{"n": "w2"}\n'
        # Carried again with nothing new: nothing appended twice.
        assert carry_back(main, wt, manifest, skip=skip) == 0
        assert (main / ".transcription" / LEDGER).read_text().count("w1") == 1
        # A file changed on both sides refuses everything, ledger included.
        (wt / ".transcription" / "a.prompt.txt").write_text("a3")
        (main / ".transcription" / "a.prompt.txt").write_text("a-other")
        with open(wt / ".transcription" / LEDGER, "a") as f:
            f.write('{"n": "w3"}\n')
        before = (main / ".transcription" / LEDGER).read_text()
        assert carry_back(main, wt, manifest, skip=skip) == 1
        assert (main / ".transcription" / LEDGER).read_text() == before
        assert (main / ".transcription" / "a.prompt.txt").read_text() == "a-other"
        # --prefer-worktree: a named conflicting file is taken from the worktree; unnamed conflicts still
        # refuse; a ledger name is rejected; a dry run writes nothing.
        (main / ".transcription" / "b.prompt.txt").write_text("b-main2")
        (wt / ".transcription" / "b.prompt.txt").write_text("b-wt")
        a_rel, b_rel = ".transcription/a.prompt.txt", ".transcription/b.prompt.txt"
        (main / a_rel).write_text("a-other")
        assert carry_back(main, wt, manifest, skip=skip, prefer=[b_rel]) == 1, "an unnamed conflict still refuses"
        assert (main / b_rel).read_text() == "b-main2"
        try:
            carry_back(main, wt, manifest, skip=skip, prefer=[b_rel, ".transcription/" + LEDGER])
            raise AssertionError("a ledger was accepted")
        except SystemExit:
            pass
        assert carry_back(main, wt, manifest, dry_run=True, skip=skip, prefer=[a_rel, b_rel]) == 0
        assert (main / a_rel).read_text() == "a-other" and (main / b_rel).read_text() == "b-main2", "dry run writes nothing"
        assert carry_back(main, wt, manifest, skip=skip, prefer=["./" + a_rel, b_rel]) == 0
        assert (main / a_rel).read_text() == "a3" and (main / b_rel).read_text() == "b-wt", "preferred files are copied"
        assert carry_back(main, wt, manifest, skip=skip) == 0, "a preferred file is recorded as carried"
        (main / a_rel).write_text("a3")
        # --keep-main: a named conflicting file keeps main's copy and is recorded as carried; a file named
        # in both lists, or a ledger, is an error; a dry run records nothing.
        (main / a_rel).write_text("a-main4")
        (wt / a_rel).write_text("a-wt4")
        assert carry_back(main, wt, manifest, skip=skip) == 1, "the conflict refuses unnamed"
        for bad in ([a_rel, ".transcription/" + LEDGER],):
            try:
                carry_back(main, wt, manifest, skip=skip, keep=bad)
                raise AssertionError("a ledger was accepted by --keep-main")
            except SystemExit:
                pass
        try:
            carry_back(main, wt, manifest, skip=skip, prefer=[a_rel], keep=["./" + a_rel])
            raise AssertionError("a path in both lists was accepted")
        except SystemExit:
            pass
        assert carry_back(main, wt, manifest, dry_run=True, skip=skip, keep=[a_rel]) == 0
        assert carry_back(main, wt, manifest, skip=skip) == 1, "a dry run records nothing"
        assert carry_back(main, wt, manifest, skip=skip, keep=[a_rel]) == 0
        assert (main / a_rel).read_text() == "a-main4", "main's copy is kept"
        assert carry_back(main, wt, manifest, skip=skip) == 0, "a kept file is recorded as carried"
        assert (main / a_rel).read_text() == "a-main4"
        (wt / a_rel).write_text("a-wt5")
        assert carry_back(main, wt, manifest, skip=skip) == 1, "a later worktree change conflicts again"
        (wt / a_rel).write_text("a-wt4")
        # A rewritten worktree ledger is refused; so is a rewritten main ledger.
        (main / ".transcription" / "a.prompt.txt").write_text("a3")
        good = (wt / ".transcription" / LEDGER).read_text()
        (wt / ".transcription" / LEDGER).write_text('{"n": "rewritten"}\n')
        assert carry_back(main, wt, manifest, skip=skip) == 1
        (wt / ".transcription" / LEDGER).write_text(good)
        (main / ".transcription" / LEDGER).write_text('{"n": "main rewritten"}\n')
        assert carry_back(main, wt, manifest, skip=skip) == 1
        # A worktree that was never cloned with a base is refused.
        try:
            carry_back(main, wt, t / "missing.json", skip=skip)
            raise AssertionError("carried back without a base")
        except SystemExit:
            pass
        # Interleaved main ledger: every base row still in main, in order, with other worktrees' rows between
        # them and one of this worktree's rows already carried through another worktree.
        lm, lw, lb = t / "lmain", t / "lwt", t / "lbase.json"
        (lm / ".transcription").mkdir(parents=True)
        (lw / ".transcription").mkdir(parents=True)
        led_m, led_w = lm / ".transcription" / LEDGER, lw / ".transcription" / LEDGER
        led_m.write_text("b1\nb2\nb3\n")
        led_w.write_text("b1\nb2\nb3\n")
        old = base_of(lw, lm, frozenset())
        del old["ledgers"][".transcription/" + LEDGER]["main_rows"]  # a base written before rows were recorded
        lb.write_text(json.dumps(old))
        led_w.write_text("b1\nb2\nb3\nw1\nw2\n")
        led_m.write_text("b1\nx1\nb2\nb3\nx2\nw1\n")
        assert carry_back(lm, lw, lb, skip=frozenset()) == 0, "an interleaved main ledger is accepted"
        assert led_m.read_text() == "b1\nx1\nb2\nb3\nx2\nw1\nw2\n", "only the row main lacks is appended"
        assert carry_back(lm, lw, lb, skip=frozenset()) == 0
        assert led_m.read_text() == "b1\nx1\nb2\nb3\nx2\nw1\nw2\n", "nothing appended twice"
        # The base now records main's rows: a later interleaving is accepted, and only new rows travel.
        led_m.write_text("x0\nb1\nx1\nb2\nb3\nx2\nw1\nx3\nw2\n")
        led_w.write_text("b1\nb2\nb3\nw1\nw2\nw3\n")
        assert carry_back(lm, lw, lb, skip=frozenset()) == 0
        assert led_m.read_text() == "x0\nb1\nx1\nb2\nb3\nx2\nw1\nx3\nw2\nw3\n"
        # A post-clone row already in main once is skipped once; a second identical row still travels.
        led_w.write_text("b1\nb2\nb3\nw1\nw2\nw3\nx9\nx9\n")
        led_m.write_text(led_m.read_text() + "x9\n")
        assert carry_back(lm, lw, lb, skip=frozenset()) == 0
        assert led_m.read_text().count("x9\n") == 2, led_m.read_text()
        # A missing or reordered base row refuses, and nothing is written.
        for bad in ("x0\nb1\nb2\nb3\nx2\nw1\nx3\nw2\nw3\nx9\nx9\n",          # x1 (a base row now) missing
                    "b1\nx0\nx1\nb2\nb3\nx2\nw1\nx3\nw2\nw3\nx9\nx9\n"):      # x0 and b1 reordered
            led_m.write_text(bad)
            with open(led_w, "a") as f:
                f.write("w4\n")
            assert carry_back(lm, lw, lb, skip=frozenset()) == 1, bad
            assert led_m.read_text() == bad, "a refusal writes nothing"
        # An old base (no recorded rows) after an interleaving refuses a missing or reordered cloned row.
        lb.write_text(json.dumps(old))
        led_w.write_text("b1\nb2\nb3\nw1\n")
        for bad in ("b1\nx1\nb3\n", "b2\nb1\nb3\n"):
            led_m.write_text(bad)
            assert carry_back(lm, lw, lb, skip=frozenset()) == 1, bad
            assert led_m.read_text() == bad
        # The worktree's own ledger must still begin with the base.
        led_m.write_text("b1\nx1\nb2\nb3\n")
        led_w.write_text("b1\nb3\nb2\nw1\n")
        assert carry_back(lm, lw, lb, skip=frozenset()) == 1
        assert led_m.read_text() == "b1\nx1\nb2\nb3\n"
        # A default (partial) clone: the ledger, the working files and the installs but .engines/work; carry-back
        # appends the ledger rows, copies a file main lacks and keeps main's differing copy of a file not cloned.
        pm, pw, pb = t / "pmain", t / "pwt", t / "pbase.json"
        for rel, text in ((".transcription/" + LEDGER, '{"n": 1}\n'), (".transcription/big.prompt.txt", "big"),
                          (".transcription/triage/f.json", "main"), (".transcription/adjudication/RUBRIC.md", "r"),
                          (".classm/jobs.json", "{}"), (".classm/classm.f.1.prompt.txt", "c"),
                          (".engines/venv/bin/python", "py"), (".engines/work/project.json", "huge"),
                          ("node_modules/x/index.js", "js")):
            (pm / rel).parent.mkdir(parents=True, exist_ok=True)
            (pm / rel).write_text(text)
        pw.mkdir()
        clone(pm, pw, pb, run=copy_run)
        for rel in (".transcription/" + LEDGER, ".transcription/adjudication/RUBRIC.md", ".classm/jobs.json",
                    ".engines/venv/bin/python", "node_modules/x/index.js"):
            assert (pw / rel).is_file(), rel
        for rel in (".transcription/big.prompt.txt", ".transcription/triage/f.json", ".classm/classm.f.1.prompt.txt",
                    ".engines/work"):
            assert not (pw / rel).exists(), rel
        assert json.loads(pb.read_text())["scope"] == "partial"
        with open(pw / ".transcription" / LEDGER, "a") as f:
            f.write('{"n": "w1"}\n')
        (pw / ".transcription/triage").mkdir()
        (pw / ".transcription/triage/f.json").write_text("worktree")
        (pw / ".transcription/new.txt").write_text("new")
        assert carry_back(pm, pw, pb, skip=frozenset()) == 0, "a file not cloned is not a conflict"
        assert (pm / ".transcription/triage/f.json").read_text() == "main", "main's copy of a file not cloned is kept"
        assert (pm / ".transcription/new.txt").read_text() == "new"
        assert (pm / ".transcription" / LEDGER).read_text() == '{"n": 1}\n{"n": "w1"}\n'
        assert json.loads(pb.read_text())["scope"] == "partial", "the scope survives a carry-back"
        assert carry_back(pm, pw, pb, skip=frozenset()) == 0 and (pm / ".transcription" / LEDGER).read_text().count("w1") == 1
        # fill: adds a missing file, never overwrites a differing one, skips ledgers, and leaves
        # carry-back with nothing to bring back for an untouched filled file.
        fm, fw, fb = t / "fmain", t / "fwt", t / "fbase.json"
        (fm / ".transcription").mkdir(parents=True)
        (fw / ".transcription").mkdir(parents=True)
        for name, text in (("keep", "main-keep"), ("new", "new"), ("new2", "new2")):
            (fm / ".transcription" / (name + ".txt")).write_text(text)
        (fm / ".transcription" / LEDGER).write_text('{"n": 1}\n')
        (fw / ".transcription" / "keep.txt").write_text("worktree-keep")
        fb.write_text(json.dumps(base_of(fw, fm, frozenset())))
        assert fill(fm, fw, fb, dry_run=True, skip=frozenset()) == 0
        assert not (fw / ".transcription" / "new.txt").exists(), "a dry run fills nothing"
        assert fill(fm, fw, fb, skip=frozenset()) == 0
        assert (fw / ".transcription" / "new.txt").read_text() == "new"
        assert (fw / ".transcription" / "new2.txt").read_text() == "new2"
        assert (fw / ".transcription" / "keep.txt").read_text() == "worktree-keep", "an existing file is not overwritten"
        assert not (fw / ".transcription" / LEDGER).exists(), "a ledger is not filled"
        assert json.loads(fb.read_text())["files"][".transcription/new.txt"] == sha(fm / ".transcription" / "new.txt")
        appends, copies, conflicts, deleted = plan(fm, fw, json.loads(fb.read_text()), frozenset())
        assert not (appends or copies or conflicts or deleted), "an untouched filled file is not carried back"
        (fw / ".transcription" / "new2.txt").write_text("new2-edited")
        appends, copies, conflicts, deleted = plan(fm, fw, json.loads(fb.read_text()), frozenset())
        assert copies == [".transcription/new2.txt"] and not (appends or conflicts or deleted), copies
        sink.close()


def main(argv):
    if argv[:1] == ["--self-test"]:
        return self_test()
    if argv[:1] == ["check"]:
        raise SystemExit("worktree_data: `check` is gone; the raw review files the records name are tracked under "
                         "reviews/raw/ and checked by tools/transcription/raw_evidence.py (the check-all step raw_evidence)")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("clone", "carry-back", "fill"))
    ap.add_argument("worktree")
    ap.add_argument("--main", help="the main worktree (default: the clone's first worktree)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--scratch", action="store_true", help="clone: the scratch folders whole, not only the ledgers and WORKING")
    ap.add_argument("--prefer-worktree", nargs="+", metavar="PATH", default=[],
                    help="carry-back: take the worktree's copy of these both-changed files")
    ap.add_argument("--keep-main", nargs="+", metavar="PATH", default=[],
                    help="carry-back: keep main's copy of these both-changed files and record them as carried")
    a = ap.parse_args(argv)
    if a.scratch and a.command != "clone":
        ap.error("--scratch applies to clone")
    if (a.prefer_worktree or a.keep_main) and a.command != "carry-back":
        ap.error("--prefer-worktree and --keep-main apply to carry-back")
    wt, main_wt, manifest = locate(Path(a.worktree), a.main)
    if a.command == "clone":
        if a.dry_run:
            ap.error("--dry-run applies to carry-back and fill")
        clone(main_wt, wt, manifest, scratch=a.scratch)
        return 0
    if a.command == "fill":
        return fill(main_wt, wt, manifest, a.dry_run)
    return carry_back(main_wt, wt, manifest, a.dry_run, prefer=a.prefer_worktree, keep=a.keep_main)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
