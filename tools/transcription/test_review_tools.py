#!/usr/bin/env python3
"""Offline regression tests for independence, noise accounting and response provenance."""
import contextlib
import copy
import hashlib
import json
import io
import re
import shutil
import sys
import tempfile
import subprocess
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_families as C
import transcribe as T
import render_compare as R
import classm as M
import yaml
import families
import rulings
import rule
import audit_skipped as skipped
import audit_transcription as transcription_audit
import input_contracts as contracts
import adapter_contracts as adapters
import carry
import triage as TR
import migrate_line_subjects as ML
import input_context
import os

T.REUSE_EVIDENCE = ()  # a test request never finds a stored reply outside its own temporary folder

# DeepSeek is a qualified, callable family (families.json): its transport, token budget and comparison
# paths run here without an override. A test of a family that is not callable (gpt) passes
# --uncallable-family itself, and FamilyTiers checks the refusal.


def log(statuses, rulings=None):
    return {"lines": {str(i): {"status": s, "reason": "test reason", "ruling": (rulings or {}).get(i, "")}
                      for i, s in enumerate(statuses)}, "duplicates": []}


class RulingContext(unittest.TestCase):
    def test_changed_input_wording_reopens_identical_expression_disagreement(self):
        """The BUG-0121 failure: the formula key survives a changed input premise."""
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(T, "LOGS", temp), patch.object(T.subjects, "current", return_value="a" * 64):
            Path(temp, "transcription").mkdir()
            args = ({"id": "x", "title": "Test form"}, "claude-opus-5-5")
            rows = [{"printed": "1", "label": "Expenses", "status": "DISAGREE",
                     "project": '{"input":"x.expenses"}', "second": '{"line":"2"}'}]
            def write(prompt):
                return T.write_log(*args, prompt, [], rows, [], "lines: []", {})
            write("Input: 2025 care paid in 2026")
            self.assertEqual(rule.apply("x", {"1": "representation; input covers the required expenses"}), ["1"])
            side = rulings.load("transcription", "x")
            self.assertTrue(next(iter(side.values()))["context"])
            write("Input: 2025 care paid in 2026")
            path = Path(rulings.log_path("transcription", "x"))
            self.assertNotIn("Ruling: open", path.read_text())
            write("Input: all 2025 incurred care, regardless of payment date")
            self.assertIn("Ruling: open", path.read_text())

    def test_sidecar_stores_expression_hashes_and_the_triage_stamp(self):
        """A transcription ruling stores both expressions by the hash of their logged text, and the stamp
        of the triage line that evaluated the reply it rules; an older row embedding expressions reads
        as the same key."""
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(rulings, "TRIAGE_DIR", temp + "/triage"), \
                patch.object(T, "LOGS", temp), patch.object(T.subjects, "current", return_value="a" * 64):
            Path(temp, "transcription").mkdir()
            Path(temp, "triage").mkdir()
            project, second = '{"input":"x.expenses"}', '{"line":"2"}'
            rows = [{"printed": "1", "label": "Expenses", "status": "DISAGREE", "project": project, "second": second}]
            T.write_log({"id": "x", "title": "Test form"}, "claude-opus-5-5", "p", [], rows, [], "lines: []", {})
            run = T.response_sha256("lines: []")
            Path(temp, "triage", "x.json").write_text(json.dumps({"policy": "executable-triage-v2", "response_sha256": run, "lines": [
                {"handle": "1", "triage": "differs", "kinds": {"value": 2},
                 "witnesses": [{"source": {"kind": "fixture", "id": "c1"}, "instance": "x"},
                               {"source": {"kind": "generated", "seed": 7, "index": 3}, "instance": "x"}]}]}))
            rule.apply("x", {"1": "representation; same amount"})
            stored = json.loads(Path(rulings.sidecar_path("transcription", "x")).read_text())["rulings"][0]
            self.assertNotIn("project", stored)
            self.assertEqual((stored["project_expr_sha256"], stored["second_expr_sha256"]),
                             (hashlib.sha256(project.encode()).hexdigest(), hashlib.sha256(second.encode()).hexdigest()))
            self.assertEqual(stored["triage"], {"verdict": "differs", "kinds": ["value"], "policy": "executable-triage-v2",
                                                "witnesses": ["fixture:c1@x", "generated:7.3@x"]})
            self.assertLess(len(json.dumps(stored["triage"])), 200)
            self.assertEqual(rulings.check(), 0)
            old = {"printed": "1", "project": project, "second": second, "ruling": "Ruling: scope"}
            self.assertEqual(rulings.compact_row("transcription", old),
                             {"printed": "1", "project_expr_sha256": stored["project_expr_sha256"],
                              "second_expr_sha256": stored["second_expr_sha256"], "ruling": "Ruling: scope"})

    def test_amend_rewrites_an_applied_ruling_of_the_same_class(self):
        """rule.py --amend corrects an applied ruling's text in the log and its sidecar entry, keeping its
        class, key and context; a change of class, an open section and a "*" key are refused."""
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(T, "LOGS", temp), patch.object(T.subjects, "current", return_value="a" * 64):
            Path(temp, "transcription").mkdir()
            rows = [{"printed": str(i), "label": "Expenses", "status": "DISAGREE", "project": '{"input":"x.expenses"}',
                     "second": '{"line":"%d"}' % (i + 1)} for i in (1, 2)]
            T.write_log({"id": "x", "title": "Test form"}, "claude-opus-5-5", "p", [], rows, [], "lines: []", {})
            rule.apply("x", {"1": "model error; 12 value records"})
            before = rulings.load("transcription", "x")
            self.assertEqual(rule.amend("x", {"1": "model error; 17 value records"}), ["1"])
            text = rulings.read_log("transcription", "x")
            self.assertIn("Ruling: model error; 17 value records", text)
            self.assertNotIn("12 value records", text)
            self.assertIn("Ruling: open", text)  # line 2 untouched
            after = rulings.load("transcription", "x")
            self.assertEqual(set(after), set(before))
            entry = next(iter(after.values()))
            self.assertEqual(entry["ruling"], "Ruling: model error; 17 value records")
            self.assertEqual(entry["context"], next(iter(before.values()))["context"])
            self.assertEqual(rulings.check(), 0)
            for bad in ({"1": "finding; the project is wrong", "severity": "low"}, {"1": "scope; out of scope"},
                        {"2": "model error; open section"}, {"*": "model error; all"}, {"3": "model error; no section"}):
                bad = {k: v for k, v in bad.items() if k != "severity"}
                with self.assertRaises(SystemExit):
                    rule.amend("x", bad)
            self.assertIn("17 value records", rulings.read_log("transcription", "x"))

    def test_amend_sets_drop_on_a_ruled_classm_model_error_or_ambiguity(self):
        """rule.py --amend may set drop on a class M model-error or ambiguity ruling that did not drop: the log
        line is suffixed [dropped], the sidecar entry drops and the fixture line is removed; drop is refused on
        another class, and clearing a drop is refused."""
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(M, "LOGS", temp), patch.object(M.subjects, "current", return_value="a" * 64), \
                patch.object(M, "fixture_path", return_value=str(Path(temp, "fixtures.json"))), \
                patch.object(rule, "drop_from_fixture") as dropped:
            Path(temp, "classm").mkdir()
            job = {"id": "classm.x.1", "branches": [], "inputs": {},
                   "fill": [{"id": f"x.line{n}", "printed": str(n), "label": "Test", "type": "Dollars"} for n in (1, 2, 3)],
                   "project": {f"x.line{n}": {"kind": "money", "cents": 100} for n in (1, 2, 3)}}
            run = {"used": [], "verdicts": {str(n): {"value": 2} for n in (1, 2, 3)}, "raw": "raw", "prompt_sha": "b" * 64}
            M.write_outputs({"id": "x", "title": "Test"}, "claude-opus-5-5", [job],
                            {job["id"]: run}, {job["id"]: {"model_reported": ["claude-opus-5-5"]}})
            rule.apply("x", {"classm.x.1 — 1": "ambiguity; amb.x, project stands",
                             "classm.x.1 — 2": "scope; synthetic", "classm.x.1 — 3": {"ruling": "model error; sum", "drop": True}},
                       "classm")
            dropped.reset_mock()
            self.assertEqual(rule.amend("x", {"classm.x.1 — 1": {"ruling": "ambiguity; amb.x, project stands",
                                                                  "drop": True}}, "classm"), ["classm.x.1 — 1"])
            dropped.assert_called_once_with("x", "classm.x.1", "1", families.DEFAULT)
            self.assertIn("Ruling: ambiguity; amb.x, project stands [dropped]", rulings.read_log("classm", "x"))
            entry = next(v for k, v in rulings.load("classm", "x").items() if k[1] == "1")
            self.assertTrue(entry["drop"])
            for bad in ({"classm.x.1 — 2": {"ruling": "scope; synthetic", "drop": True}},
                        {"classm.x.1 — 3": {"ruling": "model error; sum", "drop": False}}):
                with self.assertRaises(SystemExit):
                    rule.amend("x", bad, "classm")
            self.assertEqual(dropped.call_count, 1)

    def test_legacy_rulings_are_preserved_but_not_automatically_reused(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp):
            Path(temp, "render").mkdir()
            key = ("1", "amount", "objection")
            rulings.save("render", "x", {key: {"ruling": "Ruling: scope; old rationale", "drop": False}})
            self.assertIn(key, rulings.load("render", "x"))
            self.assertEqual(rulings.kept("render", "x", context="new context"), {})

    def test_context_tracks_subject_sources_system_and_case_prompts(self):
        header = "| subject sha256 | " + "a" * 64 + " |\n| prompt sha256 | " + "b" * 64 + " |\n"
        header += "| system sha256 | " + "c" * 64 + " |\n| date | 2026-10-23 |\n"
        header += "| irs | 2025 | 1 | whole document | " + "d" * 64 + " | - | - |\n"
        context = rulings.review_context("render", header)
        self.assertEqual(context, rulings.review_context("render", header.replace("2026-10-23", "2026-10-24")))
        for token in ("a" * 64, "b" * 64, "c" * 64, "d" * 64):
            self.assertNotEqual(context, rulings.review_context("render", header.replace(token, "e" * 64)))
        case = "\n## Lines\n\n### case classm.x.1 — prompt sha256 " + "f" * 64 + "; branches: test\n"
        self.assertNotEqual(rulings.review_context("classm", header + case),
                            rulings.review_context("classm", header + case.replace("f" * 64, "e" * 64)))

    def test_context_survives_sidecar_roundtrip_for_dropped_classm_values(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp):
            Path(temp, "classm").mkdir()
            key = ("classm.x.1", "1", "$1", "$2")
            entry = {"ruling": "Ruling: model error; arithmetic", "drop": True, "context": "abc"}
            rulings.save("classm", "x", {key: entry})
            self.assertEqual(rulings.load("classm", "x")[key], entry)
            self.assertTrue(rulings.kept("classm", "x", context="abc")[key].endswith(" [dropped]"))
            self.assertEqual(rulings.kept("classm", "x", context="changed"), {})

    def test_render_writer_reuses_only_its_own_recorded_context(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(R, "LOGS", temp), patch.object(R.subjects, "current", return_value="a" * 64):
            Path(temp, "render").mkdir()
            def write(prompt):
                return R.write_log({"id": "x", "title": "Test"}, "claude-opus-5-5", prompt, [],
                                   [{"key": "1", "label": "Test", "encoded": "source amount"}],
                                   {"1": {"status": "MISMATCH", "reason": "source objection"}}, "raw", {})
            write("original prompt")
            rule.apply("x", {"1": "scope; unsupported case"}, "render")
            path = Path(rulings.log_path("render", "x"))
            write("original prompt")
            self.assertNotIn("Ruling: open", path.read_text())
            write("changed prompt")
            self.assertIn("Ruling: open", path.read_text())

    def test_classm_writer_context_matches_its_case_headings(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(M, "LOGS", temp), patch.object(M.subjects, "current", return_value="a" * 64), \
                patch.object(M, "fixture_path", return_value=str(Path(temp, "fixtures.json"))):
            Path(temp, "classm").mkdir()
            job = {"id": "classm.x.1", "branches": [], "inputs": {},
                   "fill": [{"id": "x.line1", "printed": "1", "label": "Test", "type": "Dollars"}],
                   "project": {"x.line1": {"kind": "money", "cents": 100}}}
            run = {"used": [], "verdicts": {"1": {"value": 2}}, "raw": "raw", "prompt_sha": "b" * 64}
            def write():
                return M.write_outputs({"id": "x", "title": "Test"}, "claude-opus-5-5", [job],
                                       {job["id"]: run}, {job["id"]: {"model_reported": ["claude-opus-5-5"]}})
            write()
            rule.apply("x", {"classm.x.1 — 1": "scope; synthetic test ruling"}, "classm")
            path = Path(rulings.log_path("classm", "x"))
            write()
            self.assertNotIn("Ruling: open", path.read_text())
            run["prompt_sha"] = "c" * 64
            write()
            self.assertIn("Ruling: open", path.read_text())


class AdvisoryStaleLogs(unittest.TestCase):
    """check_logs.py: an advisory family's log fails only when it has gone stale where it would earn credit
    if it were current, and only while its family is callable; otherwise it is reported as stale-ineligible
    and passes. A form is satisfied by a qualified family's current log."""

    TIERS = {"qualified": ["claude"], "advisory": ["deepseek"], "models": {},
             "callable": {"claude": True, "deepseek": True}}

    def run_check(self, blockers, stale="subject changed since the review", callable_=True):
        import check_logs
        tiers = {**self.TIERS, "callable": {**self.TIERS["callable"], "deepseek": callable_}}
        quality = {"quality": {"state": "pending", "blockers": blockers}}

        def faults(kind, fid, family, text):
            return (0, [stale] if family == "deepseek" and stale else [])
        with tempfile.TemporaryDirectory() as d:
            for stem in ("f1", families.stem("f1", "deepseek")):
                Path(d, stem + ".md").write_text("# log\n", encoding="utf-8")
            out = io.StringIO()
            with patch.object(check_logs.families, "load", return_value=tiers), \
                 patch.object(check_logs, "log_faults", side_effect=faults), \
                 patch.object(check_logs.compare_families, "compare", return_value=quality), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                failed = check_logs.check("render", d, "RENDER_LOGS_OPTIONAL", ["f1"])
        return failed, out.getvalue()

    def test_stale_ineligible_log_is_reported_not_failed(self):
        failed, out = self.run_check(["stale subject: deepseek", "model-error noise above 10%"])
        self.assertFalse(failed)
        self.assertIn("f1: stale-ineligible", out)
        self.assertIn("model-error noise above 10%", out)

    def test_stale_log_eligible_when_current_fails(self):
        failed, out = self.run_check(["stale subject: claude, deepseek", "stale source snapshot: i1040gi",
                                      "no verified current request context for deepseek: required input/interface hash differs"])
        self.assertTrue(failed)
        self.assertNotIn("stale-ineligible", out)

    def test_current_ineligible_log_still_passes(self):
        failed, out = self.run_check(["model-error noise above 10%"], stale=None)
        self.assertFalse(failed)
        self.assertNotIn("stale-ineligible", out)

    def test_a_stale_log_of_a_family_that_is_not_callable_is_tolerated(self):
        failed, out = self.run_check(["stale subject: claude, deepseek"], callable_=False)
        self.assertFalse(failed)
        self.assertIn("1 stale-ineligible", out)

    def test_a_qualified_family_stale_log_fails_whatever_its_eligibility(self):
        import check_logs
        tiers = {"qualified": ["claude"], "advisory": [], "models": {}, "callable": {"claude": False}}
        with tempfile.TemporaryDirectory() as d:
            Path(d, "f1.md").write_text("# log\n", encoding="utf-8")
            out = io.StringIO()
            with patch.object(check_logs.families, "load", return_value=tiers), \
                 patch.object(check_logs, "log_faults", return_value=(0, ["subject changed"])), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                self.assertTrue(check_logs.check("render", d, "RENDER_LOGS_OPTIONAL", ["f1"]))


class CarriedSnapshotRows(unittest.TestCase):
    """check_logs.py: a year-carried log's source-snapshot rows are read against the year it was carried from too;
    a row matching neither year's text is stale, and a log not carried is held to this year's alone."""

    def test_carried_rows_match_either_year(self):
        import check_logs
        a, b, c, x = ("a" * 64, "b" * 64, "c" * 64, "e" * 64)
        row = lambda sha, cols: f"| i1 | Instructions | 2025 | p. 1 | {sha} | cols | {cols} |"
        now = {"i1": {"text_sha256": b, "cols_sha256": c}}
        before = {"i1": {"text_sha256": a, "cols_sha256": x}}
        log = "\n".join(["# log", row(a, x)]) + "\n"
        self.assertEqual(check_logs.snapshot_problems("render", log, now, before), [])
        self.assertEqual(check_logs.snapshot_problems("render", log, now, {}),
                         ["render log was made against a different snapshot of i1",
                          "render log was made against a different reading-order text of i1"])
        self.assertEqual(check_logs.snapshot_problems("render", "# log\n" + row(b, c) + "\n", now, before), [])
        self.assertEqual(check_logs.snapshot_problems("render", "# log\n" + row("d" * 64, c) + "\n", now, before),
                         ["render log was made against a different snapshot of i1"])


class RenderedTextGuard(unittest.TestCase):
    """render_compare.py refuses, --dry-run included, when rendered/ is not what the build renders to."""

    def test_the_render_review_refuses_a_rendering_from_before_an_edit(self):
        why = "1 rendered file(s) are not what the current build renders to (rendered/2025/gift.md: differs); regenerate: X"
        for argv in (["--dry-run"], ["--lines", "auto"], ["--from-response"], []):
            with patch.object(R.build_fresh, "rendered_stale", return_value=("rendered text", why)), \
                 patch.object(sys, "argv", ["render_compare.py", "--form", "gift", *argv]), \
                 patch.object(R, "load_form", side_effect=AssertionError("the request was built from stale text")), \
                 patch.object(R, "review_response", side_effect=AssertionError("a model was called")):
                with self.assertRaises(SystemExit) as done:
                    R.main()
            self.assertEqual(done.exception.code, "stale rendered text: " + why)


class FamilyTiers(unittest.TestCase):
    """families.json `qualified`/`advisory`/`callable`: the tiers check_logs.py reads, the refusal of a model
    whose family is not callable, the override and its cost-ledger row, and a qualified family that is not
    callable still satisfying its forms."""

    def setUp(self):
        self.env = patch.dict(os.environ)
        self.env.start()
        self.addCleanup(self.env.stop)
        os.environ.pop(families.UNCALLABLE_ENV, None); os.environ.pop(families.UNCALLABLE_REASON_ENV, None)

    def test_the_tiers_are_disjoint_and_name_their_models(self):
        tiers = families.load()
        self.assertEqual(set(tiers["qualified"]) & set(tiers["advisory"]), set())
        self.assertIn("deepseek", tiers["qualified"])
        self.assertIn("gpt", tiers["advisory"])
        self.assertEqual(tiers["models"]["deepseek"], "deepseek-flash")
        for fam in tiers["qualified"] + tiers["advisory"]:
            self.assertIn(fam, tiers["callable"])

    def test_a_family_in_both_tiers_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, "families.json")
            path.write_text(json.dumps({"qualified": ["claude"], "advisory": ["claude"], "models": {}, "callable": {}}))
            with patch.object(families, "LIST", str(path)), self.assertRaisesRegex(ValueError, "both qualified and advisory"):
                families.load()

    def test_a_family_that_is_not_callable_is_not_called(self):
        self.assertFalse(families.is_callable("claude"))
        self.assertFalse(families.is_callable("gpt"))
        self.assertFalse(families.is_callable("other"))
        self.assertTrue(families.is_callable("deepseek"))

    def test_a_family_that_is_not_callable_is_refused_before_any_transport_or_ledger_row(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(T, "RAW", temp), patch.object(T, "SCRATCH", temp), \
                patch.object(T, "_call_codex", side_effect=AssertionError("must not run codex")):
            with self.assertRaisesRegex(families.NotCallable, "is not callable.*--uncallable-family"):
                T.call_model("PUBLIC", "gpt-6-astra")
            os.environ[families.UNCALLABLE_ENV], os.environ[families.UNCALLABLE_REASON_ENV] = "claude", "why"
            with self.assertRaises(families.NotCallable):
                T.call_model("PUBLIC", "gpt-6-astra")  # the override names another family
            self.assertFalse(os.path.exists(os.path.join(temp, T.LEDGER_NAME)))

    def test_an_overridden_call_records_its_reason(self):
        os.environ[families.UNCALLABLE_ENV], os.environ[families.UNCALLABLE_REASON_ENV] = "gpt", "owner asked for one form"
        meta = {"model_reported": ["gpt-6-astra"], "usage": {}, "cost_usd": None, "transport": "codex-exec"}
        with tempfile.TemporaryDirectory() as temp, patch.object(T, "RAW", temp), patch.object(T, "SCRATCH", temp), \
                patch.object(T, "_call_codex", return_value=("lines: []", meta)):
            T.call_model("PUBLIC", "gpt-6-astra", kind="render", subject="x")
            row = json.loads(Path(temp, T.LEDGER_NAME).read_text())
        self.assertEqual(row["uncallable_family_override"], {"family": "gpt", "reason": "owner asked for one form"})

    def test_a_writer_refuses_a_model_of_a_family_that_is_not_callable(self):
        import argparse
        ap = argparse.ArgumentParser(); ap.add_argument("--model"); families.add_override_args(ap)
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(SystemExit):
            families.apply_override(ap, ap.parse_args(["--model", "gpt-6-astra"]))
        self.assertIn("not callable", err.getvalue())
        for argv in (["--uncallable-family", "gpt"], ["--uncallable-family", "deepseek", "--uncallable-family-reason", "x"]):
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                families.apply_override(ap, ap.parse_args(argv))
        families.apply_override(ap, ap.parse_args(["--model", "gpt-6-astra", "--uncallable-family", "gpt",
                                                   "--uncallable-family-reason", "one form"]))
        self.assertEqual(families.override(), ("gpt", "one form"))

    def test_a_qualified_family_that_is_not_callable_still_satisfies_its_forms(self):
        import check_logs
        tiers = {"qualified": ["claude", "deepseek"], "advisory": ["gpt"], "models": {},
                 "callable": {"claude": False, "deepseek": True, "gpt": False}}
        with tempfile.TemporaryDirectory() as d:
            Path(d, "f1.md").write_text("# claude log\n", encoding="utf-8")
            out = io.StringIO()
            with patch.object(check_logs.families, "load", return_value=tiers), \
                 patch.object(check_logs, "log_faults", return_value=(0, [])), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                failed = check_logs.check("render", d, "RENDER_LOGS_OPTIONAL", ["f1"])
        self.assertFalse(failed)
        self.assertIn("1/1 forms satisfied (claude 1)", out.getvalue())

    def test_a_form_only_an_advisory_family_logged_is_unsatisfied(self):
        import check_logs
        tiers = {"qualified": ["claude"], "advisory": ["deepseek"], "models": {},
                 "callable": {"claude": True, "deepseek": True}}
        with tempfile.TemporaryDirectory() as d:
            Path(d, families.stem("f1", "deepseek") + ".md").write_text("# deepseek log\n", encoding="utf-8")
            out = io.StringIO()
            with patch.object(check_logs.families, "load", return_value=tiers), \
                 patch.object(check_logs, "log_faults", return_value=(0, [])), \
                 contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                failed = check_logs.check("render", d, "RENDER_LOGS_OPTIONAL", ["f1"])
        self.assertTrue(failed)
        self.assertIn("unsatisfied: f1", out.getvalue())

    def test_the_second_family_report_is_kept_while_no_second_family_is_callable(self):
        with tempfile.TemporaryDirectory() as temp:
            report = Path(temp, "second_family.md"); report.write_text("history\n")
            out = io.StringIO()
            with patch.object(C, "REPORT", str(report)), \
                    patch.object(C.families, "load", return_value={"qualified": ["claude"], "advisory": ["deepseek"],
                                                                   "models": {}, "callable": {"claude": False, "deepseek": False}}), \
                    patch.object(C, "compare", side_effect=AssertionError("no comparison")), \
                    contextlib.redirect_stdout(out):
                C.main()
            self.assertEqual(report.read_text(), "history\n")
        self.assertIn("no second family is callable", out.getvalue())


class RenderedSubject(unittest.TestCase):
    def test_citation_text_never_reaches_the_rendered_subject(self):
        import subjects
        line = "- Cite: [f1099div] Instructions for Recipient, boxes 1–16 (January 2024 (continuous-use form); sha256 4ea1de80)\n"
        moved = line.replace("boxes 1–16", "box 1a")
        plain = "- Cite: [f1040] Form 1040 (2025), line 9 (2025; sha256 0123abcd)\n"
        self.assertEqual(subjects.of_rendered("x\n" + line), subjects.of_rendered("x\n" + moved))
        self.assertEqual(subjects.of_rendered(plain), subjects.of_rendered(plain.replace("line 9", "line 10")))
        self.assertNotEqual(subjects.of_rendered("Adds lines 1 and 2\n" + line), subjects.of_rendered("Adds lines 1 and 3\n" + line))


class RenderContext(unittest.TestCase):
    def documents(self):
        def entry(lid, printed, encoded):
            return {"id": lid, "printed": printed, "label": lid, "type": "NonNegDollars",
                    "encoded": encoded, "refusals": []}
        return {
            "root": {"root.credit": entry("root.credit", "11", "Add person.credit over every confirmed person entry.")},
            "person": {
                "person.credit": entry("person.credit", "credit", "Choose — [line eligible = true → line excess] [line eligible = false → line zero]"),
                "person.eligible": entry("person.eligible", "eligible", "Test line wages is greater than 100."),
                "person.excess": entry("person.excess", "excess", "Subtract 10 from line withheld."),
                "person.wages": entry("person.wages", "wages", "Add w2.box3 over every confirmed w2 entry."),
                "person.withheld": entry("person.withheld", "withheld", "Add w2.box4 over every confirmed w2 entry."),
                "person.zero": entry("person.zero", "zero", "Zero."),
            },
            "w2": {"w2.box3": entry("w2.box3", "3", "Input from box 3."),
                   "w2.box4": entry("w2.box4", "4", "Input from box 4.")},
        }

    def test_foreign_printed_fields_follow_their_local_dependencies(self):
        docs = self.documents()
        with patch.object(R, "rendered", side_effect=lambda fid: docs[fid]), \
                patch.object(R, "form_ids", return_value=set(docs)), patch.object(R, "def_titles", return_value={}):
            gloss = R.glossary("root", list(docs["root"].values()))
        ids = [e["id"] for _, e in gloss]
        self.assertEqual(set(ids), set(docs["person"]) | set(docs["w2"]))
        self.assertEqual(len(ids), len(set(ids)))

    def test_local_references_do_not_capture_other_forms_or_marker_prefixes(self):
        docs = self.documents()
        docs["person"]["person.one"] = {**docs["w2"]["w2.box3"], "id": "person.one", "printed": "1"}
        with patch.object(R, "rendered", side_effect=lambda fid: docs[fid]), patch.object(R, "form_ids", return_value=set(docs)):
            self.assertEqual(R.local_printed_refs("Enter w2 line 1 and line 11.", "person"), [])
            self.assertEqual(R.local_printed_refs("Enter person line 1.", "person"), ["person.one"])

    def test_a_prior_year_input_reference_is_not_a_current_calculation_dependency(self):
        docs = self.documents()
        docs["root"]["root.credit"]["encoded"] = "Add person.carry over every confirmed person entry."
        docs["person"]["person.carry"] = {**docs["person"]["person.zero"], "id": "person.carry",
                                          "printed": "(helper)", "encoded": "Input — Last year's line credit."}
        with patch.object(R, "rendered", side_effect=lambda fid: docs[fid]), \
                patch.object(R, "form_ids", return_value=set(docs)), patch.object(R, "def_titles", return_value={}):
            gloss = R.glossary("root", list(docs["root"].values()))
        self.assertEqual([e["id"] for _, e in gloss], ["person.carry"])

    def test_glossary_source_citations_are_selected_without_exposing_yaml(self):
        docs = self.documents()
        sources = {fid: {"id": fid, "title": fid, "tax_year": 2025,
                         "lines": [{"id": e["id"], "printed": e["printed"],
                                    "cite": {"doc": "irs", "locator": "p. 1"},
                                    "expr": {"op": "copy", "from": "PRIVATE_YAML_OPERAND"}}
                                   for e in entries.values()]} for fid, entries in docs.items()}
        with patch.object(R, "rendered", side_effect=lambda fid: docs[fid]), \
                patch.object(R, "form_ids", return_value=set(docs)), patch.object(R, "def_titles", return_value={}), \
                patch.object(R, "load_form", side_effect=lambda fid: sources[fid]):
            context = R.source_context(sources["root"])
            prompt = R.build_prompt(sources["root"], "ARCHIVED IRS TEXT")
        self.assertEqual(len(context["lines"]), 9)
        self.assertIn("person line eligible", prompt)
        self.assertIn("person line excess", prompt)
        self.assertIn("person line withheld", prompt)
        self.assertNotIn("PRIVATE_YAML_OPERAND", prompt)

    def test_real_schedule3_context_contains_withholding_and_foreign_tax_sources(self):
        context = R.source_context(T.load_form("s3"))
        excerpt, used = T.excerpt_for(context, T.manifest())
        pages = {row["doc"]: set(row["pages"]) for row in used}
        self.assertIn(117, pages["i1040gi"])
        self.assertIn(1, pages["i1116"])
        self.assertIn("Figure this amount separately for you and your spouse", excerpt)
        prompt = R.build_prompt(T.load_form("s3"), excerpt)
        self.assertIn("person line eligible", prompt)
        self.assertIn("person line excess", prompt)


class NoiseRule(unittest.TestCase):
    def test_skipped_worked_values_cannot_dilute_noise_or_earn_credit(self):
        expected = log(["AGREE"] + ["SKIPPED"] * 9)
        second = log(["DISAGREE"] + ["SKIPPED"] * 9, {0: "model error; arithmetic"})
        result = C.quality("classm", expected, second)
        self.assertEqual(result["judged"], 1)
        self.assertTrue(result["above_limit"])
        self.assertEqual(C.quality("classm", log(["SKIPPED"]), log(["SKIPPED"]))["state"], "no lines")
        self.assertEqual(C.quality("classm", log(["AGREE"]), log(["SKIPPED"]))["missing"], ["0"])

    def test_skips_are_not_reported_as_disputes_or_independence_findings(self):
        a = log(["AGREE", "SKIPPED", "SKIPPED"])
        b = log(["SKIPPED", "SKIPPED", "AGREE"])
        for record, model in ((a, "claude-opus-5-5"), (b, "deepseek-flash")):
            record.update(model=model, reported=model, subject="same", policy="test", sources=[])
        with patch.object(C, "parse_log", side_effect=[a, b]), patch.object(C.subjects, "current", return_value="same"):
            result = C.compare("classm", "f2441", "deepseek")
        self.assertEqual(result["judged"], [])
        self.assertEqual(result["yield"], [])
        self.assertEqual(result["both_disputed"], [])

    def test_correct_systematic_objection_is_not_noise(self):
        expected = log(["MATCH"] * 10)
        second = log(["MISMATCH"] * 10, {i: "finding; source p. 1 says a different amount" for i in range(10)})
        result = C.quality("render", expected, second)
        self.assertEqual(result["state"], "pass")
        self.assertEqual(result["model_errors"], 0)

    def test_unprovided_interface_contract_stays_pending_without_counting_as_model_noise(self):
        result = C.quality('transcription', log(['AGREE']), log(['DISAGREE'], {0: 'interface gap; the IRS does not define this adapter'}))
        self.assertEqual(result['state'], 'pending')
        self.assertEqual(result['model_errors'], 0)
        self.assertEqual(result['categories']['0'], 'interface_gap')

    def test_one_in_ten_model_errors_passes_but_one_in_nine_does_not(self):
        for n, state in ((10, "pass"), (9, "pending")):
            with self.subTest(n=n):
                result = C.quality("render", log(["MATCH"] * n),
                                   log(["MISMATCH"] + ["MATCH"] * (n - 1), {0: "model error; source p. 1 supports the project"}))
                self.assertEqual(result["state"], state)

    def test_representation_scope_and_ambiguity_are_not_noise(self):
        for ruling in ("representation; distinct equivalent structure", "scope; the situation is refused",
                       "ambiguity; owner chose the documented reading", "equivalent; same value"):
            with self.subTest(ruling=ruling):
                self.assertEqual(C.quality("transcription", log(["AGREE"]), log(["DISAGREE"], {0: ruling}))["state"], "pass")

    def test_open_or_unclassified_rulings_do_not_earn_evidence(self):
        for ruling in ("", "open", "project retained because I say so"):
            self.assertEqual(C.quality("render", log(["MATCH"]), log(["UNCLEAR"], {0: ruling}))["state"], "pending")

    def test_missing_lines_cannot_improve_noise_eligibility(self):
        second = log(["MATCH"] * 9 + ["MISSING"])
        result = C.quality("render", log(["MATCH"] * 10), second)
        self.assertEqual(result["judged"], 9)
        self.assertEqual(result["state"], "pending")
        self.assertEqual(result["missing"], ["9"])

    def test_invalid_and_duplicate_verdicts_cannot_pass(self):
        invalid = C.quality("render", log(["MATCH"]), log(["FOO"]))
        duplicate = log(["MATCH"]); duplicate["duplicates"] = ["0"]
        self.assertEqual(invalid["state"], "pending")
        self.assertEqual(C.quality("render", log(["MATCH"]), duplicate)["state"], "pending")

    def test_extra_lines_cannot_dilute_model_errors(self):
        result = C.quality("render", log(["MATCH"]),
                           log(["MISMATCH"] + ["MATCH"] * 10, {0: "model error; unsupported claim"}))
        self.assertEqual(result["judged"], 1)
        self.assertEqual(result["model_errors"], 1)
        self.assertTrue(result["above_limit"])
        self.assertEqual(result["state"], "pending")
        self.assertEqual(len(result["unexpected"]), 10)

    def test_stale_subject_and_empty_review_cannot_pass(self):
        self.assertEqual(C.quality("render", log(["MATCH"]), log(["MATCH"]), ["deepseek"])["state"], "pending")
        self.assertEqual(C.quality("render", log([]), log([]))["state"], "no lines")

    def test_parser_preserves_ruling_and_detects_duplicates(self):
        text = "| model requested | deepseek-v4-pro |\n\n## Lines\n\n"
        text += "### 1 — a\nStatus: **MISMATCH**\n\nModel: different amount\n\nRuling: model error; p. 1 says 5\n\n"
        text += "### 1 — a\nStatus: **MATCH**\n\nModel: matches\n\n## Raw response\n"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "log.md"; path.write_text(text)
            result = C.parse_log("render", path)
        self.assertEqual(result["duplicates"], ["1"])


class RawResponseValidation(unittest.TestCase):
    def test_render_duplicate_cannot_replace_an_objection_with_a_match(self):
        rows = [{"key": "1", "status": s, "reason": "source reason"} for s in ("MISMATCH", "MATCH")]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            R.extract(json.dumps({"lines": rows}))

    def test_render_invalid_status_and_empty_reason_fail(self):
        for status, reason in (("YES", "source reason"), ("MATCH", ""), ("MATCH", None)):
            with self.subTest(status=status, reason=reason):
                with self.assertRaises(ValueError):
                    R.extract(json.dumps({"lines": [{"key": "1", "status": status, "reason": reason}]}))

    def test_transcription_duplicate_cannot_replace_a_computation(self):
        row = {"id": "x.line1", "printed": "1", "expr": {"op": "param", "ref": "sales.zero"}}
        with self.assertRaisesRegex(ValueError, "duplicate"):
            T.extract_yaml(json.dumps({"lines": [row, row]}))

    def test_worked_value_duplicate_cannot_replace_an_answer(self):
        rows = [{"printed": key, "value": value} for key, value in (("line 1", 1), ("1", 2))]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            M.extract(json.dumps({"lines": rows}))

    def test_malformed_transcription_lines_fail(self):
        for rows in ({}, [None], [{"printed": "1"}]):
            with self.subTest(rows=rows):
                with self.assertRaises(ValueError):
                    T.extract_yaml(json.dumps({"lines": rows}))


class WorkedValueParsing(unittest.TestCase):
    def test_blank_is_distinct_from_numeric_zero_in_every_value_type(self):
        for typ in ("Dollars", "NonNegDollars", "Bool", "Count", "Rate", "Enum(status)"):
            for raw in ("", "blank", "skipped", "n/a", None):
                with self.subTest(typ=typ, raw=raw):
                    self.assertEqual(M.parse_value(raw, typ), {"kind": "blank"})

    def test_printed_zero_remains_a_numeric_assertion(self):
        self.assertEqual(M.parse_value("-0-", "Dollars"), {"kind": "money", "cents": 0})
        self.assertEqual(M.parse_value("0", "Count"), {"kind": "count", "value": 0})
        self.assertEqual(M.parse_value("no", "Bool"), {"kind": "bool", "value": False})
        self.assertEqual(M.parse_value("0%", "Rate"), {"kind": "rate", "num": 0, "den": 1})

    def test_invalid_bool_and_fractional_count_cannot_become_agreements(self):
        with self.assertRaises(ValueError):
            M.parse_value("unresolved", "Bool")
        with self.assertRaises(ValueError):
            M.parse_value("1.6", "Count")

    def test_skipped_zero_is_not_written_as_a_worked_value_fixture(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(M, "LOGS", temp), patch.object(M.subjects, "current", return_value="a" * 64), \
                patch.object(M, "fixture_path", return_value=str(Path(temp, "fixtures.json"))):
            Path(temp, "classm").mkdir()
            job = {"id": "classm.x.1", "branches": [], "inputs": {},
                   "fill": [{"id": "x.line1", "printed": "1", "label": "Test", "type": "Dollars"}],
                   "project": {"x.line1": {"kind": "money", "cents": 0}}}
            run = {"used": [], "verdicts": {"1": {"value": "blank", "work": "Part skipped"}},
                   "raw": "raw", "prompt_sha": "b" * 64}
            path, counts = M.write_outputs({"id": "x", "title": "Test"}, "claude-opus-5-5", [job],
                                          {job["id"]: run}, {job["id"]: {"model_reported": ["claude-opus-5-5"]}})
            self.assertEqual(counts["SKIPPED"], 1)
            self.assertEqual(counts["AGREE"], 0)
            self.assertIn("Status: **SKIPPED**", Path(path).read_text())
            self.assertEqual(json.loads(Path(temp, "fixtures.json").read_text())["cases"][0]["expect"], {})


class UnparsedClassmReply(unittest.TestCase):
    # An unquoted colon inside a value: yaml.scanner.ScannerError, "mapping values are not allowed here".
    MALFORMED = ('Working.\n\n```yaml\nlines:\n  - printed: "1"\n    value: "5.00"\n'
                 '    work: add line A: 2 and line B: 3\n```\n')
    GOOD = 'lines:\n  - printed: "1"\n    value: "5.00"\n    work: "2 + 3"\n'

    def test_malformed_reply_is_a_value_error_and_an_unparsed_case(self):
        with self.assertRaisesRegex(ValueError, "not valid YAML"):
            M.extract(self.MALFORMED)
        verdicts, reason = M.extract_case(self.MALFORMED)
        self.assertEqual(verdicts, {})
        self.assertIn("mapping values are not allowed", reason)
        self.assertEqual(M.extract_case(self.GOOD)[1], None)

    def test_an_earlier_draft_block_is_not_used(self):
        draft = "```yaml\n" + self.GOOD + "```\n\nRevised:\n\n" + self.MALFORMED
        self.assertEqual(M.extract_case(draft)[0], {})

    def test_unparsed_case_is_recorded_and_the_other_case_is_compared(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(M, "LOGS", temp), patch.object(M.subjects, "current", return_value="a" * 64), \
                patch.object(M, "fixture_path", return_value=str(Path(temp, "fixtures.json"))):
            Path(temp, "classm").mkdir()
            fill = [{"id": "x.line1", "printed": "1", "label": "Test", "type": "Dollars"}]
            jobs, runs = [], {}
            for n, reply in ((1, self.MALFORMED), (2, self.GOOD)):
                job = {"id": f"classm.x.{n}", "branches": [], "inputs": {}, "fill": fill,
                       "project": {"x.line1": {"kind": "money", "cents": 500}}}
                verdicts, reason = M.extract_case(reply)
                jobs.append(job)
                runs[job["id"]] = {"used": [], "verdicts": verdicts, "parse_error": reason, "raw": reply,
                                   "prompt_sha": "b" * 64}
            path, counts = M.write_outputs({"id": "x", "title": "Test"}, "claude-opus-5-5", jobs, runs,
                                           {j["id"]: {"model_reported": ["claude-opus-5-5"]} for j in jobs})
            self.assertEqual((counts["AGREE"], counts["MISSING"]), (1, 1))
            log = Path(path).read_text()
            self.assertIn("Reply not parsed: reply is not valid YAML", log)
            self.assertIn("work: add line A: 2 and line B: 3", log.partition("## Raw responses")[2])


class ArchivedSkippedAudit(unittest.TestCase):
    def example(self, raw):
        text = ('# Test\n\n## Lines\n\n### classm.x.1 — 1 — Amount\nStatus: **AGREE**\n\nValue: $0.00\n'
                '\n## Raw responses\n\n### classm.x.1\n\n```yaml\nlines:\n'
                f'  - printed: "1"\n    value: {json.dumps(raw)}\n    work: "source answer"\n```\n')
        cases = {"classm.x.1": {"id": "classm.x.1", "evidence_note": "original",
                                "expect": {"x.line1": {"kind": "money", "cents": 0}}}}
        doc = {"lines": [{"id": "x.line1", "printed": "1"}]}
        return text, cases, doc

    def test_archived_blank_loses_assertion_without_altering_raw_response(self):
        text, cases, doc = self.example("blank")
        result, removed, changed = skipped.reclassify(text, cases, doc)
        self.assertEqual(removed, [("classm.x.1", "x.line1")])
        self.assertEqual(changed, 1)
        self.assertEqual(cases["classm.x.1"]["expect"], {})
        self.assertEqual(text.partition("## Raw responses")[2], result.partition("## Raw responses")[2])
        self.assertIn("Status: **SKIPPED**", result)
        self.assertEqual(skipped.reclassify(result, cases, doc)[1:], ([], 0))

    def test_explicit_numeric_zero_keeps_its_assertion(self):
        text, cases, doc = self.example("0.00")
        result, removed, changed = skipped.reclassify(text, cases, doc)
        self.assertEqual(result, text)
        self.assertEqual((removed, changed), ([], 0))
        self.assertIn("x.line1", cases["classm.x.1"]["expect"])

    def test_unknown_line_mapping_stops_the_audit(self):
        text, cases, doc = self.example("blank")
        doc["lines"][0]["printed"] = "2"
        with self.assertRaisesRegex(ValueError, "cannot map"):
            skipped.reclassify(text, cases, doc)


class DeepSeekTransport(unittest.TestCase):
    def test_unselected_model_is_rejected_before_network_or_keychain(self):
        with patch.object(families, "selected_model", return_value="deepseek-flash"), patch.object(T, "_deepseek_key", side_effect=AssertionError("must not read keychain")), patch.object(T, "_call_deepseek", side_effect=AssertionError("must not call model")):
            with self.assertRaisesRegex(ValueError, "selected model"):
                T.call_model("PUBLIC", "deepseek-v4-pro")

    def test_family_members_cannot_substitute_for_the_selected_model(self):
        with patch.object(families, "selected_model", return_value="deepseek-flash"):
            self.assertEqual(C.model_blockers("render", "deepseek", {"model": "deepseek-flash", "reported": "deepseek-flash"}), [])
            for requested, reported in (("deepseek-v4-pro", "deepseek-v4-pro"), ("deepseek-flash", "deepseek-v4-pro")):
                self.assertTrue(C.model_blockers("render", "deepseek", {"model": requested, "reported": reported}))

    def test_peer_reset_retries_the_same_request(self):
        response = {"model": "deepseek-v4-pro", "choices": [{"message": {"content": "lines: []"}}]}
        with patch.object(T, "_deepseek_key", return_value="TEST-ONLY"), patch("urllib.request.urlopen", side_effect=[ConnectionResetError(), io.BytesIO(json.dumps(response).encode())]) as send, patch("time.sleep") as sleep:
            result, meta = T._call_deepseek("PUBLIC", "deepseek-v4-pro", 1, "SYSTEM", max_output_tokens=131072)
        self.assertEqual(result, "lines: []")
        self.assertEqual(meta["attempts"], 2)
        self.assertEqual(sleep.call_count, 1)
        self.assertEqual(send.call_args_list[0].args[0].data, send.call_args_list[1].args[0].data)
        self.assertEqual(json.loads(send.call_args_list[0].args[0].data)["max_tokens"], 131072)

    def test_peer_reset_retry_count_is_bounded(self):
        with patch.object(T, "_deepseek_key", return_value="TEST-ONLY"), patch.object(T, "DEEPSEEK_RETRIES", 2), patch("urllib.request.urlopen", side_effect=ConnectionResetError()) as send, patch("time.sleep") as sleep:
            with self.assertRaisesRegex(RuntimeError, "connection failed"):
                T._call_deepseek("PUBLIC", "deepseek-v4-pro", 1, "SYSTEM")
        self.assertEqual(send.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_options_cannot_be_silently_ignored_by_another_transport(self):
        for args in ({"reasoning_effort": "max"}, {"max_output_tokens": 131072}):
            with self.subTest(args=args), patch.object(T, "_call_claude", side_effect=AssertionError("no network")), \
                    patch.object(families, "is_callable", return_value=True):
                with self.assertRaisesRegex(ValueError, "only by the DeepSeek"):
                    T.call_model("PUBLIC", "claude-test", **args)


class IndependentPrompt(unittest.TestCase):
    def test_prompt_schema_compiles_and_distinguishes_nested_tests_from_bare_bool_ids(self):
        samples = [
            {"op": "test", "all": [{"op": "test", "eq": ["example.flag", {"const": True}]}]},
            {"op": "test", "all": ["example.flag"]},
            {"op": "copy", "from": "example.amount"},
            {"op": "copy", "from": {"const": 0}},
            {"op": "bracket_schedule", "table": "rate_schedule", "key": "example.amount", "status": "example.status"},
        ]
        code = """import { readFileSync } from 'node:fs';
import { Ajv2020 } from 'ajv/dist/2020.js';
const {schema,samples}=JSON.parse(readFileSync(0,'utf8'));
const validate=new Ajv2020({strict:false}).compile(schema);
process.stdout.write(JSON.stringify(samples.map(sample=>validate(sample))));"""
        result = subprocess.run(["node", "--input-type=module", "-e", code],
                                input=json.dumps({"schema": T.expression_schema(), "samples": samples}),
                                text=True, capture_output=True, check=True, cwd=T.ROOT)
        self.assertEqual(json.loads(result.stdout), [True, False, True, False, False])

    def test_table_interfaces_preserve_key_order_without_cells_or_rules(self):
        table = {"id": "public_rates", "title": "Printed rate table", "kind": "keyed",
                 "keys": [{"name": "period", "type": "Enum(period)"}, {"name": "year", "type": "Count"}],
                 "cell": "Rate", "rows": [{"keys": ["first", 1], "value": "PRIVATE_CELL"}],
                 "note": "PRIVATE_RULE"}
        reserved = {"id": "rate_schedule", "title": "PRIVATE_RESERVED_TABLE", "kind": "bracket_schedule"}
        text = T.table_notes([table, reserved])
        self.assertIn("public_rates", text)
        self.assertIn("[period: Enum(period), year: Count]", text)
        self.assertIn("result Rate", text)
        self.assertNotIn("PRIVATE", text)

    def test_fast_project_parser_preserves_the_entire_form_catalog(self):
        paths = [*Path(T.FORMS).glob("*.yaml"), Path(T.ROOT) / "params" / f"{T.Y}.yaml"]
        for path in paths:
            with self.subTest(path=path.name):
                self.assertEqual(T.project_yaml(path), yaml.safe_load(path.read_text()))

    def test_computed_labels_and_expression_do_not_enter_prompt(self):
        inp = {"id": "fake.input", "printed": "1", "type": "NonNegDollars", "label": "INPUT_LABEL",
               "expr": {"op": "input", "source": "Box 1 of the supplied document"}}
        output = {"id": "fake.line2", "printed": "2", "type": "NonNegDollars", "label": "PRIVATE_COMPUTED_LABEL",
                  "expr": {"op": "copy", "from": "PRIVATE_OPERAND"}}
        helper = {"id": "fake.result", "printed": "(helper)", "type": "NonNegDollars", "label": "PRIVATE_HELPER_LABEL",
                  "expr": {"op": "copy", "from": "PRIVATE_OPERAND"}}
        form = {"id": "fake", "title": "Fake worksheet", "tax_year": 2025, "lines": [inp, output, helper]}
        with patch.object(T, "exported_lines", return_value=[helper]), patch.object(T, "collection_notes", return_value=""), patch.object(T, "screen_notes", return_value=""):
            prompt = T.build_prompt(form, "PUBLIC ARCHIVED TEXT", {}, {})
        for forbidden in ("PRIVATE_COMPUTED_LABEL", "PRIVATE_HELPER_LABEL", "PRIVATE_OPERAND"):
            self.assertNotIn(forbidden, prompt)
        self.assertIn("fake.result", prompt)
        self.assertIn("Box 1 of the supplied document", prompt)
        self.assertIn("PUBLIC ARCHIVED TEXT", prompt)

    def test_reference_catalog_omits_computed_label(self):
        line = {"id": "x.a", "printed": "2", "type": "Dollars", "label": "PRIVATE_CALCULATION",
                "expr": {"op": "sum", "of": ["PRIVATE_OPERAND"]}}
        text = T.reference_note({"id": "x"}, line)
        self.assertIn("printed '2'", text)
        self.assertNotIn("PRIVATE", text)


class PartialInputContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = contracts.load('dependent', T.Y)
        cls.project = T.load_form('dependent')['lines']

    def assess(self, lines, prompt=None):
        return contracts.assess('dependent', T.Y, lines, T.model_type_context(),
                                contracts.public_prompt(self.bank) if prompt is None else prompt)

    def test_authored_cases_include_decidable_and_genuinely_missing_timing(self):
        result = self.assess(self.project)
        self.assertEqual((result['state'], len(result['cases']), result['request_context']), ('pass', 10, 'included'))
        unknown = next(test for test in result['cases'] if test['id'] == 'P09')['outputs'][1]
        self.assertEqual(unknown['actual']['kind'], 'unknown')
        self.assertEqual(unknown['actual']['input'], 'dependent[sample].dc_over12_care')

    def test_negative_care_facts_do_not_inherit_qualified_expenses(self):
        for test in contracts.cases(self.bank):
            facts = test['inputs']
            age = facts['dependent[sample].age']
            incapable = facts['dependent[sample].dc_incapable']
            if not incapable and (age >= 14 or (age == 13 and facts.get('dependent[sample].dc_under13') is False)):
                with self.subTest(case=test['id']):
                    self.assertEqual(facts['dependent[sample].dc_paid'], 0)

    def test_type_valid_unconditional_timing_dependency_fails_partial_cases(self):
        changed = json.loads(json.dumps(self.project))
        next(line for line in changed if line['id'] == 'dependent.dc_qp')['expr'] = {'op': 'copy', 'from': 'dependent.dc_under13'}
        self.assertEqual(T.validate_model_types('dependent', changed), [])
        result = self.assess(changed)
        self.assertEqual(result['state'], 'fail')
        output = result['cases'][0]['outputs'][0]
        self.assertFalse(output['pass'])
        self.assertEqual(output['actual']['kind'], 'unknown')

    def test_false_default_cannot_pass_positive_or_undetermined_box_cases(self):
        changed = json.loads(json.dumps(self.project))
        next(line for line in changed if line['id'] == 'dependent.dc_line2c')['expr'] = {'op': 'test', 'ne': [{'const': True}, {'const': True}]}
        result = self.assess(changed)
        self.assertEqual(result['state'], 'fail')
        self.assertFalse(next(test for test in result['cases'] if test['id'] == 'P09')['pass'])

    def test_invalid_count_choose_is_never_evaluated(self):
        changed = json.loads(json.dumps(self.project))
        next(line for line in changed if line['id'] == 'dependent.dc_count')['expr'] = {'op': 'choose', 'alternatives': [{'guard': {'op': 'test', 'eq': [{'const': True}, {'const': True}]}, 'then': 'dependent.one'}]}
        result = self.assess(changed)
        self.assertEqual((result['state'], result['cases']), ('invalid', []))

    def test_nonboolean_refusal_gate_is_rejected_before_evaluation(self):
        changed = json.loads(json.dumps(self.project))
        next(line for line in changed if line['id'] == 'dependent.dc_qp')['refuses'] = ['dependent.age']
        result = self.assess(changed)
        self.assertEqual((result['state'], result['cases']), ('invalid', []))

    def test_public_projection_never_exposes_reference_answers_or_rationales(self):
        bank = json.loads(json.dumps(self.bank))
        bank['cases'][0]['expect']['dependent[sample].dc_qp']['value'] = 'PRIVATE_EXPECTED'
        bank['cases'][0]['basis'] = 'PRIVATE_RATIONALE'
        prompt = contracts.public_prompt(bank)
        self.assertNotIn('PRIVATE_', prompt)
        self.assertIn('dependent[sample].age', prompt)

    def test_diagnostic_without_fact_cases_in_original_request_cannot_claim_inclusion(self):
        result = self.assess(self.project, 'Earlier actual request')
        self.assertEqual((result['state'], result['request_context']), ('pass', 'absent'))

    def test_changed_host_case_bank_invalidates_ruling_context(self):
        header = '| comparison policy | checked-expression-types-v2 |\n'
        header += '| partial-input bank sha256 | ' + 'a' * 64 + ' |\n'
        self.assertNotEqual(rulings.review_context('transcription', header),
                            rulings.review_context('transcription', header.replace('a' * 64, 'b' * 64)))

    def test_required_bank_cannot_silently_disappear(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(contracts, 'DIRECTORY', Path(temp)):
            with self.assertRaises(FileNotFoundError):
                contracts.load('dependent', T.Y)

    def test_absent_stale_or_failing_partial_checks_block_either_family(self):
        parse = C.parse_log
        for field, value in [('partial_context', 'absent'), ('partial_bank', 'old'), ('partial_result', 'fail')]:
            def record(kind, path):
                result = parse(kind, path)
                result.update(partial_policy=contracts.POLICY, partial_bank=contracts.bank_sha(self.bank),
                              partial_context='included', partial_result='pass')
                if families.split_stem(Path(path).stem)[1] == 'claude':
                    result[field] = value
                return result
            with self.subTest(field=field), patch.object(C, 'parse_log', side_effect=record):
                result = C.compare('transcription', 'dependent', 'deepseek')['quality']
                self.assertTrue(any('source-based partial-input checks: claude' in blocker for blocker in result['blockers']))


class CompleteInputContext(unittest.TestCase):
    def test_foreign_refusal_and_visibility_dependencies_are_source_targets(self):
        gate={'id':'probe.gate','printed':'(gate)','type':'Bool','expr':{'op':'test','eq':['probe.answer',{'const':True}]}}
        doc={'id':'probe','lines':[gate]}
        other={'id':'other.value','expr':{'op':'param','ref':'zero'}}
        for use in [{'refuses':[{'when':'probe.gate'}]}, {'shown_when':'probe.gate'}]:
            with self.subTest(use=use), patch.object(T,'ALL_LINES',{'other.value':('other',{**other,**use})}), \
                    patch.object(T,'load_defs',return_value={}), patch.object(adapters,'excluded_ids',return_value=set()):
                self.assertEqual(T.exported_lines(doc),[gate])

    def test_question_words_cannot_create_a_false_foreign_dependency(self):
        gate={'id':'probe.gate','printed':'(gate)','type':'Bool','expr':{'op':'test','eq':['probe.answer',{'const':True}]}}
        other={'expr':{'op':'input','source':'A description mentions "probe.gate" but does not read it.'}}
        with patch.object(T,'ALL_LINES',{'other.answer':('other',other)}), \
                patch.object(T,'load_defs',return_value={}), patch.object(adapters,'excluded_ids',return_value=set()):
            self.assertEqual(T.exported_lines({'id':'probe','lines':[gate]}),[])

    def test_old_household_logs_do_not_cover_newly_discovered_hoh_target(self):
        targets=T.required_target_keys(T.load_form('household'))
        self.assertIn('household.hoh_fails',targets)
        parse=C.parse_log
        def old_inventory(kind,path):
            record=parse(kind,path)
            record['lines'].pop('household.hoh_fails',None)
            record['input_context_policy']='legacy-unrecorded'
            return record
        with patch.object(C,'parse_log',side_effect=old_inventory):
            quality=C.compare('transcription','household','deepseek')['quality']
        self.assertTrue(any('current source targets not judged' in b and 'household.hoh_fails' in b for b in quality['blockers']))

    def test_own_collection_catalog_does_not_offer_hidden_computed_helpers(self):
        own=T.collection_notes('carloan')
        others=T.collection_notes()
        self.assertNotIn('carloan.qpvli (',own)
        self.assertIn('carloan.interest (',own)
        self.assertIn('carloan.qpvli (',others)
        self.assertIn('person.income179 (',own)

    def test_saved_request_must_contain_late_meaning_before_completeness_passes(self):
        question = "Relationship. " + "Public context. " * 14 + "Grandnieces require the household test."
        lines = {"fake.relationship": ("fake", {"expr": {"op": "input", "source": question}})}
        with patch.object(T, "load_all_lines", return_value=lines):
            self.assertEqual(T.missing_input_context(question[:160]), ["fake.relationship"])
            self.assertEqual(T.missing_input_context(question.replace(" ", "\n")), [])

    def test_late_enum_semantics_survive_own_and_foreign_input_catalogs(self):
        question = "Relationship category. " + "Public interface description. " * 12 + "sibling_descendant excludes listed nieces and nephews."
        line = {"id": "fake.relationship", "printed": "1", "type": "Enum(relationship)",
                "expr": {"op": "input", "source": question}}
        form = {"id": "fake", "title": "Fake worksheet", "tax_year": 2025, "lines": [line]}
        with patch.object(T, "exported_lines", return_value=[]), patch.object(T, "collection_notes", return_value=""), patch.object(T, "screen_notes", return_value=""):
            prompt = T.build_prompt(form, "PUBLIC ARCHIVED TEXT", {}, {})
        self.assertIn(question, prompt)
        self.assertIn(question, T.reference_note(form, line))

    def test_late_scope_exception_survives_refusal_catalog(self):
        question = "Outside scope? " + "Public screening detail. " * 14 + "Except the specifically included timing case."
        gate = {"id": "fake.gate", "printed": "(screen)", "type": "Bool", "expr": {"op": "input", "source": question}}
        target = {"id": "fake.result", "expr": {"op": "copy", "from": "fake.amount"}, "refuses": [{"when": "fake.gate"}]}
        with patch.object(T, "load_all_lines", return_value={"fake.gate": ("fake", gate), "fake.result": ("fake", target)}):
            self.assertIn(question, T.screen_notes())


class LiteralUnits(unittest.TestCase):
    def test_count_threshold_cannot_agree_with_money_threshold(self):
        project = [
            {"id": "probe.months", "printed": "(helper)", "label": "Months", "type": "Count", "expr": {"op": "input", "source": "Months"}},
            {"id": "probe.result", "printed": "1", "label": "Threshold", "type": "Bool", "expr": {"op": "test", "gt": ["probe.months", {"const": 6, "type": "Count"}]}},
        ]
        second = json.loads(json.dumps(project))
        second[1]["expr"]["gt"][1].pop("type")
        with patch.object(T, "model_type_context", return_value=ModelExpressionTypes.context(project)):
            results, _ = T.compare("probe", project, second)
        self.assertEqual(results[0]["status"], "DISAGREE")

    def test_zero_and_one_parameters_keep_their_units(self):
        expander = T.Expander("probe", [], defs={}, params={"count.zero": 0, "count.one": 1, "money.zero": 0},
                              param_types={"count.zero": "Count", "count.one": "Count", "money.zero": "Dollars"})
        for value, name in [(0, "count.zero"), (1, "count.one")]:
            self.assertEqual(expander.param(name), {"const": value, "type": "Count"})
        self.assertEqual(expander.param("money.zero"), {"const": 0})

    def test_definition_and_foreign_helper_expansion_keep_parameter_units(self):
        line = {"id": "result", "printed": "1", "type": "Count", "expr": {"op": "param", "ref": "count.zero"}}
        defs = {"inner": {"id": "inner", "lines": [line]}}
        expander = T.Expander("probe", [], defs=defs, params={"count.zero": 0}, param_types={"count.zero": "Count"})
        self.assertEqual(expander.ref({"def": "inner", "line": "result", "bind": {}}, 0), {"const": 0, "type": "Count"})
        foreign = {**line, "id": "other.zero", "printed": "(helper)"}
        with patch.object(T, "ALL_LINES", {"other.zero": ("other", foreign)}):
            self.assertEqual(expander.ref("other.zero", 0), {"const": 0, "type": "Count"})

    def test_only_money_zero_is_elided_from_sum(self):
        expander = T.Expander("probe", [], defs={})
        money = {"op": "sum", "of": [{"const": 0}, {"const": 5}]}
        self.assertEqual(expander.expr(money), {"const": 5})
        for zero in ({"const": False}, {"const": 0, "type": "Count"}):
            self.assertFalse(T.money_zero(zero))
            self.assertEqual(expander.expr({"op": "sum", "of": [zero, {"const": 5}]})["op"], "sum")

    def test_money_one_does_not_become_boolean_true(self):
        condition = {"id": "probe.condition", "printed": "(helper)", "type": "Bool", "expr": {"op": "test", "eq": ["probe.flag", {"const": True}]}}
        expander = T.Expander("probe", [condition], defs={})
        boolean = expander.expr({"op": "test", "eq": ["probe.condition", {"const": True}]})
        money = expander.expr({"op": "test", "eq": ["probe.condition", {"const": 1}]})
        self.assertNotEqual(T.canonical(boolean), T.canonical(money))
        self.assertEqual(money["test"], "eq")

    def test_bare_number_is_not_a_valid_operand(self):
        expander = T.Expander("probe", [], defs={})
        self.assertIn("unknown", expander.ref(6, 0))
        self.assertEqual(expander.ref({"const": 6}, 0), {"const": 6})

    def test_comparison_policy_changes_ruling_context_without_changing_request(self):
        head = "| prompt sha256 | " + "a" * 64 + " |\n"
        typed = head + "| comparison policy | typed-literals-v1 |\n"
        self.assertNotEqual(rulings.review_context("transcription", head), rulings.review_context("transcription", typed))


class ConcurrentWorkedReceipts(unittest.TestCase):
    def test_concurrent_cases_keep_their_own_prompt_response_and_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, 'jobs.json')
            jobs = [{'id': f'classm.fake.{i}', 'doc': 'fake', 'fill': [], 'given': [], 'own_inputs': []} for i in (1, 2, 3)]
            path.write_text(json.dumps({'jobs': jobs}))
            barrier = threading.Barrier(2)
            def reply(prompt, model, base, *args, **kw):
                if prompt != 'classm.fake.1':  # the first case runs alone; the others side by side
                    barrier.wait(timeout=5)
                return 'lines: []\n# ' + prompt, {'cost_usd': 0}
            with patch.object(M, 'JOBS', str(path)), patch.object(M, 'RAW', temp), \
                    patch.object(M.subprocess, 'run'), patch.object(M, 'load_form', return_value={'id': 'fake', 'lines': []}), \
                    patch.object(M, 'manifest', return_value={}), patch.object(M, 'excerpt_for', return_value=('SOURCE', [])), \
                    patch.object(M, 'build_prompt', side_effect=lambda form, job: job['id']), \
                    patch.object(M, 'review_response', side_effect=reply), \
                    patch.object(M, 'write_outputs', return_value=('LOG', {'AGREE': 0, 'DISAGREE': 0, 'SKIPPED': 0, 'MISSING': 0})) as write, \
                    patch.object(sys, 'argv', ['classm.py', '--doc', 'fake', '--model', 'deepseek-flash', '--case-jobs', '2']):
                with self.assertRaises(SystemExit) as done:
                    M.main()
                self.assertEqual(done.exception.code, 0)
            runs = write.call_args.args[3]
            self.assertEqual(list(runs), [job['id'] for job in jobs])
            for job in jobs:
                self.assertEqual(runs[job['id']]['raw'], 'lines: []\n# ' + job['id'])
                self.assertEqual(runs[job['id']]['prompt_sha'], transcription_audit.sha(job['id']))


class HsaPartialInputs(unittest.TestCase):
    def assess(self, lines):
        bank = contracts.load('f8889', T.Y)
        return contracts.assess('f8889', T.Y, lines, T.model_type_context(), contracts.public_prompt(bank))

    def test_source_facts_cover_zero_positive_missing_and_contradictory_figures(self):
        result = self.assess(T.load_form('f8889')['lines'])
        self.assertEqual((result['state'], len(result['cases'])), ('pass', 17))

    def test_consistency_mode_changes_the_worked_review_subject(self):
        text = Path(T.FORMS, 'f8889.yaml').read_text()
        self.assertNotEqual(T.subjects.of_computation(text), T.subjects.of_computation(text.replace('      when_known: true\n', '')))

    def test_original_required_rollover_gate_fails_zero_distribution_case(self):
        changed = json.loads(json.dumps(T.load_form('f8889')['lines']))
        next(line for line in changed if line['id'] == 'f8889.line14b')['refuses'][0].pop('when_known')
        result = self.assess(changed)
        self.assertFalse(next(case for case in result['cases'] if case['id'] == 'H01')['pass'])

    def test_skipping_the_consistency_gate_cannot_pass_supplied_contradictions(self):
        changed = json.loads(json.dumps(T.load_form('f8889')['lines']))
        next(line for line in changed if line['id'] == 'f8889.line14b')['refuses'] = []
        result = self.assess(changed)
        self.assertFalse(next(case for case in result['cases'] if case['id'] == 'H03')['pass'])
        self.assertFalse(next(case for case in result['cases'] if case['id'] == 'H09')['pass'])


class ModelExpressionTypes(unittest.TestCase):
    def test_validation_follows_count_proration_table_and_collection_operands(self):
        expressions = [
            {"op": "round", "of": "probe.bad", "unit": 100, "rule": "up"},
            {"op": "multiply_count", "amount": "probe.amount", "count": "probe.bad"},
            {"op": "prorate", "amount": "probe.amount", "part": "probe.bad", "whole": {"const": 12, "type": "Count"}},
            {"op": "prorate", "amount": "probe.amount", "part": "probe.months", "whole": "probe.bad"},
            {"op": "keyed_lookup", "table": "probe.table", "keys": ["probe.bad"]},
            {"op": "sum_over", "collection": "probe.entries", "field": "probe.bad"},
        ]
        errors = [{"line": "probe.bad", "message": "invalid helper type"}]
        for expression in expressions:
            with self.subTest(expression=expression):
                rows = {"probe.result": {"expr": expression}, "probe.bad": {"expr": {"op": "param", "ref": "not.a.line"}}}
                checked = T.checked_second('{}', errors, "probe.result", rows)
                self.assertIn("invalid_model_types", checked)
                self.assertNotIn("not.a.line", T.validation_dependencies("probe.result", rows))

    @staticmethod
    def context(lines):
        return {"forms": [{"id": "probe", "kind": "form", "lines": lines}], "defs": [],
                "params": {"enums": {}, "values": {}}, "tables": [], "register": {"entries": []}}

    def lines(self):
        return [
            {"id": "probe.months", "printed": "(helper)", "label": "Months", "type": "Count", "expr": {"op": "input", "source": "Months"}},
            {"id": "probe.result", "printed": "1", "label": "Threshold", "type": "Bool", "expr": {"op": "test", "gt": ["probe.months", {"const": 6, "type": "Count"}]}},
        ]

    def test_build_checker_accepts_typed_candidate_with_published_inputs_omitted(self):
        project = self.lines()
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            self.assertEqual(T.validate_model_types("probe", project[1:]), [])

    def test_published_input_does_not_import_hidden_authored_gate(self):
        project = self.lines()
        project[0]['refuses'] = [{'when':'probe.authored_gate'}]
        project.append({'id':'probe.authored_gate','printed':'(gate)','type':'Bool',
                        'expr':{'op':'test','gt':['probe.months',{'const':12,'type':'Count'}]}})
        with patch.object(T,'model_type_context',return_value=self.context(project)):
            self.assertEqual(T.validate_model_types('probe',[project[1]]),[])

    def test_refusals_explicitly_returned_on_input_are_still_checked(self):
        project=self.lines()
        second=json.loads(json.dumps(project))
        second[0]['refuses']=[{'when':'probe.months'}]
        with patch.object(T,'model_type_context',return_value=self.context(project)):
            self.assertTrue(T.validate_model_types('probe',second))
        second[0]['refuses']=[{'when':'probe.result','when_known':True}]
        with patch.object(T,'model_type_context',return_value=self.context(project)):
            self.assertEqual(T.validate_model_types('probe',second),[])

    def test_nonboolean_or_malformed_refusal_is_rejected_without_execution(self):
        project = self.lines()
        for refusal in ['probe.months', {'when': 'probe.result', 'when_known': 'true'}, {'when': 'probe.result', 'invented': True}]:
            candidate = [{**project[1], 'refuses': [refusal]}]
            with self.subTest(refusal=refusal), patch.object(T, 'model_type_context', return_value=self.context(project)):
                self.assertTrue(T.validate_model_types('probe', candidate))

    def test_same_expression_with_wrong_declared_type_cannot_agree(self):
        project = self.lines()
        second = json.loads(json.dumps(project[1:]))
        second[0]["type"] = "Dollars"
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            result, _ = T.compare("probe", project, second)
        self.assertEqual(result[0]["status"], "DISAGREE")
        self.assertIn("invalid_model_types", result[0]["second"])

    def test_type_error_in_printed_dependency_blocks_its_caller(self):
        project = self.lines()
        project[1]["expr"] = {"op": "copy", "from": "probe.helper"}
        project.append({"id": "probe.helper", "printed": "2", "label": "Helper", "type": "Bool",
                        "expr": {"op": "test", "gt": ["probe.months", {"const": 6, "type": "Count"}]}})
        second = json.loads(json.dumps(project[1:]))
        second[1]["expr"] = {"op": "copy", "from": "probe.months"}
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            result, _ = T.compare("probe", project, second)
        self.assertEqual(result[0]["status"], "DISAGREE")
        self.assertIn("probe.helper", result[0]["second"])

    def test_closed_inputs_cannot_be_added_or_retyped(self):
        project = self.lines()
        changed = json.loads(json.dumps(project))
        changed[0]["type"] = "Dollars"
        added = {"id": "probe.extra", "type": "Count", "expr": {"op": "input", "source": "Invented"}}
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            errors = T.validate_model_types("probe", changed + [added])
        self.assertTrue(any("published input" in e["message"] for e in errors))
        self.assertTrue(any("outside the closed interface" in e["message"] for e in errors))

    def test_omitted_helpers_are_not_borrowed_from_project_computations(self):
        project = self.lines()
        project[1]["expr"] = {"op": "copy", "from": "probe.helper"}
        project.append({"id": "probe.helper", "printed": "(helper)", "label": "Helper", "type": "Bool",
                        "expr": {"op": "test", "gt": ["probe.months", {"const": 6, "type": "Count"}]}})
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            errors = T.validate_model_types("probe", [project[1]])
        self.assertTrue(any("does not resolve" in e["message"] for e in errors))

    def test_malformed_expression_becomes_diagnostic_without_execution(self):
        project = self.lines()
        changed = {**project[1], "expr": {"op": "sum"}}
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            errors = T.validate_model_types("probe", [changed])
        self.assertTrue(any("malformed expression" in e["message"] for e in errors))

    def test_unused_invalid_helper_still_prevents_form_type_pass(self):
        project = self.lines()
        extra = {"id": "probe.unused", "printed": "(helper)", "label": "Unused", "type": "Bool",
                 "expr": {"op": "copy", "from": "probe.months"}}
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            result, _ = T.compare("probe", project, project[1:] + [extra])
        self.assertEqual(result[0]["status"], "AGREE")
        self.assertTrue(result.validation_errors)
        with tempfile.TemporaryDirectory() as temp, patch.object(T, "LOGS", temp), \
                patch.object(rulings, "REVIEWS", temp), patch.object(T.subjects, "current", return_value="a" * 64):
            Path(temp, "transcription").mkdir()
            path, _ = T.write_log({"id": "probe", "title": "Probe"}, "deepseek-flash", "request", [], result, [], "lines: []", {})
            text = Path(path).read_text()
        self.assertIn("| model type validation | fail |", text)

    def test_extra_comparison_cannot_hide_behind_a_valid_comparison(self):
        project = self.lines()
        changed = json.loads(json.dumps(project[1:]))
        changed[0]["expr"]["eq"] = ["probe.months", {"const": 1, "type": "Count"}]
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            errors = T.validate_model_types("probe", changed)
        self.assertTrue(any("project schema" in e["message"] for e in errors))

    def test_unknown_literal_annotation_cannot_be_silently_ignored(self):
        project = self.lines()
        changed = json.loads(json.dumps(project[1:]))
        changed[0]["expr"]["gt"][1]["ignored_unit"] = "money"
        with patch.object(T, "model_type_context", return_value=self.context(project)):
            errors = T.validate_model_types("probe", changed)
        self.assertTrue(any("project schema" in e["message"] for e in errors))


class InternalAdapterContracts(unittest.TestCase):
    def test_election_adapter_copies_full_amount_and_preserves_scope_and_limit_gates(self):
        context = T.model_type_context()
        original = json.loads(json.dumps(context))
        result = adapters.assess("f4952", T.Y, context)
        self.assertEqual(result["state"], "pass")
        self.assertEqual(len(result["cases"]), 19)
        self.assertTrue(all(len(test["outputs"]) == 2 for test in result["cases"]))
        self.assertFalse(result["evidence_credit"])
        self.assertEqual(context, original)
        self.assertEqual(result['boundary_inputs'], ['sb.line2','sb.line6','f1040.line3a_if_ordinary','sd.line16','sd.net_gain'])

    def test_election_gain_portion_substitution_and_gate_removal_are_caught(self):
        for change in ['gain-portion','remove-limit']:
            context=json.loads(json.dumps(T.model_type_context()))
            target=next(l for d in context['forms'] if d['id']=='f4952' for l in d['lines'] if l['id']=='f4952.election')
            if change=='gain-portion':
                target['expr']={'op':'copy','from':'f4952.line4e'}
            else:
                target=next(l for d in context['forms'] if d['id']=='f4952' for l in d['lines']
                            if any(r.get('when')=='f4952.bad_election' for r in l.get('refuses',[])))
                target['refuses']=[r for r in target['refuses'] if r['when']!='f4952.bad_election']
            with self.subTest(change=change):
                self.assertEqual(adapters.assess('f4952',T.Y,context)['state'],'fail')

    def test_engineering_boundaries_cannot_replace_reviewed_form_arithmetic(self):
        bank=json.loads(json.dumps(adapters.load('f4952',T.Y)))
        bank['boundary_inputs']=['f4952.line4e']
        with patch.object(adapters,'load',return_value=bank):
            with self.assertRaisesRegex(ValueError,'foreign return subtotal'):
                adapters.assess('f4952',T.Y,T.model_type_context())

    def test_election_adapter_is_excluded_but_printed_tax_results_remain_blind_targets(self):
        doc=T.load_form('f4952')
        self.assertNotIn('f4952.election',{line['id'] for line in T.exported_lines(doc)})
        prompt=T.build_prompt(doc,'ARCHIVED SOURCE',{}, {})
        self.assertIn('id f4952.line4h;',prompt)
        self.assertNotIn('id f4952.election (',prompt)

    def test_authored_adapter_and_all_consumer_copies_pass(self):
        result = adapters.assess("div", T.Y, T.model_type_context())
        self.assertEqual(result["state"], "pass")
        self.assertEqual(len(result["cases"]), 19)
        self.assertFalse(result["evidence_credit"])
        self.assertTrue(all(len(test["outputs"]) == 15 for test in result["cases"]))

    def test_refusal_removal_is_caught_by_engineering_cases(self):
        context = json.loads(json.dumps(T.model_type_context()))
        screen = next(line for doc in context["forms"] if doc["id"] == "div" for line in doc["lines"] if line["id"] == "div.screen")
        screen["refuses"] = []
        result = adapters.assess("div", T.Y, context)
        self.assertEqual(result["state"], "fail")
        self.assertFalse(next(test for test in result["cases"] if test["id"] == "section1202")["pass"])
        self.assertFalse(next(test for test in result["cases"] if test["id"] == "missing-section1202-answer")["pass"])

    def test_changed_adapter_amount_is_caught(self):
        context = json.loads(json.dumps(T.model_type_context()))
        screen = next(line for doc in context["forms"] if doc["id"] == "div" for line in doc["lines"] if line["id"] == "div.screen")
        screen["expr"] = {"op": "copy", "from": "div.box2b"}
        result = adapters.assess("div", T.Y, context)
        self.assertEqual(result["state"], "fail")
        self.assertFalse(next(test for test in result["cases"] if test["id"] == "accepted-positive-components")["pass"])

    def test_changed_consumer_wiring_cannot_silently_drop_coverage(self):
        context = json.loads(json.dumps(T.model_type_context()))
        line = next(line for doc in context["forms"] if doc["id"] == "g28" for line in doc["lines"] if line["id"] == "g28.line1")
        line["expr"] = {"op": "param", "ref": "sales.zero"}
        with self.assertRaisesRegex(ValueError, "consumer inventory"):
            adapters.assess("div", T.Y, context)

    def test_required_registry_cannot_disappear(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(adapters, "DIRECTORY", Path(temp)):
            with self.assertRaises(FileNotFoundError):
                adapters.load("div", T.Y)

    def test_empty_reference_answer_cannot_make_all_outputs_pass(self):
        bank = json.loads(json.dumps(adapters.load("div", T.Y)))
        bank["cases"][0]["expect"] = {}
        with tempfile.TemporaryDirectory() as temp, patch.object(adapters, "DIRECTORY", Path(temp)):
            folder = Path(temp, str(T.Y))
            folder.mkdir()
            (folder / "div.json").write_text(json.dumps(bank))
            with self.assertRaisesRegex(ValueError, "reference answer"):
                adapters.load("div", T.Y)

    def test_blind_target_list_contains_no_internal_adapter(self):
        # div exports its gate lines (other forms read them); its internal adapter is never a blind target.
        exported = {l["id"] for l in T.exported_lines(T.load_form("div"))}
        self.assertIn("div.has_ordinary", exported)
        self.assertFalse(exported & set(adapters.excluded_ids("div", T.Y)))
        self.assertNotIn("div.screen", exported)

    def test_historical_adapter_agreement_cannot_earn_source_credit(self):
        record = {"lines": {"div.screen": {"status": "AGREE"}}}
        projected = adapters.source_record("div", T.Y, record)
        self.assertFalse(projected["lines"])
        self.assertIn("div.screen", record["lines"])
        quality = C.quality("transcription", projected, projected)
        self.assertEqual(quality["state"], "no lines")
        result = C.compare("transcription", "div", "deepseek")
        self.assertEqual(result["judged"], [])
        self.assertEqual(result["excluded_adapters"], ["div.screen"])
        self.assertTrue(any("no tax-evidence credit" in text for text in result["quality"]["blockers"]))

    def test_adapter_behavior_and_reference_answers_stay_host_only(self):
        bank = json.loads(json.dumps(adapters.load("div", T.Y)))
        bank["adapters"]["div.screen"]["behavior"] = "PRIVATE_ADAPTER_BEHAVIOR_CANARY"
        bank["cases"][0]["expect"] = {"kind": "PRIVATE_ADAPTER_ANSWER_CANARY"}
        with patch.object(adapters, "load", return_value=bank):
            prompt = T.build_prompt(T.load_form("div"), "ARCHIVED SOURCE", {}, {})
        self.assertNotIn("PRIVATE_ADAPTER_", prompt)
        self.assertNotIn("id div.screen", prompt)


class SavedTranscriptionAudit(unittest.TestCase):
    def artifacts(self):
        prompt, response, subject = "Original source-only request", "lines: []\n", "a" * 64
        meta = {"prompt_sha256": transcription_audit.sha(prompt), "system_sha256": "b" * 64,
                "prompt_policy": "source-only-computation-v2", "model_requested": "deepseek-flash"}
        fields = {"subject sha256": subject, "prompt sha256": meta["prompt_sha256"],
                  "system sha256": meta["system_sha256"], "prompt policy": meta["prompt_policy"],
                  "model requested": meta["model_requested"]}
        log_text = "\n".join(f"| {k} | {v} |" for k, v in fields.items())
        log_text += "\n## Lines\n\n## Raw second transcription\n\n```yaml\n" + response + "\n```\n"
        return log_text, prompt, response, meta, subject

    def test_saved_request_identity_is_checked_without_upgrading_legacy_receipts(self):
        args = self.artifacts()
        receipt = transcription_audit.verify_saved(*args)
        self.assertEqual(receipt["request_provenance"], "bound")
        self.assertEqual(receipt["original_comparison_policy"], "legacy-unversioned")
        legacy = (*args[:3], {}, args[4])
        self.assertEqual(transcription_audit.verify_saved(*legacy)["request_provenance"], "legacy-limited")

    def test_changed_subject_prompt_reply_or_request_metadata_is_rejected(self):
        args = list(self.artifacts())
        for index, replacement in [(1, "different prompt"), (2, "lines: [different]\n"),
                                   (4, "c" * 64), (3, {**args[3], "model_requested": "deepseek-v4-pro"})]:
            changed = list(args)
            changed[index] = replacement
            with self.assertRaises(ValueError):
                transcription_audit.verify_saved(*changed)

    def test_truncated_saved_response_cannot_be_audited_as_complete(self):
        args = list(self.artifacts())
        args[3] = {**args[3], "finish_reason": "length"}
        with self.assertRaisesRegex(ValueError, "output budget"):
            transcription_audit.verify_saved(*args)

    def test_current_log_writer_strips_only_response_edge_whitespace(self):
        args = list(self.artifacts())
        args[0] = args[0].replace("```yaml\n" + args[2] + "\n```", "```yaml\n" + args[2].strip() + "\n```")
        receipt = transcription_audit.verify_saved(*args)
        self.assertEqual(receipt["response_sha256"], transcription_audit.sha(args[2]))

    def test_original_validation_policies_stay_historical(self):
        args = list(self.artifacts())
        args[0] = ("| type validation policy | project-expression-types-v1 |\n"
                   "| input context policy | complete-input-context-v1 |\n" + args[0])
        receipt = transcription_audit.verify_saved(*args)
        self.assertEqual(receipt["original_type_policy"], "project-expression-types-v1")
        self.assertEqual(receipt["original_input_context_policy"], "complete-input-context-v1")

    def test_verified_replay_archives_originals_without_editing_raw_artifacts(self):
        log_text,prompt,response,meta,subject=self.artifacts()
        with tempfile.TemporaryDirectory() as temp, patch.object(T,'RAW',str(Path(temp,'raw'))), patch.object(T,'SCRATCH',str(Path(temp,'raw'))):
            raw=Path(T.RAW);raw.mkdir()
            path=Path(temp,'probe.md');path.write_text(log_text)
            for suffix,value in [('.prompt.txt',prompt),('.response.txt',response),('.meta.json',json.dumps(meta))]:
                (raw/('probe'+suffix)).write_text(value)
            before={p.name:p.read_bytes() for p in raw.iterdir()}
            receipt=transcription_audit.prepare_replay(path,prompt,response,meta,subject)
            folder=raw/'archive/verified-replays/probe'/receipt['parent_sha256']
            self.assertEqual((folder/'probe.md').read_text(),log_text)
            self.assertEqual(path.read_text(),log_text)
            derived=('| review provenance | verified saved-response replay; no model call |\n'
                     '| parent review log sha256 | '+receipt['parent_sha256']+' |\n'+log_text)
            transcription_audit.verify_replay_archive(path,derived,prompt,response,meta,subject)
            archived_response=folder/'probe.response.txt'
            archived_response.write_text('corrupted parent')
            with self.assertRaisesRegex(ValueError,'archive hash mismatch'):
                transcription_audit.verify_replay_archive(path,derived,prompt,response,meta,subject)
            archived_response.write_text(response)
            for name,data in before.items():
                self.assertEqual((raw/name).read_bytes(),data)
            (raw/'probe.response.txt').write_text('different')
            with self.assertRaisesRegex(ValueError,'artifacts changed'):
                transcription_audit.prepare_replay(path,prompt,response,meta,subject)

    def test_unbound_legacy_receipt_cannot_be_replayed_into_new_headers(self):
        log_text,prompt,response,_,subject=self.artifacts()
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp,'probe.md');path.write_text(log_text)
            with self.assertRaisesRegex(ValueError,'unbound or legacy-limited'):
                transcription_audit.prepare_replay(path,prompt,response,{},subject,Path(temp,'archive'))
            self.assertFalse(Path(temp,'archive').exists())


class CurrentRequestContext(unittest.TestCase):
    def checked_record(self, kind, path):
        result = self.parse(kind, path)
        result.update(input_context_policy=T.INPUT_CONTEXT_POLICY, complete_inputs="pass",
                      input_context_sha256="a" * 64, type_policy=T.TYPE_VALIDATION_POLICY, model_types="pass")
        return result

    def setUp(self):
        self.parse = C.parse_log
        self.replay = {"request_provenance":"bound", "type_errors":[],
                       "input_context":{"state":"pass", "required_sha256":"a" * 64}}

    def quality(self, replay=None, error=None):
        with patch.object(C, "parse_log", side_effect=self.checked_record), \
                patch.object(transcription_audit, "audit", return_value=replay or self.replay, side_effect=error):
            return C.compare("transcription", "dcprov", "deepseek")["quality"]

    def test_live_bound_request_check_passes_without_a_global_hold(self):
        quality=self.quality()
        self.assertFalse(any("verified current request context" in b for b in quality['blockers']))
        self.assertFalse(any("BUG-0129" in b for b in quality['blockers']))

    def test_stale_interface_hash_or_wording_cannot_pass_on_recorded_header(self):
        for context in [{"state":"pass", "required_sha256":"b" * 64},
                        {"state":"fail", "required_sha256":"a" * 64}]:
            with self.subTest(context=context):
                quality=self.quality({**self.replay,"input_context":context})
                self.assertTrue(any("verified current request context" in b for b in quality['blockers']))

    def test_changed_receipts_unbound_metadata_and_new_type_errors_fail_closed(self):
        for changes in [{"request_provenance":"legacy-limited"}, {"type_errors":[{"message":"bad gate"}]}]:
            with self.subTest(changes=changes):
                quality=self.quality({**self.replay,**changes})
                self.assertTrue(any("verified current request context" in b for b in quality['blockers']))
        quality=self.quality(error=ValueError("saved prompt differs from original receipt"))
        self.assertTrue(any("saved prompt differs" in b for b in quality['blockers']))

    def test_interface_fingerprint_is_bound_into_ruling_context(self):
        header='| required input context sha256 | '+ 'a' * 64 +' |\n| comparison policy | checked-expression-types-v2 |\n'
        self.assertNotEqual(rulings.review_context('transcription',header),
                            rulings.review_context('transcription',header.replace('a' * 64,'b' * 64)))


class DefinitionInterfaces(unittest.TestCase):
    def test_legacy_comparison_blocks_transcription_but_not_render(self):
        # Both dcprov reviews agree; a log compared before unit preservation must still not qualify.
        parse = C.parse_log
        def legacy(kind, path):
            result = parse(kind, path)
            result["comparison_policy"] = "legacy-unversioned"
            return result
        with patch.object(C, "parse_log", side_effect=legacy):
            transcription = C.compare("transcription", "dcprov", "deepseek")["quality"]
            rendering = C.compare("render", "dcprov", "deepseek")["quality"]
        self.assertEqual(transcription["state"], "pending")
        self.assertFalse(any("BUG-0129" in b for b in transcription["blockers"]))
        self.assertTrue(any("unit-preserving comparison" in b for b in transcription["blockers"]))
        # The render logs are live data: a dormant family's log goes stale when the form changes, so only the
        # legacy policy's own blockers are asserted absent, not that the comparison passes.
        self.assertFalse(any("BUG-0129" in b for b in rendering["blockers"]))
        self.assertFalse(any("unit-preserving comparison" in b for b in rendering["blockers"]))

    def test_either_family_without_passing_types_blocks_transcription(self):
        parse = C.parse_log
        for family in ("claude", "deepseek"):
            def checked(kind, path):
                result = parse(kind, path)
                result.update(comparison_policy=T.COMPARISON_POLICY, type_policy=T.TYPE_VALIDATION_POLICY,
                              model_types="fail" if families.split_stem(Path(path).stem)[1] == family else "pass")
                return result
            with self.subTest(family=family), patch.object(C, "parse_log", side_effect=checked):
                quality = C.compare("transcription", "dcprov", "deepseek")["quality"]
                self.assertTrue(any("expression type validation: " + family in b for b in quality["blockers"]))

    def test_legacy_prompt_cannot_qualify_merely_by_rechecking_expression_types(self):
        parse = C.parse_log
        def incomplete(kind, path):
            result = parse(kind, path)
            result.update(comparison_policy=T.COMPARISON_POLICY, type_policy=T.TYPE_VALIDATION_POLICY,
                          model_types="pass", input_context_policy="unrecorded", complete_inputs="unrecorded")
            return result
        with patch.object(C, "parse_log", side_effect=incomplete):
            quality = C.compare("transcription", "dcprov", "deepseek")["quality"]
        self.assertTrue(any("complete input context" in b for b in quality["blockers"]))

    def test_namespace_change_preserves_computation(self):
        project = [{"id": "line2"}, {"id": "line13"}]
        second = [{"id": "se.line13", "printed": "13", "expr": {"op": "multiply_rate", "amount": "se.line2", "rate": {"param": "se.half"}}}]
        normalized = T.normalize_definition_ids("se", project, second)
        self.assertEqual(normalized[0]["id"], "line13")
        self.assertEqual(normalized[0]["expr"], {"op": "multiply_rate", "amount": "line2", "rate": {"param": "se.half"}})
        self.assertEqual(second[0]["id"], "se.line13")

    def test_unknown_helpers_are_not_renamed(self):
        second = [{"id": "se.own_helper", "expr": {"op": "copy", "from": "se.own_input"}}]
        self.assertEqual(T.normalize_definition_ids("se", [{"id": "line13"}], second), second)

    def test_conflicting_namespace_aliases_are_rejected(self):
        second = [{"id": i, "expr": {"op": "copy", "from": "line2"}} for i in ("line13", "se.line13")]
        with self.assertRaisesRegex(ValueError, "conflicting ids"):
            T.normalize_definition_ids("se", [{"id": "line13"}], second)

    def test_the_tiers_can_differ_by_review_kind(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "families.json"
            path.write_text(json.dumps({"qualified": ["claude", "deepseek"], "advisory": [], "callable": {}, "models": {},
                                       "by_kind": {"classm": {"qualified": ["claude"], "advisory": ["deepseek"]}}}))
            with patch.object(families, "LIST", str(path)):
                self.assertEqual(families.load("render")["qualified"], ["claude", "deepseek"])
                self.assertEqual(families.load("classm")["qualified"], ["claude"])
                self.assertEqual(families.load("classm")["advisory"], ["deepseek"])


def node_module(script):
    """Run an ES module snippet from this directory and return its JSON output."""
    out = subprocess.run(["node", "--input-type=module", "-e", script], cwd=str(Path(__file__).resolve().parent),
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


class ClassMReplyHandles(unittest.TestCase):
    """T-070 (1), T-081 (1), T-076 (1): answers keyed in a form the prompt did not give."""

    def write(self, fill, verdicts, existing=()):
        with tempfile.TemporaryDirectory() as temp, patch.object(rulings, "REVIEWS", temp), \
                patch.object(M, "LOGS", temp), patch.object(M.subjects, "current", return_value="a" * 64), \
                patch.object(M, "fixture_path", return_value=str(Path(temp, "fixtures.json"))):
            Path(temp, "classm").mkdir()
            if existing:
                Path(temp, "fixtures.json").write_text(json.dumps({"tax_year": 2025, "cases": list(existing)}))
            job = {"id": "classm.x.1", "branches": [], "inputs": {"x.a": 1}, "fill": fill,
                   "project": {l["id"]: {"kind": "money", "cents": 500} for l in fill}}
            run = {"used": [], "verdicts": verdicts, "raw": "raw", "prompt_sha": "b" * 64}
            err = io.StringIO()
            with patch.object(sys, "stderr", err):
                _, counts = M.write_outputs({"id": "x", "title": "Test"}, "claude-opus-5-5", [job],
                                            {job["id"]: run}, {job["id"]: {"model_reported": ["claude-opus-5-5"]}})
            return counts, err.getvalue()

    def test_unparenthesised_worksheet_marker_is_an_answer(self):
        fill = [{"id": "x.s5_1", "printed": "(Step 5, 1)", "label": "Step 5", "type": "Dollars"},
                {"id": "x.clw1", "printed": "(CLW 1)", "label": "CLW", "type": "Dollars"}]
        verdicts = M.extract('lines:\n  - printed: "Step 5, 1"\n    value: "5.00"\n  - printed: "line CLW 1"\n    value: "5.00"\n')
        counts, _ = self.write(fill, verdicts)
        self.assertEqual((counts["AGREE"], counts["MISSING"]), (2, 0))

    def test_echoed_value_type_is_an_answer_but_another_parenthesis_is_not(self):
        fill = [{"id": "x.line1", "printed": "1", "label": "One", "type": "NonNegDollars"},
                {"id": "x.line2", "printed": "2", "label": "Two", "type": "Dollars"}]
        verdicts = M.extract('lines:\n  - printed: "line 1 (NonNegDollars)"\n    value: "5.00"\n'
                             '  - printed: "line 2 (NonNegDollars)"\n    value: "5.00"\n')
        counts, _ = self.write(fill, verdicts)
        self.assertEqual((counts["AGREE"], counts["MISSING"]), (1, 1))

    def test_prompt_does_not_parenthesise_the_value_type_after_the_line_number(self):
        job = {"given": [], "own_inputs": [], "collections": {}, "status": "single",
               "fill": [{"id": "x.line1", "printed": "1", "label": "Enter the gain", "type": "NonNegDollars"}]}
        prompt = M.build_prompt({"id": "x", "title": "T", "tax_year": 2025, "lines": job["fill"]}, job)
        self.assertNotIn("line 1 (NonNegDollars)", prompt)
        self.assertIn("- line 1: Enter the gain [value type: NonNegDollars]", prompt)

    def test_replaced_cases_are_named_for_the_mutation_step(self):
        fill = [{"id": "x.line1", "printed": "1", "label": "One", "type": "Dollars"}]
        old = [{"id": "classm.x.1", "inputs": {"x.a": 1}, "expect": {}}, {"id": "classm.x.2", "inputs": {"x.a": 9}, "expect": {}}]
        _, err = self.write(fill, {"1": {"value": "5.00", "work": ""}}, old)
        self.assertIn("1 earlier class M case(s) replaced (classm.x.2)", err)


class TranscriptionVisibility(unittest.TestCase):
    """T-076 (2): equal amounts do not agree when only the project hides the line."""

    def test_candidate_without_shown_when_differs_on_hidden_lines(self):
        import copy
        doc = T.load_form("g28")
        second = copy.deepcopy(doc["lines"])
        hidden = {T.marker_keys(doc["lines"])[l["id"]] for l in doc["lines"] if l.get("shown_when")}
        self.assertTrue(hidden)
        results, _ = T.compare("g28", doc["lines"], second)
        self.assertTrue(all(r["status"] == "AGREE" for r in results))
        for line in second:
            line.pop("shown_when", None)
        results, _ = T.compare("g28", doc["lines"], second)
        for r in results:
            if r["printed"] in hidden:
                self.assertEqual(r["status"], "DISAGREE", r["printed"])
                self.assertIn('"shown_when"', r["project"])


class TriageWitnesses(unittest.TestCase):
    """T-070 (2), T-070 (3), T-083."""

    def test_branch_coverage_counts_only_the_choose_lines_where_the_sides_differ(self):
        """triage_rules branchSides, coverBranches, untakenBranches: a choose both sides share needs no coverage; the
        reply's own choose and a project choose the reply writes otherwise need each alternative taken; lines of
        other documents are not followed."""
        out = node_module(
            "import { branchSides, coverBranches, untakenBranches } from './triage_rules.mjs';"
            "const ch = (g) => ({ op: 'choose', alternatives: [{ guard: g, then: 'x.a' }, { guard: { not: g }, then: 'x.b' }] });"
            "const shared = { id: 'x.s', expr: ch('x.g') }, mine = { id: 'x.l', expr: ch('x.h') };"
            "const differing = branchSides({ project: [shared, mine], candidate: [shared, { id: 'x.l', expr: ch('x.k') }, { id: 'x.c', expr: ch('x.g') }] }, id => id.slice(2));"
            "const local = key => key.startsWith('x.') ? key.slice(2) : undefined;"
            "const der = (op, taken, operands = []) => ({ op, takenGuardIndex: taken, operands: operands.map(ref => ({ ref })) });"
            "const cov = { reached: new Set(), taken: new Set() };"
            "const p = new Map([['x.l', der('choose', 0, ['x.s', 'y.o'])], ['x.s', der('choose', 1)], ['y.o', der('copy', undefined, ['x.c'])]]);"
            "coverBranches(cov, differing, 'project', p, 'x.l', local);"
            "const first = untakenBranches(cov, differing);"
            "coverBranches(cov, differing, 'project', new Map([['x.l', der('choose', 1)]]), 'x.l', local);"
            "const c = new Map([['x.l', der('choose', 0, ['x.c'])], ['x.c', der('choose', 0)]]);"
            "coverBranches(cov, differing, 'candidate', c, 'x.l', local);"
            "console.log(JSON.stringify([[...differing.project.keys()], [...differing.candidate.keys()].sort(), first, untakenBranches(cov, differing)]))")
        self.assertEqual(out, [["l"], ["c", "l"], ["project l alternative 1"],
                               ["candidate c alternative 1", "candidate l alternative 1"]])

    def test_refused_or_unknown_visibility_is_not_a_shown_amount(self):
        out = node_module("import { displayed } from './triage_rules.mjs';"
                          "const v = { kind: 'money', cents: 500 };"
                          "console.log(JSON.stringify([displayed(v, { kind: 'refusal', reason: 'r' }), displayed(v, { kind: 'unknown' }),"
                          "displayed(v, { kind: 'bool', value: false }), displayed(v, { kind: 'bool', value: true })]))")
        self.assertEqual(out, [{"kind": "refusal"}, {"kind": "unknown"}, {"kind": "hidden"}, {"kind": "money", "cents": 500}])

    def test_a_line_the_reply_hides_compares_as_hidden(self):
        """The reply's own shown_when (triage.mjs applies it as it applies the project's): a line it hides
        agrees with the project's blank or hidden line and differs from an amount the project shows."""
        out = node_module("import { same, difference } from './triage_rules.mjs';"
                          "const h = { kind: 'hidden' }, v = { kind: 'money', cents: 500 }, z = { kind: 'money', cents: 0 };"
                          "console.log(JSON.stringify([same(z, h), same(h, h), same(v, h), difference(v, h),"
                          "difference({ kind: 'refusal' }, h), difference(h, v), same(h, z)]))")
        self.assertEqual(out, [True, True, False, "candidate-hides-shown", "project-refuses", "candidate-shows-skipped", True])

    def test_pairs_carry_the_reply_shown_when(self):
        import triage
        lines = [{"id": "x.g", "printed": "(gate)", "type": "Bool", "label": "g", "expr": {"op": "input", "source": "q"}},
                 {"id": "x.l1", "printed": "1", "type": "Money", "label": "one", "expr": {"op": "input", "source": "a"}},
                 {"id": "x.l2", "printed": "2", "type": "Money", "label": "two", "expr": {"op": "ref", "ref": "x.l1"}}]
        second = [{"id": "x.s2", "printed": "2", "type": "Money", "expr": {"op": "ref", "ref": "x.l1"}, "shown_when": "x.g"}]
        with patch.object(triage.T, "exported_lines", lambda d: []):
            pairs = triage.pairs_for("x", lines, second, [("2", "DISAGREE", True)])
        self.assertEqual((pairs[0]["shown_when"], pairs[0]["candidate_shown_when"]), (None, "x.g"))

    def test_completed_witnesses_are_sampled_apart_from_refused_ones(self):
        out = node_module("import { recordWitness } from './triage_rules.mjs';"
                          "const s = { witnesses: [], completed_witnesses: [] };"
                          "for (let i = 0; i < 10; i++) recordWitness(s, 'value', 'refused', () => ({ kind: 'value', i }), 6);"
                          "for (let i = 10; i < 26; i++) recordWitness(s, 'value', 'completed', () => ({ kind: 'value', i, project_return: 'completed' }), 6);"
                          "recordWitness(s, 'project-unknown', 'completed', () => ({ kind: 'project-unknown', i: 30 }), 6);"
                          "console.log(JSON.stringify([s.witnesses.length, s.completed_witnesses.map(w => w.i)]))")
        self.assertEqual(out, [7, [10, 11, 12, 13, 14, 15, 30]])

    def record(self, temp, line):
        import triage
        stem = families.stem("x", "deepseek")
        Path(temp, stem + ".json").write_text(json.dumps({"state": "invalid", "errors": ["bad ref"], "lines": [line]}))
        return triage

    def test_explain_reports_a_line_without_witnesses(self):
        with tempfile.TemporaryDirectory() as temp:
            triage = self.record(temp, {"handle": "3", "triage": "candidate invalid"})
            with patch.object(triage, "OUT", temp), self.assertRaisesRegex(SystemExit, "no witnesses .*candidate invalid"):
                triage.explain("x", "deepseek", "3", 0, 6)

    def test_explain_reaches_completed_witnesses(self):
        with tempfile.TemporaryDirectory() as temp:
            w = {"kind": "value", "source": {"kind": "fixture", "id": "f"}, "instance": "x", "project_return": "completed"}
            triage = self.record(temp, {"handle": "3", "triage": "differs", "project": "x.line3", "candidate": "x.line3",
                                        "witnesses": [], "completed_witnesses": [w]})
            seen = {}
            def run(cmd, input, **kw):
                seen["payload"] = json.loads(input)
                return subprocess.CompletedProcess(cmd, 0, stdout="{}", stderr="")
            with patch.object(triage, "OUT", temp), patch.object(triage.subprocess, "run", side_effect=run), \
                    patch.object(triage, "whole_reply", return_value="lines: []"), \
                    patch.object(triage.T, "load_form", return_value={"lines": []}), patch.object(triage.T, "load_defs", return_value={}), \
                    patch.object(triage.T, "model_type_context", return_value={}), patch.object(sys, "stdout", io.StringIO()):
                triage.explain("x", "deepseek", "3", 0, 6, completed=True)
            self.assertEqual(seen["payload"]["explain"]["source"], w["source"])


class TriageLineScopedPasses(unittest.TestCase):
    """A log mixing a whole-form section and two line-scoped passes: each section is evaluated against
    the reply that judged it, with the project's other computed lines spliced beside a pass reply."""
    A, B = "aaaaaaaaaaaa", "bbbbbbbbbbbb"
    DOC = {"id": "x", "lines": [
        {"id": "x.i1", "printed": "A", "type": "Money", "label": "in", "expr": {"op": "input", "source": "q"}},
        {"id": "x.l1", "printed": "1", "type": "Money", "label": "one", "expr": {"op": "ref", "ref": "x.i1"}},
        {"id": "x.l2", "printed": "2", "type": "Money", "label": "two", "expr": {"op": "ref", "ref": "x.l1"}},
        {"id": "x.h", "printed": "(helper)", "type": "Money", "label": "h", "expr": {"op": "ref", "ref": "x.l1"}},
        {"id": "x.l3", "printed": "3", "type": "Money", "label": "three", "expr": {"op": "ref", "ref": "x.h"}},
        {"id": "x.l4", "printed": "4", "type": "Money", "label": "four", "expr": {"op": "ref", "ref": "x.l3"}}]}
    WHOLE = "```yaml\nlines:\n- {id: x.l1, printed: '1', type: Money, expr: {op: ref, ref: x.i1}}\n```\n"
    REPLY_A = ("```yaml\nlines:\n- {id: x.hh, printed: (helper), type: Money, expr: {op: ref, ref: x.l1}}\n"
               "- {id: x.l2, printed: '2', type: Money, expr: {op: ref, ref: x.hh}}\n```\n")
    REPLY_B = ("```yaml\nlines:\n- {id: x.hh, printed: (helper), type: Money, expr: {op: ref, ref: x.l2}}\n"
               "- {id: x.l3, printed: '3', type: Money, expr: {op: ref, ref: x.hh}}\n```\n")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / ".transcription").mkdir()
        self.replies = {self.A: ("2", self.REPLY_A), self.B: ("3, 4", self.REPLY_B)}
        for pid, (_, raw) in self.replies.items():
            self.receipt(pid, raw)
        (self.root / ".transcription" / (families.stem("x", "deepseek") + ".response.txt")).write_text(self.WHOLE)
        self.write_log()
        self.payloads = []

    def receipt(self, pid, raw, prompt_sha=None):
        base = self.root / ".transcription" / f"x.deepseek.lines-{pid}"
        Path(str(base) + ".response.txt").write_text(raw)
        Path(str(base) + ".meta.json").write_text(json.dumps({"prompt_sha256": prompt_sha or pid * 5 + "abcd"}))

    def write_log(self, logged=None):
        section = lambda h, status="DISAGREE", pid=None: (f"### {h} — x\n\nStatus: **{status}**\nRuling: open\n"
                                                          + (f"Reviewed in: pass {pid}\n" if pid else "") + "\n")
        block = lambda pid, scope, raw: (f"#### Pass {pid}\n\n| field | value |\n| --- | --- |\n| date | 2026-11-0{1 if pid == self.A else 2} |\n"
                                         f"| review scope | lines {scope} |\n| prompt sha256 | {pid * 5 + 'abcd'} |\n"
                                         f"| receipt | .transcription/x.deepseek.lines-{pid} |\n\n##### Raw second transcription\n\n"
                                         f"```yaml\n{raw.strip()}\n```\n")
        logged = logged or {}
        text = ("# log\n\n## Lines\n\n" + section("1") + section("2", pid=self.A) + section("3", pid=self.B)
                + section("4", "MISSING", self.B) + section("9", "AGREE", "cccccccccccc")
                + f"\n{T.PASS_HEADING}\n\nintro\n\n"
                + "\n".join(block(pid, scope, logged.get(pid, raw)) for pid, (scope, raw) in self.replies.items())
                + f"\n## Raw second transcription\n\n```yaml\n{self.WHOLE.strip()}\n```\n")
        self.log = self.root / "x.deepseek.md"
        self.log.write_text(text)

    def run_evaluator(self, cmd, input, **kw):
        payload = json.loads(input)
        self.payloads.append(payload)
        lines = [{"handle": p["handle"], "compared": 3, "differ": 1, "kinds": {"value": 1},
                  "witnesses": [{"kind": "value", "source": {"kind": "fixture", "id": "f"}, "instance": "x"}]} for p in payload["pairs"]]
        out = {"state": "evaluated", "errors": [], "invalid_lines": [], "bank": {"runs": len(self.payloads)}, "failures": [], "lines": lines}
        if "explain" in payload:
            out = {"handle": payload["explain"]["handle"]}
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(out), stderr="")

    def patched(self):
        import triage
        stack = contextlib.ExitStack()
        for target, attr, value in ((triage, "ROOT", str(self.root)), (triage, "OUT", str(self.root / "out")),
                                    (rulings, "log_path", lambda *a: str(self.log)), (triage.T, "load_form", lambda f: self.DOC),
                                    (triage.T, "load_defs", lambda: {}), (triage.T, "exported_lines", lambda d: []),
                                    (triage.T, "model_type_context", lambda: {}), (triage.T.subjects, "current", lambda *a: "s"),
                                    (triage.subprocess, "run", self.run_evaluator)):
            stack.enter_context(patch.object(target, attr, value))
        return triage, stack

    def test_each_section_is_evaluated_against_the_reply_that_judged_it(self):
        triage, stack = self.patched()
        with stack:
            path, record = triage.triage("x", "deepseek", 1, 1, 1)
        whole, a, b = self.payloads
        self.assertEqual([l["id"] for l in whole["lines"]], ["x.l1"])
        # Pass A: its own lines, then the project's computed lines outside its scope (x.l2).
        self.assertEqual([l["id"] for l in a["lines"]], ["x.hh", "x.l2", "x.l1", "x.h", "x.l3", "x.l4"])
        self.assertEqual(a["lines"][0]["expr"], {"op": "ref", "ref": "x.l1"})
        # Pass B: its own helper of the same id, not pass A's; the scoped line 4 it omitted is not supplied.
        self.assertEqual([l["id"] for l in b["lines"]], ["x.hh", "x.l3", "x.l1", "x.l2", "x.h"])
        self.assertEqual(b["lines"][0]["expr"], {"op": "ref", "ref": "x.l2"})
        self.assertEqual([[p["handle"] for p in q["pairs"]] for q in (whole, a, b)], [["1"], ["2"], ["3"]])
        lines = {l["handle"]: l for l in record["lines"]}
        self.assertEqual([l["handle"] for l in record["lines"]], ["1", "2", "3", "4"])
        self.assertNotIn("pass", lines["1"])
        self.assertEqual({h: lines[h].get("pass") for h in "234"}, {"2": self.A, "3": self.B, "4": self.B})
        self.assertEqual({h: lines[h]["triage"] for h in "1234"}, {"1": "differs", "2": "differs", "3": "differs", "4": "missing"})
        self.assertEqual(record["bank"], {"runs": 1})
        self.assertEqual({p: (v["review_scope"], v["bank"], v["response_sha256"]) for p, v in record["passes"].items()},
                         {self.A: (["2"], {"runs": 2}, hashlib.sha256(self.REPLY_A.strip().encode()).hexdigest()),
                          self.B: (["3", "4"], {"runs": 3}, hashlib.sha256(self.REPLY_B.strip().encode()).hexdigest())})
        self.assertNotIn("receipt_verified", record["passes"][self.A])
        self.assertEqual(json.loads(Path(path).read_text()), record)

    def test_explain_rebuilds_a_pass_witness_from_the_spliced_pass_reply(self):
        triage, stack = self.patched()
        with stack, patch.object(sys, "stdout", io.StringIO()):
            triage.triage("x", "deepseek", 1, 1, 1)
            triage.explain("x", "deepseek", "3", 0, 6)
            triage.explain("x", "deepseek", "1", 0, 6)
        b, whole = self.payloads[-2:]
        self.assertEqual([l["id"] for l in b["lines"]], ["x.hh", "x.l3", "x.l1", "x.l2", "x.h"])
        self.assertEqual([l["id"] for l in whole["lines"]], ["x.l1"])

    def test_explain_refuses_a_record_from_another_reply_than_the_log_now_names(self):
        triage, stack = self.patched()
        with stack:
            triage.triage("x", "deepseek", 1, 1, 1)
            stem = Path(self.root, "out", families.stem("x", "deepseek") + ".json")
            record = json.loads(stem.read_text())
            del record["lines"][2]["pass"]
            stem.write_text(json.dumps(record))
            with self.assertRaisesRegex(SystemExit, r"'3' from the whole-form reply, but the log now has it from pass bbbbbbbbbbbb; rerun triage"):
                triage.explain("x", "deepseek", "3", 0, 6)

    def assert_refused(self, pattern):
        triage, stack = self.patched()
        with stack, self.assertRaisesRegex(SystemExit, pattern):
            triage.triage("x", "deepseek", 1, 1, 1)
        self.assertEqual(self.payloads, [])

    def test_replies_are_read_from_the_log_without_review_data(self):
        """A checkout without .transcription/ (a fresh clone) triages from the committed log alone; a
        receipt it cannot check is recorded as unverified."""
        shutil.rmtree(self.root / ".transcription")
        triage, stack = self.patched()
        with stack:
            path, record = triage.triage("x", "deepseek", 1, 1, 1)
        self.assertEqual([l["id"] for l in self.payloads[0]["lines"]], ["x.l1"])
        self.assertEqual([l["id"] for l in self.payloads[2]["lines"]][:2], ["x.hh", "x.l3"])
        self.assertEqual({p: v.get("receipt_verified") for p, v in record["passes"].items()}, {self.A: False, self.B: False})
        self.assertEqual({l["handle"]: l["triage"] for l in record["lines"]}, {"1": "differs", "2": "differs", "3": "differs", "4": "missing"})
        self.assertTrue(path.startswith(str(self.root / "out")))

    def test_a_receipt_for_another_request_is_refused(self):
        self.receipt(self.A, self.REPLY_A, prompt_sha="f" * 64)
        self.assert_refused(rf"2 \(pass {self.A}: .*answers a different request\)$")

    def test_a_receipt_that_is_not_the_logged_reply_is_refused(self):
        self.write_log({self.B: self.REPLY_A})
        self.assert_refused(rf"3 \(pass {self.B}: .*is not the reply the log records\)")

    def test_an_unparseable_pass_reply_is_refused(self):
        self.replies[self.B] = ("3, 4", "no yaml here\n")
        self.receipt(self.B, "no yaml here\n")
        self.write_log()
        self.assert_refused(rf"3 \(pass {self.B}: its reply cannot be parsed")

    def test_a_scope_naming_a_line_no_longer_compared_is_refused(self):
        self.replies[self.A] = ("2, 7", self.REPLY_A)
        self.write_log()
        self.assert_refused(rf"2 \(pass {self.A}: its scope names lines the form no longer compares: 7\)")

    def test_whole_form_log_records_no_passes(self):
        self.log.write_text("# log\n\n## Lines\n\n### 1 — x\n\nStatus: **DISAGREE**\nRuling: open\n\n"
                            "### 9 — x\n\nStatus: **AGREE**\nReviewed in: pass cccccccccccc\n\n## Raw second transcription\n\n"
                            f"```yaml\n{self.WHOLE.strip()}\n```\n")
        triage, stack = self.patched()
        with stack:
            path, record = triage.triage("x", "deepseek", 1, 1, 1)
        self.assertEqual(len(self.payloads), 1)
        self.assertNotIn("passes", record)
        self.assertEqual([(l["handle"], "pass" in l) for l in record["lines"]], [("1", False)])
        self.assertEqual(record["response_sha256"], hashlib.sha256(self.WHOLE.strip().encode()).hexdigest())


class ClassMProvenance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.jobs = Path(self.temp.name) / "jobs.json"
        self.job = {"id": "classm.fake.1", "doc": "fake", "fill": [], "given": [], "own_inputs": [1]}
        self.jobs.write_text(json.dumps({"jobs": [self.job]}))
        self.base = str(Path(self.temp.name) / "classm.fake.1.deepseek")
        with patch.object(T, "call_model", return_value=("lines: []", {"model_reported": ["deepseek-v4-pro"]})):
            T.review_response("AMOUNT 1", "deepseek-v4-pro", self.base, M.PROMPT_POLICY, system=M.system_for("SOURCE"))

    def run_main(self, extra, stale="planted: the build is stale"):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import build_fresh
        with patch.object(build_fresh, "stale", return_value=stale), patch.object(M, "JOBS", str(self.jobs)), patch.object(M, "RAW", self.temp.name), patch.object(M.subprocess, "run") as build, patch.object(M, "load_form", return_value={"id": "fake", "lines": []}), patch.object(M, "manifest", return_value={}), patch.object(M, "excerpt_for", return_value=("SOURCE", [])), patch.object(M, "build_prompt", side_effect=lambda f, j: f"AMOUNT {j['own_inputs'][0]}"), patch.object(M, "write_outputs", return_value=("LOG", {"AGREE": 0, "DISAGREE": 0, "SKIPPED": 0, "MISSING": 0})) as write, patch.object(sys, "argv", ["classm.py", "--doc", "fake", "--model", "deepseek-v4-pro", *extra]), patch.object(T, "call_model", side_effect=AssertionError("must stay offline")):
            try:
                M.main()
            finally:
                self.assertEqual(build.call_count, 2 if stale else 1, "reuse must also rebuild current jobs")
                self.assertIn("classm-jobs", build.call_args_list[-1][0][0], "the document's jobs are always rebuilt")
                self.written = write.call_count

    def test_fresh_build_is_not_rebuilt_but_jobs_are(self):
        with self.assertRaises(SystemExit) as result:
            self.run_main(["--from-response"], stale=None)
        self.assertEqual(result.exception.code, 0)

    def test_current_jobs_can_reuse_matching_request(self):
        with self.assertRaises(SystemExit) as result:
            self.run_main(["--from-response"])
        self.assertEqual(result.exception.code, 0)
        self.assertEqual(self.written, 1)

    def test_changed_job_amount_cannot_relabel_saved_work_or_write_fixtures(self):
        self.job["own_inputs"] = [2]
        self.jobs.write_text(json.dumps({"jobs": [self.job]}))
        with self.assertRaisesRegex(ValueError, "fresh review"):
            self.run_main(["--from-response"])
        self.assertEqual(self.written, 0)

    def test_dry_run_preserves_actual_request_and_response(self):
        saved = {s: Path(self.base + s).read_bytes() for s in (".prompt.txt", ".response.txt", ".meta.json")}
        self.run_main(["--dry-run"])
        self.assertEqual(self.written, 0)
        self.assertTrue(Path(self.base + ".preview.prompt.txt").exists())
        self.assertEqual(saved, {s: Path(self.base + s).read_bytes() for s in saved})


class ClassMSharedSource(unittest.TestCase):
    """Every case of a document gets the document's IRS text as its system prompt; a Claude run of
    CACHE_MIN_CASES cases or more caches it, with the first case run alone before the others."""

    def run_cases(self, n, model, case_jobs=1, dry=False):
        calls, active, order = [], [0], []
        lock = threading.Lock()
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp, 'jobs.json')
            jobs = [{'id': f'classm.fake.{i}', 'doc': 'fake', 'fill': [], 'given': [], 'own_inputs': []} for i in range(1, n + 1)]
            path.write_text(json.dumps({'jobs': jobs}))
            def reply(prompt, model, base, policy, from_response, system, *args, prompt_cache=False, **kw):
                with lock:
                    active[0] += 1
                    order.append((prompt, active[0]))
                calls.append((prompt, system, prompt_cache))
                with lock:
                    active[0] -= 1
                return 'lines: []', {'cost_usd': 0}
            out = io.StringIO()
            with patch.object(M, 'JOBS', str(path)), patch.object(M, 'RAW', temp), \
                    patch.object(M.subprocess, 'run'), patch.object(M, 'load_form', return_value={'id': 'fake', 'lines': []}), \
                    patch.object(M, 'manifest', return_value={}), patch.object(M, 'excerpt_for', return_value=('SOURCE PAGES', [])), \
                    patch.object(M, 'build_prompt', side_effect=lambda form, job: job['id']), \
                    patch.object(M, 'review_response', side_effect=reply), \
                    patch.object(M, 'write_outputs', return_value=('LOG', {'AGREE': 0, 'DISAGREE': 0, 'SKIPPED': 0, 'MISSING': 0})), \
                    patch.object(sys, 'argv', ['classm.py', '--doc', 'fake', '--model', model, '--case-jobs', str(case_jobs),
                                               *(['--dry-run'] if dry else [])]), \
                    contextlib.redirect_stdout(out):
                try:
                    M.main()
                except SystemExit:
                    pass
            return calls, order, out.getvalue()

    def test_source_is_the_system_prompt_and_not_in_the_case_request(self):
        job = {"given": [], "own_inputs": [], "collections": {}, "status": "single",
               "fill": [{"id": "x.line1", "printed": "1", "label": "Enter the gain", "type": "NonNegDollars"}]}
        prompt = M.build_prompt({"id": "x", "title": "T", "tax_year": 2025, "lines": job["fill"]}, job)
        self.assertNotIn(M.SOURCE_HEADING, prompt)
        self.assertIn('the IRS\ntext given above (the section headed "IRS text")', prompt)
        system = M.system_for("PAGE TEXT")
        self.assertTrue(system.startswith(M.SYSTEM) and system.endswith(M.SOURCE_HEADING + "\n\nPAGE TEXT"))

    def test_three_claude_cases_cache_one_system_and_the_first_runs_alone(self):
        calls, order, _ = self.run_cases(4, 'claude-opus-5-5', case_jobs=3)
        self.assertEqual({c[1] for c in calls}, {M.system_for('SOURCE PAGES')})
        self.assertTrue(all(c[2] for c in calls))
        self.assertEqual(order[0], ('classm.fake.1', 1))

    def test_fewer_cases_or_another_family_do_not_cache(self):
        for n, model in ((2, 'claude-opus-5-5'), (4, 'deepseek-flash')):
            calls, _, _ = self.run_cases(n, model)
            self.assertEqual(len(calls), n)
            self.assertFalse(any(c[2] for c in calls), (n, model))

    def test_dry_run_prints_the_characters_as_billed(self):
        system = len(M.system_for('SOURCE PAGES'))
        _, _, out = self.run_cases(3, 'claude-opus-5-5', dry=True)
        sizes = [int(n.replace(',', '')) for n in re.findall(r"prompt ([\d,]+) chars", out)]
        case = len('classm.fake.1')
        self.assertEqual(sizes, [M.spend.request_chars(case, system, 'write'), M.spend.request_chars(case, system, 'read'),
                                 M.spend.request_chars(case, system, 'read')])
        _, _, out = self.run_cases(2, 'claude-opus-5-5', dry=True)
        self.assertEqual([int(n.replace(',', '')) for n in re.findall(r"prompt ([\d,]+) chars", out)], [case + system] * 2)

    def test_receipt_keeps_the_system_prompt_of_its_own_request(self):
        with tempfile.TemporaryDirectory() as temp:
            base = str(Path(temp, 'classm.fake.1'))
            with patch.object(T, 'call_model', return_value=('lines: []', {'model_reported': ['claude-opus-5-5']})):
                T.review_response('CASE', 'claude-opus-5-5', base, M.PROMPT_POLICY, system=M.system_for('S'))
            M.keep_system(base, 'OTHER CASE', M.system_for('S'))
            self.assertFalse(Path(base + '.system.txt').exists())
            M.keep_system(base, 'CASE', M.system_for('S'))
            self.assertEqual(Path(base + '.system.txt').read_text(), M.system_for('S'))


class ClaudeTransportCache(unittest.TestCase):
    def call(self, system, prompt_cache):
        result = json.dumps({"type": "result", "subtype": "success", "result": "ok", "modelUsage": {}, "total_cost_usd": 0})
        seen = {}
        def fake(cmd, **kw):
            seen["cmd"], seen["env"] = cmd, kw["env"]
            if "--system-prompt-file" in cmd:
                seen["file"] = Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text()
            return subprocess.CompletedProcess(cmd, 0, result, "")
        with patch.object(T.subprocess, "run", side_effect=fake), patch.dict(os.environ, {"DISABLE_PROMPT_CACHING": "1"}):
            T._call_claude("P", "claude-opus-5-5", 10, system, prompt_cache)
        return seen

    def test_caching_is_off_unless_asked(self):
        self.assertEqual(self.call("S", False)["env"].get("DISABLE_PROMPT_CACHING"), "1")
        self.assertNotIn("DISABLE_PROMPT_CACHING", self.call("S", True)["env"])

    def test_a_long_system_prompt_is_sent_as_a_file(self):
        short = self.call("S", False)["cmd"]
        self.assertEqual(short[short.index("--system-prompt") + 1], "S")
        long = "x" * (T.SYSTEM_ARG_MAX + 1)
        seen = self.call(long, True)
        self.assertNotIn("--system-prompt", seen["cmd"])
        self.assertEqual(seen["file"], long)


class ResponseProvenance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = str(Path(self.temp.name) / "qdcg.deepseek")
        self.model = "deepseek-v4-pro"

    def initial(self):
        with patch.object(T, "call_model", return_value=("RESPONSE", {"model_reported": [self.model]})) as call:
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, system="SYSTEM")
        self.assertEqual(call.call_count, 1)

    def test_exact_saved_request_can_be_reused_without_network(self):
        self.initial()
        with patch.object(T, "call_model", side_effect=AssertionError("must not call a model")):
            text, meta = T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")
        self.assertEqual(text, "RESPONSE")
        self.assertEqual(meta["model_requested"], self.model)

    def test_changed_prompt_model_system_or_policy_requires_fresh_review(self):
        self.initial()
        for prompt, model, policy, system in (("OTHER", self.model, T.PROMPT_POLICY, "SYSTEM"),
                                               ("PROMPT", "deepseek-other", T.PROMPT_POLICY, "SYSTEM"),
                                               ("PROMPT", self.model, "other-policy", "SYSTEM"),
                                               ("PROMPT", self.model, T.PROMPT_POLICY, "OTHER")):
            with self.subTest(prompt=prompt, model=model, policy=policy, system=system):
                with self.assertRaisesRegex(ValueError, "fresh review"):
                    T.review_response(prompt, model, self.base, policy, True, system)

    def test_legacy_response_cannot_acquire_new_provenance(self):
        self.initial()
        Path(self.base + ".meta.json").write_text(json.dumps({"model_reported": [self.model]}))
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")

    def test_reasoning_effort_is_bound_in_both_directions(self):
        self.initial()
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM", "max")
        with patch.object(T, "call_model", return_value=("STRONGER RESPONSE", {"model_reported": [self.model]})):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, False, "SYSTEM", "max")
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")

    def test_output_budget_is_bound_in_both_directions(self):
        self.initial()
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM", max_output_tokens=131072)
        with patch.object(T, "call_model", return_value=("LARGER RESPONSE", {"model_reported": [self.model]})) as call:
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, False, "SYSTEM", max_output_tokens=131072)
        self.assertEqual(call.call_args.kwargs["timeout"], 1800)
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")

    def test_original_fixed_budget_receipt_cannot_be_relabelled(self):
        self.initial()
        path = Path(self.base + ".meta.json")
        meta = json.loads(path.read_text()); meta.pop("request_max_tokens"); path.write_text(json.dumps(meta))
        original = path.read_bytes()
        text, reused = T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")
        self.assertEqual(text, "RESPONSE")
        self.assertNotIn("request_max_tokens", reused)
        self.assertEqual(path.read_bytes(), original)
        with self.assertRaisesRegex(ValueError, "fresh review"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM", max_output_tokens=131072)

    def test_truncated_response_is_preserved_but_never_accepted(self):
        with patch.object(T, "call_model", return_value=("lines: []", {"finish_reason": "length", "model_reported": [self.model]})):
            with self.assertRaisesRegex(ValueError, "exhausted"):
                T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, system="SYSTEM")
        self.assertEqual(Path(self.base + ".response.txt").read_text(), "lines: []")
        with self.assertRaisesRegex(ValueError, "exhausted"):
            T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, True, "SYSTEM")

    def test_dry_run_does_not_overwrite_live_request(self):
        self.initial()
        before = {suffix: Path(self.base + suffix).read_bytes() for suffix in (".prompt.txt", ".response.txt", ".meta.json")}
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(sys, "argv", ["transcribe.py", "--form", "qdcg", "--model", self.model, "--dry-run"]), patch.object(T, "call_model", side_effect=AssertionError("dry run must be offline")):
            T.main()
        self.assertTrue(Path(self.base + ".preview.prompt.txt").exists())
        self.assertEqual(before, {suffix: Path(self.base + suffix).read_bytes() for suffix in before})


