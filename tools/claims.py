#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Form claims: two lanes (branches, usually in their own worktrees) never edit the same form at once.

A claim names a form id (a file forms/<year>/<id>.yaml or forms/ny/<year>/<id>.yaml) or the key `inputs`. Claims are
held by a branch and kept in <git common dir>/claims.json, so every worktree of the clone sees them.

- Lanes commit as they go on their own branches. tools/hooks/pre-commit runs `check`: a commit that changes a form
  claimed by another branch is refused, and a commit on a lane branch claims the forms it changes.
- New input ids. A lane branch may add input ids and commit without any `inputs` claim. Its commit is refused only
  when an input id it adds collides with one another live branch adds since that branch left this one's history: the
  same id in a form file of the same directory (tax year, jurisdiction) with a different line definition. Adding the
  same id with the same definition is not a conflict.
- The integration path. A commit on an integration branch (`integrate*`, `integration*`) that adds input ids claims
  `inputs` and is refused while another branch holds it; a commit on `next` that adds input ids is refused while an
  integration branch holds `inputs`. So one integration at a time ripples new input ids into `next`.
- A commit on main or next claims nothing: they are the base every lane starts from, never merged into another branch
  or deleted, so a claim of theirs would never be released.
- A merge may change forms claimed by the branch it merges; tools/hooks/post-commit then releases that branch's claims.
- A claim whose branch no longer exists is ignored and pruned.

    claims.py claim KEY... [--reason TEXT]    claim for the current branch before starting work (`inputs`: an
                                               integration branch only)
    claims.py release KEY...                   release claims (any holder's; say why in the commit)
    claims.py list
    claims.py check TREE PARENT...             pre-commit: TREE is the staged tree, PARENTs HEAD and MERGE_HEADs
    claims.py merged                           post-commit: release the claims of branches HEAD merged
    claims.py --self-test
"""
import contextlib
import datetime
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

FORM = re.compile(r"^forms/(?:ny/)?\d{4}/([^/]+)\.yaml$")
INPUTS = "inputs"
MAIN = "main"
NEXT = "next"
BASES = (MAIN, NEXT, "(detached)")


def integration(name):
    """Whether a branch is on the integration path: `next`, or an `integrate*` or `integration*` branch."""
    return name == NEXT or name.startswith("integrate") or name.startswith("integration")


def git(*args, cwd=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True, cwd=cwd).stdout.strip()


def store_path(cwd=None):
    return os.path.join(os.path.abspath(os.path.join(cwd or ".", git("rev-parse", "--git-common-dir", cwd=cwd))),
                        "claims.json")


@contextlib.contextmanager
def store(cwd=None):
    """The claims, locked for the duration; written back on exit."""
    path = store_path(cwd)
    with open(path + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.load(open(path)) if os.path.exists(path) else {}
        before = json.dumps(data, sort_keys=True)
        yield data
        if json.dumps(data, sort_keys=True) != before:
            with open(path + ".tmp", "w") as f:
                json.dump(data, f, indent=1, sort_keys=True)
                f.write("\n")
            os.replace(path + ".tmp", path)


def branch(cwd=None):
    return subprocess.run(["git", "symbolic-ref", "-q", "--short", "HEAD"], capture_output=True, text=True,
                          cwd=cwd).stdout.strip()


def branches(cwd=None):
    return set(git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=cwd).split())


def prune(data, cwd=None):
    live = branches(cwd)
    for key in [k for k, c in data.items() if c["branch"] not in live]:
        del data[key]


def input_lines(tree, path, cwd=None):
    """The input lines of a form file in a tree, by id, each as canonical JSON (empty when absent or unreadable)."""
    try:
        doc = yaml.safe_load(git("show", f"{tree}:{path}", cwd=cwd))
    except (subprocess.CalledProcessError, yaml.YAMLError):
        return {}
    body = (doc or {}).get("form") or (doc or {}).get("def") or {}
    return {l["id"]: json.dumps(l, sort_keys=True, default=str) for l in body.get("lines") or []
            if isinstance(l, dict) and (l.get("expr") or {}).get("op") == "input"}


def form_paths(tree, parent, cwd=None):
    """The form files changed between parent and tree (all form files of tree when parent is None)."""
    paths = git("diff-tree", "-r", "--name-only", parent, tree, cwd=cwd).splitlines() if parent else \
        git("ls-tree", "-r", "--name-only", tree, cwd=cwd).splitlines()
    return [p for p in paths if FORM.match(p)]


def added_inputs(tree, parent, paths, cwd=None):
    """The input ids that tree adds over parent in the given form files: {(directory, id): (definition, path)}."""
    out = {}
    for p in paths:
        before = input_lines(parent, p, cwd) if parent else {}
        for i, d in input_lines(tree, p, cwd).items():
            if i not in before:
                out[(os.path.dirname(p), i)] = (d, p)
    return out


def touched(tree, parent, cwd=None):
    """(forms changed between parent and tree, the input ids added as in added_inputs)."""
    paths = form_paths(tree, parent, cwd)
    return {FORM.match(p).group(1) for p in paths}, added_inputs(tree, parent, paths, cwd)


def collisions(added, head, skip, cwd=None):
    """The input ids in `added` that another live branch adds with a different definition: [(id, path, branch)].

    Each branch not in `skip` is compared from its merge base with head to its tip, so only what it added since it
    left head's history counts (next included: an id it gained from an integration is a real conflict too)."""
    dirs = {d for d, _ in added}
    found = []
    for b in sorted(branches(cwd) - skip):
        tip = git("rev-parse", b, cwd=cwd)
        base = subprocess.run(["git", "merge-base", tip, head], capture_output=True, text=True, cwd=cwd).stdout.strip()
        if base == tip:
            continue
        paths = [p for p in form_paths(tip, base or None, cwd) if os.path.dirname(p) in dirs]
        theirs = added_inputs(tip, base or None, paths, cwd)
        for k, (d, p) in sorted(added.items()):
            if k in theirs and theirs[k][0] != d:
                found.append((k[1], p, b))
    return found


def check(tree, parents, cwd=None):
    """The refusal (a message) or None. On a branch other than main and next, claims what the commit changes."""
    me = branch(cwd) or "(detached)"
    head = parents[0] if parents else None
    merged = {b for b in branches(cwd) for p in parents[1:] if git("rev-parse", b, cwd=cwd) == p}
    forms, added = touched(tree, head, cwd)
    on_path = integration(me)
    keys = forms | ({INPUTS} if added and on_path else set())
    with store(cwd) as data:
        prune(data, cwd)
        held = {k: data[k]["branch"] for k in keys if k in data and data[k]["branch"] not in ({me} | merged)}
        if held:
            return ("this commit changes " + ", ".join(f"{k} (claimed by {b})" for k, b in sorted(held.items()))
                    + "; finish or merge that branch first, or release the claim with tools/claims.py release")
        if added and head and not on_path:
            clash = collisions(added, head, {me, MAIN} | merged, cwd)
            if clash:
                return ("this commit adds input ids that another branch adds with a different definition: "
                        + ", ".join(f"{i} in {p} (also added by {b})" for i, p, b in clash)
                        + "; agree one definition (or rename one id) before committing")
        if me not in BASES:
            now = datetime.date.today().isoformat()
            for k in keys - set(data):
                data[k] = {"branch": me, "since": now, "how": "commit"}
    return None


def release_merged(cwd=None):
    """Release the claims of the branches whose tips are HEAD's second and later parents."""
    parents = git("rev-list", "--parents", "-n", "1", "HEAD", cwd=cwd).split()[2:]
    gone = {b for b in branches(cwd) for p in parents if git("rev-parse", b, cwd=cwd) == p}
    with store(cwd) as data:
        for k in [k for k, c in data.items() if c["branch"] in gone]:
            del data[k]
    return gone


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd == "--self-test":
        return self_test()
    if cmd == "check":
        why = check(rest[0], rest[1:])
        if why:
            print(f"pre-commit: {why}", file=sys.stderr)
            return 1
        return 0
    if cmd == "merged":
        gone = release_merged()
        if gone:
            print(f"claims: released the claims of {', '.join(sorted(gone))} (merged)")
        return 0
    if cmd == "list":
        with store() as data:
            prune(data)
            for k, c in sorted(data.items()):
                print(f"{k:24s} {c['branch']:40s} since {c['since']} ({c['how']}){'  ' + c['reason'] if c.get('reason') else ''}")
        return 0
    if cmd in ("claim", "release"):
        reason = None
        if "--reason" in rest:
            i = rest.index("--reason")
            reason, rest = rest[i + 1], rest[:i] + rest[i + 2:]
        if not rest:
            print(f"claims: {cmd} needs at least one key", file=sys.stderr)
            return 2
        me = branch()
        with store() as data:
            prune(data)
            if cmd == "release":
                for k in rest:
                    data.pop(k, None)
                return 0
            if me in ("", MAIN, NEXT):
                print("claims: claims are held by a lane's or an integration branch, not by main, next or a detached"
                      " HEAD", file=sys.stderr)
                return 2
            if INPUTS in rest and not integration(me):
                print("claims: `inputs` is held only by an integration branch (integrate*, integration*); a lane adds"
                      " input ids without it", file=sys.stderr)
                return 2
            taken = {k: data[k]["branch"] for k in rest if k in data and data[k]["branch"] != me}
            if taken:
                print("claims: already claimed: " + ", ".join(f"{k} by {b}" for k, b in sorted(taken.items())), file=sys.stderr)
                return 1
            for k in rest:
                data[k] = {"branch": me, "since": datetime.date.today().isoformat(), "how": "explicit",
                           **({"reason": reason} if reason else {})}
        return 0
    print(f"claims: unknown command {cmd}", file=sys.stderr)
    return 2


def self_test():
    """Lanes in a temporary repository: claims on commit, lanes adding inputs, input id collisions, the integration
    path's `inputs` claim, release on merge, pruning."""
    def run(*a):
        return git(*a, cwd=repo)

    def write(path, inputs, label=None):
        os.makedirs(os.path.join(repo, os.path.dirname(path)), exist_ok=True)
        lines = [{"id": i, "expr": {"op": "input"}, **({"label": label} if label else {})} for i in inputs] \
            + [{"id": "x.total", "expr": {"op": "add"}}]
        open(os.path.join(repo, path), "w").write(yaml.safe_dump({"form": {"id": "x", "lines": lines}}))

    def commit(msg):
        run("add", "-A")
        tree = run("write-tree")
        parents = [run("rev-parse", "HEAD")]
        mh = os.path.join(repo, ".git", "MERGE_HEAD")
        if os.path.exists(mh):
            parents += open(mh).read().split()
        why = check(tree, parents, repo)
        if why is None:
            run("commit", "-qm", msg)
        return why

    def held(key):
        with store(repo) as data:
            return data.get(key, {}).get("branch")

    failures = []

    def expect(cond, what):
        if not cond:
            failures.append(what)

    with tempfile.TemporaryDirectory() as repo:
        run("init", "-q", "-b", MAIN)
        run("config", "user.email", "t@example.com"); run("config", "user.name", "t")
        write("forms/2025/a.yaml", ["a.one"]); write("forms/2025/b.yaml", ["b.one"])
        run("add", "-A"); run("commit", "-qm", "base")
        run("branch", NEXT)
        run("checkout", "-qb", "lane1", NEXT)
        open(os.path.join(repo, "forms/2025/a.yaml"), "a").write("# edit\n")
        expect(commit("lane1 edits a") is None, "a lane's first commit of a form is accepted")
        expect(held("a") == "lane1", "the commit claims the form for its branch")
        run("checkout", "-qb", "lane2", NEXT)
        open(os.path.join(repo, "forms/2025/a.yaml"), "a").write("# other\n")
        why = commit("lane2 edits a")
        expect(why is not None and "a (claimed by lane1)" in why, "another lane's commit of a claimed form is refused")
        run("reset", "-q", "--hard")
        write("forms/2025/b.yaml", ["b.one", "b.two"])
        expect(commit("lane2 adds an input") is None, "a lane may add an input id and commit")
        expect(held(INPUTS) is None, "a lane's commit adding an input id does not claim inputs")
        run("checkout", "-q", "lane1")
        write("forms/2025/a.yaml", ["a.one", "a.two"])
        expect(commit("lane1 adds an input") is None, "another lane adding a different input id also commits")
        run("checkout", "-qb", "lane3", NEXT)
        write("forms/2025/c.yaml", ["b.two"], label="another meaning")
        why = commit("lane3 adds b.two, defined otherwise")
        expect(why is not None and "b.two in forms/2025/c.yaml (also added by lane2)" in why,
               "a lane adding an id another branch adds with a different definition is refused")
        write("forms/2025/c.yaml", ["b.two"])
        expect(commit("lane3 adds b.two, defined alike") is None, "the same id with the same definition is accepted")
        write("forms/ny/2025/d.yaml", ["a.two"], label="another directory")
        expect(commit("lane3 adds a.two in New York") is None, "an id of another directory (year, jurisdiction) is no collision")
        run("checkout", "-q", "-b", "integrate-1", NEXT)
        run("merge", "-q", "--no-commit", "--no-ff", "lane1")
        expect(commit("integrate lane1") is None, "an integration branch's merge of a lane's inputs is accepted")
        expect(held(INPUTS) == "integrate-1", "an integration commit adding input ids claims inputs")
        release_merged(repo)
        expect(held("a") is None and held(INPUTS) == "integrate-1", "the merge releases the merged branch's claims only")
        run("checkout", "-q", "-b", "integrate-2", NEXT)
        run("merge", "-q", "--no-commit", "--no-ff", "lane2")
        why = commit("integrate lane2")
        expect(why is not None and "inputs (claimed by integrate-1)" in why,
               "a second integration adding input ids is refused while the first holds inputs")
        run("merge", "--abort")
        run("checkout", "-q", NEXT)
        run("merge", "-q", "--no-commit", "--no-ff", "lane2")
        why = commit("next merges lane2")
        expect(why is not None and "inputs (claimed by integrate-1)" in why,
               "next adding input ids is refused while an integration branch holds inputs")
        run("merge", "--abort")
        run("merge", "-q", "--ff-only", "integrate-1")
        run("branch", "-qD", "integrate-1", "integrate-2")
        run("merge", "-q", "--no-commit", "--no-ff", "lane2")
        expect(commit("next merges lane2") is None, "next takes inputs once no integration branch holds it")
        release_merged(repo)
        expect(held(INPUTS) is None and held("b") is None, "next claims nothing")
        run("branch", "-qD", "lane2")
        with store(repo) as data:
            prune(data, repo)
            expect(set(data) <= {"c", "d"} and all(c["branch"] == "lane3" for c in data.values()),
                   "a deleted branch's claims are pruned")
        run("branch", "-qD", "lane3")
        with store(repo) as data:
            prune(data, repo)
            expect(not data, "every claim of deleted branches is pruned")
    for f in failures:
        print(f"claims self-test: FAILED: {f}")
    print("claims self-test: " + ("ok" if not failures else f"{len(failures)} failure(s)"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
