#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Sampled standing reviews (completeness, screens): when a review is due, how many samples it needs, and which
findings carry an earlier ruling.

A sampled review behaves like a random sample of the gaps in its subject: each run finds a different subset. So a
subject is reviewed by SAMPLES_PER_MILESTONE independent samples, and their findings (the union) are ruled once.

- A record holds one subject (a hash of what is reviewed, without the reviewer's own instructions) and the samples
  run against it. Each sample records the hash of the instructions it ran under (`system_sha`).
- Between releases a record whose subject changed is `due`: reported, not failed. A release is refused while any
  subject is due, short of samples, or holds unruled findings (`--release` of the check scripts).
- A record marked `grandfathered` holds a single review made before sampling; it satisfies the milestone until its
  subject changes.
- A change to the reviewer's instructions does not make a subject due; it applies at the subject's next sample.
- A finding whose item and normalised quote equal those of a ruled finding on the same subject carries that ruling.
- A unit of a form behind a return-wide refusal (EXEMPT_BEHIND; today the K-1 forms while `scope.k1` refuses every
  return with a K-1, T-352) is `exempt`: it is neither due nor short and plans no sample, because no return reaches it.
  The exemption holds only while the refusal does (refused_by): when the canonical scope no longer refuses every
  return the input answers yes, the units are due again with nothing to change here. Its existing samples' findings
  still need rulings, and --force-rerun still samples it.
- A ruling that confirms an open bug of medium or high severity (or of none recorded) counts as ruled between releases,
  but a release is refused while one stands unless `--allow-open-bugs` is given, and the release records them
  (`open_defects`, `release_open_bugs`).
"""
import json
import re

SAMPLES_PER_MILESTONE = 1   # parsed samples a subject needs per release (the consolidation charter, section 4)
# Forms no return reaches while the scope input refuses every return that answers it yes: {form: scope input}.
EXEMPT_BEHIND = {"k1p": "scope.k1", "k1s": "scope.k1", "f7203": "scope.k1"}
_REFUSED = {}


def _scope_lines(year=None):
    """The scope document's lines for the year: canonical/<year>/scope.json when built, else forms/<year>/scope.yaml,
    else none."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    if year is None:
        from taxyear import Y as year
    built, source = root / "canonical" / str(year) / "scope.json", root / "forms" / str(year) / "scope.yaml"
    if built.exists():
        doc = json.loads(built.read_text(encoding="utf-8"))
    elif source.exists():
        import yaml
        doc = yaml.safe_load(source.read_text(encoding="utf-8"))
    else:
        return []
    doc = (doc or {}).get("form", doc) or {}
    return [l for l in doc.get("lines") or [] if isinstance(l, dict)]


def _is_yes(test, flag):
    return test == {"op": "test", "eq": [flag, {"const": True}]}


def refused_by(flag, lines=None):
    """Whether the scope refuses every return with `flag` answered yes: some line's refusal has `when` naming `flag`
    itself, or a line whose expression is a test that is true when any of its parts is and has `flag` = true as one
    part. Any other shape (a condition added, the refusal or the part removed) is not recognised, and the exemption
    it supports lapses."""
    if lines is None:
        if flag not in _REFUSED:
            _REFUSED[flag] = refused_by(flag, _scope_lines())
        return _REFUSED[flag]
    by_id = {l.get("id"): l for l in lines}
    for line in lines:
        for refusal in line.get("refuses") or []:
            if not isinstance(refusal, dict) or set(refusal) - {"when", "form", "remedy", "cite"}:
                continue
            when = refusal.get("when")
            expr = (by_id.get(when) or {}).get("expr") or {}
            if when == flag or (expr.get("op") == "test" and set(expr) == {"op", "any"}
                                and any(_is_yes(t, flag) for t in expr.get("any") or [])):
                return True
    return False


def exempt(form, lines=None):
    """The reason a unit of `form` needs no sample (EXEMPT_BEHIND, while refused_by holds), or None."""
    flag = EXEMPT_BEHIND.get(form)
    if flag and refused_by(flag, lines):
        return f"out of scope while {flag} refuses every return that answers it yes"
    return None


def parsed(record):
    """The samples of a record whose response parsed."""
    return [s for s in record.get("samples") or [] if not s.get("parse_error")]


def satisfied(record):
    """True when the record's subject needs no further sample this milestone."""
    return bool(record.get("grandfathered")) or len(parsed(record)) >= SAMPLES_PER_MILESTONE


def wanted(record, subject, asked=None, form=None):
    """(samples to run, whether that goes beyond the milestone). `asked` is an explicit --samples count. A unit of an
    exempt form (exempt) needs none, so any sample of it goes beyond the milestone."""
    have = len(parsed(record)) if record and record.get("subject_sha") == subject else 0
    full = bool(record and record.get("subject_sha") == subject and record.get("grandfathered")) or bool(exempt(form))
    need = 0 if full else max(SAMPLES_PER_MILESTONE - have, 0)
    n = need if asked is None else asked
    return n, n > need


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def carry_key(item, quote):
    return (str(item), norm(quote))


def unit_findings(key, form, sha, r, why_changed, ok, rerun):
    """The findings of one reviewed unit (a screen, a gate) whose samples each give a verdict: `due` when its record
    is missing or on another subject; one `unruled` (`<key>#<k>`) per parsed sample whose verdict is not `ok`; `short`
    when it lacks the milestone's samples. `rerun` is the command that samples it. A unit of an exempt form (exempt) is
    neither due nor short; its current samples' findings stand as for any unit."""
    why_exempt = exempt(form)
    if why_exempt and (not r or r.get("subject_sha") != sha or not satisfied(r)):
        print(f"  exempt: {key} ({form}): {why_exempt}; no sample needed")
    if why_exempt and (not r or r.get("subject_sha") != sha):
        return []
    if not r or r.get("subject_sha") != sha:
        why = "never reviewed" if not r else why_changed
        return [{"kind": "due", "line": key, "form": form, "subject": sha, "detail": f"{why}; run {rerun}"}]
    out = []
    for k, smp in enumerate(r.get("samples") or [], 1):
        if smp.get("parse_error"):
            print(f"  note: {key}: sample {k} did not parse and does not count")
        elif smp.get("verdict") != ok:
            out.append({"kind": "unruled", "line": f"{key}#{k}", "form": form, "subject": sha,
                        "carry": (smp.get("verdict"), norm(json.dumps(smp.get("findings") or [], sort_keys=True))),
                        "detail": f"verdict {smp.get('verdict')} with {len(smp.get('findings') or [])} finding(s); "
                                  f"adjudicate and rule with subject_sha {sha[:12]}"})
    if not satisfied(r) and not why_exempt:
        out.append({"kind": "short", "line": key, "form": form, "subject": sha,
                    "detail": f"{len(parsed(r))} of {SAMPLES_PER_MILESTONE} sample(s); run {rerun}"})
    return out


def unit_of(key):
    """The unit of a per-sample ruling key, unruled:<unit>#<k>."""
    return key.split(":", 1)[1].rsplit("#", 1)[0]


def accepted(rulings, shas):
    """The per-sample rulings whose subject_sha is their unit's current subject."""
    return {k: r for k, r in rulings.items() if isinstance(r, dict) and r.get("subject_sha") == shas.get(unit_of(k))}


def carried(found, rulings):
    """{key: ruling} for unruled samples equal (verdict and normalised findings) to a ruled sample of the same unit."""
    own = {}
    for f in found:
        k = "unruled:" + f["line"]
        if f["kind"] == "unruled" and k in rulings:
            own.setdefault((unit_of(k), f["carry"]), k)
    out = {}
    for f in found:
        k = "unruled:" + f["line"]
        src = own.get((unit_of(k), f.get("carry")))
        if f["kind"] == "unruled" and k not in rulings and src:
            out[k] = {**rulings[src], "carried_from": src}
    return out


BUG_ID = re.compile(r"BUG-\d{4}")
# A class that classes a defect or a real gap: "defect ...", "real gap ...", or either after a severity ("low defect: ...").
DEFECT_CLASS = re.compile(r"(?:(?:low|medium|high|critical) )?(?:defect|real gap)\b", re.I)
# The severities an open bug may have and still not hold a release back; an open bug of any other severity, or of none
# recorded, holds it back unless the release allows open bugs.
RELEASE_SEVERITIES = ("low",)


def confirmed_bugs(ruling):
    """The bug ids a ruling confirms as defects: its `bug` (a completeness real gap) and `bugs` fields, the ids its own
    class names when the class classes a defect or a real gap (DEFECT_CLASS), and the ids in a finding it classes so.
    An id named only in its reason, in a class that rules no defect ("no gate defect; ... (BUG-NNNN)"), or in a finding
    classed otherwise (covered, out of scope, model error), is context, not a confirmation."""
    if not isinstance(ruling, dict):
        return set()
    ids = set(BUG_ID.findall(str(ruling.get("bug") or "")))
    ids |= {b for b in ruling.get("bugs") or [] if isinstance(b, str) and BUG_ID.fullmatch(b)}
    if DEFECT_CLASS.match(str(ruling.get("class") or "")):
        ids |= set(BUG_ID.findall(str(ruling.get("class") or "")))
    for f in ruling.get("findings") or []:
        if isinstance(f, dict) and DEFECT_CLASS.match(str(f.get("class") or "")):
            ids |= set(BUG_ID.findall(json.dumps(f)))
    return ids


def severity(entry):
    """The first word of a bug entry's Severity field when it is a severity (low, medium, high, critical), else None."""
    m = re.match(r"[\s*]*(low|medium|high|critical)\b", entry.fields.get("Severity", ""), re.I)
    return m.group(1).lower() if m else None


def open_defects(rulings, entries=None):
    """[(ruling key, bug id, severity)] for each bug a ruling confirms (confirmed_bugs) that is open in the inventory
    (tools/bug_status.py) and whose severity is not one a release accepts (RELEASE_SEVERITIES): medium, high, or none
    recorded. `entries` are bug_status's entries (read from the tree when None)."""
    if entries is None:
        import bug_status
        entries, _ = bug_status.read_tree()
    by_id = {e.id: e for e in entries}
    out = []
    for key in sorted(rulings):
        for bug in sorted(confirmed_bugs(rulings[key])):
            e = by_id.get(bug)
            if e is not None and e.status == "open" and severity(e) not in RELEASE_SEVERITIES:
                out.append((key, bug, severity(e)))
    return out


def release_open_bugs(rulings, allow, entries=None):
    """The release gate on open defects: print each ruling that confirms an open bug a release does not accept
    (open_defects) and return 1, or with `allow` (the release's --allow-open-bugs) print them as allowed, each on a
    line beginning "allowed open bug:", which tools/release.sh records in the release, and return 0."""
    found = open_defects(rulings, entries)
    for key, bug, sev in found:
        what = f"{key} confirms {bug}, open, severity {sev or 'not recorded'}"
        print(f"  allowed open bug: {what}" if allow else f"  open bug: {what}")
    if found and not allow:
        print(f"  {len(found)} ruling(s) confirm open bugs of medium or high severity (or none recorded); fix the bugs, "
              "or release with --allow-open-bugs, which the release records")
        return 1
    return 0