class ReplyReuseAndReasons(unittest.TestCase):
    """A request a stored receipt answered is not sent again unless forced; every ledger row says why it was made."""
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.raw = Path(self.temp.name, "raw")
        (self.raw / "old").mkdir(parents=True)
        self.base = str(self.raw / "case")
        self.model = "claude-test"
        self.env = patch.dict(os.environ, {}, clear=False)
        self.env.start()
        for k in (T.RERUN_REASON_ENV, T.CALL_REASON_ENV):
            os.environ.pop(k, None)
        self.patches = [patch.object(T, "RAW", str(self.raw)), patch.object(T, "SCRATCH", self.temp.name),
                        patch.object(T, "REUSE_EVIDENCE", (str(self.raw),))]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.env.stop()
        self.temp.cleanup()

    def rows(self):
        path = Path(self.temp.name, T.LEDGER_NAME)
        return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

    def review(self, base=None, prompt="PROMPT", system="SYSTEM", reply="RESPONSE"):
        def transport(p, model, timeout, system, prompt_cache=False):
            return reply, {"model_reported": [model], "usage": {}, "cost_usd": 0.5}
        with patch.object(families, "require_callable"), patch.object(families, "require_selected_model"), \
                patch.object(T, "_call_claude", side_effect=transport) as call:
            text, meta = T.review_response(prompt, self.model, base or self.base, T.PROMPT_POLICY, system=system,
                                           kind="classm", subject="s")
        return text, meta, call.call_count

    def test_the_same_request_reuses_the_stored_reply_at_no_cost(self):
        os.environ[T.CALL_REASON_ENV] = "first review"
        self.assertEqual(self.review()[2], 1)
        os.environ[T.CALL_REASON_ENV] = "content change"
        text, meta, calls = self.review(reply="OTHER")
        self.assertEqual((text, calls, meta["cost_usd"]), ("RESPONSE", 0, 0.0))
        text, meta, calls = self.review(base=str(self.raw / "old" / "moved"))  # another base finds it by walking
        self.assertEqual((text, calls), ("RESPONSE", 0))
        self.assertEqual(Path(str(self.raw / "old" / "moved") + ".response.txt").read_text(), "RESPONSE")
        self.assertEqual(meta["reused_from"], os.path.relpath(self.base, T.ROOT))
        first, again, moved = self.rows()
        self.assertEqual((first["reason"], first["scope"]), ("first review", "whole"))
        self.assertEqual((again["reason"], again["requested_reason"], again["estimated_cost_usd"], again["transport"]),
                         ("reused", "content change", 0.0, "reused"))
        self.assertEqual(again["response_sha256"], first["response_sha256"])
        self.assertEqual(moved["reason"], "reused")

    def test_a_different_request_or_a_forced_rerun_calls(self):
        self.review()
        for kwargs in ({"prompt": "OTHER"}, {"system": "OTHER SYSTEM"}):
            with self.subTest(**kwargs):
                self.assertEqual(self.review(base=str(self.raw / "x"), **kwargs)[2], 1)
        os.environ[T.RERUN_REASON_ENV] = "owner asked"
        text, _, calls = self.review(reply="FRESH")
        self.assertEqual((text, calls), ("FRESH", 1))
        self.assertEqual(self.rows()[-1]["reason"], "force-rerun")
        self.assertEqual(self.rows()[-1]["rerun_reason"], "owner asked")

    def test_a_truncated_or_edited_receipt_is_not_reused(self):
        self.review()
        meta = json.loads(Path(self.base + ".meta.json").read_text())
        Path(self.base + ".meta.json").write_text(json.dumps({**meta, "finish_reason": "length"}))
        self.assertEqual(self.review(base=str(self.raw / "y"))[2], 1)
        Path(str(self.raw / "y") + ".prompt.txt").write_text("PROMPT edited")
        Path(self.base + ".meta.json").write_text(json.dumps(meta))
        Path(self.base + ".prompt.txt").write_text("PROMPT edited")
        self.assertEqual(self.review(base=str(self.raw / "z"))[2], 1)

    def test_a_call_repeating_a_failed_one_is_a_retry(self):
        os.environ[T.CALL_REASON_ENV] = "content change"
        with patch.object(families, "require_callable"), patch.object(families, "require_selected_model"), \
                patch.object(T, "_call_claude", side_effect=RuntimeError("down")):
            with self.assertRaises(RuntimeError):
                T.review_response("PROMPT", self.model, self.base, T.PROMPT_POLICY, system="SYSTEM")
        self.review()
        failed, retried = self.rows()
        self.assertEqual((failed["reason"], retried["reason"]), ("content change", "retry"))
        self.assertEqual(T.call_reason("PROMPT", self.model), "content change", "a later call is not a retry")

    def test_every_reason_is_named(self):
        for r in ("first review", "content change", "sibling refresh", "force-rerun", "release sample", "retry", "reused"):
            self.assertIn(r, T.CALL_REASONS)


