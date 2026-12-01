#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Calibrate adjudication on a cheaper model against the rulings already made: draw ruled findings of the sampled
reviews (screens, false-no, completeness), have the candidate model adjudicate them blind, and measure agreement.

    adjudication_calibration.py sample --n 20 [--kinds screens,false_no,completeness] [--reference opus] [--seed S]
                                       --out DIR
        DIR/packet.json: one item per finding (id, kind, unit, the reviewer's finding or claim, the brief to follow);
        DIR/key.json: the standing ruling of each item (its class, bucket and the ruling's provenance). The key is
        never given to the adjudicating agent.
    adjudication_calibration.py compare --key DIR/key.json --answers ANSWERS.json [--json]
        ANSWERS.json: {"<item id>": {"class": "...", "evidence": "..."}}, the candidate's rulings. Prints agreement
        on the class bucket, agreement on defect versus not, and every disagreement; a reference defect the candidate
        did not rule a defect is a missed defect.
    adjudication_calibration.py --self-test

Only rulings that rule the record's current samples are drawn (the ruling's subject_sha is the record's). The draw
is stratified: up to half the items are findings ruled defects (samples.DEFECT_CLASS), so a small sample still
measures the direction that matters. A class's bucket is "defect" when DEFECT_CLASS matches it, else its words before
any colon or parenthesis, lower-cased, bug ids removed.

The procedure is in tools/README.md ("Adjudication on Sonnet: calibration"); the agreement that admits Sonnet is the
owner's decision, made on the comparison's figures.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import samples  # noqa: E402

KINDS = ("screens", "false_no", "completeness")
BRIEFS = {"screens": "reviews/{y}/screens/adjudication/BRIEF.md",
          "false_no": "reviews/{y}/false_no/adjudication/BRIEF.md",
          "completeness": "reviews/{y}/completeness/adjudication/BRIEF.md"}


def bucket(cls):
    """The class's bucket: "defect", or its leading words (see the module docstring)."""
    text = str(cls or "").strip()
    if samples.DEFECT_CLASS.match(text):
        return "defect"
    text = re.sub(samples.BUG_ID, "", text)
    text = re.split(r"[:(;]", text, maxsplit=1)[0]
    return re.sub(r"\s+", " ", text).strip().lower() or "-"


def brief(kind, root, year):
    """The kind's tracked adjudication brief, or None where the kind has none (the calibration brief then carries the
    rubric the reference rulings name)."""
    path = BRIEFS[kind].format(y=year)
    return path if (root / path).exists() else None


def _unit_samples(kind, root, year):
    """{unit: (subject_sha, samples)} of the kind's records."""
    base = root / "reviews" / str(year)
    out = {}
    if kind == "screens":
        for r in json.loads((base / "screens" / "screen_review.json").read_text()):
            out[r["screen"]] = (r.get("subject_sha"), r.get("samples") or [])
    elif kind == "false_no":
        for path in sorted((base / "false_no").glob("*.json")):
            if path.name == "rulings.json":
                continue
            for key, r in (json.loads(path.read_text()).get("reviews") or {}).items():
                out[key] = (r.get("subject_sha"), r.get("samples") or [])
    else:
        for r in json.loads((base / "completeness" / "completeness.json").read_text()):
            out[r["form"]] = (r.get("subject_sha"), r.get("samples") or [])
    return out


def current_subjects(kind):
    """{unit: its current subject} from the kind's check (the subject the next review of the unit would have)."""
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        if kind == "screens":
            import check_screens
            return check_screens.findings()[1]
        if kind == "false_no":
            import check_false_no
            return check_false_no.findings()[1]
        import baseline_check
        import check_completeness
        from transcribe import ROOT, manifest
        from taxyear import Y
        forms = baseline_check.load_forms(Path(ROOT) / "canonical" / Y)
        return check_completeness.findings(forms, manifest(), check_completeness.read_records(str(check_completeness.RECORD)))[3]


def items(kind, root, year, reference=None, current=None):
    """[(item, key)] for every finding of the kind whose ruling rules the record's current samples and, with
    `reference`, whose ruling's recorded adjudication names that model (case-insensitive). With `current` ({unit:
    subject}, current_subjects), only units whose record is still on the current subject: a finding on wording since
    changed would be judged against text the reference never saw."""
    base = root / "reviews" / str(year)
    rulings = json.loads((base / kind / "rulings.json").read_text()).get("rulings", {})
    units = _unit_samples(kind, root, year)
    out = []
    for rkey, ruling in sorted(rulings.items()):
        if not isinstance(ruling, dict) or not rkey.startswith("unruled:"):
            continue
        if reference and reference.lower() not in str(ruling.get("adjudication") or "").lower():
            continue
        ref = rkey.split(":", 1)[1]
        if kind == "completeness":
            m = re.fullmatch(r"(.+)#(\d+)\.(\d+)", ref)
            if not m or m.group(1) not in units:
                continue
            unit, k, n = m.group(1), int(m.group(2)), int(m.group(3))
            sha, smp = units[unit]
            if ruling.get("subject_sha") != sha or k > len(smp) or n > len(smp[k - 1].get("claims") or []) or \
                    (current is not None and current.get(unit) != sha):
                continue
            finding = smp[k - 1]["claims"][n - 1]
            pairs = [(f"{kind}:{ref}", finding, ruling.get("class"))]
        else:
            unit, _, k = ref.rpartition("#")
            if unit not in units or not k.isdigit():
                continue
            sha, smp = units[unit]
            k = int(k)
            if ruling.get("subject_sha") != sha or k > len(smp) or (current is not None and current.get(unit) != sha):
                continue
            found = smp[k - 1].get("findings") or []
            pairs = [(f"{kind}:{ref}.{f.get('n')}", found[f["n"]], f.get("class"))
                     for f in ruling.get("findings") or [] if isinstance(f, dict) and isinstance(f.get("n"), int)
                     and f["n"] < len(found)]
        for ident, finding, cls in pairs:
            out.append(({"id": ident, "kind": kind, "unit": unit, "sample": k, "subject_sha": sha, "finding": finding,
                         "brief": brief(kind, root, year)},
                        {"id": ident, "class": cls, "bucket": bucket(cls),
                         "provenance": ruling.get("adjudication") or ruling.get("ruled_by") or "unrecorded"}))
    return out


def draw(pool, n, seed):
    """n items, up to half of them reference defects, in a stable order for the seed."""
    rng = random.Random(seed)
    defects = [p for p in pool if p[1]["bucket"] == "defect"]
    others = [p for p in pool if p[1]["bucket"] != "defect"]
    rng.shuffle(defects)
    rng.shuffle(others)
    take = defects[: min(len(defects), n // 2)]
    take += others[: n - len(take)]
    return sorted(take, key=lambda p: p[0]["id"])


def compare(key, answers):
    """{n, answered, bucket_agree, defect_agree, missed_defects, extra_defects, disagreements}."""
    rows, missing = [], []
    for ident, ref in sorted(key.items()):
        got = answers.get(ident)
        if not isinstance(got, dict) or not got.get("class"):
            missing.append(ident)
            continue
        rows.append((ident, ref, got, bucket(got["class"])))
    agree = [r for r in rows if r[1]["bucket"] == r[3]]
    defect_agree = [r for r in rows if (r[1]["bucket"] == "defect") == (r[3] == "defect")]
    return {"n": len(key), "answered": len(rows), "unanswered": missing,
            "bucket_agree": len(agree), "defect_agree": len(defect_agree),
            "reference_defects": sum(r[1]["bucket"] == "defect" for r in rows),
            "missed_defects": [r[0] for r in rows if r[1]["bucket"] == "defect" and r[3] != "defect"],
            "extra_defects": [r[0] for r in rows if r[1]["bucket"] != "defect" and r[3] == "defect"],
            "disagreements": [{"id": r[0], "reference": r[1]["class"], "candidate": r[2]["class"]}
                              for r in rows if r[1]["bucket"] != r[3]]}


def report(res):
    n = res["answered"] or 1
    print(f"answered {res['answered']} of {res['n']}; class bucket agreement {res['bucket_agree']}/{res['answered']} "
          f"({100 * res['bucket_agree'] / n:.0f}%); defect-or-not agreement {res['defect_agree']}/{res['answered']} "
          f"({100 * res['defect_agree'] / n:.0f}%)")
    print(f"reference defects {res['reference_defects']}; missed by the candidate {len(res['missed_defects'])}; "
          f"defects the reference did not rule {len(res['extra_defects'])}")
    for d in res["disagreements"]:
        print(f"  {d['id']}: reference {d['reference']!r}, candidate {d['candidate']!r}")
    for ident in res["unanswered"]:
        print(f"  {ident}: no answer")


def self_test():
    assert bucket("defect: BUG-0950") == "defect" and bucket("real gap") == "defect"
    assert bucket("medium defect (BUG-0001)") == "defect"
    assert bucket("accepted WIDE") == "accepted wide" and bucket("covered (by s.x)") == "covered"
    assert bucket("no gate defect; context (BUG-0002)") == "no gate defect"
    pool = [({"id": f"i{i}"}, {"bucket": "defect" if i < 3 else "covered"}) for i in range(10)]
    got = draw(pool, 4, 1)
    assert len(got) == 4 and sum(p[1]["bucket"] == "defect" for p in got) == 2 and got == draw(pool, 4, 1)
    key = {"a": {"class": "defect", "bucket": "defect"}, "b": {"class": "covered", "bucket": "covered"},
           "c": {"class": "accepted WIDE", "bucket": "accepted wide"}, "d": {"class": "covered", "bucket": "covered"}}
    res = compare(key, {"a": {"class": "covered"}, "b": {"class": "low defect: x"}, "c": {"class": "accepted WIDE"}})
    assert (res["answered"], res["bucket_agree"], res["defect_agree"]) == (3, 1, 1), res
    assert res["missed_defects"] == ["a"] and res["extra_defects"] == ["b"] and res["unanswered"] == ["d"]
    from taxyear import Y
    root = HERE.parents[1]
    for kind in KINDS:
        pool = items(kind, root, Y)
        assert pool, f"{kind}: no ruled finding of a current sample"
        assert len(items(kind, root, Y, "opus")) <= len(pool)
        assert all(p[0]["finding"] for p in pool)
    print("adjudication_calibration: self-test passed")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("sample")
    s.add_argument("--n", type=int, default=20)
    s.add_argument("--kinds", default=",".join(KINDS))
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--reference", default="opus", help="draw only rulings whose adjudication names this model")
    s.add_argument("--out", required=True)
    c = sub.add_parser("compare")
    c.add_argument("--key", required=True)
    c.add_argument("--answers", required=True)
    c.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        self_test()
        return 0
    if a.cmd == "sample":
        from taxyear import Y
        kinds = [k.strip() for k in a.kinds.split(",") if k.strip()]
        bad = [k for k in kinds if k not in KINDS]
        if bad:
            ap.error("unknown kind: " + ", ".join(bad))
        pool = [p for k in kinds for p in items(k, HERE.parents[1], Y, a.reference, current_subjects(k))]
        chosen = draw(pool, a.n, a.seed)
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "packet.json").write_text(json.dumps([p[0] for p in chosen], indent=1, ensure_ascii=False) + "\n")
        (out / "key.json").write_text(json.dumps({p[1]["id"]: p[1] for p in chosen}, indent=1, ensure_ascii=False) + "\n")
        print(f"{len(chosen)} item(s) of {len(pool)} ruled findings ({sum(p[1]['bucket'] == 'defect' for p in chosen)} "
              f"reference defects) -> {out}/packet.json; key in {out}/key.json")
        return 0
    if a.cmd == "compare":
        res = compare(json.loads(Path(a.key).read_text()), json.loads(Path(a.answers).read_text()))
        print(json.dumps(res, indent=1)) if a.json else report(res)
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