class CostLedger(unittest.TestCase):
    META = {"model_reported": ["deepseek-flash"], "usage": {"prompt_tokens": 1000, "completion_tokens": 100,
            "prompt_cache_hit_tokens": 200, "prompt_cache_miss_tokens": 800}, "cost_usd": None, "transport": "deepseek"}

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.ledger = Path(self.temp.name, T.LEDGER_NAME)

    def tearDown(self):
        self.temp.cleanup()

    def rows(self):
        return [json.loads(line) for line in self.ledger.read_text().splitlines()]

    def test_success_and_failure_each_append_one_line_without_touching_meta(self):
        meta = json.loads(json.dumps(self.META))
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(families, "selected_model", return_value="deepseek-flash"), \
                patch.object(T, "_call_deepseek", return_value=("lines: []", meta)):
            text, got = T.call_model("PUBLIC", "deepseek-flash", kind="render", subject="f8962")
        self.assertEqual((text, got), ("lines: []", self.META))
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(families, "selected_model", return_value="deepseek-flash"), \
                patch.object(T, "_call_deepseek", side_effect=RuntimeError("deepseek HTTP 500")):
            with self.assertRaisesRegex(RuntimeError, "HTTP 500"):
                T.call_model("PUBLIC", "deepseek-flash", kind="render", subject="f8962")
        ok, failed = self.rows()
        self.assertEqual((ok["kind"], ok["subject"], ok["model_requested"], ok["transport"], ok["prompt_chars"], ok["outcome"]),
                         ("render", "f8962", "deepseek-flash", "deepseek", 6, "ok"))
        self.assertEqual(ok["usage"], self.META["usage"])
        self.assertIsNone(ok["cost_usd"])
        self.assertIsInstance(ok["estimated_cost_usd"], float)
        self.assertTrue(failed["outcome"].startswith("error: RuntimeError"))

    def call(self, **kwargs):
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(families, "selected_model", return_value="deepseek-flash"), \
                patch.object(T, "_call_deepseek", return_value=("lines: []", json.loads(json.dumps(self.META)))):
            T.call_model("PUBLIC", "deepseek-flash", **kwargs)

    def test_every_review_kind_records_the_runs_year_and_jurisdiction(self):
        for kind in ("transcription", "render", "classm", "completeness", "screen", "false_no", "question", "tables"):
            self.call(kind=kind, subject="s")
        rows = self.rows()
        self.assertEqual([r["kind"] for r in rows], ["transcription", "render", "classm", "completeness", "screen", "false_no", "question", "tables"])
        for r in rows:
            self.assertEqual((r["year"], r["jurisdiction"]), (T.YEAR, T.jurisdiction.J))
            self.assertIsInstance(r["year"], int)

    def test_the_ledger_follows_the_runs_context_and_an_explicit_value_wins(self):
        with patch.object(T, "YEAR", 2026), patch.object(T.jurisdiction, "J", "ny"):
            self.call(kind="screen", subject="ny_it201.ask.x")
        self.call(kind="render", subject="f1040", year=2024, jurisdiction_id="us")
        ctx, explicit = self.rows()
        self.assertEqual((ctx["year"], ctx["jurisdiction"]), (2026, "ny"))
        self.assertEqual((explicit["year"], explicit["jurisdiction"]), (2024, "us"))

    def test_a_bad_year_or_jurisdiction_is_refused_and_the_review_still_returns(self):
        import datetime
        now = datetime.datetime.now(datetime.timezone.utc)
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name):
            for bad in ({"year": "2025"}, {"year": True}, {"jurisdiction_id": "ca"}):
                with self.assertRaises(ValueError):
                    T.record_cost(now, 0.1, "claude-x", "claude-print", "P", "S", {}, "ok", **bad)
        self.assertFalse(self.ledger.exists())
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), contextlib.redirect_stderr(io.StringIO()):
            self.call(kind="render", subject="x", jurisdiction_id="ca")  # the ledger never loses a review result
        self.assertFalse(self.ledger.exists())

    def test_rejected_options_make_no_ledger_line(self):
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(T, "_call_claude", side_effect=AssertionError("no network")), \
                patch.object(families, "is_callable", return_value=True):
            with self.assertRaises(ValueError):
                T.call_model("PUBLIC", "claude-test", reasoning_effort="max")
        self.assertFalse(self.ledger.exists())

    def test_receipt_is_unchanged_by_the_ledger(self):
        base = str(Path(self.temp.name, "x"))
        with patch.object(T, "RAW", self.temp.name), patch.object(T, "SCRATCH", self.temp.name), patch.object(families, "selected_model", return_value="deepseek-flash"), \
                patch.object(T, "_call_deepseek", return_value=("lines: []", json.loads(json.dumps(self.META)))):
            T.review_response("PROMPT", "deepseek-flash", base, T.PROMPT_POLICY, system="SYSTEM", kind="transcription", subject="x")
        saved = json.loads(Path(base + ".meta.json").read_text())
        self.assertEqual(set(saved) - set(self.META), {"prompt_sha256", "system_sha256", "prompt_policy", "model_requested",
                                                       "reasoning_effort", "request_max_tokens"})
        self.assertEqual(self.rows()[0]["subject"], "x")

    def test_deepseek_estimate_follows_peak_hours(self):
        import datetime
        prices = {"models": {"m": {"basis": "deepseek", "source": "S", "off_peak_factor": 0.5, "peak_hours_utc": [[1, 4]],
                                   "per_million_usd": {"input_cache_hit": 1.0, "input_cache_miss": 2.0, "output": 4.0}}}}
        usage = {"prompt_cache_hit_tokens": 1_000_000, "prompt_cache_miss_tokens": 1_000_000, "completion_tokens": 1_000_000}
        monday_peak = datetime.datetime(2026, 11, 2, 2, tzinfo=datetime.timezone.utc)
        saturday = datetime.datetime(2026, 11, 7, 2, tzinfo=datetime.timezone.utc)
        self.assertEqual(T.estimate_cost("m", usage, None, monday_peak, prices)[0], 7.0)
        self.assertEqual(T.estimate_cost("m", usage, None, saturday, prices)[0], 3.5)
        self.assertEqual(T.estimate_cost("unpriced", usage, None, saturday, prices), (None, "no price entry"))

    def test_price_table_cites_every_filled_price(self):
        for model, entry in T.load_prices()["models"].items():
            with self.subTest(model=model):
                self.assertTrue(entry.get("source", "").startswith("https://"))

    def test_concurrent_writers_keep_whole_lines(self):
        import multiprocessing
        ctx = multiprocessing.get_context("fork")
        procs = [ctx.Process(target=_ledger_writer, args=(self.temp.name, n)) for n in range(4)]
        for p in procs:
            p.start()
        for p in procs:
            p.join()
        rows = self.rows()
        self.assertEqual(len(rows), 4 * 50)
        self.assertEqual({r["subject"] for r in rows}, {f"w{n}" for n in range(4)})


def _ledger_writer(raw, n):
    import datetime
    T.RAW = T.SCRATCH = raw
    for _ in range(50):
        T.record_cost(datetime.datetime.now(datetime.timezone.utc), 0.1, "claude-x", "claude-print", "P" * 5000, "S",
                      {"usage": {}, "cost_usd": 0.01}, "ok", "transcription", f"w{n}")


class CostSummary(unittest.TestCase):
    ROWS = [
        {"subject": "f8962", "kind": "render", "model_requested": "claude-opus-5-5", "estimated_cost_usd": 1.0, "year": 2026, "jurisdiction": "us"},
        {"subject": "ny_it201", "kind": "render", "model_requested": "claude-opus-5-5", "estimated_cost_usd": 2.0, "year": 2026, "jurisdiction": "ny"},
        {"subject": "f8962", "kind": "render", "model_requested": "claude-opus-5-5", "estimated_cost_usd": 4.0},
        {"subject": "classm.ny_it201.3", "kind": "classm", "model_requested": "claude-opus-5-5", "estimated_cost_usd": 8.0},
        {"subject": "gate:f8889.x", "kind": "false_no", "model_requested": "claude-opus-5-5", "estimated_cost_usd": 16.0},
        {"subject": None, "kind": "transport-check", "model_requested": "claude-opus-5-5", "estimated_cost_usd": None},
    ]

    def test_a_row_without_the_fields_is_read_as_2025_and_a_jurisdiction_from_its_subject(self):
        import costs
        self.assertEqual([(costs.row_year(r), costs.row_jurisdiction(r)) for r in self.ROWS],
                         [(2026, "us"), (2026, "ny"), (2025, "us"), (2025, "ny"), (2025, "us"), (2025, "us")])

    def test_summary_breaks_spend_down_by_year_and_jurisdiction(self):
        import costs
        groups = costs.summarize(self.ROWS, ["year", "jurisdiction"])
        self.assertEqual({k: g["estimated_usd"] for k, g in groups.items()},
                         {("2025", "ny"): 8.0, ("2025", "us"): 20.0, ("2026", "ny"): 2.0, ("2026", "us"): 1.0})
        self.assertEqual(groups[("2025", "us")]["unpriced"], 1)

    def test_summary_breaks_spend_down_by_reason(self):
        import costs
        rows = [{"reason": "content change", "estimated_cost_usd": 1.0}, {"reason": "sibling refresh: BUG-0950", "estimated_cost_usd": 2.0},
                {"reason": "reused", "estimated_cost_usd": 0.0}, {"rerun_reason": "owner asked", "estimated_cost_usd": 4.0},
                {"estimated_cost_usd": 8.0}]
        groups = costs.summarize(rows, ["reason"])
        self.assertEqual({k[0]: g["estimated_usd"] for k, g in groups.items()},
                         {"content change": 1.0, "sibling refresh": 2.0, "reused": 0.0, "force-rerun": 4.0, "unrecorded": 8.0})

    def test_a_reused_reply_does_not_price_a_call(self):
        import spend
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "costs.jsonl")
            row = {"outcome": "ok", "tool": "classm.py", "model_requested": "claude-opus-5-5", "prompt_chars": 1000,
                   "timestamp": "2026-11-30T00:00:00+00:00"}
            path.write_text("".join(json.dumps({**row, **extra}) + "\n" for extra in
                                    ({"estimated_cost_usd": 1.0}, {"estimated_cost_usd": 0.0, "reason": "reused"})))
            fixed, per = spend.prices(str(path))[("classm.py", "claude")]
        self.assertAlmostEqual(fixed + per * 1000, 1.0)


class SourceCatalog(unittest.TestCase):
    def test_selection_ignores_the_reviewed_forms_encoding(self):
        mani = T.manifest()
        form = T.load_form("f8960")
        excerpt, used = T.excerpt_for(form, mani)
        before = T.catalog_selection(form, excerpt, used, mani)
        altered = json.loads(json.dumps(form))
        for line in altered["lines"]:
            line["expr"] = {"op": "copy", "from": "mq.total"}
            line["refuses"] = ["sc.unsupported"]
            line["shown_when"] = "ftc.credit"
        self.assertEqual(T.catalog_selection(altered, excerpt, used, mani), before)

    def test_named_line_of_a_worksheet_title_and_of_an_enter_on_sentence(self):
        mani = T.manifest()
        self.assertIn(("1040", "27a"), T.source_profile(T.load_form("eic"), mani)["fed"])
        self.assertIn(("1040", "2b"), T.source_profile(T.load_form("sb"), mani)["fed"])
        self.assertIn(("1040", "2b"), T.named_lines("Include • Form 1040 or 1040-SR, line 2b.", mani))
        self.assertIn(("1040s1", "17"), T.named_lines("enter it on line 17 of Schedule 1", mani))

    def test_screening_list_carries_each_gates_interface(self):
        lines = T.load_all_lines()
        gate = next(r["when"] for _, l in lines.values() for r in (l.get("refuses") or [])
                    if lines.get(r["when"], (0, {"expr": {}}))[1]["expr"].get("op") == "input")
        doc_id, line = lines[gate]
        self.assertIn(T.reference_note({"id": doc_id}, line), T.screen_notes())

    def test_shown_when_is_requested_where_the_source_conditions_a_line(self):
        with patch.object(T, "exported_lines", return_value=[]), patch.object(T, "collection_notes", return_value=""), \
                patch.object(T, "screen_notes", return_value=""):
            prompt = T.build_prompt(T.load_form("div"), "ARCHIVED SOURCE", {}, {})
        self.assertIn(T.SHOWN_WHEN_NOTE, prompt)
        self.assertIn("shown_when: <Bool line id of this document>", prompt)


class _Files(carry.Snapshot):
    """A snapshot held in memory: {relative path: text}."""

    def __init__(self, files):
        super().__init__("memory")
        self.files = files

    def read(self, rel):
        return self.files.get(rel)

    def forms(self):
        return sorted(p.split("/")[-1][:-5] for p in self.files if p.startswith("forms/") and p.endswith(".yaml"))

    def tables(self):
        return {}


def _form(fid, lines):
    return yaml.safe_dump({"form": {"id": fid, "title": fid, "lines": lines}})


class CarryOver(unittest.TestCase):
    """carry.py rules a repeat disagreement from an earlier ruling only when it and the line are unchanged."""
    LINES = [{"id": "x.a", "printed": "1", "type": "Dollars", "expr": {"op": "input"}, "cite": {"doc": "d", "locator": "p. 1"}},
             {"id": "x.b", "printed": "2", "type": "Dollars", "expr": {"op": "copy", "from": "x.a"}},
             {"id": "x.c", "printed": "3", "type": "Dollars", "expr": {"op": "copy", "from": "y.z"}}]
    OTHER = [{"id": "y.z", "printed": "1", "type": "Dollars", "expr": {"op": "input"}}]

    def files(self, lines=None, other=None):
        return {f"forms/{rulings.Y}/x.yaml": _form("x", lines or self.LINES),
                f"forms/{rulings.Y}/y.yaml": _form("y", other or self.OTHER), f"params/{rulings.Y}.yaml": "params: {}\n"}

    def write(self, rows, prompt="P"):
        args = ({"id": "x", "title": "Test form"}, "claude-opus-5-5")
        return T.write_log(*args, prompt, [], rows, [], "lines: []", {})

    def rows(self, second='{"op":"copy","from":"x.other"}'):
        return [{"printed": "2", "label": "B", "status": "DISAGREE", "project": '{"from":"x.a","op":"copy"}', "second": second},
                {"printed": "3", "label": "C", "status": "DISAGREE", "project": '{"from":"y.z","op":"copy"}', "second": '{"const":0}'}]

    def run_carry(self, temp, source_text, current, source=None, dry_run=False):
        with patch.object(carry, "source_log", return_value=(source_text, "old.md", source or _Files(self.files()))), \
                patch.object(carry.subjects, "of_text", return_value="a" * 64):
            return carry.carry("transcription", "x", origin="old.md", dry_run=dry_run, current=current)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.patches = [patch.object(rulings, "REVIEWS", self.temp.name), patch.object(T, "LOGS", self.temp.name),
                        patch.object(T.subjects, "current", return_value="a" * 64)]
        for p in self.patches:
            p.start()
        Path(self.temp.name, "transcription").mkdir()
        self.write(self.rows())
        rule.apply("x", {"2": "model error; the reply copies an unrelated line",
                         "3": {"ruling": "finding; line 3 reads the wrong input", "severity": "medium"}})
        self.source = Path(rulings.log_path("transcription", "x")).read_text()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.temp.cleanup()

    def test_repeat_disagreement_carries_with_its_source_and_class(self):
        self.write(self.rows(), prompt="a changed prompt")  # new review context: both open again
        text = Path(rulings.log_path("transcription", "x")).read_text()
        self.assertEqual(text.count("Ruling: open"), 2)
        ruled, stats, left = self.run_carry(self.temp.name, self.source, _Files(self.files()))
        self.assertEqual(list(ruled), ["2"])
        self.assertEqual(stats["carried"], 1)
        self.assertEqual(left, [("3", "earlier ruling not carried: finding or defect")])
        text = Path(rulings.log_path("transcription", "x")).read_text()
        line = next(l for l in text.splitlines() if l.startswith("Ruling: model error"))
        self.assertTrue(line.endswith("(carried over from old.md, review of " + carry.recorded(self.source, "date") + ")"))
        self.assertEqual(C.ruling_category(line[len("Ruling: "):]), "model_error")
        self.assertEqual(text.count("Ruling: open"), 1)  # the finding is re-judged
        side = rulings.load("transcription", "x")
        self.assertEqual({v["context"] for v in side.values() if v["ruling"] == line}, {rulings.review_context("transcription", text)})
        self.assertEqual(rulings.check(), 0)

    def test_dry_run_writes_nothing(self):
        self.write(self.rows(), prompt="a changed prompt")
        before = Path(rulings.log_path("transcription", "x")).read_text()
        ruled, _, _ = self.run_carry(self.temp.name, self.source, _Files(self.files()), dry_run=True)
        self.assertEqual(list(ruled), ["2"])
        self.assertEqual(Path(rulings.log_path("transcription", "x")).read_text(), before)

    def test_a_different_model_tree_does_not_carry(self):
        self.write(self.rows(second='{"op":"copy","from":"x.something_else"}'), prompt="a changed prompt")
        ruled, _, left = self.run_carry(self.temp.name, self.source, _Files(self.files()))
        self.assertEqual(ruled, {})
        self.assertIn(("2", "no earlier ruling on the same disagreement"), left)

    def test_a_changed_line_or_a_line_it_reads_does_not_carry(self):
        self.write(self.rows(), prompt="a changed prompt")
        changed = [dict(l) for l in self.LINES]
        changed[0] = {**changed[0], "type": "NonNegDollars"}  # x.a, read by line 2
        ruled, _, left = self.run_carry(self.temp.name, self.source, _Files(self.files(lines=changed)))
        self.assertEqual(ruled, {})
        self.assertIn(("2", "the project line or what it reads changed"), left)

    def test_a_citation_or_an_unread_line_does_not_block(self):
        self.write(self.rows(), prompt="a changed prompt")
        changed = [dict(l) for l in self.LINES]
        changed[0] = {**changed[0], "cite": {"doc": "d", "locator": "p. 2"}}
        changed[2] = {**changed[2], "type": "NonNegDollars"}  # x.c, not read by line 2
        ruled, _, _ = self.run_carry(self.temp.name, self.source, _Files(self.files(lines=changed)))
        self.assertEqual(list(ruled), ["2"])

    def test_closure_follows_other_documents(self):
        old, new = _Files(self.files()), _Files(self.files(other=[{**self.OTHER[0], "type": "NonNegDollars"}]))
        self.assertNotEqual(carry.line_subject("transcription", old, "x", "3"), carry.line_subject("transcription", new, "x", "3"))
        self.assertEqual(carry.line_subject("transcription", old, "x", "2"), carry.line_subject("transcription", new, "x", "2"))

    def test_a_stale_log_carries_nothing(self):
        self.write(self.rows(), prompt="a changed prompt")
        with patch.object(carry.subjects, "of_text", return_value="b" * 64):
            ruled, _, left = carry.plan("transcription", "x", origin="old.md", current=_Files(self.files()))
        self.assertEqual(ruled, {})
        self.assertEqual({w for _, w in left}, {"the log is stale; rerun first"})

    def test_against_the_working_tree_currency_is_log_state(self):
        # A line-scoped pass leaves the header's whole-form subject behind; check_logs.py's
        # log_state still calls the log current, and carry must agree with it.
        self.write(self.rows(), prompt="a changed prompt")
        working_tree = carry.Snapshot(None)
        with patch.object(carry.subjects, "log_state", return_value=None) as state, \
                patch.object(carry.subjects, "of_text", return_value="b" * 64):
            _, _, left = carry.plan("transcription", "x", origin="old.md", current=working_tree)
        state.assert_called_once()
        self.assertNotIn("the log is stale; rerun first", {w for _, w in left})
        with patch.object(carry.subjects, "log_state", return_value="the transcription log is stale for lines ..."), \
                patch.object(carry.subjects, "of_text", return_value="a" * 64):
            ruled, _, left = carry.plan("transcription", "x", origin="old.md", current=working_tree)
        self.assertEqual(ruled, {})
        self.assertEqual({w for _, w in left}, {"the log is stale; rerun first"})

    def test_validation_failure_is_ruled_mechanically_and_shown_when_is_not(self):
        invalid = T.canonical({"invalid_model_types": [{"line": "x.h", "message": "x.x.h: whole operand\nis not money"},
                                                       {"line": None, "message": "model contains a non-finite numeric value"}],
                               "expression": {"op": "copy", "from": "x.h"}})
        rows = [{"printed": "2", "label": "B", "status": "DISAGREE", "project": '{"from":"x.a","op":"copy"}', "second": invalid},
                {"printed": "3", "label": "C", "status": "DISAGREE", "project": '{"shown_when":{"line":"x.a"},"value":{"const":0}}',
                 "second": '{"shown_when":null,"value":{"const":0}}'}]
        self.write(rows, prompt="a changed prompt")
        with patch.object(carry, "source_log", return_value=(None, "no source log", None)), \
                patch.object(carry.subjects, "of_text", return_value="a" * 64):
            ruled, stats, left = carry.carry("transcription", "x", current=_Files(self.files()))
        self.assertEqual((list(ruled), stats["mechanical"], stats["carried"]), (["2"], 1, 0))
        self.assertEqual(left, [("3", "no source log")])  # a missing shown_when is a source reading
        text = Path(rulings.log_path("transcription", "x")).read_text()
        line = next(l for l in text.splitlines() if l.startswith(carry.MECHANICAL))
        self.assertIn('x.h: "x.x.h: whole operand is not money"', line)
        self.assertIn('the reply: "model contains a non-finite numeric value"', line)
        self.assertEqual(C.ruling_category(line[len("Ruling: "):]), "model_error")
        entry = next(v for v in rulings.load("transcription", "x").values() if v["ruling"] == line)
        self.assertEqual(entry["run"], T.response_sha256("lines: []"))
        self.assertRegex(entry["date"], r"^\d{4}-\d{2}-\d{2}$")
        # Not mechanical: a valid reply, a MISSING line, another kind.
        valid = {"status": "DISAGREE", "key": ("2", "{}", '{"op":"copy","from":"x.a"}')}
        self.assertIsNone(carry.mechanical("transcription", valid))
        self.assertIsNone(carry.mechanical("transcription", {"status": "MISSING", "key": ("2", "{}", "None")}))
        self.assertIsNone(carry.mechanical("render", {"status": "MISMATCH", "key": ("2", "x", invalid)}))
        self.assertEqual(rulings.check(), 0)

    def test_rulings_are_stamped_and_a_finding_needs_a_severity(self):
        side = rulings.load("transcription", "x")
        finding = next(v for v in side.values() if v["ruling"].startswith("Ruling: finding"))
        self.assertEqual((finding["severity"], finding["run"]), ("medium", T.response_sha256("lines: []")))
        self.write(self.rows(), prompt="a changed prompt")
        with self.assertRaisesRegex(SystemExit, "needs a severity"):
            rule.apply("x", {"3": "finding; again"})
        with self.assertRaisesRegex(SystemExit, "severity"):
            rule.apply("x", {"3": {"ruling": "defect in the line", "severity": "grave"}})
        self.assertEqual(rule.apply("x", {"3": "scope; no severity needed"}), ["3"])
        # Stamps survive a load/save round trip and malformed stamps fail the check.
        before = rulings.load("transcription", "x")
        self.assertTrue(all("date" in v for v in before.values()))
        rulings.save("transcription", "x", before)
        self.assertEqual(rulings.load("transcription", "x"), before)
        path = Path(rulings.sidecar_path("transcription", "x"))
        data = json.loads(path.read_text())
        data["rulings"][0]["run"] = "not-a-hash"
        path.write_text(json.dumps(data))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(rulings.check(), 1)

    def test_a_section_names_the_reply_it_records(self):
        text = Path(rulings.log_path("transcription", "x")).read_text()
        self.assertEqual(rulings.section_reply("transcription", text, "2 — B", "Status: **DISAGREE**\n"), "lines: []")
        fenced = "```yaml\nlines:\n  - id: a\n```"
        classm_log = ("x\n## Lines\n\n### case c.1 — prompt sha256 " + "0" * 64 + "; branches: b\n\n## Raw responses\n\n"
                      "### c.1\n\n```yaml\n" + fenced + "\n```\n\n### c.2\n\n```yaml\nlines: []\n```\n")
        self.assertEqual(rulings.section_reply("classm", classm_log, "c.1 — 2 — L", ""), fenced)
        self.assertEqual(rulings.section_reply("classm", classm_log, "c.2 — 2 — L", ""), "lines: []")
        self.assertIsNone(rulings.section_reply("classm", classm_log, "c.3 — 2 — L", ""))

    def test_ledger_names_the_reply_a_ruling_stamps(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(T, "RAW", temp), patch.object(T, "SCRATCH", temp), \
                patch.object(families, "selected_model", return_value="deepseek-flash"), \
                patch.object(T, "_call_deepseek", return_value=("\nlines: []\n", {"usage": {}, "cost_usd": None})):
            T.call_model("PUBLIC", "deepseek-flash", kind="transcription", subject="x")
            row = json.loads(Path(temp, T.LEDGER_NAME).read_text())
        self.assertEqual(row["response_sha256"], T.response_sha256("lines: []"))
        self.assertEqual(row["prompt_sha256"], T.hashlib.sha256(b"PUBLIC").hexdigest())

    def test_classes_that_are_re_judged(self):
        self.assertEqual(carry.excluded("Ruling: finding; wrong line"), "finding or defect")
        self.assertEqual(carry.excluded("Ruling: defect in the encoding"), "finding or defect")
        self.assertEqual(carry.excluded("Ruling: project corrected after BUG-0001"), "finding or defect")
        self.assertEqual(carry.excluded("Ruling: interface gap; no contract yet"), "unsettled class (interface gap)")
        self.assertEqual(carry.excluded("Ruling: the model may be right"), "unsettled class (unclassified)")
        self.assertEqual(carry.excluded("Ruling: open"), "open")
        for settled in ("model error; x", "scope; x", "representation; x", "ambiguity (amb.x); x", "model error; x [dropped]"):
            self.assertIsNone(carry.excluded("Ruling: " + settled), settled)

    def test_carried_text_is_marked_once_and_keeps_the_drop(self):
        once = carry.carried_text("Ruling: model error; x [dropped]", "a/b.md", "2026-11-01")
        self.assertEqual(once, "Ruling: model error; x (carried over from a/b.md, review of 2026-11-01)")
        self.assertEqual(carry.carried_text(once, "c.md", "2026-11-03"), once)
        self.assertEqual(rulings.split_ruling(once + " [dropped]"), (once, True))

    def test_every_committed_version_is_searched_and_a_newer_finding_stops(self):
        """A ruling found only in an older committed version carries; a newer finding on the same
        disagreement is not overridden by an older settled ruling."""
        self.write(self.rows(), prompt="a changed prompt")
        older = self.source
        rule.apply("x", {"2": {"ruling": "finding; the line reads the wrong amount", "severity": "low"}})
        newer = Path(rulings.log_path("transcription", "x")).read_text()
        self.write(self.rows(), prompt="another prompt")
        blank = older.replace("Ruling: model error; the reply copies an unrelated line", "Ruling: open")
        snap = _Files(self.files())
        with patch.object(carry.subjects, "of_text", return_value="a" * 64):
            for versions, want in (([blank, older], ["2"]), ([newer, older], [])):
                srcs = [(t, f"v{i}", snap) for i, t in enumerate(versions)]
                with patch.object(carry, "source_logs", return_value=(srcs, None)):
                    ruled, _, left = carry.plan("transcription", "x", current=snap)
                self.assertEqual(list(ruled), want)
            self.assertIn(("2", "earlier ruling not carried: finding or defect"), left)
            srcs = [(blank, "v0", snap), (older, "v1", snap)]
            with patch.object(carry, "source_logs", return_value=(srcs, None)):
                ruled, _, _ = carry.plan("transcription", "x", current=snap)
            self.assertIn("(carried over from v1, review of", ruled["2"])

    def test_default_sources_are_the_committed_versions_newest_first(self):
        rel = f"{carry._dirs('reviews')[-1]}/transcription/x.md"
        shown = {f"new:{rel}": "NEW", f"old:{rel}": "OLD"}

        def git(*args):
            if args[0] == "log":
                return "new\nold\n"
            return shown.get(args[1]) if args[0] == "show" else None
        with patch.object(carry, "_git", side_effect=git):
            srcs, why = carry.source_logs("transcription", "x", families.DEFAULT, None)
        self.assertIsNone(why)
        self.assertEqual([(t, l, s.rev) for t, l, s in srcs], [("NEW", f"{rel} at new", "new"), ("OLD", f"{rel} at old", "old")])
        with patch.object(carry, "_git", return_value=""):
            self.assertEqual(carry.source_logs("transcription", "x", families.DEFAULT, None), ([], "no source log"))

    def test_handles_name_lines(self):
        snap = _Files({f"forms/{rulings.Y}/x.yaml": _form("x", self.LINES + [
            {"id": "x.d", "printed": "4", "type": "Dollars", "expr": {"op": "input"}},
            {"id": "x.e", "printed": "4", "type": "Dollars", "expr": {"op": "input"}}])})
        self.assertEqual(carry.find_line(snap, "x", "1")["id"], "x.a")
        self.assertEqual(carry.find_line(snap, "x", "x.b")["id"], "x.b")
        self.assertEqual(carry.find_line(snap, "x", "b")["id"], "x.b")
        self.assertIsNone(carry.find_line(snap, "x", "4"))  # shared printed number
        self.assertEqual(carry.find_line(snap, "x", "4 (x.e)")["id"], "x.e")
        self.assertEqual(carry.find_line(snap, "x", "person[taxpayer].x[e1].c")["id"], "x.c")

    def test_content_keys(self):
        t = {"key": ("2", '{"b": 1, "a": 2}', '{"x": 1}'), "status": "DISAGREE", "case": None}
        u = {"key": ("2", '{"a":2,"b":1}', '{"x":1}'), "status": "DISAGREE", "case": None}
        self.assertEqual(carry.content("transcription", t), carry.content("transcription", u))
        r1 = {"key": ("2", "Enter line 1.", "objection one"), "status": "MISMATCH"}
        r2 = {"key": ("2", "Enter line 1.", "objection two"), "status": "MISMATCH"}
        r3 = {"key": ("2", "Enter line 1.", "objection two"), "status": "UNCLEAR"}
        self.assertEqual(carry.content("render", r1), carry.content("render", r2))
        self.assertNotEqual(carry.content("render", r2), carry.content("render", r3))
        m1 = {"key": ("classm.x.1", "2", "$1.00", "$2.00"), "status": "DISAGREE"}
        m2 = {"key": ("classm.x.1", "2", "$1.00", "$3.00"), "status": "DISAGREE"}
        self.assertNotEqual(carry.content("classm", m1), carry.content("classm", m2))


class TriageRulings(unittest.TestCase):
    """carry.py rules an open transcription disagreement that executable triage shows equivalent on every input,
    except the one in AUDIT_EVERY its identity selects, which is held for an agent."""
    LINES, OTHER = CarryOver.LINES, CarryOver.OTHER
    files, write, rows = CarryOver.files, CarryOver.write, CarryOver.rows

    def triage(self, line=None, bank=None, **record):
        text = Path(rulings.log_path("transcription", "x")).read_text()
        run = rulings.section_run("transcription", text, "2", next(c for k, _, c in rulings.log_sections(
            "transcription", text, with_content=True) if k[0] == "2"))
        good = {"handle": "2", "triage": "agrees on sample", "compared": 600, "agree": 600, "differ": 0, "absent": 0,
                "invalid": 0, "sources": {"fixture": 80, "generated": 500, "partial": 20},
                "branches": {"differing_choose_lines": 1, "untaken": 0, "untaken_examples": []}}
        rec = {"policy": TR.POLICY,
               "subject_sha256": "a" * 64, "response_sha256": run, "state": "evaluated", "errors": [],
               "bank": {"fixtures": 1768, "generated": 500, "seed": 20261026, "partial_records": 40, "evaluation_failures": 0,
                        **(bank or {})},
               "lines": [{**good, **(line or {})}], **record}
        Path(self.triage_dir, "x.json").write_text(json.dumps(rec))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        for p in (patch.object(rulings, "REVIEWS", self.temp.name), patch.object(T, "LOGS", self.temp.name),
                  patch.object(T.subjects, "current", return_value="a" * 64),
                  patch.object(carry.subjects, "of_text", return_value="a" * 64)):
            p.start()
            self.addCleanup(p.stop)
        Path(self.temp.name, "transcription").mkdir()
        self.triage_dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.triage_dir)
        p = patch.object(rulings, "TRIAGE_DIR", self.triage_dir)
        p.start()
        self.addCleanup(p.stop)
        self.write(self.rows(second='{"op":"copy","from":"x.renamed_but_equal"}'), prompt="a changed prompt")

    def run_triage(self, **kw):
        with patch.object(carry, "source_logs", return_value=([], "no source log")):
            return carry.carry("transcription", "x", current=_Files(self.files()), **kw)

    def test_equivalent_on_every_input_is_ruled_mechanically_with_its_evidence(self):
        self.triage()
        with patch.object(carry, "held_for_audit", return_value=False):
            ruled, stats, left = self.run_triage()
        self.assertEqual(list(ruled), ["2"])
        self.assertEqual(stats["triage"], 1)
        self.assertTrue(ruled["2"].startswith(carry.TRIAGE_RULING))
        for evidence in ("600 values compared", "1768 fixture cases", "500 generated returns seed 20261026", "one in 10"):
            self.assertIn(evidence, ruled["2"])
        self.assertEqual(C.ruling_category(ruled["2"][len("Ruling: "):]), "representation")
        text = Path(rulings.log_path("transcription", "x")).read_text()
        self.assertIn(ruled["2"], text)
        self.assertEqual(rulings.check(), 0)
        self.assertIn("3", [h for h, _ in left])  # no triage line for it: left open

    def test_the_audit_sample_is_held_open_and_listed_never_ruled(self):
        self.triage()
        with patch.object(carry, "held_for_audit", return_value=True):
            ruled, stats, left = self.run_triage()
        self.assertEqual(ruled, {})
        self.assertEqual(stats["held"], 1)
        self.assertIn(("2", "triage-equivalent, held for adjudication (the one-in-10 audit sample)"), left)
        self.assertEqual(Path(rulings.log_path("transcription", "x")).read_text().count("Ruling: open"), 2)

    def test_the_audit_sample_is_chosen_by_identity_one_in_ten(self):
        sec = lambda i: {"handle": str(i), "status": "DISAGREE", "key": (str(i), '{"const": 1}', '{"const": %d}' % i)}
        picks = [carry.held_for_audit("transcription", "x", families.DEFAULT, sec(i)) for i in range(2000)]
        self.assertEqual(picks, [carry.held_for_audit("transcription", "x", families.DEFAULT, sec(i)) for i in range(2000)])
        self.assertTrue(150 <= sum(picks) <= 250, sum(picks))  # about one in ten
        self.assertNotEqual(picks, [carry.held_for_audit("transcription", "y", families.DEFAULT, sec(i)) for i in range(2000)])

    def test_anything_short_of_agreement_on_every_input_is_not_ruled(self):
        cases = {"a difference": dict(line={"triage": "differs", "differ": 3}),
                 "a missing value": dict(line={"absent": 1}),
                 "too few generated returns": dict(bank={"generated": 100}),
                 "no generated return compared": dict(line={"sources": {"fixture": 80}}),
                 "an evaluation failure": dict(bank={"evaluation_failures": 2}),
                 "an earlier version of the form": dict(subject_sha256="b" * 64),
                 "another reply": dict(response_sha256="c" * 64),
                 "another triage policy": dict(policy="executable-triage-v0"),
                 "an alternative of a differing line never taken": dict(line={"branches": {
                     "differing_choose_lines": 1, "untaken": 1, "untaken_examples": ["candidate x.s2 alternative 1"]}}),
                 "a record without branch coverage": dict(line={"branches": None})}
        for name, kw in cases.items():
            with self.subTest(name):
                self.triage(**kw)
                with patch.object(carry, "held_for_audit", return_value=False):
                    ruled, _, _ = self.plan_only()
                self.assertEqual(ruled, {}, name)

    def plan_only(self):
        with patch.object(carry, "source_logs", return_value=([], "no source log")):
            return carry.plan("transcription", "x", current=_Files(self.files()))

    def differing(self, witnesses=("fixture:a@x", "generated:20261026.4@x")):
        """A triage record finding the reply's line 2 differing, and the stamp a ruling on it would carry."""
        w = [{"kind": "amount", "source": {"kind": "fixture", "id": "a"}, "instance": "x"},
             {"kind": "amount", "source": {"kind": "generated", "seed": 20261026, "index": 4}, "instance": "x"}]
        self.triage(line={"triage": "differs", "differ": 2, "kinds": {"amount": 2}, "witnesses": w})
        return {"verdict": "differs", "kinds": ["amount"], "witnesses": list(witnesses), "policy": TR.POLICY}

    def earlier(self, stamp, ruling="model error; the reply ignores the cap", subject=None):
        """A sidecar entry from an earlier reply on line 2 (other expressions), with its triage stamp."""
        side = rulings.load("transcription", "x")
        subject = subject or carry.line_subject("transcription", _Files(self.files()), "x", "2")
        side[rulings.stored_key("transcription", ("2", '{"from":"x.a","op":"copy"}', '{"op":"copy","from":"x.other"}'))] = {
            "ruling": "Ruling: " + ruling, "drop": False, "date": "2026-11-01", "subject_key": subject, "triage": stamp}
        rulings.save("transcription", "x", side)

    def test_a_reply_differing_as_an_earlier_ruled_reply_did_carries_that_ruling(self):
        stamp = self.differing()
        self.earlier(stamp)
        ruled, stats, _ = self.run_triage()
        self.assertEqual(list(ruled), ["2"])
        self.assertEqual(stats["by_triage_match"], 1)
        self.assertTrue(ruled["2"].startswith("Ruling: model error; the reply ignores the cap (carried over from "
                                              "x.rulings.json, matched by triage kinds and witnesses, review of 2026-11-01)"))
        self.assertEqual(rulings.check(), 0)

    def test_other_witnesses_another_line_or_a_finding_do_not_carry(self):
        cases = {"other witnesses": dict(stamp=dict(witnesses=["fixture:b@x"])),
                 "other kinds": dict(stamp=dict(kinds=["refusal"])),
                 "the line changed since": dict(subject="0" * 64),
                 "a finding": dict(ruling="finding; the project omits the cap")}
        for name, kw in cases.items():
            with self.subTest(name):
                self.setUp()
                stamp = self.differing()
                self.earlier({**stamp, **kw.get("stamp", {})}, kw.get("ruling", "model error; the reply ignores the cap"),
                             kw.get("subject"))
                ruled, _, left = self.run_triage(dry_run=True)
                self.assertEqual(ruled, {}, name)
                if name == "a finding":
                    self.assertIn(("2", "earlier ruling not carried: finding or defect (matched by triage kinds and "
                                        "witnesses)"), left)

    def test_an_earlier_finding_on_the_same_disagreement_is_not_overridden(self):
        self.triage()
        with patch.object(carry, "held_for_audit", return_value=False), \
                patch.object(carry, "match", return_value=(None, "earlier ruling not carried: finding or defect")), \
                patch.object(carry, "source_logs", return_value=([("no sections", "old.md", _Files(self.files()))], None)):
            ruled, _, left = carry.plan("transcription", "x", current=_Files(self.files()))
        self.assertEqual(ruled, {})
        self.assertIn(("2", "earlier ruling not carried: finding or defect"), left)


class CarryClosure(unittest.TestCase):
    """carry.closure follows what a line reads as the evaluator resolves it, each part as the review kind sees it."""
    Y = rulings.Y

    def files(self, **change):
        """A small project: form p reads a parameter, a definition instance and a sum over collection c;
        definitions d and e share a local line id. `change` replaces a document's lines, a document's own
        fields (`<doc>_head`) or the parameters text."""
        lines = {
            "p": [{"id": "p.rate", "printed": "(helper)", "type": "Rate", "label": "Rate", "expr": {"op": "param", "ref": "p.r"}},
                  {"id": "p.inst", "printed": "1", "type": "Dollars", "label": "Line one",
                   "expr": {"op": "copy", "from": {"def": "d", "bind": {"amount": "p.in"}, "line": "out"}}},
                  {"id": "p.in", "printed": "(helper)", "type": "Dollars", "label": "Amount",
                   "expr": {"op": "input", "source": "How much?"}},
                  {"id": "p.sum", "printed": "2", "type": "Dollars", "label": "Line two",
                   "expr": {"op": "sum_over", "collection": "c", "field": "c.amt", "where": {"op": "test", "eq": ["c.kind", {"const": True}]}}},
                  {"id": "p.other", "printed": "3", "type": "Dollars", "label": "Line three", "expr": {"op": "copy", "from": "c.unread"}}],
            "c": [{"id": "c.amt", "printed": "1", "type": "Dollars", "label": "Amount", "expr": {"op": "input", "source": "Amount?"}},
                  {"id": "c.kind", "printed": "(helper)", "type": "Bool", "label": "Kind", "expr": {"op": "input", "source": "Kind?"}},
                  {"id": "c.unread", "printed": "2", "type": "Dollars", "label": "Other", "expr": {"op": "input", "source": "Other?"}}],
            "d": [{"id": "amount", "printed": "1", "type": "Dollars", "label": "Amount", "expr": {"op": "input", "source": "Bound."}},
                  {"id": "out", "printed": "2", "type": "Dollars", "label": "Out", "expr": {"op": "copy", "from": "amount"}},
                  {"id": "spare", "printed": "3", "type": "Dollars", "label": "Spare", "expr": {"op": "copy", "from": "amount"}}],
            "e": [{"id": "out", "printed": "1", "type": "Dollars", "label": "Out", "expr": {"op": "input", "source": "Other definition."}}],
        }
        heads = {"p": {"kind": "form"}, "c": {"kind": "form", "collection": {"parent": None, "implicit": None}},
                 "d": {"kind": "def", "parameters": ["amount"]}, "e": {"kind": "def", "parameters": []}}
        for k, v in change.items():
            if k.endswith("_head"):
                heads[k[:-5]] = {**heads[k[:-5]], **v}
            elif k in lines:
                lines[k] = v
        out = {}
        for fid in lines:
            wrapper = "def" if heads[fid]["kind"] == "def" else "form"
            out[f"forms/{self.Y}/{fid}.yaml"] = yaml.safe_dump({wrapper: {"id": fid, "title": fid, **heads[fid], "lines": lines[fid]}})
        out[f"params/{self.Y}.yaml"] = change.get("params", yaml.safe_dump(
            {"params": {"values": {"p.r": {"value": {"num": 1, "den": 2}, "type": "Rate"}, "unused": {"value": 5}},
                        "enums": {}}}))
        return out

    def same(self, line_id, kind="transcription", base=None, **change):
        old, new = _Files(self.files(**(base or {}))), _Files(self.files(**{**(base or {}), **change}))
        a = carry.closure(old, "p", old.line("p", line_id), kind=kind)
        b = carry.closure(new, "p", new.line("p", line_id), kind=kind)
        return a == b

    def edit(self, doc, line_id, **fields):
        lines = yaml.safe_load(self.files()[f"forms/{self.Y}/{doc}.yaml"])
        lines = (lines.get("form") or lines.get("def"))["lines"]
        return [{**l, **fields} if l["id"] == line_id else l for l in lines]

    def test_only_the_parameters_a_line_reads(self):
        params = yaml.safe_load(self.files()[f"params/{self.Y}.yaml"])
        added = {**params["params"]["values"], "new_param": {"value": 1}, "unused": {"value": 6}}
        self.assertTrue(self.same("p.rate", params=yaml.safe_dump({"params": {**params["params"], "values": added}})))
        changed = {**params["params"]["values"], "p.r": {"value": {"num": 1, "den": 3}, "type": "Rate"}}
        self.assertFalse(self.same("p.rate", params=yaml.safe_dump({"params": {**params["params"], "values": changed}})))
        self.assertTrue(self.same("p.inst", params=yaml.safe_dump({"params": {**params["params"], "values": changed}})))

    def test_a_definition_instance_follows_the_named_line_in_its_own_scope(self):
        self.assertTrue(self.same("p.inst", d=self.edit("d", "spare", type="NonNegDollars")))
        self.assertTrue(self.same("p.inst", e=self.edit("e", "out", type="NonNegDollars")))  # same local id, other def
        self.assertFalse(self.same("p.inst", d=self.edit("d", "out", type="NonNegDollars")))
        self.assertFalse(self.same("p.inst", d=self.edit("d", "amount", type="NonNegDollars")))  # read by out
        self.assertFalse(self.same("p.inst", p=self.edit("p", "p.in", type="NonNegDollars")))  # the bound operand
        self.assertFalse(self.same("p.inst", d_head={"parameters": ["amount", "spare"]}))

    def test_a_collection_sum_reads_the_roster_fields_and_the_lines_it_names(self):
        self.assertTrue(self.same("p.sum", c=self.edit("c", "c.unread", type="NonNegDollars")))
        self.assertFalse(self.same("p.sum", c=self.edit("c", "c.amt", type="NonNegDollars")))
        self.assertFalse(self.same("p.sum", c=self.edit("c", "c.kind", expr={"op": "input", "source": "Kind, reworded?"})))
        self.assertFalse(self.same("p.sum", c_head={"collection": {"parent": None, "implicit": "only"}}))
        self.assertTrue(self.same("p.inst", c_head={"collection": {"parent": None, "implicit": "only"}}))

    def test_each_kind_sees_its_own_view(self):
        reworded = self.edit("p", "p.inst", label="Line one, reworded", help="New help")
        self.assertTrue(self.same("p.inst", "transcription", p=reworded))
        self.assertTrue(self.same("p.inst", "classm", p=reworded))
        self.assertFalse(self.same("p.inst", "render", p=reworded))
        cited = self.edit("p", "p.inst", cite={"doc": "f", "locator": "p. 9"})
        self.assertTrue(self.same("p.inst", "render", p=cited))
        question = self.edit("p", "p.in", expr={"op": "input", "source": "How much, reworded?"})
        self.assertFalse(self.same("p.inst", "transcription", p=question))  # an input's question is kept

    def test_a_line_naming_a_whole_document_still_reads_all_of_it(self):
        lines = self.edit("p", "p.other", note_ref="c")
        self.assertTrue(self.same("p.other", c=self.edit("c", "c.kind", type="Count")))
        self.assertFalse(self.same("p.other", base={"p": lines}, c=self.edit("c", "c.kind", type="Count")))
        old = _Files(self.files(p=lines))
        nodes = carry.closure(old, "p", old.line("p", "p.other"))
        self.assertIn("doc c", nodes)
        self.assertIn("line c:c.kind", nodes)


class CompletenessPages(unittest.TestCase):
    """The pages a completeness review is given."""

    def test_instructions_printed_on_the_form_are_used_only_when_no_other_document_is_cited(self):
        import completeness_review as CR
        line = lambda doc, loc: {"cite": {"doc": doc, "locator": loc}, "refuses": []}
        on_form = {"lines": [line("f4952", "p. 3, Line 1"), line("f4952", "p. 4")]}
        self.assertEqual(CR.cited_pages(on_form), {"f4952": {3, 4}})
        mixed = {"lines": [line("f4952", "p. 3"), line("i8960", "p. 9")]}
        self.assertEqual(CR.cited_pages(mixed), {"i8960": {9}})

    def test_a_param_named_like_a_line_does_not_tie_a_refusal_to_its_readers(self):
        import completeness_review as CR
        shared = {"id": "z", "lines": [{"id": "z.zero", "expr": {"op": "input"}}]}
        reader = {"id": "r", "lines": [{"id": "r.a", "expr": {"op": "copy", "from": "z.zero"}}]}
        gated = {"id": "g", "lines": [
            {"id": "g.gate", "expr": {"test": "gt", "args": [{"line": "g.cost"}, {"param": "z.zero"}]}},
            {"id": "g.cost", "expr": {"op": "input"}},
            {"id": "g.x", "expr": {"op": "input"}, "refuses": [{"when": "g.gate", "form": "Form G line 1"}]}]}
        self.assertEqual(CR.elsewhere(reader, [shared, reader, gated]), [])
        gated["lines"][0]["expr"]["args"][1] = {"line": "z.zero"}
        self.assertEqual(CR.elsewhere(reader, [shared, reader, gated]), ["- g: Form G line 1"])

    def test_a_refusal_on_another_form_is_context_not_subject(self):
        import completeness_review as CR
        from unittest import mock
        reader = {"id": "r", "title": "R", "lines": [
            {"id": "r.a", "label": "A", "cite": {"doc": "ir", "locator": "p. 1"}, "expr": {"op": "copy", "from": "s.x"}}]}
        other = lambda text: {"id": "s", "title": "S", "lines": [
            {"id": "s.x", "label": "X", "expr": {"op": "input", "source": "X?"}, "refuses": [{"when": "s.x", "form": text}]}]}
        with mock.patch.object(CR, "sections", return_value=([("ir", 1, 1, "[ir page 1]\ntext")], ["ir p. 1"])):
            p1, _, s1 = CR.prompt_for(reader, {}, [reader, other("Form S line 1")])
            p2, _, s2 = CR.prompt_for(reader, {}, [reader, other("Form S line 1, reworded")])
            self.assertNotEqual(p1, p2)   # the reviewer is shown the reworded refusal
            self.assertEqual(s1, s2)      # but the form's review stays current
            reader["lines"][0]["label"] = "A changed"
            self.assertNotEqual(CR.prompt_for(reader, {}, [reader, other("Form S line 1")])[2], s1)


class ScopeKeys(unittest.TestCase):
    """A pass's review scope row splits at ", " only outside parentheses."""

    def test_printed_keys_holding_a_comma_stay_whole(self):
        import subjects
        self.assertEqual(subjects.scope_keys("lines eic.zero, (Step 5, 1), 6 (eic.wsb_6), 4b"),
                         ["eic.zero", "(Step 5, 1)", "6 (eic.wsb_6)", "4b"])
        self.assertIsNone(subjects.scope_keys("whole"))


class LineScopedCatalog(unittest.TestCase):
    """A line-scoped transcription catalog lists the collections its scoped lines sum over."""

    def test_schedule_d_lines_scoped_alone_still_see_the_sales_collection(self):
        doc, mani = T.load_form("sd"), T.manifest()
        ids = [l["id"] for l in doc["lines"] if l["id"].startswith("sd.line1a.")]
        reach = T.members_of(doc, ids)
        scoped = {**doc, "lines": [l for l in doc["lines"] if l["id"] in reach]}
        excerpt, used = T.excerpt_for(scoped, mani)
        selected = T.catalog_selection(doc, excerpt, used, mani, whole_text=False, cited=scoped)
        self.assertIn("sales", selected)
        self.assertIn("sales", T.collections_read(scoped))


class LocatorPages(unittest.TestCase):
    """transcribe.py reads page lists with tools/citations.py's grammar."""
    def test_pages_joined_by_and_are_all_read(self):
        self.assertEqual(T.locator_pages("pp. 17 and 19, Steps 1 and 4"), {17, 19})
        self.assertEqual(T.locator_pages("p. 12, Column (g); p946 pp. 71–73 and 77–79, Table A-2"), {12, 71, 72, 73, 77, 78, 79})

    def test_a_hyphenated_document_id_names_its_own_pages(self):
        mani = {"i5695": {}, "fs-2025-01": {}}
        more, rest = T.secondary_pages('p. 1, Costs; fs-2025-01 p. 5, Energy Efficient', mani, "i5695")
        self.assertEqual(more, {"fs-2025-01": {5}})
        self.assertEqual(T.locator_pages(rest), {1})


def synthetic_reply(lines):
    return "lines:\n" + yaml.safe_dump([{k: l[k] for k in ("id", "printed", "type", "expr") if k in l}
                                        for l in lines], sort_keys=False)


class LineScopedReviews(unittest.TestCase):
    """A line-scoped review reviews only some lines and merges into the existing log; no model call."""
    FORM = "f8960"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        for kind in ("transcription", "render"):
            Path(self.temp.name, kind).mkdir()
        for target, value in ((rulings, "REVIEWS"), (T, "LOGS"), (R, "LOGS"), (T, "RAW"), (T, "SCRATCH")):
            p = patch.object(target, value, self.temp.name if value != "LOGS" else str(Path(self.temp.name, "transcription" if target is T else "render")))
            p.start(); self.addCleanup(p.stop)
        self.doc = T.load_form(self.FORM)
        self.computed = [l for l in self.doc["lines"] if l["expr"].get("op") != "input"]

    def base_log(self, change=None):
        """A whole review of the form from a synthetic reply equal to the project's lines except `change`."""
        reply = [dict(l, **(change or {}).get(l["id"], {})) for l in self.computed]
        raw = synthetic_reply(reply)
        results, extra = T.compare(self.FORM, self.doc["lines"], T.extract_yaml(raw)["lines"])
        T.write_log(self.doc, "claude-opus-5-5", "BASE PROMPT", [], results, extra, raw, {"prompt_policy": T.PROMPT_POLICY})
        return Path(rulings.log_path("transcription", self.FORM)).read_text()

    def scoped(self, names, reply_lines, recorded=None, receipts=False):
        """Run transcribe.py's --lines path with a synthetic saved reply; with `receipts`, the reply's
        receipt is saved where the pass records it, as review_response saves it."""
        args = type("A", (), {"form": self.FORM, "model": "claude-opus-5-5", "lines": names, "dry_run": False,
                              "from_response": False, "reasoning_effort": None, "max_output_tokens": None})()
        params_doc = T.project_yaml(Path(T.ROOT) / "params" / f"{T.Y}.yaml")
        values = (params_doc.get("params") or params_doc)["values"]
        reply = (synthetic_reply(reply_lines), {"prompt_policy": T.LINE_PROMPT_POLICY, "model_reported": ["claude-opus-5-5"]})

        def respond(prompt, model, base, policy, *rest, **kw):
            meta = {**reply[1], **self.bound_meta(prompt, policy, model)}
            for suffix, value in ((".prompt.txt", prompt), (".response.txt", reply[0]), (".meta.json", json.dumps(meta))):
                Path(base + suffix).write_text(value)
            return reply[0], meta
        with contextlib.ExitStack() as stack:
            stack.enter_context(patch.object(T, "review_response", **({"side_effect": respond} if receipts else {"return_value": reply})))
            stack.enter_context(patch.object(T, "call_model", side_effect=AssertionError("offline")))
            if recorded is not None:
                stack.enter_context(patch.object(T, "recorded_line_subjects", return_value=(recorded, "test")))
            stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
            try:
                T.scoped_main(args, self.doc, T.manifest(), {k: v["value"] for k, v in values.items()}, values)
            except SystemExit:
                pass
        return Path(rulings.log_path("transcription", self.FORM)).read_text()

    def sections(self, text):
        return dict((part.partition("\n")[0].split(" — ")[0], part)
                    for part in text.partition("\n## Lines\n")[2].split("\n## ")[0].split("\n### ")[1:])

    def test_reach_stops_at_printed_lines_and_records_their_type(self):
        members, boundary = T.subjects.reach(self.doc, "f8960.line8")
        self.assertIn("f8960.line1", boundary)
        self.assertNotIn("f8960.line1", members)
        text = Path(T.FORMS, self.FORM + ".yaml").read_text()
        keys = T.line_keys(self.doc)
        base, _ = T.subjects.line_subjects_of("transcription", self.FORM, text, keys)
        moved = text.replace("from: f1040.line2b", "from: f1040.line2a", 1)
        other, _ = T.subjects.line_subjects_of("transcription", self.FORM, moved, keys)
        self.assertEqual([k for k in base if base[k] != other[k]], ["1"])
        retyped = text.replace("      printed: \"1\"\n      type: Dollars", "      printed: \"1\"\n      type: NonNegDollars", 1)
        self.assertNotEqual(retyped, text)
        third, _ = T.subjects.line_subjects_of("transcription", self.FORM, retyped, keys)
        self.assertEqual(sorted(k for k in base if base[k] != third[k]), ["1", "8"])

    def test_scoped_prompt_lists_only_scoped_lines_and_no_project_computation(self):
        scope, reach = T.scoped_lines(self.doc, ["f8960.line1"])
        self.assertEqual(scope, {"f8960.line1", "f8960.line8"})
        with patch.object(T, "collection_notes", return_value=""), patch.object(T, "screen_notes", return_value=""):
            full = T.build_prompt(self.doc, "SOURCE", {}, {})
            again = T.build_prompt(self.doc, "SOURCE", {}, {}, scope=None)
            part = T.build_prompt(self.doc, "SOURCE", {}, {}, scope=scope)
        self.assertEqual(full, again)
        self.assertIn("printed '1' (id f8960.line1", part)
        self.assertIn(T.SCOPE_NOTE, part)
        listed = part.partition(T.SCOPE_NOTE)[2].partition("\n\n")[0]
        self.assertIn("printed '17' (id f8960.line17", listed)
        self.assertNotIn("f8960.line1;", listed)
        for line in self.computed:   # no project expression or computed label enters the request
            if line["id"] not in scope and line["printed"] in T.HELPER_PRINTED:
                self.assertNotIn(line["id"], part)
        self.assertNotIn("f1040.line2b", part.replace("SOURCE", ""))

    def test_scoped_prompt_states_the_display_condition_of_listed_unscoped_lines(self):
        scope, _ = T.scoped_lines(self.doc, ["f8960.line1"])
        doc = copy.deepcopy(self.doc)
        listed_ids = [l["id"] for l in doc["lines"] if l["id"] not in scope and l["printed"] not in T.HELPER_PRINTED
                      and l["expr"].get("op") != "input"]
        self.assertGreaterEqual(len(listed_ids), 2)
        shown, plain = listed_ids[:2]
        for l in doc["lines"]:
            l.pop("shown_when", None)
            if l["id"] == shown:
                l["shown_when"] = "f8960.gate"
        with patch.object(T, "collection_notes", return_value=""), patch.object(T, "screen_notes", return_value=""):
            part = T.build_prompt(doc, "SOURCE", {}, {}, scope=scope)
        listed = part.partition(T.SCOPE_NOTE)[2].partition("\n\n")[0].splitlines()
        row = lambda lid: next(r for r in listed if f"(id {lid};" in r)
        self.assertIn("; shown only when f8960.gate is true, its amount computed either way)", row(shown))
        self.assertNotIn("shown only when", row(plain))
        self.assertIn('marked "shown only when" is skipped where its condition is false, not zeroed',
                      " ".join(T.SCOPE_NOTE.split()))

    def test_partial_review_merges_and_keeps_rulings_of_both_reviews(self):
        old = self.base_log({"f8960.line2": {"expr": {"op": "copy", "from": "f1040.line3a"}}})
        self.assertEqual(rule.apply(self.FORM, {"2": "representation; base-review ruling"}), ["2"])
        old = Path(rulings.log_path("transcription", self.FORM)).read_text()
        self.assertIn(T.subjects.LINE_SUBJECTS, old)
        self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, old))
        rows, rest = T.subjects.recorded(old)
        stale = dict(rows, **{"1": "0" * 64})   # as if line 1 changed since the base review
        reply = [l for l in self.computed if l["id"] in ("f8960.line8",)] + \
                [{"id": "f8960.line1", "printed": "1", "type": "Dollars", "expr": {"op": "copy", "from": "f1040.line2a"}}]
        new = self.scoped("auto", reply, recorded=(stale, rest))
        before, after = self.sections(old), self.sections(new)
        self.assertEqual(set(before), set(after))
        for key in before:
            if key == "1":
                self.assertIn("Status: **DISAGREE**", after[key])
                self.assertRegex(after[key], r"Ruling: open\nReviewed in: pass [0-9a-f]{12}\n")
            else:
                self.assertEqual(before[key], after[key], key)
        self.assertIn("Ruling: representation; base-review ruling", after["2"])
        self.assertEqual(new.partition("\n## Lines\n")[0].count("| line-scoped reviews | 1 "), 1)
        self.assertIn("| agree / disagree / missing | 23 / 2 / 0 |", new)
        self.assertEqual(len(rulings.pass_blocks(new)), 1)
        self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, new))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rulings.check(), 0)
        # A ruling on the pass's section is bound to the pass's own context.
        self.assertEqual(rule.apply(self.FORM, {"1": "model error; line 1 is line 2b"}), ["1"])
        new = Path(rulings.log_path("transcription", self.FORM)).read_text()
        contexts = {k[0]: v["context"] for k, v in rulings.load("transcription", self.FORM).items()}
        base_context = rulings.review_context("transcription", new)
        self.assertEqual(contexts["2"], base_context)
        self.assertEqual(contexts["1"], rulings.review_context("transcription", next(iter(rulings.pass_blocks(new).values()))))
        self.assertNotEqual(contexts["1"], base_context)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rulings.check(), 0)
        # The same request and disagreement again reuses that ruling; the replaced pass is not duplicated.
        again = self.scoped("auto", reply, recorded=(stale, rest))
        self.assertNotIn("Ruling: open", again)
        self.assertEqual(len(rulings.pass_blocks(again)), 1)
        # A wider pass (line 1 named explicitly brings line 8, its reader) replaces the narrower one.
        wider = self.scoped("f8960.line1", reply)
        blocks = rulings.pass_blocks(wider)
        self.assertEqual(len(blocks), 1)
        self.assertIn("| review scope | lines 1, 8 |", next(iter(blocks.values())))
        self.assertIn("Ruling: open", self.sections(wider)["1"])   # a new request: the earlier ruling is not reused
        # Every line of an earlier pass reviewed again by the whole review: no pass remains.
        self.base_log()
        self.assertEqual(rulings.pass_blocks(Path(rulings.log_path("transcription", self.FORM)).read_text()), {})

    @staticmethod
    def bound_meta(prompt, policy, model="claude-opus-5-5"):
        return {"prompt_sha256": transcription_audit.sha(prompt), "system_sha256": transcription_audit.sha(T.TRANSCRIBE_SYSTEM),
                "prompt_policy": policy, "model_requested": model}

    def test_audit_verifies_each_line_scoped_pass(self):
        reply = [dict(l) for l in self.computed]
        raw = synthetic_reply(reply)
        meta = self.bound_meta("BASE PROMPT", T.PROMPT_POLICY)
        results, extra = T.compare(self.FORM, self.doc["lines"], T.extract_yaml(raw)["lines"])
        T.write_log(self.doc, "claude-opus-5-5", "BASE PROMPT", [], results, extra, raw, meta)
        for suffix, value in ((".prompt.txt", "BASE PROMPT"), (".response.txt", raw), (".meta.json", json.dumps(meta))):
            Path(T.RAW, self.FORM + suffix).write_text(value)
        path = Path(rulings.log_path("transcription", self.FORM))
        old = path.read_text()
        rows, rest = T.subjects.recorded(old)
        line1 = [{"id": "f8960.line1", "printed": "1", "type": "Dollars", "expr": {"op": "copy", "from": "f1040.line2a"}}]
        new = self.scoped("auto", [l for l in self.computed if l["id"] == "f8960.line8"] + line1,
                          recorded=(dict(rows, **{"1": "0" * 64}), rest), receipts=True)
        (pid, block), = rulings.pass_blocks(new).items()
        with patch.object(T.subjects, "log_state", return_value=None):
            result = transcription_audit.audit(path)
        self.assertEqual(result["request_provenance"], "bound")
        (p,) = result["passes"]
        self.assertEqual((p["pass"], p["request_provenance"], p["type_errors"], p["changes"]), (pid, "bound", [], []))
        self.assertEqual(p["scope"], ["1"])
        self.assertEqual(p["input_context"]["required_sha256"], C.parse_log_text("transcription", new)["passes"][pid]["input_context_sha256"])
        # The pass is held to its own receipt.
        receipt = Path(T.ROOT, transcription_audit.fields_of(block)["receipt"] + ".response.txt")
        receipt.write_text(receipt.read_text() + "\n  - id: extra\n")
        with patch.object(T.subjects, "log_state", return_value=None), self.assertRaisesRegex(ValueError, "embedded in the pass"):
            transcription_audit.audit(path)
        # A stale line fails the merged log before any reply is compared.
        with patch.object(T.subjects, "log_state", return_value="the transcription log is stale for lines 1"), \
                self.assertRaisesRegex(ValueError, "stale"):
            transcription_audit.audit(path)

    @contextlib.contextmanager
    def reworded(self, line_id, question):
        """The year's documents with one other document's input question reworded."""
        index = T.subjects._all_lines(T.Y)
        fid, line = index[line_id]
        changed = {**line, "expr": {**line["expr"], "source": question}}
        with patch.dict(T.subjects._ALL, {T.Y: {**index, line_id: (fid, changed)}}):
            yield

    def test_a_reworded_foreign_question_stales_exactly_its_readers(self):
        before = T.subjects.current_foreign("sa", T.Y)
        with self.reworded("person.blind", "Were you blind? (reworded)"):
            after = T.subjects.current_foreign("sa", T.Y)
        self.assertEqual(sorted(k for k in before if before[k] != after[k]), ["4b", "sa.deduction", "sa.itemizes"])
        # A log of the reader records the rows; the rewording stales those lines, and --lines auto takes them.
        old = self.base_log()
        rows = T.subjects.recorded_foreign(old)
        self.assertEqual(set(rows), {k for k, _ in T.line_keys(self.doc)})
        self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, old))
        read = sorted({s for l in self.doc["lines"] for s in T.subjects._strings({k: v for k, v in l.items() if k != "id"})
                       if s in T.subjects._all_lines(T.Y) and not s.startswith(self.FORM + ".")
                       and (T.subjects._all_lines(T.Y)[s][1].get("expr") or {}).get("op") == "input"})
        target = read[0]
        with self.reworded(target, "A reworded question"):
            moved = T.subjects.foreign_stale(self.FORM, T.Y, old)
            self.assertTrue(moved)
            self.assertIn("foreign interfaces", T.subjects.log_state("transcription", self.FORM, T.Y, old))
            with contextlib.redirect_stdout(io.StringIO()):
                keys, *_ = T.plan_scope("transcription", self.FORM, old, ["auto"])
            self.assertEqual(sorted(keys), sorted(moved))
            # A line-scoped review of those lines rewrites their rows and keeps the others.
            by_id = dict(T.line_keys(self.doc))
            new = self.scoped("auto", [l for l in self.computed if l["id"] in T.members_of(self.doc, {by_id[k] for k in moved})])
            self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, new))
            after = T.subjects.recorded_foreign(new)
        self.assertEqual({k for k in rows if rows[k] != after[k]}, set(moved))
        # Back to the original wording, the rewritten rows are stale and the others are not.
        self.assertEqual(sorted(T.subjects.foreign_stale(self.FORM, T.Y, new)), sorted(moved))
        # A log written before the table existed is not checked (the check is prospective).
        legacy = re.sub(r"\n## Foreign interfaces\n.*?(?=\n## )", "", old, flags=re.S)
        self.assertIsNone(T.subjects.recorded_foreign(legacy))
        with self.reworded(target, "A reworded question"):
            self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, legacy))

    def test_a_pass_record_is_held_to_the_header_conditions(self):
        good = {"model": "deepseek-flash", "reported": "deepseek-flash", "policy": T.LINE_PROMPT_POLICY,
                "comparison_policy": T.COMPARISON_POLICY, "type_policy": T.TYPE_VALIDATION_POLICY, "model_types": "pass",
                "input_context_policy": T.INPUT_CONTEXT_POLICY, "complete_inputs": "pass", "input_context_sha256": "a" * 64}
        with patch.object(families, "selected_model", return_value="deepseek-flash"):
            self.assertEqual(C.pass_blockers("transcription", "deepseek", good), [])
            for change, blocker in [({"policy": "source-only-computation-v1+lines-v1"}, "prompt-independence"),
                                    ({"model_types": "fail"}, "type validation"), ({"complete_inputs": "fail"}, "input context"),
                                    ({"comparison_policy": "legacy"}, "unit-preserving"),
                                    ({"reported": "claude-opus-5-5"}, "named second family")]:
                with self.subTest(change=change):
                    self.assertTrue(any(blocker in b for b in C.pass_blockers("transcription", "deepseek", {**good, **change})))
            self.assertEqual(C.pass_blockers("render", "deepseek", {**good, "policy": "anything"}), [])

    def test_per_line_staleness_names_exactly_the_lines_not_yet_reviewed(self):
        old = self.base_log()
        self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, old))
        tampered = re.sub(r"^\| 16 \| [0-9a-f]{64} \|$", "| 16 | " + "0" * 64 + " |", old, flags=re.M)
        state = T.subjects.log_state("transcription", self.FORM, T.Y, tampered.replace(
            re.search(r"^\| subject sha256 \| ([0-9a-f]{64}) \|$", old, re.M).group(1), "1" * 64))
        self.assertIn("lines changed or not yet reviewed: 16;", state)
        self.assertIn("--lines auto", state)
        rest = re.sub(r"^\| \(rest of the document\) \| [0-9a-f]{64} \|$", "| (rest of the document) | " + "0" * 64 + " |", old, flags=re.M)
        self.assertIn("outside every compared line", T.subjects.log_state("transcription", self.FORM, T.Y, rest.replace(
            re.search(r"^\| subject sha256 \| ([0-9a-f]{64}) \|$", old, re.M).group(1), "1" * 64)))

    def test_a_scope_missing_a_changed_line_is_refused(self):
        old = self.base_log()
        rows, rest = T.subjects.recorded(old)
        with self.assertRaises(SystemExit) as raised, contextlib.redirect_stdout(io.StringIO()):
            with patch.object(T, "recorded_line_subjects", return_value=((dict(rows, **{"16": "0" * 64}), rest), "test")):
                T.plan_scope("transcription", self.FORM, old, ["f8960.line1"])
        self.assertIn("16", str(raised.exception))

    def test_legacy_log_with_every_line_current_records_its_table_without_a_call(self):
        old = self.base_log()
        cur = T.subjects.recorded(old)
        subject = re.search(r"^\| subject sha256 \| ([0-9a-f]{64}) \|$", old, re.M).group(1)
        # Reviewed whole before tables existed, of a version that differs from the current one only
        # outside every line subject (e.g. a reworded refusal no compared line reaches).
        legacy = (old.partition("\n" + T.subjects.LINE_SUBJECTS + "\n")[0] + "\n## Raw second transcription\n"
                  + old.partition("\n## Raw second transcription\n")[2]).replace(subject, "1" * 64)
        Path(rulings.log_path("transcription", self.FORM)).write_text(legacy)
        self.assertIn("earlier form", T.subjects.log_state("transcription", self.FORM, T.Y, legacy))
        new = self.scoped("auto", [], recorded=cur)
        self.assertEqual(T.subjects.recorded(new), cur)
        self.assertIsNone(T.subjects.log_state("transcription", self.FORM, T.Y, new))
        self.assertEqual(self.sections(new), self.sections(legacy))
        # A second run finds the table and leaves the log as it is.
        self.assertEqual(self.scoped("auto", []), new)

    def test_legacy_log_finds_the_reviewed_version(self):
        old = self.base_log()
        legacy = old.partition("\n" + T.subjects.LINE_SUBJECTS + "\n")[0] + "\n## Raw second transcription\n" + old.partition("\n## Raw second transcription\n")[2]
        (rec, where) = T.recorded_line_subjects("transcription", self.FORM, legacy)
        self.assertEqual(where, "working tree")
        self.assertEqual(rec, T.subjects.recorded(old))

    def test_render_partial_review_merges(self):
        judged = R.judged_lines(self.doc)
        verdicts = {e["key"]: {"status": "MATCH", "reason": "says what the text says"} for e in judged}
        verdicts["2"] = {"status": "MISMATCH", "reason": "base objection"}
        R.write_log(self.doc, "claude-opus-5-5", "BASE", [], judged, verdicts, "raw", {})
        self.assertEqual(rule.apply(self.FORM, {"2": "representation; base"}, "render"), ["2"])
        old = Path(rulings.log_path("render", self.FORM)).read_text()
        scope = R.render_scope(self.doc, ["f8960.line1"])
        keys = [e["key"] for e in R.judged_lines(self.doc, scope)]
        self.assertIn("1", keys)
        reply = "lines:\n" + "".join(f'  - key: "{k}"\n    status: {"UNCLEAR" if k == "1" else "MATCH"}\n    reason: "pass reason"\n' for k in keys)
        args = type("A", (), {"form": self.FORM, "model": "claude-opus-5-5", "lines": "f8960.line1", "dry_run": False,
                              "from_response": False, "reasoning_effort": None, "max_output_tokens": None})()
        with patch.object(R, "review_response", return_value=(reply, {"prompt_policy": R.LINE_PROMPT_POLICY})), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                R.scoped_main(args, self.doc)
            except SystemExit:
                pass
        new = Path(rulings.log_path("render", self.FORM)).read_text()
        before, after = self.sections(old), self.sections(new)
        self.assertEqual(set(before), set(after))
        for key in before:
            if key in keys:
                self.assertRegex(after[key], r"Reviewed in: pass [0-9a-f]{12}\n")
            else:
                self.assertEqual(before[key], after[key], key)
        self.assertIn("Status: **UNCLEAR**", after["1"])
        self.assertIsNone(T.subjects.log_state("render", self.FORM, T.Y, new))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(rulings.check(), 0)


class ScreenLineKeys(unittest.TestCase):
    """Two computed `(screen)` lines of one form are two compared lines: each has its own log key, a
    line-scoped pass over both stores one section per line, and the request still shows them bare."""
    FORM = "ira"
    SCREENS = ("ira.special", "ira.reservist_repaid")
    setUp = LineScopedReviews.setUp
    base_log = LineScopedReviews.base_log
    scoped = LineScopedReviews.scoped
    sections = LineScopedReviews.sections

    def stored(self):
        p = patch.object(rulings, "STORE_ELSEWHERE", True)
        p.start(); self.addCleanup(p.stop)

    def test_the_catalog_leaves_out_an_interface_computed_from_a_line_under_review(self):
        """An other-form line computed from a line the reply writes (div.has_capital_gain from
        sd.distributions_if_dividends) is not offered as an operand, unless the reviewed form itself reads it."""
        x = {"id": "x", "lines": [
            {"id": "x.l1", "printed": "1", "type": "Money", "label": "one", "expr": {"op": "input", "source": "a"}},
            {"id": "x.l2", "printed": "2", "type": "Money", "label": "two", "expr": {"op": "copy", "from": "x.l1"}},
            {"id": "x.l3", "printed": "3", "type": "Money", "label": "three", "expr": {"op": "copy", "from": "y.read"}}]}
        y = {"id": "y", "lines": [
            {"id": "y.in", "printed": "A", "type": "Money", "label": "in", "expr": {"op": "input", "source": "b"}},
            {"id": "y.circ", "printed": "(helper)", "type": "Bool", "label": "c", "expr": {"op": "test", "gt": ["y.mid", {"const": 0}]}},
            {"id": "y.mid", "printed": "(helper)", "type": "Money", "label": "m", "expr": {"op": "copy", "from": "x.l2"}},
            {"id": "y.read", "printed": "4", "type": "Money", "label": "r", "expr": {"op": "copy", "from": "x.l2"}},
            {"id": "y.free", "printed": "5", "type": "Money", "label": "f", "expr": {"op": "copy", "from": "x.l1"}}]}
        docs = {"x": x, "y": y}
        lines = {l["id"]: (d["id"], l) for d in docs.values() for l in d["lines"]}
        with patch.object(T, "form_files", return_value=[("x.yaml", ""), ("y.yaml", "")]), \
                patch.object(T, "load_form", side_effect=docs.__getitem__), patch.object(T, "load_all_lines", return_value=lines):
            whole = set(T.catalog_lines("x", {"y": "shared page"}))
            scoped = set(T.catalog_lines("x", {"y": "shared page"}, under_review={"x.l2"}))
            other = set(T.catalog_lines("x", {"y": "shared page"}, under_review={"x.l3"}))
        self.assertEqual(whole, {"y.in", "y.circ", "y.mid", "y.read", "y.free"})
        self.assertEqual(scoped, {"y.in", "y.read", "y.free"})  # y.read stays: x.l3 reads it
        self.assertEqual(other, whole)

    def test_a_reference_to_a_screening_input_compares_by_its_id(self):
        """Two screening inputs share the bare `(screen)` key, but a line that reads one does not agree with a
        reply that reads the other; a reply reading the same one agrees."""
        q = lambda i: {"id": i, "printed": "(screen)", "type": "Bool", "label": i, "expr": {"op": "input", "source": i + "?"}}
        line = lambda ref: {"id": "x.l1", "printed": "1", "type": "Bool", "label": "one",
                            "expr": {"op": "test", "eq": [ref, {"const": True}]}}
        project = [q("x.q1"), q("x.q2"), line("x.q1")]
        compared = lambda reply: {r["printed"]: r["status"] for r in T.compare("x", project, reply)[0]}
        with patch.object(T, "validate_model_types", return_value=[]), patch.object(T, "load_defs", return_value={}), \
                patch.object(T, "year_params", return_value={"values": {}}):
            self.assertEqual(compared([line("x.q1")]), {"1": "AGREE"})
            self.assertEqual(compared([line("x.q2")]), {"1": "DISAGREE"})
        inputs = {l["id"]: l for l in project[:2]}
        e = T.Expander("x", project, {}, inputs=inputs)
        self.assertEqual(e.ref("x.q2", 0), {"line": "(screen) (x.q2)"})

    def test_keys_are_qualified_only_among_computed_screen_lines(self):
        screen = lambda i, computed: {"id": i, "printed": "(screen)", "type": "Bool",
                                      "expr": {"op": "not", "arg": "x.q"} if computed else {"op": "input", "source": "Q?"}}
        two = T.marker_keys([screen("x.a", True), screen("x.b", True), screen("x.q", False)])
        self.assertEqual(two, {"x.a": "(screen) (x.a)", "x.b": "(screen) (x.b)", "x.q": "(screen)"})
        self.assertEqual(T.marker_keys([screen("x.a", True), screen("x.q", False), screen("x.r", False)]),
                         {"x.a": "(screen)", "x.q": "(screen)", "x.r": "(screen)"})
        # A reply that gives one of them bare, under the project's id, is keyed as the project keys it.
        self.assertEqual(T.second_keys(two, [screen("x.b", True)]), {"x.b": "(screen) (x.b)"})
        keys = [k for k, _ in T.line_keys(self.doc)]
        self.assertEqual(len(keys), len(set(keys)))
        with patch.object(T, "collection_notes", return_value=""), patch.object(T, "screen_notes", return_value=""):
            prompt = T.build_prompt(self.doc, "SOURCE", {}, {}, scope=set(self.SCREENS))
        for i in self.SCREENS:
            self.assertIn(f"  - printed '(screen)' (id {i};", prompt)

    def test_a_line_scoped_pass_over_two_screen_lines_stores_both(self):
        self.stored()
        self.base_log()
        scope, _ = T.scoped_lines(self.doc, list(self.SCREENS))
        self.assertTrue(set(self.SCREENS) <= scope)
        reply = [dict(l, printed="(screen)") if l["id"] in self.SCREENS else l for l in self.computed if l["id"] in scope]
        reply = [dict(l, expr={"op": "test", "eq": [{"const": True}, {"const": True}]}) if l["id"] == "ira.special" else l
                 for l in reply]
        text = self.scoped(",".join(self.SCREENS), reply)
        sections = self.sections(text)
        special, repaid = sections["(screen) (ira.special)"], sections["(screen) (ira.reservist_repaid)"]
        self.assertIn("Status: **DISAGREE**", special)
        self.assertIn("Status: **AGREE**", repaid)
        self.assertNotIn("(screen)", sections)
        index = self.store_index()
        self.assertEqual(len([l for l in index["lines"] if l["key"].startswith("(screen)")]), 2)
        self.assertEqual(rulings.read_log("transcription", self.FORM), text)
        import review_store
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(review_store.check(), 0)

    def test_a_pass_over_one_screen_line_matches_it_by_id(self):
        self.stored()
        self.base_log()
        scope, _ = T.scoped_lines(self.doc, ["ira.special"])
        self.assertNotIn("ira.reservist_repaid", scope)
        reply = [dict(l, printed="(screen)") if l["id"] in self.SCREENS else l for l in self.computed if l["id"] in scope]
        sections = self.sections(self.scoped("ira.special", reply))
        self.assertIn("Status: **AGREE**", sections["(screen) (ira.special)"])
        self.assertIn("(screen) (ira.reservist_repaid)", sections)  # kept from the whole review

    def store_index(self):
        import review_store
        return json.loads(Path(review_store.index_path("transcription", self.FORM)).read_text())

    def test_a_record_with_two_parts_of_one_name_is_refused(self):
        import review_store
        self.stored()
        with self.assertRaisesRegex(ValueError, "share a name"):
            review_store.write_record({"kind": "transcription", "form": "x", "family": "claude"},
                                      [("section (screen)", "a"), ("section (screen)", "b")])


class ScopedCatalog(unittest.TestCase):
    """A line-scoped request's catalog is narrowed by the scoped lines' citations; no model call."""

    def scoped(self, fid, names):
        mani = T.manifest()
        doc = T.load_form(fid)
        scope, reach = T.scoped_lines(doc, names)
        scoped_doc = {**doc, "lines": [l for l in doc["lines"] if l["id"] in reach]}
        excerpt, used = T.excerpt_for(scoped_doc, mani)
        return doc, scope, reach, excerpt, used, mani, scoped_doc

    def test_named_forms_are_narrowed_and_required_interfaces_stay(self):
        for fid, names in (("sales", ["sales.e", "sales.g"]), ("sli", ["1"])):
            doc, scope, reach, excerpt, used, mani, scoped_doc = self.scoped(fid, names)
            before = T.catalog_selection(doc, excerpt, used, mani, whole_text=False)
            after = T.catalog_selection(doc, excerpt, used, mani, whole_text=False, cited=scoped_doc)
            for d, why in before.items():
                if why != "named form":
                    self.assertEqual(after[d], why, d)        # the other source rules are unchanged
                elif d in after and after[d] != why:
                    listed = T.listed_lines(fid, d, after)
                    self.assertTrue(after[d].startswith(T.NAMED_FORM_INPUTS), d)
                    self.assertFalse(T.load_form(d).get("collection"), d)
                    self.assertTrue({l["id"] for l in T.load_form(d)["lines"] if l["expr"].get("op") == "input"} <= listed)
                elif d not in after:   # a collection, or a form with no input the excerpt names no line of
                    other = T.load_form(d)
                    self.assertTrue(other.get("collection") or not any(l["expr"].get("op") == "input" for l in other["lines"]), d)
            self.assertNotIn(fid, after)
            prompt = T.build_prompt(doc, excerpt, {}, T.catalog_lines(fid, after), None, T.collection_notes(fid, after), scope=scope)
            assessed = {**doc, "lines": [l for l in doc["lines"] if l["id"] in reach or l["expr"].get("op") == "input"]}
            self.assertEqual(input_context.assess(assessed, [], T.model_type_context(), prompt)["missing"], [], fid)
            if fid == "sales":
                self.assertNotIn("person", after)
                self.assertIn("f1040.status", T.catalog_lines(fid, after))   # whole (a shared page) or narrowed
                self.assertIn("sales.e", prompt)                  # the reviewed collection's fields are all listed
                whole = T.build_prompt(doc, excerpt, {}, T.catalog_lines(fid, before), None, T.collection_notes(fid, before), scope=scope)
                self.assertLess(len(prompt), 0.75 * len(whole))

    def test_a_whole_review_catalog_is_unchanged(self):
        doc = T.load_form("sales")
        mani = T.manifest()
        excerpt, used = T.excerpt_for(doc, mani)
        whole = T.catalog_selection(doc, excerpt, used, mani)
        self.assertFalse(any(why.startswith((T.NAMED_LINES, T.NAMED_FORM_INPUTS)) for why in whole.values()))
        self.assertIn("named form", whole.values())


class WordingBlindSubjects(unittest.TestCase):
    """A transcription log's line subjects leave out wording (label, help, note), and the no-call
    migration rewrites a table to them without turning a stale log current."""
    FORM = "f8960"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        Path(self.temp.name, "transcription").mkdir()
        self.yaml = Path(self.temp.name, self.FORM + ".yaml")
        self.orig = Path(T.FORMS, self.FORM + ".yaml").read_text()
        self.yaml.write_text(self.orig)
        real = T.subjects.path
        for target, value, new in ((rulings, "REVIEWS", self.temp.name), (T, "LOGS", str(Path(self.temp.name, "transcription"))),
                                   (T, "RAW", self.temp.name), (T, "SCRATCH", self.temp.name),
                                   (T.subjects, "path", lambda kind, fid, year: str(self.yaml) if kind == "transcription" and fid == self.FORM
                                    else real(kind, fid, year))):
            p = patch.object(target, value, new)
            p.start(); self.addCleanup(p.stop)
        self.doc = T.load_form(self.FORM)
        self.keys = T.line_keys(self.doc)

    def edited(self, change):
        """The YAML of the form with `change(document)` applied; written as the working tree."""
        raw = yaml.safe_load(self.orig)
        change(raw["form"])
        text = yaml.safe_dump(raw, sort_keys=False, allow_unicode=True)
        self.yaml.write_text(text)
        return text

    def line(self, doc, line_id):
        return next(l for l in doc["lines"] if l["id"] == line_id)

    def base_log(self):
        """A whole review written while the working tree is the original YAML (synthetic agreeing reply)."""
        self.yaml.write_text(self.orig)
        computed = [l for l in self.doc["lines"] if l["expr"].get("op") != "input"]
        raw = synthetic_reply(computed)
        results, extra = T.compare(self.FORM, self.doc["lines"], T.extract_yaml(raw)["lines"])
        T.write_log(self.doc, "claude-opus-5-5", "BASE PROMPT", [], results, extra, raw, {"prompt_policy": T.PROMPT_POLICY})
        return Path(rulings.log_path("transcription", self.FORM)).read_text()

    def citation_only_log(self):
        """The same review with the line subjects the table recorded before wording was left out."""
        with ML.citation_only_subjects():
            return self.base_log()

    def state(self, text):
        return T.subjects.log_state("transcription", self.FORM, T.Y, text)

    def wording(self, doc):
        doc["note"] = "Reworded document note."
        self.line(doc, "f8960.line8")["label"] = "Reworded label of line 8"
        self.line(doc, "f8960.prior_2i")["label"] = "Reworded label of an input"
        self.line(doc, "f8960.line17")["note"] = "A new note on line 17."

    def test_a_wording_edit_does_not_stale_a_log(self):
        log = self.base_log()
        self.assertIsNone(self.state(log))
        text = self.edited(self.wording)
        self.assertNotEqual(T.subjects.of_form(text), T.subjects.of_form(self.orig))   # the whole subject moved
        self.assertIsNone(self.state(log))

    def test_an_input_question_or_title_edit_stales(self):
        log = self.base_log()
        self.edited(lambda d: self.line(d, "f8960.prior_2i")["expr"].update(source="A reworded question?"))
        state = self.state(log)
        self.assertIn("lines changed or not yet reviewed:", state)
        stale = state.partition("lines changed or not yet reviewed: ")[2].partition(";")[0].split(", ")
        readers = sorted(k for k, i in self.keys if "f8960.prior_2i" in T.subjects.closure(self.doc, i))
        self.assertEqual(sorted(stale), readers)
        self.assertTrue(readers)
        self.edited(lambda d: d.update(title="Another title"))     # the request carries the title
        self.assertIn("outside every compared line", self.state(log))

    def test_migration_rewrites_a_citation_only_table_and_is_idempotent(self):
        old = self.citation_only_log()
        self.assertIsNone(self.state(old))
        self.assertIsNone(ML.state_before(self.FORM, old))
        self.edited(self.wording)
        self.assertIsNotNone(self.state(old))   # unmigrated, a wording edit stales it
        self.yaml.write_text(self.orig)
        versions = ML.Versions(self.FORM, T.Y, texts=[("working tree", self.orig)])
        new, how, before, after = ML.migrate_one(self.FORM, old, T.Y, versions, self.keys)
        self.assertIn("rows rewritten from the working tree", how)
        self.assertEqual((before, after), (None, None))
        self.assertEqual(T.subjects.recorded(new), T.subjects.current_line_subjects("transcription", self.FORM, T.Y))
        self.assertEqual(new.replace(T.subjects.LINE_SUBJECTS, "").count("\n"), old.replace(T.subjects.LINE_SUBJECTS, "").count("\n"))
        outside = lambda t: t.partition("\n" + T.subjects.LINE_SUBJECTS + "\n")[0] + t.partition("\n" + T.subjects.FOREIGN + "\n")[2]
        self.assertEqual(outside(new), outside(old))                   # nothing else in the log changes
        again, how, _, _ = ML.migrate_one(self.FORM, new, T.Y, versions, self.keys)
        self.assertEqual(again, new)
        self.assertEqual(how, "already wording-blind")
        # Migrated, the log stays current through a wording edit.
        self.edited(self.wording)
        self.assertIsNone(self.state(new))

    def test_a_genuinely_stale_log_stays_stale(self):
        old = self.citation_only_log()
        changed = self.edited(lambda d: (self.wording(d), self.line(d, "f8960.line1")["expr"].update({"from": "f1040.line2a"})))
        versions = lambda: ML.Versions(self.FORM, T.Y, texts=[("working tree", changed), ("revision 0123456789ab", self.orig)])
        self.assertIsNotNone(ML.state_before(self.FORM, old))
        new, how, before, after = ML.migrate_one(self.FORM, old, T.Y, versions(), self.keys)
        self.assertIn("revision 0123456789ab", how)
        self.assertEqual(after, "the transcription log is stale for lines changed or not yet reviewed: 1; "
                                f"rerun them: transcribe.py --form {self.FORM} --lines auto")
        self.assertEqual(ML.migrate_one(self.FORM, new, T.Y, versions(), self.keys)[0], new)
        # A log reviewed whole with no table: the table of its reviewed version is recorded, still stale for line 1.
        legacy = (old.partition("\n" + T.subjects.LINE_SUBJECTS + "\n")[0] + "\n## Raw second transcription\n"
                  + old.partition("\n## Raw second transcription\n")[2])
        self.assertIn("reviewed an earlier form", ML.state_before(self.FORM, legacy))
        new, how, _, after = ML.migrate_one(self.FORM, legacy, T.Y, versions(), self.keys)
        self.assertEqual(how, "table recorded from the revision 0123456789ab")
        self.assertIn("lines changed or not yet reviewed: 1;", after)
        self.assertIsNone(T.subjects.recorded_foreign(new))

    def test_a_stale_log_the_migration_would_make_current_is_left_as_it_is(self):
        old = self.base_log()
        legacy = (old.partition("\n" + T.subjects.LINE_SUBJECTS + "\n")[0] + "\n## Raw second transcription\n"
                  + old.partition("\n## Raw second transcription\n")[2])
        changed = self.edited(self.wording)
        versions = ML.Versions(self.FORM, T.Y, texts=[("working tree", changed), ("revision 0123456789ab", self.orig)])
        new, how, before, after = ML.migrate_one(self.FORM, legacy, T.Y, versions, self.keys)
        self.assertEqual(new, legacy)
        self.assertIn("would turn stale -> current, left as it is", how)
        self.assertIsNotNone(before)
        self.assertEqual(after, before)


import gates as G  # noqa: E402
import screen_review as SR  # noqa: E402
import check_screens as CS  # noqa: E402
import false_no_review as FN  # noqa: E402
import check_false_no as CFN  # noqa: E402
import migrate_screen_subjects as MS  # noqa: E402
import baseline_check  # noqa: E402


def _gate_lines(condition_prompt="Did you or your spouse receive any dividends?"):
    """A synthetic document `div` with one existence gate `div.any` over two gated inputs, and a computed condition
    `div.has_1a` gating a third; `lines` as screen_review.load_lines gives them."""
    cite = {"doc": "i1099div", "locator": "p. 1, Box 1a"}
    eq = lambda ref, v: {"op": "test", "eq": [ref, {"const": v}]}
    def gate(gid, cond, inp, guard=None):
        g = guard or (lambda v: eq(cond, v))
        return {"id": gid, "printed": gid[-2:], "label": gid, "type": "NonNegDollars", "cite": cite,
                "expr": {"op": "choose", "alternatives": [{"guard": g(True), "then": inp}, {"guard": g(False), "then": "div.zero"}]}}
    def inp(iid, gid, q):
        return {"id": iid, "printed": "1", "label": iid, "type": "NonNegDollars", "cite": cite, "gated_by": gid,
                "expr": {"op": "input", "source": q}}
    ls = [
        {"id": "div.any", "printed": "(gate)", "label": "Any dividends", "type": "Bool", "cite": cite, "expr": {"op": "input", "source": condition_prompt}},
        gate("div.box1a", "div.any", "div.box1a_amount"), inp("div.box1a_amount", "div.box1a", "Ordinary dividends (box 1a)"),
        gate("div.box2a", "div.any", "div.box2a_amount"), inp("div.box2a_amount", "div.box2a", "Capital gain distributions (box 2a)"),
        {"id": "div.has_1a", "printed": "(helper)", "label": "Box 1a above zero", "type": "Bool", "cite": cite,
         "expr": {"op": "test", "gt": ["div.box1a", {"const": 0}]}},
        gate("div.box1b", "div.has_1a", "div.box1b_amount"), inp("div.box1b_amount", "div.box1b", "Qualified dividends (box 1b)"),
        {"id": "div.zero", "printed": "zero", "label": "zero", "type": "NonNegDollars", "cite": cite, "expr": {"op": "param", "ref": "div.zero"}},
    ]
    return {l["id"]: ("div", l) for l in ls}


ENGLISH = lambda doc, lid: f"English of {lid}"


class GateUnits(unittest.TestCase):
    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(G, "_QUESTIONS", {}))

    def test_gate_lines_group_by_their_condition(self):
        units = G.units(_gate_lines())
        self.assertEqual(sorted(units), ["gate:div.any", "gate:div.has_1a"])
        self.assertEqual([g["id"] for _, g, _ in units["gate:div.any"]["gates"]], ["div.box1a", "div.box2a"])
        self.assertEqual([i["id"] for _, _, i in units["gate:div.any"]["gates"]], ["div.box1a_amount", "div.box2a_amount"])
        self.assertEqual(units["gate:div.has_1a"]["condition"], "div.has_1a")
        self.assertEqual(G.unit_form(units["gate:div.any"], _gate_lines()), "div")

    def test_the_subject_follows_wording_and_gated_lines_not_the_prompt(self):
        lines = _gate_lines()
        unit = G.units(lines)["gate:div.any"]
        base = G.subject(unit, lines, ENGLISH)
        self.assertEqual(base, G.subject(unit, _gate_lines(), ENGLISH))
        reworded = _gate_lines("Did you receive any dividends?")
        self.assertNotEqual(base, G.subject(G.units(reworded)["gate:div.any"], reworded, ENGLISH))
        relabelled = _gate_lines()
        relabelled["div.box2a_amount"][1]["expr"]["source"] = "Capital gain distributions"
        self.assertNotEqual(base, G.subject(G.units(relabelled)["gate:div.any"], relabelled, ENGLISH))
        self.assertNotEqual(base, G.subject(unit, lines, lambda d, l: "other English"))
        recited = _gate_lines()
        recited["div.box1a"][1]["cite"] = {"doc": "i1099div", "locator": "p. 2, Box 1a"}
        self.assertNotEqual(base, G.subject(G.units(recited)["gate:div.any"], recited, ENGLISH))
        # The interview's own wording, where the bank gives one, is what the filer reads.
        with patch.object(G, "_QUESTIONS", {"div.any": {"prompt": "Any dividends or fund distributions?", "help": "Not sure is yes."}}):
            self.assertNotEqual(base, G.subject(unit, lines, ENGLISH))

    def test_a_question_asked_on_the_false_branch_is_described_as_asked_when_the_condition_does_not_hold(self):
        lines = _gate_lines()
        held, _ = G.describe(G.units(lines)["gate:div.has_1a"], lines, ENGLISH)
        self.assertNotIn("Polarity", held)
        gate = lines["div.box1b"][1]["expr"]["alternatives"]
        gate[0]["guard"]["eq"][1], gate[1]["guard"]["eq"][1] = {"const": False}, {"const": True}
        unit = G.units(lines)["gate:div.has_1a"]
        condition, items = G.describe(unit, lines, ENGLISH)
        self.assertIn("asked when this condition is FALSE", condition)
        self.assertIn("When the condition does NOT hold: English of div.box1b", items[0])
        self.assertIn("When it holds: zero, and the question below is not asked.", items[0])
        self.assertNotIn("When the condition holds", items[0])
        # The other unit keeps the plain framing, and a unit with both kinds says each item states its branch.
        cond_any, items_any = G.describe(G.units(lines)["gate:div.any"], lines, ENGLISH)
        self.assertNotIn("Polarity", cond_any)
        self.assertIn("When the condition holds: English of div.box1a", items_any[0])
        lines["div.box1a"][1]["expr"]["alternatives"] = [
            {"guard": {"op": "test", "eq": ["div.any", {"const": False}]}, "then": "div.box1a_amount"},
            {"guard": {"op": "test", "eq": ["div.any", {"const": True}]}, "then": "div.zero"}]
        mixed, items_mixed = G.describe(G.units(lines)["gate:div.any"], lines, ENGLISH)
        self.assertIn("some gated questions below are asked when this condition is FALSE", mixed)
        self.assertIn("When the condition does NOT hold", items_mixed[0])
        self.assertIn("When the condition holds", items_mixed[1])

    def test_a_marker_whose_gate_line_is_not_a_choose_makes_no_unit(self):
        lines = _gate_lines()
        lines["div.box2a"][1]["expr"] = {"op": "sum", "of": ["div.box2a_amount"]}
        self.assertEqual([g["id"] for _, g, _ in G.units(lines)["gate:div.any"]["gates"]], ["div.box1a"])


class GateReviewRuns(unittest.TestCase):
    """The screen review of a gate and the false-no review, run offline: the model call is a stub, the archived pages
    a placeholder, and every file goes to a temporary directory."""
    REPLY_COVERS = "verdict: COVERS\nfindings: []\n"
    REPLY_FALSE_NO = ("verdict: FALSE_NO\nfindings:\n  - kind: FALSE_NO\n    pattern: '1'\n    who: a filer paid in 2025 on a 2021 sale\n"
                      "    why_no: in 2025\n    line: div.box1a\n    irs_text: x\n    severity: high\n    fix: any year\n")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(G, "_QUESTIONS", {}))
        for mod in (SR, FN):
            stack.enter_context(patch.object(mod, "RAW", self.temp.name))
            stack.enter_context(patch.object(mod, "excerpt_for", return_value=("ARCHIVED PAGES", [{"doc": "i1099div", "pages": [1]}])))
        stack.enter_context(patch.object(SR, "encoded_english", ENGLISH))
        stack.enter_context(patch.object(FN, "encoded_english", ENGLISH))
        stack.enter_context(patch.object(CS, "encoded_english", ENGLISH))
        stack.enter_context(patch.object(CFN, "encoded_english", ENGLISH))
        self.out = Path(self.temp.name) / "false_no"
        stack.enter_context(patch.object(FN, "OUT", str(self.out)))
        self.lines = _gate_lines()
        self.unit = G.units(self.lines)["gate:div.any"]

    def test_the_screen_review_covers_choose_guard_gates(self):
        units = SR.units(self.lines)
        self.assertEqual(units["gate:div.any"][0], "gate")
        prompt, used = SR.prompt_for("gate:div.any", self.unit, self.lines, {})
        for text in ("Did you or your spouse receive any dividends?", "div.box1a", "div.box2a_amount", "Capital gain distributions (box 2a)",
                     "English of div.box1a", "ARCHIVED PAGES", "NARROW", "SOURCE", "spouse"):
            self.assertIn(text, prompt)
        with patch.object(SR, "call_model", side_effect=AssertionError("a dry run makes no call")):
            dry = SR.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", True, False)
        self.assertEqual(dry["lines"], 2)
        with patch.object(SR, "call_model", return_value=(self.REPLY_COVERS, {"model_reported": ["claude-opus-5-5"], "cost_usd": 0.2})) as call:
            r = SR.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", False, False)
        self.assertEqual(call.call_args.kwargs["kind"], "screen")
        self.assertEqual(call.call_args.kwargs["subject"], "gate:div.any")
        self.assertEqual((r["kind"], r["verdict"], r["condition"]), ("gate", "COVERS", "div.any"))
        self.assertEqual(r["subject_sha"], G.subject(self.unit, self.lines, ENGLISH))
        self.assertTrue((Path(self.temp.name) / "gate_div.any.prompt.txt").exists())

    def test_screen_currency_of_gates(self):
        sha = G.subject(self.unit, self.lines, ENGLISH)
        kinds = lambda reviewed: {f["line"]: f["kind"] for f in CS.gate_findings(self.lines, reviewed)[0]}
        self.assertEqual(kinds({})["gate:div.any"], "due")
        covers = lambda subject: {"subject_sha": subject, "samples": [{"verdict": "COVERS", "prompt_sha": "p1"}]}
        other = G.subject(G.units(self.lines)["gate:div.has_1a"], self.lines, ENGLISH)
        current = {"gate:div.any": covers(sha), "gate:div.has_1a": covers(other)}
        with patch.object(CS.samples, "SAMPLES_PER_MILESTONE", 1):
            self.assertEqual(kinds(current), {})
            changed = _gate_lines("Did you receive dividends?")
            self.assertEqual({f["line"]: f["kind"] for f in CS.gate_findings(changed, current)[0]}, {"gate:div.any": "due"})
            narrow = dict(current, **{"gate:div.any": {"subject_sha": sha, "samples": [
                {"verdict": "NARROW", "findings": [{"kind": "NARROW"}]}]}})
            self.assertEqual(kinds(narrow), {"gate:div.any#1": "unruled"})
            found, shas = CS.gate_findings(self.lines, narrow)
            self.assertEqual(CS.accepted({"unruled:gate:div.any#1": {"subject_sha": "old"}}, shas), {},
                             "a ruling of another subject is not accepted")
            self.assertEqual(kinds(dict(current, **{"gate:gone": {}})), {"gate:gone": "orphan"})
        with patch.object(CS.samples, "SAMPLES_PER_MILESTONE", 2):
            self.assertEqual(kinds(current), {"gate:div.any": "short", "gate:div.has_1a": "short"})

    def test_the_false_no_review_logs_per_form_with_its_kind_in_the_cost_ledger(self):
        prompt, _ = FN.prompt_for(self.unit, self.lines, {})
        for text in ("Did you or your spouse receive any dividends?", "adversarial", "A narrow time frame", "A missing spouse",
                     "A document for a fact", "L-1", "L-43" if "L-43" in FN.PATTERNS else "L-40", "severity", "ARCHIVED PAGES"):
            self.assertIn(text, prompt)
        with patch.object(FN, "call_model", side_effect=AssertionError("a dry run makes no call")):
            self.assertEqual(FN.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", True, False)["lines"], 2)
        with patch.object(FN, "call_model", return_value=(self.REPLY_FALSE_NO, {"model_reported": ["claude-opus-5-5"], "cost_usd": 0.25})) as call:
            r = FN.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", False, False)
        self.assertEqual((call.call_args.kwargs["kind"], call.call_args.kwargs["subject"]), ("false_no", "gate:div.any"))
        self.assertEqual(T.TOOL_KINDS["false_no_review.py"], "false_no")
        self.assertEqual((r["verdict"], r["form"], r["findings"][0]["severity"]), ("FALSE_NO", "div", "high"))
        subjects = {"gate:div.any": "s1", "gate:div.has_1a": "s2"}
        FN.write_results([({"k": 1}, r)], subjects)
        log = json.loads((self.out / "div.json").read_text())
        self.assertEqual(list(log["reviews"]), ["gate:div.any"])
        self.assertEqual([x["verdict"] for x in log["reviews"]["gate:div.any"]["samples"]], ["FALSE_NO"])
        # A second sample of the same subject appends; another gate merges into the same form's log.
        FN.write_results([({"k": 2}, r)], subjects)
        self.assertEqual(len(json.loads((self.out / "div.json").read_text())["reviews"]["gate:div.any"]["samples"]), 2)
        r2 = dict(r, gate="gate:div.has_1a", verdict="SOUND", findings=[])
        FN.write_results([({"k": 1}, r2)], subjects)
        self.assertEqual(sorted(json.loads((self.out / "div.json").read_text())["reviews"]), ["gate:div.any", "gate:div.has_1a"])
        # --from-response parses the saved reply without a call.
        with patch.object(FN, "call_model", side_effect=AssertionError("offline")):
            again = FN.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", False, True)
        self.assertEqual(again["verdict"], "FALSE_NO")

    def test_false_no_currency_and_rulings(self):
        with patch.object(FN, "call_model", return_value=(self.REPLY_FALSE_NO, {"model_reported": ["claude-opus-5-5"]})):
            r = FN.run_one("gate:div.any", self.unit, self.lines, {}, "claude-opus-5-5", False, False)
        with patch.object(FN, "call_model", return_value=("verdict: SOUND\nfindings: []\n", {"model_reported": ["claude-opus-5-5"]})):
            r2 = FN.run_one("gate:div.has_1a", G.units(self.lines)["gate:div.has_1a"], self.lines, {}, "claude-opus-5-5", False, False)
        record = lambda flat: dict(FN.as_sample(flat)[0], samples=[FN.as_sample(flat)[1]])
        reviewed = {"gate:div.any": ("div", record(r)), "gate:div.has_1a": ("div", record(r2))}
        kinds = lambda lines, reviewed: {f["line"]: f["kind"] for f in CFN.findings(lines, reviewed)[0]}
        with patch.object(CFN.samples, "SAMPLES_PER_MILESTONE", 1):
            self.assertEqual(kinds(self.lines, {}), {"gate:div.any": "due", "gate:div.has_1a": "due"})
            self.assertEqual(kinds(self.lines, reviewed), {"gate:div.any#1": "unruled"})
            self.assertEqual(kinds(_gate_lines("Did you get dividends?"), reviewed), {"gate:div.any": "due"})
            self.assertEqual(kinds(self.lines, dict(reviewed, **{"gate:gone": ("div", {})})),
                             {"gate:div.any#1": "unruled", "gate:gone": "orphan"})
            found, shas = CFN.findings(self.lines, reviewed)
            # A ruling is accepted only with the record's subject_sha; an equal second sample carries it.
            good = {"unruled:gate:div.any#1": {"subject_sha": shas["gate:div.any"], "reason": "L-1 designed out"}}
            self.assertEqual(CFN.samples.accepted({"unruled:gate:div.any#1": {"subject_sha": "older"}}, shas), {})
            self.assertEqual(CFN.samples.accepted(good, shas), good)
            twice = dict(reviewed, **{"gate:div.any": ("div", dict(record(r), samples=[FN.as_sample(r)[1]] * 2))})
            found2, _ = CFN.findings(self.lines, twice)
            self.assertEqual(set(CFN.samples.carried(found2, good)), {"unruled:gate:div.any#2"})
        rulings_path, report = Path(self.temp.name) / "rulings.json", Path(self.temp.name) / "report.md"
        rulings_path.write_text(json.dumps({"rulings": good}))
        found = [f for f in found if f["kind"] not in ("due", "short")]
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(CFN.baseline_check.run("false_no", [], found, rulings_path, report, "t", "l"), 0)
            self.assertEqual(CFN.baseline_check.run("false_no", [], found, Path(self.temp.name) / "none.json", report, "t", "l"), 1)


def _screen_lines(gated):
    """Document `div` with a refusal screen `div.pr` (a Bool input) and the line `div.line` that refuses on it; with
    `gated`, the screen's input is gated on `div.any` by the gate line `div.pr_if_any`, which the refusal names."""
    cite = {"doc": "i1099div", "locator": "p. 1"}
    eq = lambda ref, v: {"op": "test", "eq": [ref, {"const": v}]}
    refusal = {"when": "div.pr_if_any" if gated else "div.pr", "form": "Form X", "remedy": "file it", "cite": cite}
    ls = [
        {"id": "div.any", "printed": "(gate)", "label": "Any", "type": "Bool", "cite": cite, "expr": {"op": "input", "source": "Any dividends?"}},
        {"id": "div.pr", "printed": "(screen)", "label": "Screen", "type": "Bool", "cite": cite, "expr": {"op": "input", "source": "Outside scope?"}},
        {"id": "div.line", "printed": "1", "label": "Line", "type": "NonNegDollars", "cite": cite, "refuses": [refusal],
         "expr": {"op": "const", "value": 0}},
        {"id": "div.false", "printed": "f", "label": "false", "type": "Bool", "cite": cite, "expr": {"op": "param", "ref": "div.false"}},
    ]
    if gated:
        ls[1]["gated_by"] = "div.pr_if_any"
        ls.append({"id": "div.pr_if_any", "printed": "g", "label": "gate", "type": "Bool", "cite": cite,
                   "expr": {"op": "choose", "alternatives": [{"guard": eq("div.any", True), "then": "div.pr"},
                                                             {"guard": eq("div.any", False), "then": "div.false"}]}})
    return {l["id"]: ("div", l) for l in ls}


class GatedScreens(unittest.TestCase):
    """A refusal screen whose input is gated stays a screen: its refusals name the gate line, not the input."""

    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(G, "_QUESTIONS", {}))
        stack.enter_context(patch.object(G, "_TICKS", {}))
        stack.enter_context(patch.object(SR, "encoded_english", ENGLISH))
        stack.enter_context(patch.object(SR, "excerpt_for", return_value=("ARCHIVED PAGES", [])))

    def test_a_gated_screen_is_still_a_screen(self):
        for gated in (False, True):
            found = SR.screens(_screen_lines(gated))
            self.assertEqual(list(found), ["div.pr"])
            self.assertEqual([l["id"] for _, l, _ in found["div.pr"]], ["div.line"])

    def test_a_refusal_on_a_gate_of_a_non_bool_input_is_not_a_screen(self):
        lines = _screen_lines(True)
        lines["div.pr"][1]["type"] = "NonNegDollars"
        self.assertEqual(SR.screens(lines), {})

    def test_the_prompt_shows_the_gate_and_the_subject_ignores_it(self):
        plain, gated = _screen_lines(False), _screen_lines(True)
        p_plain, _ = SR.prompt_for("div.pr", SR.screens(plain)["div.pr"], plain, {})
        p_gated, _ = SR.prompt_for("div.pr", SR.screens(gated)["div.pr"], gated, {})
        self.assertNotIn("Gate condition", p_plain)
        self.assertIn("Gate condition: The filer is asked (input `div.any`", p_gated)
        self.assertIn("Any dividends?", p_gated)
        self.assertIn("Outside scope?", p_gated)
        self.assertEqual(SR.screen_subject("div.pr", SR.screens(plain)["div.pr"], plain, {}),
                         SR.screen_subject("div.pr", SR.screens(gated)["div.pr"], gated, {}))
        self.assertEqual(SR.screen_subject("div.pr", SR.screens(plain)["div.pr"], plain, {}),
                         __import__("hashlib").sha256(p_plain.encode()).hexdigest())

    def test_the_prompt_shows_the_help_and_the_subject_ignores_it(self):
        plain = _screen_lines(False)
        gated = SR.screens(plain)["div.pr"]
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Outside scope?", "help": ""}}):
            before = SR.screen_subject("div.pr", gated, plain, {})
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Outside scope?", "help": "Count foreign accounts too."}}):
            prompt, _ = SR.prompt_for("div.pr", gated, plain, {})
            self.assertIn("Help shown with it: Count foreign accounts too.", prompt)
            self.assertEqual(SR.screen_subject("div.pr", gated, plain, {}), before)

    def test_a_review_recorded_before_the_gate_stays_current_and_a_reworded_screen_does_not(self):
        plain, gated = _screen_lines(False), _screen_lines(True)
        old = SR.screen_subject("div.pr", SR.screens(plain)["div.pr"], plain, {})
        covers = {"subject_sha": old, "grandfathered": True, "samples": [{"verdict": "COVERS"}]}
        for lines, record in ((gated, covers), (plain, covers)):
            with patch.object(CS, "load_lines", return_value=lines), patch.object(CS, "manifest", return_value={}), \
                    patch.object(CS, "screens", SR.screens), patch.object(CS, "RECORD", Path(tempfile.mkdtemp()) / "r.json"), \
                    patch.object(CS, "RULINGS", Path("/nonexistent")), patch.object(CS.pending, "listed", return_value=set()):
                CS.RECORD.write_text(json.dumps([{"screen": "div.pr", **record}]))
                self.assertEqual([f for f in CS.findings()[0] if f["line"] == "div.pr"], [])
        reworded = _screen_lines(True)
        reworded["div.pr"][1]["expr"]["source"] = "Outside scope or abroad?"
        with patch.object(CS, "load_lines", return_value=reworded), patch.object(CS, "manifest", return_value={}), \
                patch.object(CS, "RECORD", Path(tempfile.mkdtemp()) / "r.json"), patch.object(CS, "RULINGS", Path("/nonexistent")), \
                patch.object(CS.pending, "listed", return_value=set()):
            CS.RECORD.write_text(json.dumps([{"screen": "div.pr", **covers}]))
            self.assertEqual([f["kind"] for f in CS.findings()[0] if f["line"] == "div.pr"], ["due"])


class ScreenWording(unittest.TestCase):
    """A screen's prompt and subject hold the question as the interview shows it (screen_review.question_text)."""

    def setUp(self):
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(patch.object(G, "_QUESTIONS", {}))
        stack.enter_context(patch.object(G, "_TICKS", {}))
        stack.enter_context(patch.object(SR, "encoded_english", ENGLISH))
        stack.enter_context(patch.object(SR, "excerpt_for", return_value=("ARCHIVED PAGES", [])))
        self.lines = _screen_lines(False)
        self.gated = SR.screens(self.lines)["div.pr"]

    def subject(self):
        return SR.screen_subject("div.pr", self.gated, self.lines, {})

    def prompt(self):
        return SR.prompt_for("div.pr", self.gated, self.lines, {})[0]

    def test_the_prompt_shows_the_interview_prompt_and_a_rewording_makes_the_screen_due(self):
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Did you have income from abroad?", "help": ""}}):
            self.assertIn("Input `div.pr`: Did you have income from abroad?", self.prompt())
            self.assertNotIn("Outside scope?", self.prompt())
            first = self.subject()
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Did you have income from outside the US?", "help": ""}}):
            self.assertNotEqual(self.subject(), first)

    def test_a_tick_box_screen_shows_its_heading_and_label_and_both_are_in_the_subject(self):
        asked = {"div.pr": {"prompt": "Did you have income from abroad?", "help": ""}}
        box = {"heading": "Do any of these apply to you?", "tick": "Income from abroad"}
        with patch.object(G, "_QUESTIONS", asked), patch.object(G, "_TICKS", {"div.pr": box}):
            prompt, first = self.prompt(), self.subject()
            self.assertIn("Screen heading: Do any of these apply to you?", prompt)
            self.assertIn("Label beside the box: Income from abroad", prompt)
            self.assertIn("Did you have income from abroad?", prompt)
        for changed in ({**box, "tick": "Foreign income"}, {**box, "heading": "Does any of these apply?"}):
            with patch.object(G, "_QUESTIONS", asked), patch.object(G, "_TICKS", {"div.pr": changed}):
                self.assertNotEqual(self.subject(), first)

    def test_an_input_no_profile_asks_shows_the_form_text_and_says_so(self):
        self.assertIn("Input `div.pr`: Outside scope?\n(No interview profile asks this input", self.prompt())

    def test_the_migration_moves_a_record_current_on_the_form_text_with_its_rulings(self):
        old = MS.source_subject("div.pr", self.gated, self.lines, {})
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Did you have income from abroad?", "help": ""}}):
            new = self.subject()
            self.assertNotEqual(new, old)
            rows = [{"screen": "div.pr", "subject_sha": old, "samples": [{"verdict": "WIDE"}]},
                    {"screen": "div.other", "subject_sha": "x", "samples": []}]
            rulings = {"rulings": {"unruled:div.pr#1": {"subject_sha": old}, "unruled:gate:div.any#1": {"subject_sha": old}},
                       "baseline": {"unruled:div.pr#1": baseline_check.subject_hash({"subject": old}, {})}}
            moves, left = MS.plan(self.lines, {}, {r["screen"]: r for r in rows})
            self.assertEqual(moves, {"div.pr": (old, new)})
            self.assertEqual(MS.apply(moves, rows, rulings, "2026-01-01"), {"records": 1, "rulings": 1, "baseline": 1})
            self.assertEqual(rows[0]["subject_sha"], new)
            self.assertEqual(rows[0]["subject_migrated"], {"from": old, "date": "2026-01-01"})
            self.assertEqual(rulings["rulings"]["unruled:div.pr#1"]["subject_sha"], new)
            self.assertEqual(rulings["rulings"]["unruled:gate:div.any#1"]["subject_sha"], old)
            self.assertEqual(rulings["baseline"]["unruled:div.pr#1"], baseline_check.subject_hash({"subject": new}, {}))
            self.assertEqual(MS.plan(self.lines, {}, {r["screen"]: r for r in rows})[0], {})

    def test_the_migration_leaves_a_record_on_another_subject_due(self):
        with patch.object(G, "_QUESTIONS", {"div.pr": {"prompt": "Did you have income from abroad?", "help": ""}}):
            moves, left = MS.plan(self.lines, {}, {"div.pr": {"screen": "div.pr", "subject_sha": "f" * 64, "samples": []}})
        self.assertEqual(moves, {})
        self.assertIn("due", left["div.pr"])


class StructuredTextOneLineTests(unittest.TestCase):
    """Where a question or label shares a line with what follows it, structured text keeps its items and nesting."""
    STRUCTURED = "Does any of these apply?\n\nIncluding:\n- a\n  - c\n  - d\n- b\n\nIf none, answer no."

    def test_inline_keeps_item_boundaries_and_nesting(self):
        import structured_text as S
        self.assertEqual(S.inline(self.STRUCTURED),
                         "Does any of these apply? \u2014 Including: (1) a [nested: c; d]; (2) b \u2014 If none, answer no.")

    def test_inline_leaves_plain_text_unchanged(self):
        import structured_text as S
        self.assertEqual(S.inline("Plain  question, one line."), "Plain  question, one line.")

    def test_reference_note_and_classm_names_use_it(self):
        line = {"id": "x.q", "printed": "(gate)", "type": "Bool", "expr": {"op": "input", "source": self.STRUCTURED}}
        self.assertIn("input Does any of these apply? \u2014 Including: (1) a [nested: c; d]; (2) b", T.reference_note({"id": "x"}, line))
        given = {"doc": "other", "printed": "(helper)", "label": self.STRUCTURED}
        with patch.object(M, "title_of", return_value="Other"):
            self.assertIn("Including: (1) a [nested: c; d]; (2) b", M.given_name(given, "x"))


class ReviewStore(unittest.TestCase):
    """A log is stored as one record per pass and a per-form index; its view is the log byte for byte."""
    S1, S2, S3, REST = "1" * 64, "2" * 64, "3" * 64, "4" * 64

    def log(self, ruling="Ruling: open", s2=None, pass_b=False):
        import subjects as S
        head = ("# Transcription agreement — x\n\nintro\n\n| field | value |\n| --- | --- |\n| date | 2026-11-01 |\n"
                + ("| line-scoped reviews | 1 (latest 2026-11-02); see Line-scoped reviews |\n" if pass_b else "")
                + "| prompt sha256 | " + "a" * 64 + " |\n| prompt policy | p-v1 |\n| subject sha256 | " + "5" * 64 + " |\n"
                + "| printed lines compared | 2 |\n| agree / disagree / missing | 1 / 1 / 0 |\n")
        sec1 = "1 — one\nStatus: **AGREE**\n\n"
        sec2 = (f"2 — two\nStatus: **DISAGREE**\n\nProject:\n\n```json\n{{\"const\": 1}}\n```\n\nSecond:\n\n```json\n{{\"const\": 2}}\n```\n\n{ruling}\n"
                + ("Reviewed in: pass bbbbbbbbbbbb\n" if pass_b else "") + "\n")
        tail = S.table({"1": self.S1, "2": s2 or self.S2}, self.REST)
        if pass_b:
            block = ("#### Pass bbbbbbbbbbbb\n\n| field | value |\n| --- | --- |\n| date | 2026-11-02 |\n| review scope | lines 2 |\n"
                     "| prompt sha256 | " + "b" * 64 + " |\n| subject sha256 | " + "6" * 64 + " |\n\n##### Raw second transcription\n\n```yaml\nlines: [b]\n```")
            tail += [T.PASS_HEADING, "", T.PASS_INTRO, "", block, ""]
        return (head + "\n## Lines\n" + "\n### " + sec1 + "\n### " + sec2 + "\n" + "\n".join(tail).rstrip("\n") + "\n"
                + "\n## Raw second transcription\n\n```yaml\nlines: [a]\n```\n")

    def setUp(self):
        import review_store
        self.store = review_store
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        stack = contextlib.ExitStack()
        stack.enter_context(patch.object(rulings, "REVIEWS", self.temp.name))
        stack.enter_context(patch.object(rulings, "STORE_ELSEWHERE", True))
        self.addCleanup(stack.close)

    def records(self):
        d = Path(self.temp.name, "store", "transcription")
        return {p.name: p.read_text() for p in d.glob("*.md")} if d.exists() else {}

    def test_view_is_the_log_and_a_ruling_changes_only_the_index(self):
        text = self.log()
        rulings.write_log("transcription", "x", text)
        self.assertEqual(rulings.read_log("transcription", "x"), text)
        index = json.loads(Path(self.store.index_path("transcription", "x")).read_text())
        self.assertNotIn("extras", index)  # the frame is generated, not stored
        self.assertEqual([(l["key"], l["status"], l.get("ruling")) for l in index["lines"]],
                         [("1", "AGREE", None), ("2", "DISAGREE", "Ruling: open")])
        self.assertEqual(index["__rest__"], self.REST)
        self.assertEqual(index["lines"][0]["subject_key"], self.store.subject_key(self.S1, None))
        before = self.records()
        self.assertEqual(len(before), 1)
        self.assertIn("Ruling: open", next(iter(before.values())))
        ruled = self.log("Ruling: scope; same amount")
        rulings.write_log("transcription", "x", ruled)
        self.assertEqual(rulings.read_log("transcription", "x"), ruled)
        self.assertEqual(self.records(), before)  # the record is never rewritten
        self.assertEqual(self.store.check(), 0)

    def test_a_line_scoped_pass_adds_one_record_and_keeps_the_rest(self):
        rulings.write_log("transcription", "x", self.log())
        first = self.records()
        merged = self.log("Ruling: open", s2=self.S3, pass_b=True)
        rulings.write_log("transcription", "x", merged)
        self.assertEqual(rulings.read_log("transcription", "x"), merged)
        after = self.records()
        self.assertEqual(len(after), 2)
        self.assertTrue(set(first) <= set(after))  # the whole-form record is kept, unchanged
        passes = self.store.line_passes("transcription", "x")
        self.assertEqual({k: v["pass"] for k, v in passes.items()}, {"1": None, "2": "bbbbbbbbbbbb"})
        index = json.loads(Path(self.store.index_path("transcription", "x")).read_text())
        self.assertEqual(index["head_rows"]["line-scoped reviews"], "1 (latest 2026-11-02); see Line-scoped reviews")
        self.assertEqual(self.store.check(), 0)

    def test_a_new_whole_review_replaces_the_base_record(self):
        rulings.write_log("transcription", "x", self.log())
        first = set(self.records())
        again = self.log().replace("| date | 2026-11-01 |", "| date | 2026-11-05 |").replace("a" * 64, "c" * 64)
        rulings.write_log("transcription", "x", again)
        self.assertEqual(rulings.read_log("transcription", "x"), again)
        after = set(self.records())
        self.assertEqual(len(after), 1)
        self.assertFalse(first & after)  # the earlier review's record is no longer named, so it is removed

    def test_a_record_stored_with_other_content_is_refused(self):
        rulings.write_log("transcription", "x", self.log())
        path = next(Path(self.temp.name, "store", "transcription").glob("*.md"))
        ident, parts = self.store.parse_record(path.read_text())
        with self.assertRaisesRegex(ValueError, "never rewritten"):
            self.store.write_record(ident, [(n, t + "x") for n, t in parts.items()])

    def test_a_line_subject_without_a_verdict_fails_the_store_check(self):
        stack = contextlib.ExitStack()
        stack.enter_context(patch.object(self.store, "SUBJECT_VERDICT_EXCEPTIONS", {}))
        self.addCleanup(stack.close)
        rulings.write_log("transcription", "x", self.log())
        path = Path(self.store.index_path("transcription", "x"))
        good = json.loads(path.read_text())
        self.assertEqual(self.store.subject_verdict_gap(good), ([], []))
        self.assertEqual(self.store.check(), 0)
        extra = copy.deepcopy(good)
        extra["subjects"]["x.zero"] = "9" * 64  # a subject recorded for a line no pass judged
        path.write_text(json.dumps(extra))
        self.assertEqual(self.store.subject_verdict_gap(extra), (["x.zero"], []))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(self.store.check(), 1)
        self.assertIn("line subject without a verdict section: x.zero", err.getvalue())
        held = {"transcription/x": "test"}
        with patch.object(self.store, "SUBJECT_VERDICT_EXCEPTIONS", held):
            path.write_text(json.dumps(extra))
            self.assertEqual(self.store.check(), 0)  # listed: held
            path.write_text(json.dumps(good))
            with contextlib.redirect_stderr(err):
                self.assertEqual(self.store.check(), 1)  # no gap left: the entry must go
        self.assertIn("has no gap", err.getvalue())
        bare = copy.deepcopy(good)
        del bare["subjects"]["2"]  # a verdict section with no subject
        path.write_text(json.dumps(bare))
        self.assertEqual(self.store.subject_verdict_gap(bare), ([], ["2"]))
        with contextlib.redirect_stderr(err):
            self.assertEqual(self.store.check(), 1)
        self.assertIn("verdict section without a line subject: 2", err.getvalue())
        nosubj = {k: v for k, v in good.items() if k != "subjects"}
        self.assertEqual(self.store.subject_verdict_gap(nosubj), ([], []))  # whole-form index without subjects

    def test_index_state_follows_lines_rest_and_foreign_interfaces(self):
        import subjects as S
        index = {"subjects": {"1": "a", "2": "b"}, "__rest__": "r", "foreign": {"1": "f"}}
        with patch.object(S, "current", return_value="w"), \
                patch.object(S, "current_line_subjects", return_value=({"1": "a", "2": "b"}, "r")), \
                patch.object(S, "current_foreign", return_value={"1": "f", "2": "g"}), patch.object(S.os.path, "exists", return_value=True):
            self.assertIsNone(S.index_state("transcription", "x", "2025", index, "v", True))
            self.assertIn("outside every compared line", S.index_state("transcription", "x", "2025", {**index, "__rest__": "q"}, "v", True))
            self.assertIn("lines changed or not yet reviewed: 2", S.index_state("transcription", "x", "2025", {**index, "subjects": {"1": "a", "2": "c"}}, "v", True))
            self.assertIn("foreign interfaces", S.index_state("transcription", "x", "2025", {**index, "foreign": {"1": "e"}}, "v", True))
            self.assertIsNone(S.index_state("transcription", "x", "2025", {**index, "__rest__": "q"}, "w", False))  # reviewed whole, unchanged

    # A subtree both sides repeat, above SHARED_MIN_CHARS, holding a smaller repeated subtree of its own.
    BIG = {"guard": {"test": "all", "args": [{"line": "1"}, {"input": "x.coverage_changed_during_the_year"}]},
           "then": {"param": "x.limit_for_family_coverage"}}

    def side(self, n):
        return json.dumps({"op": "max", "args": [self.BIG, {"const": n}, self.BIG]}, sort_keys=True, ensure_ascii=False)

    def shared_log(self, ruling="Ruling: open"):
        return self.log(ruling).replace('{"const": 1}\n', self.side(1) + "\n").replace('{"const": 2}\n', self.side(2) + "\n")

    def test_a_large_record_stores_repeated_subtrees_once_and_reads_back_as_written(self):
        text = self.shared_log()
        with patch.object(self.store, "SHARED_MIN_BYTES", 0):
            rulings.write_log("transcription", "x", text)
        self.assertEqual(rulings.read_log("transcription", "x"), text)
        (stored,) = self.records().values()
        self.assertIn("<!-- part shared -->", stored)
        self.assertNotIn(json.dumps(self.BIG, sort_keys=True, ensure_ascii=False), stored)
        self.assertEqual(len(re.findall(r'\{"\$shared": "[0-9a-f]{16}"\}', stored)), 5)  # 4 uses of BIG, 1 of its guard
        # the ruling key is the sha256 of the text as written, read back expanded
        (key, ruling), = rulings.log_sections("transcription", rulings.read_log("transcription", "x"))
        self.assertEqual(rulings.stored_key("transcription", key),
                         rulings.stored_key("transcription", ("2", self.side(1), self.side(2))))
        ruled = self.shared_log("Ruling: scope; same amount")
        with patch.object(self.store, "SHARED_MIN_BYTES", 0):
            rulings.write_log("transcription", "x", ruled)
        self.assertEqual(rulings.read_log("transcription", "x"), ruled)
        self.assertEqual(list(self.records().values()), [stored])  # a ruling still changes only the index
        self.assertEqual(self.store.check(), 0)

    def test_a_record_stored_unshared_is_read_and_kept_as_it_is(self):
        text = self.shared_log()
        rulings.write_log("transcription", "x", text)  # below SHARED_MIN_BYTES: stored as written
        (name, stored), = self.records().items()
        self.assertNotIn("<!-- part shared -->", stored)
        ident, parts = self.store.parse_record(stored)
        with patch.object(self.store, "SHARED_MIN_BYTES", 0):
            self.assertEqual(self.store.write_record(ident, list(parts.items())), name[:-3])  # the same parts: accepted
            self.assertEqual(self.records(), {name: stored})  # and not rewritten
            with self.assertRaisesRegex(ValueError, "never rewritten"):
                self.store.write_record(ident, [(n, t + "x") for n, t in parts.items()])
            self.assertEqual(self.store.share(), 1)  # reported, not written
            self.assertEqual(self.records(), {name: stored})
            self.store.share(write=True)
        self.assertIn("<!-- part shared -->", self.records()[name])
        self.assertEqual(rulings.read_log("transcription", "x"), text)
        self.assertEqual(self.store.check(), 0)

    def test_text_that_could_be_read_as_a_reference_is_stored_unshared(self):
        held = self.shared_log().replace("Status: **DISAGREE**", 'Status: **DISAGREE**\n{"$shared": "0123456789abcdef"}')
        noncanonical = self.shared_log().replace(self.side(1), json.dumps(json.loads(self.side(1)), sort_keys=True, separators=(",", ":")))
        ident = {"kind": "transcription", "form": "x", "family": families.DEFAULT, "scope": "whole", "subjects": {}}
        for text in (held, noncanonical):
            with self.subTest(held=text is held), patch.object(self.store, "SHARED_MIN_BYTES", 0):
                p = self.store.parse("transcription", text)
                parts = [("section " + k, s) for k, s in p["sections"]]
                shared = self.store._share(parts)
                if text is held:
                    self.assertIs(shared, parts)
                else:  # the non-canonical side is kept as written; the other side's repeats are still shared
                    self.assertIn(("section 1", parts[0][1]), shared)
                    self.assertEqual(self.store._unshare(dict(shared)), dict(parts))
                    self.assertIn(json.dumps(self.BIG, sort_keys=True, separators=(",", ":")), dict(shared)["section 2"])
                self.assertEqual(self.store.parse_record(self.store._compose("0" * 64, ident, shared))[1], dict(parts))

    def test_a_shared_part_naming_a_later_or_missing_subtree_is_refused(self):
        ident = {"kind": "transcription", "form": "x", "family": families.DEFAULT, "scope": "whole", "subjects": {}}
        ref = lambda s: '{"$shared": "' + s + '"}'
        for shared in (f"{'a' * 16} [{ref('b' * 16)}]\n{'b' * 16} 1", f"{'a' * 16} [{ref('a' * 16)}]", f"{'a' * 16} 1\n{'a' * 16} 2"):
            content = self.store._compose("0" * 64, ident, [("section 2", f"```json\n{ref('a' * 16)}\n```"), ("shared", shared)])
            with self.subTest(shared=shared), self.assertRaises(ValueError):
                self.store.parse_record(content)
        content = self.store._compose("0" * 64, ident, [("section 2", f"```json\n{ref('c' * 16)}\n```"), ("shared", f"{'a' * 16} 1")])
        with self.assertRaisesRegex(ValueError, "does not hold"):
            self.store.parse_record(content)
        with self.assertRaisesRegex(ValueError, "reserved"):
            self.store.write_record(ident, [("shared", "x")])


class YearCarriedLogs(unittest.TestCase):
    """A review carried across a synthetic tax year: check_logs.py checks each record's source pages against the
    archive of the year it was made in and each carried line's year-carry key against year_carry's current one,
    and an ingest in the new year keeps a record the earlier year's index still names."""
    PAGE = "Line 1 Enter the amount.\nLine 2 Add line 1 to itself.\nDo not enter less than zero.\n"
    SHAS = {"2025": ("a" * 64, "b" * 64), "2026": ("c" * 64, "d" * 64)}

    def form(self, year):
        cite = lambda line: {"doc": "ix", "locator": f"ix p. 1, Line {line}"}
        return {"form": {"id": "x", "kind": "form", "title": "X", "tax_year": int(year), "lines": [
            {"id": "x.a", "printed": "1", "label": "Amount", "type": "Dollars",
             "expr": {"op": "input", "source": "Amount"}, "cite": cite(1)},
            {"id": "x.b", "printed": "2", "label": "Twice line 1", "type": "Dollars",
             "expr": {"op": "sum", "of": ["x.a", "x.a"]}, "cite": cite(2)}]}}

    def write_year(self, year, page=None):
        for d in ("forms", "sources"):
            Path(self.root, d, year).mkdir(parents=True, exist_ok=True)
        Path(self.root, "forms", year, "x.yaml").write_text(yaml.safe_dump(self.form(year)))
        Path(self.root, "sources", year, "ix.cols.txt").write_text(page or self.PAGE)
        text, cols = self.SHAS[year]
        Path(self.root, "sources", year, "manifest.json").write_text(json.dumps({"documents": [
            {"id": "ix", "file": "ix.pdf", "text_file": "ix.txt", "cols_file": "ix.cols.txt",
             "text_sha256": text, "cols_sha256": cols}]}))

    def log(self, year, date="2025-12-01"):
        text, cols = self.SHAS[year]
        head = ("# Transcription agreement — x\n\n| field | value |\n| --- | --- |\n| date | " + date + " |\n"
                "| prompt sha256 | " + ("e" if year == "2025" else "9") * 64 + " |\n| subject sha256 | " + "5" * 64 + " |\n\n"
                "## Source pages given to the model\n\n| document | revision | pages | selection | text sha256 | "
                "reading-order pages | cols sha256 |\n| --- | --- | --- | --- | --- | --- | --- |\n"
                f"| ix | {year} | 1 | whole document | {text} | 1 | {cols} |\n")
        return head + "\n## Lines\n\n### 2 — two\nStatus: **AGREE**\n\n\n## Raw second transcription\n\n```yaml\nlines: [a]\n```\n"

    def setUp(self):
        import check_logs
        import review_store
        import year_carry
        self.check_logs, self.store, self.year_carry = check_logs, review_store, year_carry
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = self.temp.name
        reviews_top = Path(self.root, "reviews")
        manifests = lambda year: {e["id"]: e for e in json.loads(
            Path(self.root, "sources", str(year), "manifest.json").read_text())["documents"]}
        stack = contextlib.ExitStack()
        for target, name, value in ((review_store, "REVIEWS_TOP", str(reviews_top)), (rulings, "STORE_ELSEWHERE", True),
                                    (rulings, "REVIEWS", str(reviews_top / "2026")), (check_logs, "ROOT", self.root),
                                    (check_logs, "Y", "2026"), (check_logs, "manifest", manifests),
                                    (review_store, "state", lambda *a: None)):
            stack.enter_context(patch.object(target, name, value))
        self.addCleanup(stack.close)
        self.write_year("2025")
        self.write_year("2026")

    def carry(self):
        """The 2025 review of x carried into 2026 as year_carry.write marks it: its index lines marked with the
        2026 year-carry key, its base record named as made in 2025."""
        with patch.object(rulings, "REVIEWS", str(Path(self.root, "reviews", "2025"))):
            rulings.write_log("transcription", "x", self.log("2025"))
            index = json.loads(Path(self.store.index_path("transcription", "x")).read_text())
        Y = self.year_carry
        got = Y.carry_keys("transcription", Y.Tree(self.root, "2025"), Y.Tree(self.root, "2026"), "x", ["2"])
        self.assertTrue(got["2"][0], got)
        carried = {**index, "lines": [Y.year_marked(l, "2025", got["2"][2]) for l in index["lines"]],
                   "carried_from": "2025", "base_sources": "2025"}
        path = Path(self.store.index_path("transcription", "x"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(carried))
        return carried

    def faults(self):
        return self.check_logs.log_faults("transcription", "x", families.DEFAULT, rulings.read_log("transcription", "x"))[1]

    def test_a_carried_record_is_checked_against_the_archive_it_was_made_against(self):
        self.carry()
        self.assertEqual(self.faults(), [])
        # read against this year's archive, as every row was before, the same record is stale
        self.assertTrue(self.check_logs.snapshot_faults("transcription", rulings.read_log("transcription", "x"), "2026"))

    def test_a_carried_record_whose_own_archive_moved_is_stale(self):
        self.carry()
        self.SHAS = {**self.SHAS, "2025": ("f" * 64, "b" * 64)}
        self.write_year("2025")
        self.assertEqual(self.faults(), ["transcription log was made against a different snapshot of ix (record "
                                         + self.store.load_index("transcription", "x")["base"][:12] + ", 2025 sources)"])

    def test_a_record_not_carried_is_checked_against_this_years_archive(self):
        index = self.carry()
        bare = {**{k: v for k, v in index.items() if k not in ("carried_from", "base_sources")},
                "lines": [{k: v for k, v in l.items() if k != "carried"} for l in index["lines"]]}
        Path(self.store.index_path("transcription", "x")).write_text(json.dumps(bare))
        self.assertIn("transcription log was made against a different snapshot of ix", self.faults())

    def test_a_carried_line_whose_new_source_text_changed_since_the_carry_is_stale(self):
        self.carry()
        self.write_year("2026", self.PAGE.replace("less than zero.", "less than zero. If zero, stop here."))
        (fault,) = self.faults()
        self.assertIn("carries lines from 2025 that no longer carry: 2 (cited text changed", fault)
        self.write_year("2026")  # the text the carry was judged on again: current
        self.assertEqual(self.faults(), [])

    def test_a_carried_line_whose_recorded_key_differs_is_stale(self):
        index = self.carry()
        index["lines"][0]["carried"]["year_key"] = "0" * 64
        Path(self.store.index_path("transcription", "x")).write_text(json.dumps(index))
        self.assertIn("its year-carry key changed since the carry", self.faults()[0])

    def test_an_ingest_in_the_new_year_keeps_marks_and_records_another_year_names(self):
        index = self.carry()
        base = index["base"]
        text = rulings.read_log("transcription", "x")
        rulings.write_log("transcription", "x", text)  # the same log stored again: marks and base year kept
        again = self.store.load_index("transcription", "x")
        self.assertEqual((again["base_sources"], again["lines"][0]["carried"]), ("2025", index["lines"][0]["carried"]))
        rulings.write_log("transcription", "x", self.log("2026", "2026-12-01"))  # a new 2026 review of the form
        fresh = self.store.load_index("transcription", "x")
        self.assertNotEqual(fresh["base"], base)
        self.assertNotIn("base_sources", fresh)
        self.assertTrue(Path(self.store.record_path("transcription", base)).exists())  # the 2025 index names it
        self.assertEqual(self.faults(), [])


# The tests run against a fixed families.json, not the live one, so that which family the owner makes callable does
# not change their outcome: Claude and GPT not callable, DeepSeek callable and the default model of its family.
FAMILIES_FIXTURE = {"qualified": ["claude", "deepseek"], "advisory": ["gpt"],
                    "models": {"deepseek": "deepseek-flash", "gpt": "gpt-6-astra"},
                    "callable": {"claude": False, "deepseek": True, "gpt": False}}
_families_patch = None


def setUpModule():
    global _families_patch
    fixture = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump(FAMILIES_FIXTURE, fixture)
    fixture.close()
    _families_patch = patch.object(families, "LIST", fixture.name)
    _families_patch.start()


def tearDownModule():
    path = families.LIST
    _families_patch.stop()
    os.unlink(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
