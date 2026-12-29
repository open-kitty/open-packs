"""The pack-doctor gate (#252, #345): charter's whole-pack check, run from the pinned jar, judged fail-closed.

Most tests drive ``scripts/ci/charter_pack_doctor.py`` with a stand-in ``java`` that answers as pack-doctor would, so
they run anywhere. ``RealPackDoctor`` runs the real jar when ``PACK_DOCTOR_JAR`` names one; the ``Charter service
validation`` job sets it to the jar of the pin, so the invalid fixtures and this checkout's packs are proven against
the real tool there.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))

import charter_pack_doctor as gate  # noqa: E402

SCRIPT = ROOT / "scripts" / "ci" / "charter_pack_doctor.py"
ALL_CHECKS = ["PACK", "CLOSURE", "REFERENCES", "RELATIONS", "ROUND_TRIP"]
#: The gate's fault for each kind of bad ``checks`` (US1 scenarios 2 to 4): each is named on its own.
UNKNOWN_CHECK = "which the charter does not define"
CHECK_ORDER = "the report's checks are out of the charter's order"


def report(names: list[str], *, problems: list | None = None, checks: list[str] | None = None,
           skipped: list | None = None, exit_code: int | None = None) -> dict:
    """A ``PackDoctorReport`` of the measured shape (research.md R2): its summary states the exit code it implies."""
    problems = problems or []
    document = {"tool": {"name": "pack-doctor", "version": "0.1.0-SNAPSHOT"},
                "inputs": {"packs": [f"./packs/{name}" for name in names],
                           "options": {"full": True, "round_trip": True}},
                "checks": checks or ALL_CHECKS,
                "packs": [{"name": name, "level": "org", "path": f"./packs/{name}"} for name in names],
                "problems": problems,
                "summary": {"packs": len(names), "violations": len(problems), "warnings": 0, "notices": 0,
                            "exit_code": (1 if problems else 0) if exit_code is None else exit_code}}
    if skipped is not None:
        document["skipped"] = skipped
    return document


def problem(code: str, *violations: str) -> dict:
    return {"title": "Validation failed", "status": 422, "detail": f"{code} here", "code": code,
            "violations": [{"pointer": "pack.yaml", "code": v, "detail": f"{v} detail"} for v in violations]}


class JudgeTheSet(unittest.TestCase):
    """The run over every pack and valid fixture must be a clean, complete verdict."""

    def judge(self, exit_code: int, document: dict | None, stderr: str = "", names=("a", "b")) -> list[str]:
        result = gate.Result(exit_code=exit_code, report=document, stderr=stderr)
        return gate.judge_set(result, list(names))

    def test_a_clean_complete_verdict_passes(self) -> None:
        stderr = "Picked up JAVA_TOOL_OPTIONS: x\nwarning: a: file_not_held docs/README.md: not held (notes)\n"
        self.assertEqual(self.judge(0, report(["a", "b"]), stderr), [])

    def test_exit_2_fails_closed_as_no_verdict(self) -> None:
        # Exit 2 is a usage fault or a failure outside a pack read: nothing was judged, so the gate fails closed.
        failures = self.judge(2, None, "pack-doctor: no command: give validate or remediate before the options\n")
        self.assertTrue(failures)
        self.assertIn("exited 2", failures[0])
        self.assertTrue(any("no command" in line for line in failures))

    def test_an_unknown_top_level_key_fails(self) -> None:
        failures = self.judge(0, {**report(["a", "b"]), "repairs": []})
        self.assertTrue(any("'repairs'" in line for line in failures), failures)

    def test_a_missing_or_skipped_references_check_fails(self) -> None:
        self.assertTrue(any("did not run REFERENCES" in line
                            for line in self.judge(0, report(["a", "b"], checks=["PACK", "CLOSURE", "ROUND_TRIP"]))))
        skipped = report(["a", "b"], checks=["PACK", "CLOSURE", "ROUND_TRIP"],
                         skipped=[{"check": "REFERENCES", "reason": "a closure failed to compose"}])
        failures = self.judge(0, skipped)
        self.assertIn("skipped REFERENCES", failures[0])

    def test_a_summary_exit_code_that_disagrees_with_the_run_fails(self) -> None:
        failures = self.judge(0, report(["a", "b"], exit_code=1))
        self.assertTrue(any("summary.exit_code is 1, but pack-doctor exited 0" in line for line in failures), failures)
        document = report(["a", "b"])
        del document["summary"]
        self.assertTrue(any("summary.exit_code is None" in line for line in self.judge(0, document)))

    def test_another_tool_name_fails(self) -> None:
        for tool in ({"name": "pack-check", "version": "0.1.0-rc.3"}, None):
            with self.subTest(tool=tool):
                failures = self.judge(0, {**report(["a", "b"]), "tool": tool})
                self.assertTrue(any("tool.name" in line for line in failures), failures)

    def test_a_run_without_full_or_round_trip_fails(self) -> None:
        for options in ({"full": False, "round_trip": True}, {"full": True, "round_trip": False}, {}):
            with self.subTest(options=options):
                document = report(["a", "b"])
                document["inputs"]["options"] = options
                self.assertTrue(any("inputs.options" in line for line in self.judge(0, document)))

    def test_checks_must_be_an_ordered_list_of_known_checks(self) -> None:
        # Each kind of fault is named by its own message, not by one merged "not a subset ... in that order".
        for checks, fault in (("PACK CLOSURE REFERENCES RELATIONS ROUND_TRIP", "not a list of check names"),
                              (["CLOSURE", "PACK", "REFERENCES", "RELATIONS", "ROUND_TRIP"], CHECK_ORDER),
                              ([*ALL_CHECKS, "NONSENSE"], f"the report lists check NONSENSE, {UNKNOWN_CHECK}")):
            with self.subTest(checks=checks):
                document = report(["a", "b"])
                document["checks"] = checks
                failures = self.judge(0, document)
                self.assertTrue(any(fault in line for line in failures), failures)

    def test_checks_out_of_order_name_the_order_not_an_unknown_check(self) -> None:
        # US1 scenario 3: every name is the charter's, so only the order is wrong.
        document = report(["a", "b"], checks=["PACK", "CLOSURE", "REFERENCES", "ROUND_TRIP", "RELATIONS"])
        failures = self.judge(0, document)
        self.assertTrue(any(CHECK_ORDER in line for line in failures), failures)
        self.assertFalse(any(UNKNOWN_CHECK in line for line in failures), failures)

    def test_a_check_the_charter_does_not_define_is_named_not_the_order(self) -> None:
        # US1 scenario 4, in checks: the name is unknown, and the known checks around it are in order.
        failures = self.judge(0, report(["a", "b"], checks=["PACK", "CLOSURE", "NONSENSE", "REFERENCES", "RELATIONS",
                                                             "ROUND_TRIP"]))
        self.assertTrue(any(f"the report lists check NONSENSE, {UNKNOWN_CHECK}" in line for line in failures), failures)
        self.assertFalse(any(CHECK_ORDER in line for line in failures), failures)

    def test_checks_out_of_order_and_unknown_are_each_named_once(self) -> None:
        failures = self.judge(0, report(["a", "b"], checks=["CLOSURE", "PACK", "NONSENSE", "REFERENCES", "RELATIONS",
                                                             "ROUND_TRIP", "NONSENSE"]))
        self.assertEqual(sum(UNKNOWN_CHECK in line for line in failures), 1, failures)
        self.assertEqual(sum(CHECK_ORDER in line for line in failures), 1, failures)

    def test_every_check_missing_from_the_full_set_is_named(self) -> None:
        # US1 scenario 2: the full set runs every check, so each one left out is named.
        for check in ALL_CHECKS:
            with self.subTest(check=check):
                failures = self.judge(0, report(["a", "b"], checks=[c for c in ALL_CHECKS if c != check]))
                self.assertIn(f"pack-doctor did not run {check}; a verdict without it proves nothing", failures)
                self.assertFalse(any(CHECK_ORDER in line or UNKNOWN_CHECK in line for line in failures), failures)

    def test_a_check_left_out_after_a_refusal_is_its_consequence_not_a_second_fault(self) -> None:
        # With a problem in the report, the checks pack-doctor then left out follow from it: they are listed under the
        # refusal, worded as its consequence, and the refusal stays the only fault.
        document = report(["a", "b"], checks=["PACK", "ROUND_TRIP"], problems=[problem("validation_failed")])
        failures = self.judge(1, document)
        self.assertIn("  CLOSURE not run, because pack-doctor refused the packs (see the problems above)", failures)
        self.assertIn("  REFERENCES not run, because pack-doctor refused the packs (see the problems above)", failures)
        self.assertIn("  RELATIONS not run, because pack-doctor refused the packs (see the problems above)", failures)
        self.assertEqual([line for line in failures if not line.startswith("  ")],
                         ["pack-doctor refused the packs (exit 1):"], failures)

    def test_a_skipped_check_the_charter_does_not_define_fails(self) -> None:
        # US1 scenario 4, in skipped[].check: the pinned charter's enum is CLOSURE, REFERENCES and RELATIONS.
        for check in ("NONSENSE", "PACK", None):
            with self.subTest(check=check):
                document = report(["a", "b"], skipped=[{"check": check, "reason": "no facts"}])
                failures = self.judge(0, document)
                self.assertTrue(any(f"the report skips check {check!r}, which the charter does not define" in line
                                    for line in failures), failures)
        for check in ("CLOSURE", "REFERENCES", "RELATIONS"):
            with self.subTest(check=check):
                self.assertFalse(any("the report skips check" in line for line in self.judge(
                    0, report(["a", "b"], skipped=[{"check": check, "reason": "no facts"}]))))

    def test_a_four_check_report_of_the_full_set_is_refused_for_relations(self) -> None:
        # US1 scenario 2: the report of the old pin, without RELATIONS, no longer passes for the full set.
        failures = self.judge(0, report(["a", "b"], checks=["PACK", "CLOSURE", "REFERENCES", "ROUND_TRIP"]))
        self.assertEqual(failures, ["pack-doctor did not run RELATIONS; a verdict without it proves nothing"])

    def test_a_boolean_exit_code_in_the_summary_fails(self) -> None:
        document = report(["a", "b"])
        document["summary"]["exit_code"] = False  # False == 0, but it is not an exit code
        self.assertTrue(any("summary.exit_code is False" in line for line in self.judge(0, document)))

    def test_a_pack_reported_twice_is_named(self) -> None:
        document = report(["a", "b"])
        document["packs"].append(dict(document["packs"][0]))
        self.assertTrue(any("reported twice: ['a']" in line for line in self.judge(0, document)))

    def test_exit_1_fails_and_names_every_problem_and_violation(self) -> None:
        failures = self.judge(1, report(["a", "b"], problems=[problem("validation_failed", "round_trip_red")]))
        self.assertTrue(any("round_trip_red" in line for line in failures))

    def test_any_other_exit_code_fails(self) -> None:
        for code in (3, 137, -9):
            with self.subTest(code=code):
                self.assertTrue(self.judge(code, report(["a", "b"])))

    def test_exit_0_with_a_problem_still_fails(self) -> None:
        self.assertTrue(self.judge(0, report(["a", "b"], problems=[problem("validation_failed")])))
        # Landing review: a problems or skipped value that is empty but not a list is not a report the gate can read.
        for key, value in (("problems", {}), ("problems", ""), ("skipped", {}), ("skipped", 0)):
            with self.subTest(key=key, value=value):
                failures = self.judge(0, {**report(["a", "b"]), key: value})
                self.assertTrue(any(f"the report's {key} is" in line for line in failures), failures)

    def test_exit_0_without_a_parseable_report_fails(self) -> None:
        self.assertTrue(self.judge(0, None))

    def test_the_cause_of_a_skipped_check_comes_first(self) -> None:
        # Review of #332: on a pack that cannot be read (a missing companion), the generic "refused" and "did not run
        # CLOSURE" lines buried the cause, which only the skipped check's reason names. It now leads.
        reason = "CLOSURE needs the composition facts; cave-kitty cannot be read: steps/implement.prompt.md: missing"
        document = report(["a", "b"], checks=["PACK", "ROUND_TRIP"], skipped=[{"check": "CLOSURE", "reason": reason},
                                                                               {"check": "REFERENCES", "reason": reason}],
                          problems=[problem("validation_failed")])
        failures = self.judge(1, document)
        self.assertIn("steps/implement.prompt.md: missing", failures[0])

    def test_a_skipped_or_missing_check_fails(self) -> None:
        self.assertTrue(self.judge(0, report(["a", "b"], checks=["PACK", "REFERENCES", "ROUND_TRIP"])))
        skipped = [{"check": "CLOSURE", "reason": "no facts"}]
        self.assertTrue(self.judge(0, report(["a", "b"], skipped=skipped)))

    def test_a_pack_left_out_or_added_fails(self) -> None:
        self.assertTrue(self.judge(0, report(["a"])))
        self.assertTrue(self.judge(0, report(["a", "b", "c"])))

    def test_a_warning_other_than_file_not_held_fails(self) -> None:
        # driftTest, which this replaces, failed on every load warning; file_not_held stays a notice here because a
        # stray file warns, never fails (operator ruling R34, #331).
        stderr = "warning: b: prompt_slot_not_empty missions/x/prompt.md: legacy text in a slot\n"
        failures = self.judge(0, report(["a", "b"]), stderr)
        self.assertTrue(any("prompt_slot_not_empty" in line for line in failures))

    def test_a_warning_in_a_format_the_gate_cannot_read_fails(self) -> None:
        # A later pin that changes the warning format must not let every warning pass unread.
        for line in ("WARNING: b: prompt_slot_not_empty x", "warning[b]: prompt_slot_not_empty x", "warning: no code"):
            with self.subTest(line=line):
                self.assertTrue(self.judge(0, report(["a", "b"]), line + "\n"))
        # The same, if a later pin moved warnings into the JSON report.
        with self.subTest(report_key="warnings"):
            failures = self.judge(0, {**report(["a", "b"]), "warnings": [{"code": "prompt_slot_not_empty"}]})
            self.assertTrue(any("'warnings'" in line for line in failures))

    def test_file_not_held_warnings_are_returned_as_notices(self) -> None:
        stderr = "warning: a: file_not_held x/README.md: x/README.md: not held (notes)\n"
        self.assertEqual(gate.warnings(stderr), [("a", "file_not_held", "x/README.md: x/README.md: not held (notes)")])


class JudgeAnInvalidFixture(unittest.TestCase):
    """Non-vacuity: every invalid fixture is refused with the code its expected-code names."""

    def judge(self, exit_code: int, document: dict | None, expected: str) -> list[str]:
        return gate.judge_invalid(gate.Result(exit_code=exit_code, report=document, stderr=""), expected)

    def test_a_refusal_naming_the_expected_code_passes(self) -> None:
        self.assertEqual(self.judge(1, report(["x"], problems=[problem("validation_failed", "retired")]), "retired"), [])
        self.assertEqual(self.judge(1, report(["x"], problems=[problem("pack_dependency_unknown")]),
                                    "pack_dependency_unknown"), [])

    def test_an_accepted_fixture_fails(self) -> None:
        self.assertTrue(self.judge(0, report(["x"]), "retired"))

    def test_a_refusal_with_another_code_fails(self) -> None:
        self.assertTrue(self.judge(1, report(["x"], problems=[problem("validation_failed", "retired")]),
                                   "pack_dependency_unknown"))

    def test_the_report_of_an_invalid_fixture_is_read_as_strictly_as_the_sets(self) -> None:
        # FR-005, #349: a refusal read from a report the gate cannot read proves nothing.
        refused = report(["x"], problems=[problem("validation_failed", "retired")])
        cases = {"tool.name": {**refused, "tool": {"name": "pack-check", "version": "x"}},
                 "summary.exit_code": {**refused, "summary": {**refused["summary"], "exit_code": 0}},
                 "a key this gate cannot read": {**refused, "repairs": []},
                 "inputs.options": {**refused, "inputs": {"packs": ["x"], "options": {}}}}
        for needle, document in cases.items():
            with self.subTest(fault=needle):
                failures = self.judge(1, document, "retired")
                self.assertTrue(any(needle in line for line in failures), failures)

    def test_an_ordered_subset_with_the_rest_skipped_passes(self) -> None:
        # A fixture refused at PACK lists only the checks it ran, and skips the rest: that refusal is read as usual.
        refused = report(["x"], checks=["PACK", "ROUND_TRIP"], problems=[problem("validation_failed", "retired")],
                         skipped=[{"check": "CLOSURE", "reason": "no facts"}, {"check": "REFERENCES", "reason": "no facts"}])
        self.assertEqual(self.judge(1, refused, "retired"), [])

    def test_a_fixture_run_that_leaves_relations_out_or_skips_it_passes(self) -> None:
        # US1 scenario 5: a fixture's run may leave RELATIONS out of checks (unknown-dependency lists PACK, CLOSURE and
        # ROUND_TRIP: no root's closure was judged), or list it in skipped with the checks before it (a pack that
        # cannot be read), with an ordered subset in checks.
        reason = "needs the composition facts; x cannot be read"
        for checks, skipped, code in (
                (["PACK", "CLOSURE", "ROUND_TRIP"], None, "pack_dependency_unknown"),
                (["PACK", "ROUND_TRIP"], [{"check": check, "reason": reason}
                                          for check in ("CLOSURE", "REFERENCES", "RELATIONS")], "retired")):
            with self.subTest(checks=checks):
                refused = report(["x"], checks=checks, skipped=skipped,
                                 problems=[problem(code) if code == "pack_dependency_unknown"
                                           else problem("validation_failed", code)])
                self.assertEqual(self.judge(1, refused, code), [])

    def test_an_unknown_check_in_checks_or_skipped_is_refused(self) -> None:
        # US1 scenario 4: a refusal read from a report naming a check the charter does not define proves nothing.
        refused = {"checks": report(["x"], checks=["PACK", "NONSENSE", "ROUND_TRIP"],
                                    problems=[problem("validation_failed", "retired")]),
                   "skipped": report(["x"], checks=["PACK", "ROUND_TRIP"], problems=[problem("validation_failed", "retired")],
                                     skipped=[{"check": "NONSENSE", "reason": "no facts"}])}
        for where, document in refused.items():
            with self.subTest(where=where):
                failures = self.judge(1, document, "retired")
                self.assertTrue(any("NONSENSE" in line and "which the charter does not define" in line
                                    for line in failures), failures)

    def test_a_check_skipped_twice_or_both_run_and_skipped_is_refused(self) -> None:
        # FR-005: the skipped list names each check it skips once, and never a check the run lists as run.
        for where, checks, skipped, says in (
                ("twice", ["PACK", "ROUND_TRIP"], ["RELATIONS", "RELATIONS"], "skips check RELATIONS more than once"),
                ("both", ["PACK", "CLOSURE", "ROUND_TRIP"], ["CLOSURE"], "both runs and skips check CLOSURE")):
            with self.subTest(where=where):
                document = report(["x"], checks=checks, problems=[problem("validation_failed", "retired")],
                                  skipped=[{"check": check, "reason": "no facts"} for check in skipped])
                failures = self.judge(1, document, "retired")
                self.assertTrue(any(says in line for line in failures), failures)

    def test_a_malformed_pack_version_is_a_problem_not_a_crash(self) -> None:
        # #343: rc.3 crashed on it (exit 2, charter#624); pack-doctor refuses it as pack_version_invalid (exit 1).
        refused = report(["x"], problems=[problem("validation_failed", "pack_version_invalid")])
        self.assertEqual(self.judge(1, refused, "pack_version_invalid"), [])

    def test_exit_2_is_never_taken_for_an_expected_code(self) -> None:
        # The retired `failed` expectation: exit 2 judged nothing, so no expectation matches it.
        for expected in ("retired", "failed", "pack_version_invalid"):
            with self.subTest(expected=expected):
                self.assertTrue(self.judge(2, None, expected))


class CommandFor(unittest.TestCase):
    """The run's argument vector is built from checked values only (SonarCloud S8701/S8705)."""

    def test_only_existing_files_and_resolved_pack_directories_reach_the_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            java, jar, pack = root / "java", root / "pack-doctor.jar", root / "packs" / "a"
            java.write_text("#!/bin/sh\n")
            java.chmod(0o755)
            jar.write_bytes(b"jar")
            pack.mkdir(parents=True)
            relative = Path(os.path.relpath(pack))
            report_file = root / "report" / "packs.yaml"
            command = gate.command_for(str(java), jar, [relative], report_file)
            self.assertEqual(command, [str(java.resolve()), "-jar", str(jar.resolve()), "validate",
                                       "--pack", str(pack.resolve()), "--round-trip", "--full",
                                       "--report", str(report_file.resolve())])
            for bad_java, bad_jar, bad_pack in ((str(root / "nope"), jar, pack), (str(jar), jar, pack),
                                                (str(java), root / "x.zip", pack), (str(java), jar, root / "missing"),
                                                (str(java), jar, Path("--config-root"))):
                with self.subTest(java=bad_java, jar=bad_jar, pack=bad_pack), self.assertRaises(gate.GateError):
                    gate.command_for(bad_java, bad_jar, [bad_pack], report_file)

    def test_a_report_inside_a_pack_is_refused_by_its_real_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            java, jar, pack = root / "java", root / "pack-doctor.jar", root / "packs" / "a"
            java.write_text("#!/bin/sh\n")
            java.chmod(0o755)
            jar.write_bytes(b"jar")
            (pack / "sub").mkdir(parents=True)
            (root / "into-pack").symlink_to(pack, target_is_directory=True)
            (root / "dangling").symlink_to(pack / "nope.yaml")
            (root / "pack-link").symlink_to(pack, target_is_directory=True)
            cases = {"a directory symlink into the pack": ([pack], root / "into-pack" / "r.yaml"),
                     "a file symlink into the pack": ([pack], root / "dangling"),
                     "a pack given by a symlink": ([root / "pack-link"], pack / "r.yaml"),
                     "a .. path": ([pack], root / "packs" / "x" / ".." / "a" / "r.yaml"),
                     "the pack directory itself": ([pack], pack)}
            for name, (packs, target) in cases.items():
                with self.subTest(case=name), self.assertRaises(gate.GateError):
                    gate.command_for(str(java), jar, packs, target)

    def test_a_report_file_inside_a_pack_is_refused(self) -> None:
        # pack-doctor refuses a report inside a pack it checks; the gate never asks for one.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            java, jar, pack = root / "java", root / "pack-doctor.jar", root / "packs" / "a"
            java.write_text("#!/bin/sh\n")
            java.chmod(0o755)
            jar.write_bytes(b"jar")
            pack.mkdir(parents=True)
            for inside in (pack / "report.yaml", pack / "sub" / "report.yaml"):
                with self.subTest(report=inside), self.assertRaises(gate.GateError):
                    gate.command_for(str(java), jar, [pack], inside)


class ExpectedCode(unittest.TestCase):
    def test_two_pack_doctor_lines_are_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "expected-code").write_text("pack-doctor: retired\npack-doctor: case_variant\n")
            with self.assertRaises(gate.GateError):
                gate.expected_pack_doctor(Path(tmp))

    def test_the_pack_doctor_line_is_read_and_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp)
            (fixture / "expected-code").write_text("# note\ncomposition: x  # c\npack-doctor: retired  # why\n")
            self.assertEqual(gate.expected_pack_doctor(fixture), "retired")
            for text in ("composition: x\n", "pack-doctor: Not A Code\n",
                         "pack-check: retired\n"):  # the old key is read no more (#345): no line, so refused
                (fixture / "expected-code").write_text(text)
                with self.subTest(text=text), self.assertRaises(gate.GateError):
                    gate.expected_pack_doctor(fixture)

    def test_every_invalid_fixture_names_its_pack_doctor_code(self) -> None:
        fixtures = sorted(path for path in (ROOT / "tests" / "fixtures" / "invalid").iterdir() if path.is_dir())
        self.assertEqual(len(fixtures), 7)
        expected = {fixture.name: gate.expected_pack_doctor(fixture) for fixture in fixtures}
        # #343: the two expectations that lagged charter main now name what pack-doctor answers.
        self.assertEqual(expected["case-variant-readme"], "case_variant")
        self.assertEqual(expected["malformed-pack-version"], "pack_version_invalid")
        # #459: the S2 refusal witnesses, the same code as at composition and registration.
        self.assertEqual(expected["bare-redefinition"], "pack_sibling_conflict")
        self.assertEqual(expected["preset-redefinition"], "pack_sibling_conflict")


STUB = textwrap.dedent("""\
    #!/usr/bin/env python3
    # A stand-in for `java -jar pack-doctor.jar validate ...`: answers from the JSON plan in $STUB_PLAN, keyed by
    # whether the run is the set run (more than one --pack) or names a fixture directory. With "names": "auto" it
    # writes a PackDoctorReport over the packs it was given, refusing them with the plan's "codes" when there are any,
    # to standard output and, as pack-doctor does, to the --report file.
    import json, os, sys
    plan = json.load(open(os.environ["STUB_PLAN"]))
    packs = [sys.argv[i + 1] for i, arg in enumerate(sys.argv) if arg == "--pack"]
    target = next((sys.argv[i + 1] for i, arg in enumerate(sys.argv) if arg == "--report"), None)
    key = "set" if len(packs) > 1 else os.path.basename(packs[0].rstrip("/"))
    answer = plan.get(key, plan.get("default"))
    if answer.get("names") == "auto":
        codes = answer.get("codes", [])
        problems = [{"title": "Validation failed", "status": 422, "code": "validation_failed",
                     "violations": [{"pointer": "pack.yaml", "code": c, "detail": c} for c in codes]}] if codes else []
        answer["stdout"] = json.dumps({"tool": {"name": "pack-doctor", "version": "stub"},
            "inputs": {"packs": packs, "options": {"full": "--full" in sys.argv, "round_trip": "--round-trip" in sys.argv}},
            "checks": ["PACK", "CLOSURE", "REFERENCES", "RELATIONS", "ROUND_TRIP"], "problems": problems,
            "packs": [{"name": os.path.basename(p.rstrip("/")), "level": "org", "path": p} for p in packs],
            "summary": {"packs": len(packs), "violations": len(codes), "warnings": 0, "notices": 0,
                        "exit_code": answer["exit"]}})
        if target:
            open(target, "w").write(answer["stdout"])
    sys.stdout.write(answer.get("stdout", ""))
    sys.stderr.write(answer.get("stderr", ""))
    sys.exit(answer["exit"])
    """)
#: How the stand-in refuses the invalid fixture of the scratch repository, as pack-doctor does (#343).
REFUSED = {"exit": 1, "names": "auto", "codes": ["pack_version_invalid"]}


class EndToEnd(unittest.TestCase):
    """The script over a scratch repository, with the stand-in java."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        for pack in ("packs/alpha", "packs/beta", "tests/fixtures/valid/example"):
            (self.repo / pack).mkdir(parents=True)
            (self.repo / pack / "pack.yaml").write_text("pack_version: 1.0.0\n")
        (self.repo / "packs" / "README.md").write_text("not a pack\n")
        bad = self.repo / "tests" / "fixtures" / "invalid" / "bad"
        bad.mkdir(parents=True)
        (bad / "pack.yaml").write_text("pack_version: nope\n")
        (bad / "expected-code").write_text("pack-doctor: pack_version_invalid\n")
        self.java = self.tmp / "java"
        self.java.write_text(STUB)
        self.java.chmod(0o755)
        self.jar = self.tmp / "pack-doctor.jar"
        self.jar.write_bytes(b"stub")

    def run_gate(self, plan: dict) -> subprocess.CompletedProcess:
        plan_file = self.tmp / "plan.json"
        plan_file.write_text(json.dumps(plan))
        env = dict(os.environ, STUB_PLAN=str(plan_file))
        return subprocess.run([sys.executable, str(SCRIPT), "--jar", str(self.jar), "--java", str(self.java),
                               "--root", str(self.repo), "--report-dir", str(self.tmp / "report")],
                              capture_output=True, text=True, env=env, check=False)

    def test_green_when_the_set_is_clean_and_every_invalid_fixture_is_refused_as_named(self) -> None:
        done = self.run_gate({"set": {"exit": 0, "names": "auto"}, "bad": REFUSED})
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        # Each run's --report YAML is kept with its stderr, outside every pack.
        for name in ("packs.yaml", "packs.stderr.txt", "invalid-bad.yaml", "invalid-bad.stderr.txt"):
            self.assertTrue((self.tmp / "report" / name).is_file(), name)

    def test_the_set_is_every_pack_and_valid_fixture_validated_with_round_trip_and_full(self) -> None:
        record = self.tmp / "argv.txt"
        self.java.write_text(STUB.replace("answer = plan.get", "open(%r, 'a').write(repr(sys.argv[1:]) + chr(10))\n"
                                          "answer = plan.get" % str(record), 1))
        self.run_gate({"set": {"exit": 0, "names": "auto"}, "bad": REFUSED})
        runs = [eval(line) for line in record.read_text().splitlines()]  # noqa: S307 (our own repr)
        set_run = next(argv for argv in runs if argv.count("--pack") > 1)
        self.assertEqual(set_run[:3], ["-jar", str(self.jar.resolve()), "validate"])
        self.assertIn("--round-trip", set_run)
        self.assertIn("--full", set_run)
        given = sorted(Path(set_run[i + 1]).relative_to(self.repo).as_posix()
                       for i, arg in enumerate(set_run) if arg == "--pack")
        self.assertEqual(given, ["packs/alpha", "packs/beta", "tests/fixtures/valid/example"])
        self.assertTrue(all(argv[2] == "validate" and "--round-trip" in argv and "--full" in argv for argv in runs))

    def test_a_pack_directory_without_a_pack_yaml_cannot_be_left_out_unseen(self) -> None:
        (self.repo / "packs" / "gamma").mkdir()
        (self.repo / "packs" / "gamma" / "pack.yml").write_text("misnamed\n")
        done = self.run_gate({"set": {"exit": 0, "names": "auto"}, "bad": REFUSED})
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("gamma", done.stdout)

    def test_the_set_run_exiting_2_fails_the_gate(self) -> None:
        done = self.run_gate({"set": {"exit": 2, "stderr": "pack-doctor: cannot write the report\n"}, "bad": REFUSED})
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("exited 2", done.stdout)

    def test_the_set_refused_with_the_curation_codes_fails_the_gate(self) -> None:
        done = self.run_gate({"set": {"exit": 1, "names": "auto", "codes": ["artifact_schema_error"]}, "bad": REFUSED})
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("artifact_schema_error", done.stdout)

    def test_an_invalid_fixture_that_passes_fails_the_gate(self) -> None:
        done = self.run_gate({"set": {"exit": 0, "names": "auto"}, "bad": {"exit": 0, "names": "auto"}})
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_the_fixture_is_judged_without_its_expected_code(self) -> None:
        # pack-doctor does not model expected-code, so a fixture carrying it would be red for that file alone.
        record = self.tmp / "seen.txt"
        stub = STUB.replace("answer = plan.get", "open(%r, 'a').write(repr(sorted(os.listdir(packs[0]))) + chr(10)) "
                            "if len(packs) == 1 else None\nanswer = plan.get" % str(record), 1)
        self.java.write_text(stub)
        self.run_gate({"set": {"exit": 0, "names": "auto"}, "default": {"exit": 2}})
        self.assertEqual(record.read_text().strip(), "['pack.yaml']")

    def test_a_report_dir_inside_a_pack_is_refused_before_anything_is_made_there(self) -> None:
        plan_file = self.tmp / "plan.json"
        plan_file.write_text(json.dumps({"set": {"exit": 0, "names": "auto"}, "bad": REFUSED}))
        inside = self.repo / "packs" / "alpha" / "report"
        done = subprocess.run([sys.executable, str(SCRIPT), "--jar", str(self.jar), "--java", str(self.java),
                               "--root", str(self.repo), "--report-dir", str(inside)],
                              capture_output=True, text=True, env=dict(os.environ, STUB_PLAN=str(plan_file)), check=False)
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("must lie outside every pack", done.stdout)
        self.assertFalse(inside.exists())

    def test_a_missing_jar_cannot_run_and_fails(self) -> None:
        self.jar.unlink()
        done = self.run_gate({"set": {"exit": 0, "names": "auto"}})
        self.assertEqual(done.returncode, 2)


class JarScript(unittest.TestCase):
    """The two jar scripts on a release pin, with stand-in git and curl: what they run is what the lock pins."""

    COMMIT = "c" * 40
    # script, the lock key holding its jar's digest, the jar it prints
    SCRIPTS = (("charter_pack_doctor_jar.sh", "pack_doctor_sha256", "pack-doctor-1.0.0.jar"),
               ("charter_service_jar.sh", "jar_sha256", "spec-kitty-charter-service-1.0.0.jar"))
    RELEASE = "https://github.com/open-kitty/spec-kitty-charter/releases/download/service-v1.0.0/"

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "repo"
        (self.repo / "scripts" / "ci").mkdir(parents=True)
        for name in ("charter_pack_doctor_jar.sh", "charter_service_jar.sh", "charter_release_asset.sh", "charter_lock.py"):
            shutil.copy2(ROOT / "scripts" / "ci" / name, self.repo / "scripts" / "ci" / name)
        self.jar_bytes = b"the pinned jar"
        import hashlib
        self.digest = hashlib.sha256(self.jar_bytes).hexdigest()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        # curl writes the served bytes to --output (and may then fail); git ls-remote answers the tag's refs.
        (self.bin / "curl").write_text("#!/bin/sh\necho \"$*\" > \"$URL_LOG.args\"\nwhile [ $# -gt 0 ]; do [ \"$1\" = --output ] && out=\"$2\"; "
                                       "url=\"$1\"; shift; done\necho \"$url\" > \"$URL_LOG\"\n"
                                       "printf %s \"$SERVED\" > \"$out\"\n"
                                       "[ -z \"$CURL_EXIT\" ] || exit \"$CURL_EXIT\"\n")
        # An annotated tag lists its tag object, then its commit as `refs/tags/<tag>^{}`; a lightweight tag only its commit.
        # With GIT_FAILS=n, the first n listings fail as a host that drops the connection would.
        (self.bin / "git").write_text(
            "#!/bin/sh\nt=refs/tags/${TAG:-service-v1.0.0}\n"
            "if [ -n \"$GIT_FAILS\" ]; then n=$(cat \"$URL_LOG.git\" 2>/dev/null || echo 0); echo $((n + 1)) > \"$URL_LOG.git\"; "
            "if [ \"$n\" -lt \"$GIT_FAILS\" ]; then echo 'fatal: unable to access' >&2; exit 128; fi; fi\n"
            "if [ -n \"$TAG_OBJECT\" ]; then printf '%s\\t%s\\n%s\\t%s^{}\\n' \"$TAG_OBJECT\" $t \"$TAGGED\" $t\n"
            "else printf '%s\\t%s\\n' \"$TAGGED\" $t; fi\n")
        for tool in ("curl", "git"):
            (self.bin / tool).chmod(0o755)

    def run_script(self, script: str, key: str, *, digest: str, tagged: str, served: bytes,
                   curl_exit: int = 0, tag_object: str = "", git_fails: int = 0,
                   tag: str = "service-v1.0.0", contract_tag: str = "contract-packs-v1.0.0") -> subprocess.CompletedProcess:
        digests = {"pack_doctor_sha256": "a" * 64, "jar_sha256": "a" * 64, key: digest}
        (self.repo / "charter.lock.yaml").write_text(
            f"commit: {self.COMMIT}\nrelease_tag: {tag}\njar_sha256: {digests['jar_sha256']}\n"
            f"pack_doctor_sha256: {digests['pack_doctor_sha256']}\ncontract_tag: {contract_tag}\n"
            f"contract_sha256: {'b' * 64}\n")
        env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}", TAGGED=tagged, TAG_OBJECT=tag_object,
                   SERVED=served.decode(), URL_LOG=str(self.tmp / "url"), CURL_EXIT=str(curl_exit or ""),
                   GIT_FAILS=str(git_fails or ""), TAG=tag, CHARTER_LS_REMOTE_RETRY_SLEEPS="0 0 0")
        return subprocess.run(["bash", str(self.repo / "scripts" / "ci" / script), str(self.tmp / "work")],
                              capture_output=True, text=True, env=env, check=False)

    def test_a_one_version_release_is_downloaded_from_its_v_tag(self) -> None:
        for script, key, jar in self.SCRIPTS:
            with self.subTest(script=script):
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=self.jar_bytes,
                                       tag="v1.0.0", contract_tag="v1.0.0")
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), [str(self.tmp / "work" / jar)])
                self.assertEqual((self.tmp / "url").read_text().strip(),
                                 self.RELEASE.replace("service-v1.0.0", "v1.0.0") + jar)

    def test_a_tag_listing_that_fails_is_retried_then_fails_closed(self) -> None:
        for script, key, jar in self.SCRIPTS:
            with self.subTest(script=script, fails=3):
                (self.tmp / "url.git").unlink(missing_ok=True)
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=self.jar_bytes,
                                       git_fails=3)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), [str(self.tmp / "work" / jar)])
                self.assertEqual(done.stderr.count("retrying in 0s"), 3)
            with self.subTest(script=script, fails=4):
                (self.tmp / "url.git").unlink(missing_ok=True)
                (self.tmp / "work" / jar).unlink(missing_ok=True)
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=self.jar_bytes,
                                       git_fails=4)
                self.assertEqual(done.returncode, 1)
                self.assertEqual(done.stdout, "")
                self.assertIn("cannot list the tags of open-kitty/spec-kitty-charter after 4 attempts", done.stderr)
                self.assertNotIn("points at", done.stderr)

    def test_a_main_pin_fetches_the_commit_through_the_retried_helper(self) -> None:
        # #523: on a main pin both scripts fetch the pinned commit with fetch_pinned_commit: a failed fetch is retried with
        # backoff, then fails closed before anything is built.
        git = self.tmp / "bin" / "git"
        git.write_text(
            "#!/bin/sh\nwhile [ \"$1\" = -C ] || [ \"$1\" = -c ]; do shift 2; done\n"
            "case \"$1\" in\n  init) mkdir -p \"$2/.git\" ;;\n  rev-parse) exit 1 ;;\n"
            "  fetch) n=$(cat \"$URL_LOG.fetch\" 2>/dev/null || echo 0); echo $((n + 1)) > \"$URL_LOG.fetch\"; "
            "echo 'fatal: unable to access' >&2; exit 128 ;;\nesac\nexit 0\n")
        for script, _key, _jar in self.SCRIPTS:
            with self.subTest(script=script):
                (self.tmp / "url.fetch").unlink(missing_ok=True)
                shutil.rmtree(self.tmp / "work", ignore_errors=True)
                (self.repo / "charter.lock.yaml").write_text(f"commit: {self.COMMIT}\n")
                env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}", URL_LOG=str(self.tmp / "url"),
                           CHARTER_FETCH_RETRY_SLEEPS="0 0")
                done = subprocess.run(["bash", str(self.repo / "scripts" / "ci" / script), str(self.tmp / "work")],
                                      capture_output=True, text=True, env=env, check=False)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertEqual((self.tmp / "url.fetch").read_text().strip(), "3")
                self.assertEqual(done.stderr.count("retrying in 0s"), 2)
                self.assertIn(f"at {self.COMMIT} after 3 attempts; failing closed", done.stderr)
                self.assertNotIn("building", done.stderr)

    def test_the_pinned_jar_is_printed(self) -> None:
        for script, key, jar in self.SCRIPTS:
            with self.subTest(script=script):
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=self.jar_bytes)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout.splitlines(), [str(self.tmp / "work" / jar)])
                # The release of the pinned tag, by name: never a floating "latest".
                self.assertEqual((self.tmp / "url").read_text().strip(), self.RELEASE + jar)
                # Over https only, redirects included: a downgrade to http is never followed.
                arguments = (self.tmp / "url.args").read_text()
                self.assertIn("--proto =https", arguments)
                self.assertIn("--proto-redir =https", arguments)

    def test_a_jar_with_another_digest_is_refused_and_no_path_is_printed(self) -> None:
        for script, key, jar in self.SCRIPTS:
            with self.subTest(script=script):
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=b"some other jar")
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(done.stdout, "")
                self.assertIn("refusing to run it", done.stderr)
                self.assertEqual(list((self.tmp / "work").iterdir()), [])  # the unverified download is gone

    def test_a_failed_download_leaves_nothing_in_the_work_dir(self) -> None:
        for script, key, jar in self.SCRIPTS:
            with self.subTest(script=script):
                done = self.run_script(script, key, digest=self.digest, tagged=self.COMMIT, served=b"half a jar",
                                       curl_exit=22)
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual(done.stdout, "")
                self.assertEqual(list((self.tmp / "work").iterdir()), [])  # neither the jar nor a partial file

    def test_a_tag_that_points_elsewhere_than_the_lock_commit_is_refused(self) -> None:
        other = "d" * 40
        # (what the tag's commit is, the annotated tag object's own sha or "" for a lightweight tag, accepted)
        cases = {"lightweight tag elsewhere": (other, "", False),
                 "annotated tag whose commit is the lock's": (self.COMMIT, other, True),
                 "annotated tag whose object is the lock's sha but whose commit is elsewhere": (other, self.COMMIT, False)}
        for script, key, jar in self.SCRIPTS:
            for name, (tagged, tag_object, accepted) in cases.items():
                with self.subTest(script=script, tag=name):
                    done = self.run_script(script, key, digest=self.digest, tagged=tagged, tag_object=tag_object,
                                           served=self.jar_bytes)
                    if accepted:
                        self.assertEqual(done.returncode, 0, done.stderr)
                        shutil.rmtree(self.tmp / "work")  # the next case starts with an empty work dir
                        continue
                    self.assertNotEqual(done.returncode, 0)
                    self.assertEqual(done.stdout, "")
                    self.assertIn("names two charters", done.stderr)
                    self.assertFalse((self.tmp / "work").exists() and list((self.tmp / "work").iterdir()))  # no download


#: Descriptor ids of the in-test packs below (any well-formed ULID; the packs are judged under their directory names).
BASE_ID, TOP_ID, OTHER_ID = "01M6MF4FV4Y48NTGPEDEG5DQPS", "01M6MF4FV4Y48NTGPEDEG5DQPT", "01M6MF4FV4Y48NTGPEDEG5DQPV"
PARENT_ID, A_ID, B_ID = "01M6MF4FV4Y48NTGPEDEG5DQPW", "01M6MF4FV4Y48NTGPEDEG5DQPX", "01M6MF4FV4Y48NTGPEDEG5DQPY"
#: The artifact files the in-test packs hold, by kind: (path, text), each formatted with the artifact's id (``artifact``).
ARTIFACTS = {
    "directive": ("directives/{slug}.directive.yaml",
                  "id: {id}\nschema_version: '1.0'\ntitle: A rule\nintent: Say what the rule is for.\nenforcement: required\n"),
    "tactic": ("tactics/{slug}.tactic.yaml", "id: {id}\nschema_version: '1.0'\nname: A tactic\nsteps:\n- title: Do the thing\n"),
    "procedure": ("procedures/{slug}.procedure.yaml",
                  "schema_version: '1.0'\nid: {id}\ntitle: A procedure\ndescription: Do things in order.\n"
                  "entry_condition: The work is ready.\nexit_condition: The work is done.\nsteps:\n- title: Do the thing\n"),
    "agent_profile": ("agent_profiles/{slug}.agent.yaml",
                      "profile-id: {id}\nname: Tester\nrole: implementer\npurpose: Tests things.\n"
                      "specialization:\n  primary-focus: tests\n"),
}


def artifact(kind: str, artifact_id: str, extra: str = "") -> dict[str, str]:
    """One file of ``kind`` declaring ``artifact_id``, with ``extra`` YAML appended: ``{path: text}``."""
    path, text = ARTIFACTS[kind]
    return {path.format(slug=artifact_id.lower().replace("_", "-")): text.format(id=artifact_id) + extra}


#: How an agent profile writes each list it names artifacts in (``referencing``): the list's key, and one item.
SOURCES = {"directive-references": "- code: {}\n  name: A rule\n  rationale: Why it applies.\n",
           "collaboration.operating-procedures": "- {}\n",
           "tactic-references": "- id: {}\n  rationale: Why it applies.\n"}
#: The fourth source of ``referencing``: the targets of graph edges from the profile, in its pack's fragment.
EDGE = "graph-edge-target"


class Refused(NamedTuple):
    """A row's expected refusal (``RealPackDoctor.assert_refused``): one problem ``code`` whose detail holds ``detail``,
    with its only violation at ``pointer`` (``violation``'s code when given, which ``says`` it), or none without a
    pointer; ``checks`` is the measured check list when it is not every check (``judge``'s ``expected_checks``)."""

    code: str
    detail: str
    pointer: str | None = None
    violation: str | None = None
    says: str | None = None
    checks: list[str] | None = None


def schema_pass():
    """``validate_pack_schemas`` (the schema pass), imported only where needed: it needs pyyaml and jsonschema."""
    import validate_pack_schemas

    return validate_pack_schemas


@unittest.skipUnless(os.environ.get("PACK_DOCTOR_JAR"), "PACK_DOCTOR_JAR names no pack-doctor jar")
class RealPackDoctor(unittest.TestCase):
    """Against the real jar of the pin (the Charter service validation job sets PACK_DOCTOR_JAR)."""

    FIXTURE = ROOT / "tests" / "fixtures" / "invalid" / "malformed-pack-version"

    checkout: subprocess.CompletedProcess | None = None

    @staticmethod
    def gate(repo: Path) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--jar", os.environ["PACK_DOCTOR_JAR"], "--root", str(repo)],
                              capture_output=True, text=True, check=False)

    @classmethod
    def gate_over_this_checkout(cls) -> subprocess.CompletedProcess:
        if cls.checkout is None:
            cls.checkout = cls.gate(ROOT)
        return cls.checkout

    def test_every_invalid_fixture_is_refused_as_its_expected_code_says(self) -> None:
        # Every fixture (case_variant and pack_version_invalid since #343; the two redefinitions since #459), beside one
        # valid pack so the set passes, and the packs the redefinition fixtures build on, which the gate gives each of
        # them as its dependency closure: general-purpose and its seven members.
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", repo / "packs" / "example-pack")
            for name in ("general-purpose", "foundation", "writing", "testing", "refactoring", "architecture",
                         "analysis-research", "planning-analysis"):
                shutil.copytree(ROOT / "packs" / name, repo / "packs" / name)
            shutil.copytree(ROOT / "tests" / "fixtures" / "invalid", repo / "tests" / "fixtures" / "invalid")
            done = self.gate(repo)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        for fixture in sorted((ROOT / "tests" / "fixtures" / "invalid").iterdir()):
            with self.subTest(fixture=fixture.name):
                self.assertIn(f"ok: pack-doctor refuses invalid fixture {fixture.name} as expected "
                              f"({gate.expected_pack_doctor(fixture)})", done.stdout)

    def test_the_set_report_is_clean_and_ran_every_check(self) -> None:
        # Formerly test_the_set_report_parses_and_holds_only_the_curation_codes, which allowed the curation's codes
        # (#345 item 7, #350) until the curation landed. At acb4b140 the set has no problem at all (NFR-001).
        packs = gate.pack_dirs(ROOT / "packs") + gate.pack_dirs(ROOT / "tests" / "fixtures" / "valid")
        with tempfile.TemporaryDirectory() as tmp:
            result = gate.run(gate.java_command(None), Path(os.environ["PACK_DOCTOR_JAR"]), packs,
                              Path(tmp) / "packs.yaml")
        self.assertEqual(result.exit_code, 0, result.stderr[-2000:])
        self.assertIsNotNone(result.report)
        self.assertEqual(gate.report_faults(result), [])
        self.assertEqual(result.report["checks"], ALL_CHECKS)
        self.assertNotIn("skipped", result.report)
        self.assertEqual(gate.codes(result.report), set(), gate.problem_lines(result.report)[:20])

    def test_the_gate_passes_this_checkout(self) -> None:
        done = self.gate_over_this_checkout()
        self.assertEqual(done.returncode, 0, done.stdout[-4000:])

    def run_with_stray(self, name: str) -> subprocess.CompletedProcess[str]:
        """The gate over one valid pack holding one stray file ``name``, with the invalid fixture it needs to run."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            pack = repo / "packs" / "example-pack"
            shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
            (pack / name).write_text("a maintainer's note\n", encoding="utf-8")
            shutil.copytree(self.FIXTURE, repo / "tests" / "fixtures" / "invalid" / "malformed-pack-version")
            return subprocess.run([sys.executable, str(SCRIPT), "--jar", os.environ["PACK_DOCTOR_JAR"],
                                   "--root", str(repo)], capture_output=True, text=True, check=False)

    def test_a_stray_note_and_an_unmodelled_stray_file_pass_as_notices(self) -> None:
        # Operator ruling on #331: a stray file warns, never fails. At the pinned charter (spec-kitty-charter#631 is in
        # acb4b140, as it was in f6f21e4c) the round trip skips the files the store does not hold, so notes.txt passes
        # too, as a file_not_held notice, where the pin before f6f21e4c refused it as round_trip_red.
        for name in ("notes.md", "notes.txt"):
            with self.subTest(name=name):
                done = self.run_with_stray(name)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertNotIn("round_trip_red", done.stdout)
        stray = self.run_with_stray("notes.txt")
        self.assertIn("file_not_held", stray.stdout)
        self.assertIn("notes.txt", stray.stdout)

    # ------------------------------------------------------------------ WP10: the retired rules, proven against the jar
    # (#346, #348, C-003). Each Python rule retired from validate_pack_schemas.py is paired with an in-test pack that this
    # jar refuses with the charter's code, beside the same pack without the defect, which it accepts. A rule #348 lists
    # that the jar does not fire stays in Python; its test here pins that answer, so a pin whose pack-doctor starts
    # judging it turns red and says the Python copy can go. A recorded out-of-map addition of WP10.

    def scratch(self) -> Path:
        """A temporary directory for this test, made on first use and removed after it."""
        if not hasattr(self, "root"):
            temporary = tempfile.TemporaryDirectory()
            self.addCleanup(temporary.cleanup)
            self.root = Path(temporary.name)
        return self.root

    def pack(self, name: str, pack_id: str, files: dict[str, str], depends_on: tuple[str, ...] = (),
             level: str = "org", parent_pack: str | None = None) -> Path:
        """``root/<case>/<name>``: a well-formed pack labelled ``level`` (varied to show the label changes nothing)
        holding ``files``, with an empty graph unless they give one, depending on ``depends_on`` and naming ``parent_pack`` as its parent when given."""
        descriptor = (f"schema_version: '2.0'\npack_id: {pack_id}\npack_version: 1.0.0\nname: {name}\n"
                      f"pack_level: {level}\npack_drg: drg/fragment.yaml\n")
        if parent_pack:
            descriptor += f"parent_pack: {parent_pack}\n"
        if depends_on:
            descriptor += "depends_on:\n" + "".join(f"- pack_id: {dep}\n  range: '>=1.0,<2'\n" for dep in depends_on)
        pack = self.scratch() / self.case / name
        for relative, text in {"pack.yaml": descriptor, "drg/fragment.yaml": "nodes: []\nedges: []\n", **files}.items():
            (pack / relative).parent.mkdir(parents=True, exist_ok=True)
            (pack / relative).write_text(text, encoding="utf-8")
        return pack

    def judge(self, case: str, build, expected_checks: list[str] | None = None) -> dict:
        """The report of ``pack-doctor validate --round-trip --full`` over the packs ``build()`` makes under ``case``.

        It ran every check, nothing skipped, unless ``expected_checks`` names the checks the measured answer runs (a pack
        refused at PACK runs PACK and ROUND_TRIP): then it ran exactly those, and skipped every other one, by name."""
        self.case = case
        packs = build()
        result = gate.run(gate.java_command(None), Path(os.environ["PACK_DOCTOR_JAR"]), packs, self.scratch() / f"{case}.yaml")
        self.assertIn(result.exit_code, (0, 1), result.stderr[-2000:])
        self.assertIsNotNone(result.report, result.stderr[-2000:])
        self.assertEqual(gate.report_faults(result), [])
        if expected_checks is None:
            self.assertEqual(result.report["checks"], ALL_CHECKS, result.report.get("skipped"))  # nothing skipped: judged
            self.assertNotIn("skipped", result.report)
        else:
            self.assertEqual(result.report["checks"], expected_checks, result.report.get("skipped"))
            skipped = [entry["check"] for entry in result.report.get("skipped") or []]
            self.assertEqual(skipped, [check for check in ALL_CHECKS if check not in expected_checks
                                       and check not in ("PACK", "ROUND_TRIP")])
        return result.report

    def assert_clean(self, report: dict) -> None:
        self.assertEqual(report["problems"], [], gate.problem_lines(report))
        self.assertEqual(report["summary"]["exit_code"], 0)

    def assert_refused(self, report: dict, code: str, detail: str, pointer: str | None = None,
                       violation: str | None = None) -> None:
        """Exactly one problem, ``code``, whose detail holds ``detail``; given ``pointer``, its only violation is at it,
        with the problem's own code, or with ``violation`` when the problem wraps another (``validation_failed``)."""
        problems = [p for p in report["problems"] if p.get("code") == code]
        self.assertEqual(len(problems), 1, gate.problem_lines(report))
        self.assertEqual(len(report["problems"]), 1, gate.problem_lines(report))  # caused by the defect alone
        self.assertIn(detail, problems[0]["detail"])
        if pointer is not None:
            self.assertEqual([(v["code"], v["pointer"]) for v in problems[0]["violations"]], [(violation or code, pointer)],
                             gate.problem_lines(report))
        else:  # a REFERENCES or RELATIONS problem is one fault, its detail's: it wraps no other
            self.assertEqual(problems[0].get("violations") or [], [], gate.problem_lines(report))
        self.assertEqual(report["summary"]["exit_code"], 1)

    # ------------------------------------------------------------------ #346: the preset rules of cross_pack_violations

    def preset_pack(self, items: str) -> list[Path]:
        return [self.pack("a", BASE_ID, {
            **artifact("directive", "D_001"),
            "drg/fragment.yaml": "nodes:\n- {id: D_001, kind: directives, title: A rule, body_path: directives/d.directive.yaml}\n"
                                 "- {id: NODE_ONLY, kind: directives, title: Only a node}\nedges: []\n",
            "presets/p.yaml": f"schema_version: '1.0'\nid: p\ndescription: A preset.\nactivated_directives:\n{items}",
        })]

    def test_a_preset_item_no_pack_of_its_closure_declares_is_preset_item_undeclared(self) -> None:
        self.assert_clean(self.judge("declared", lambda: self.preset_pack("- id: D_001\n- id: NODE_ONLY\n")))
        self.assert_refused(self.judge("undeclared", lambda: self.preset_pack("- id: D_001\n- id: NOWHERE\n")),
                            "preset_item_undeclared", "activates directive:NOWHERE",
                            "presets/p.yaml#/activated_directives/1")

    def test_a_must_have_item_no_pack_of_its_closure_holds_as_a_file_is_preset_item_not_held(self) -> None:
        self.assert_clean(self.judge("held", lambda: self.preset_pack("- {id: D_001, must_have: true}\n")))
        self.assert_refused(self.judge("not-held", lambda: self.preset_pack("- {id: NODE_ONLY, must_have: true}\n")),
                            "preset_item_not_held", "requires directive:NODE_ONLY (must_have)",
                            "presets/p.yaml#/activated_directives/0")

    # ------------------------------------------------------------------ the target parts of prompt_fragment_composition

    def enhanced(self, step: str = "specify", prompt: bool = True, slot: str = "x:block",
                 prompt_path: bool = True) -> list[Path]:
        """``base`` defines mission type ``dev`` with step ``specify`` (writing its ``prompt_path`` when ``prompt_path``);
        ``top`` depends on it and enhances ``step``."""
        written = "  prompt_path: steps/specify.prompt.md\n" if prompt_path else ""
        files = {
            "missions/dev/dev.mission-type.yaml": "schema_version: '1.0'\nid: dev\ntitle: Dev\ndescription: Develop.\n"
                                                  f"steps:\n- id: specify\n  title: Specify\n{written}",
            "drg/fragment.yaml": "nodes:\n- {id: dev, kind: mission_types, title: Dev, body_path: missions/dev/dev.mission-type.yaml}\n"
                                 "- {id: dev/specify, kind: actions, title: Specify}\n"
                                 "edges:\n- {source: 'mission_type:dev', target: 'action:dev/specify', relation: requires}\n",
        }
        if prompt:
            files["missions/dev/steps/specify.prompt.md"] = "# Specify\n\n<!-- x:block:start -->\n<!-- x:block:end -->\n"
        base = self.pack("base", BASE_ID, files)
        top = self.pack("top", TOP_ID, {
            "missions/dev/enhancements/enh.step-enhancement.yaml":
                f"schema_version: '1.0'\nid: enh\nprompt_fragments:\n- slot: '{slot}'\n  path: enh.prompt-fragment.md\n",
            "missions/dev/enhancements/enh.prompt-fragment.md": "# Guidance\n\nDo the thing.\n",
            "drg/fragment.yaml": "nodes:\n- {id: enh, kind: step_enhancements, title: Enh, "
                                 "body_path: missions/dev/enhancements/enh.step-enhancement.yaml}\n"
                                 f"edges:\n- {{source: 'step_enhancement:enh', target: 'base::action:dev/{step}', relation: enhances}}\n",
        }, depends_on=(BASE_ID,))
        return [base, top]

    def test_an_enhancement_whose_target_step_does_not_exist_is_pack_reference_artifact_missing(self) -> None:
        self.assert_clean(self.judge("step", self.enhanced))
        self.assert_refused(self.judge("no-step", lambda: self.enhanced(step="gone")),
                            "pack_reference_artifact_missing", "enhances `base::action:dev/gone`")
        # A target qualified with a pack outside top's depends_on closure.
        def elsewhere() -> list[Path]:
            base, top = self.enhanced()
            enhancement = top / "drg" / "fragment.yaml"
            enhancement.write_text(enhancement.read_text(encoding="utf-8").replace("base::", "other::"), encoding="utf-8")
            return [base, top, self.pack("other", OTHER_ID, {})]
        self.assert_refused(self.judge("other-pack", elsewhere), "pack_reference_pack_missing", "other::action:dev/specify")

    def test_a_target_step_whose_prompt_cannot_be_read_is_artifact_schema_error(self) -> None:
        report = self.judge("no-prompt-yet", self.enhanced)
        self.assert_clean(report)
        # The target's own pack is refused at PACK, so CLOSURE, REFERENCES and RELATIONS are skipped for the set: the answer.
        report = self.judge("no-prompt", lambda: self.enhanced(prompt=False), expected_checks=["PACK", "ROUND_TRIP"])
        self.assertEqual(report["summary"]["exit_code"], 1)
        violations = [(v["code"], v["pointer"], v["detail"]) for p in report["problems"] for v in p.get("violations") or []]
        self.assertEqual(violations, [("artifact_schema_error", "missions/dev/dev.mission-type.yaml",
                                       "missions/dev/dev.mission-type.yaml: step 'specify' names steps/specify.prompt.md: missing")],
                         gate.problem_lines(report))  # caused by the missing prompt alone
        self.assertEqual(len(report["problems"]), 1, gate.problem_lines(report))

    def test_a_target_step_without_a_prompt_path_is_left_to_open_packs(self) -> None:
        # A step that writes no prompt_path has no prompt (the pinned mission-type schema derives none), so the jar
        # accepts a fragment aimed at it, with or without a file at steps/specify.prompt.md. Only the C38 house rule of
        # validate_pack_schemas.py refuses it (prompt_slot_missing), so that rule must not fall back to a default path.
        for case, prompt in (("no-prompt-path", False), ("no-prompt-path-file-beside", True)):
            with self.subTest(case):
                self.assert_clean(self.judge(case, lambda: self.enhanced(prompt=prompt, prompt_path=False)))
                packs = [self.scratch() / case / "base", self.scratch() / case / "top"]
                self.assertEqual(schema_pass().prompt_fragment_composition_violations(packs), [
                    "top/missions/dev/enhancements/enh.step-enhancement.yaml: prompt_slot_missing at "
                    "/prompt_fragments/0/slot: target 'base::action:dev/specify' declares no slot 'x:block'"])

    def test_an_undeclared_prompt_slot_is_left_to_open_packs(self) -> None:
        # The house rule (C38): the charter refuses an undeclared slot only for a stored activation that has it in force.
        self.assert_clean(self.judge("no-slot", lambda: self.enhanced(slot="x:other")))

    # ------------------------------------------------------------------ unlisted_constituents: retired (decision 01M8BMA8)

    ANTI_PATTERN = ("schema_version: '1.0'\nid: secret-in-repo\ntitle: A secret in the repository\n"
                    "description: Credentials committed beside the code.\nseverity: breaking\n"
                    "bad_example: An API key in config.yaml.\n")

    def anti_patterned(self, listed: bool) -> list[Path]:
        """The valid example pack with an anti-pattern file and its node, its manifest stamped as the charter derives it
        (content hashes of the bytes, manifest_hash of the RFC 8785 JSON), listing the anti-pattern when ``listed``."""
        pack = self.scratch() / self.case / "example-pack"
        shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
        path = "anti_patterns/secret-in-repo.anti-pattern.yaml"
        (pack / path).parent.mkdir()
        (pack / path).write_text(self.ANTI_PATTERN, encoding="utf-8")
        fragment = pack / "drg" / "fragment.yaml"
        fragment.write_text(fragment.read_text(encoding="utf-8").replace(
            "edges:\n", f"- id: secret-in-repo\n  kind: anti_patterns\n  title: A secret\n  body_path: {path}\nedges:\n", 1),
            encoding="utf-8")
        yaml = schema_pass().yaml
        manifest = yaml.safe_load((pack / "pack-manifest.yaml").read_text(encoding="utf-8"))
        del manifest["manifest_hash"]
        if listed:
            digest = hashlib.sha256((pack / path).read_bytes()).hexdigest()
            manifest["constituents"].append({"kind": "anti_pattern", "id": "secret-in-repo", "path": path, "content_hash": digest})
        canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        manifest = {"schema_version": manifest.pop("schema_version"),
                    "manifest_hash": hashlib.sha256(canonical).hexdigest(), **manifest}
        (pack / "pack-manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
        return [pack]

    def test_an_anti_pattern_file_the_manifest_does_not_list_is_manifest_membership(self) -> None:
        # The retired Python unlisted_constituents (#182) is a strict subset of pack-doctor's manifest_membership, which
        # compares the manifest's lists with those derived from the files the pack holds (decision 01M8BMA8). An
        # anti-pattern file is a constituent (#348 (f), T050), so a manifest that leaves it out is refused here.
        self.assert_clean(self.judge("anti-pattern-listed", lambda: self.anti_patterned(listed=True)))
        report = self.judge("anti-pattern-unlisted", lambda: self.anti_patterned(listed=False))
        self.assertEqual([(p["code"], [(v["code"], v["pointer"], v["detail"]) for v in p["violations"]]) for p in report["problems"]],
                         [("validation_failed", [("manifest_membership", "pack-manifest.yaml",
                                                  "pack-manifest.yaml: leaves out constituent anti_pattern:secret-in-repo at "
                                                  "anti_patterns/secret-in-repo.anti-pattern.yaml, which the pack holds")])])
        self.assertEqual(report["summary"]["exit_code"], 1)
        # The retired Python membership rule also refused a listed file the pack does not hold, and an entry listed
        # twice (landing review): both are manifest_membership's too.
        directive = "directive:EXAMPLE_001_SECRET_HANDLING at directives/example-001-secret-handling.directive.yaml"
        for case, detail in (("listed-not-held", f"lists constituent {directive}, which the pack does not hold"),
                             ("listed-twice", f"lists constituent {directive} twice")):
            with self.subTest(case):
                def broken(case: str = case) -> list[Path]:
                    pack = self.scratch() / case / "example-pack"
                    shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
                    if case == "listed-not-held":
                        (pack / "directives" / "example-001-secret-handling.directive.yaml").unlink()
                    else:
                        yaml = schema_pass().yaml
                        manifest = yaml.safe_load((pack / "pack-manifest.yaml").read_text(encoding="utf-8"))
                        manifest["constituents"].append(dict(manifest["constituents"][0]))
                        (pack / "pack-manifest.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False), encoding="utf-8")
                    return [pack]
                report = self.judge(case, broken)
                violations = [(v["code"], v["detail"]) for p in report["problems"] for v in p.get("violations") or []]
                self.assertIn(("manifest_membership", f"pack-manifest.yaml: {detail}"), violations, gate.problem_lines(report))
                self.assertEqual(report["summary"]["exit_code"], 1)

    def test_a_graph_node_no_file_declares_is_left_to_open_packs(self) -> None:
        # The kept unlisted_nodes (decision 01M8BMA8): manifest_membership derives its lists from the files the pack
        # holds, so a tactic node that no file declares is not in them and the jar accepts the pack. Only the schema
        # pass names it. When this fails, the pinned pack-doctor judges it: retire unlisted_nodes.
        def ghost() -> list[Path]:
            pack = self.scratch() / self.case / "example-pack"
            shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
            fragment = pack / "drg" / "fragment.yaml"
            fragment.write_text(fragment.read_text(encoding="utf-8").replace(
                "edges:\n", "- id: ghost\n  kind: tactics\n  title: A ghost\nedges:\n", 1), encoding="utf-8")
            return [pack]
        self.assert_clean(self.judge("ghost", ghost))
        pack = self.scratch() / "ghost" / "example-pack"
        manifest = schema_pass().yaml.safe_load((pack / "pack-manifest.yaml").read_text(encoding="utf-8"))
        contract = schema_pass().contract_for(None)
        # The production call shape (validate_pack): the files the pack holds are passed, and still hold no ghost.
        self.assertEqual(schema_pass().unlisted_nodes(manifest, schema_pass().declared_nodes(pack),
                                                     schema_pass().held_artifacts(pack, contract)), ["tactic:ghost"])

    # ------------------------------------------------------------------ the missing manifest: a house rule (decision 01M8HRXNHS6BR5NMN4JDW7FC7X)

    def test_a_pack_without_a_manifest_is_left_to_open_packs(self) -> None:
        # The charter treats the manifest as optional (WholePackStore.LoadedPack holds an Optional one, empty when the pack
        # has none), so the jar accepts the valid example pack with its pack-manifest.yaml deleted, and its remediate
        # writes one. Only the schema pass refuses the pack. When this fails, the pinned pack-doctor requires a manifest:
        # retire the house rule in validate_pack.
        def bare() -> list[Path]:
            pack = self.scratch() / self.case / "example-pack"
            shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
            (pack / "pack-manifest.yaml").unlink()
            return [pack]
        self.assert_clean(self.judge("no-manifest", bare))
        pack = self.scratch() / "no-manifest" / "example-pack"
        report = schema_pass().validate_pack(pack, schema_pass().contract_for(None))
        self.assertEqual(report.violations, [f"example-pack/pack-manifest.yaml: missing: a pack carries the manifest the "
                                             f"charter derives; run `pack-doctor remediate {pack}` to write it"])

    # ------------------------------------------------------------------ the references a profile or an edge writes
    # pack-doctor judges an agent profile's references at REFERENCES, as it judges a graph edge's endpoints (charter
    # docs/guides/check-packs.md, "The references"), so this repository keeps no Python copy of those rules.

    def holding(self, name: str, pack_id: str, files: dict[str, str] | None = None, **descriptor) -> Path:
        """``self.pack(name, ...)`` holding one artifact of each kind a profile names: the directive ``<N>_001`` (``N``
        the name's first letter, upper-cased), the tactic ``<name>-tactic`` and the procedure ``<name>-procedure``."""
        held = {**artifact("directive", f"{name[0].upper()}_001"), **artifact("tactic", f"{name}-tactic"),
                **artifact("procedure", f"{name}-procedure")}
        return self.pack(name, pack_id, {**held, **(files or {})}, **descriptor)

    def referencing(self, source: str, references) -> list[Path]:
        """``base``, ``other`` and ``top``, each ``holding`` its artifacts; ``top`` depends on ``base`` (not on ``other``)
        and holds the profile ``tester``, which writes ``references`` in the list ``source`` names (``SOURCES``), or,
        for ``EDGE``, the fragment of ``top`` has a ``requires`` edge from the profile to each. ``references`` is a
        tuple of references, or a string written whole as the list's value. When a reference names the pack
        ``parent``, it is made too, and ``top`` names it as its ``parent_pack``, never in ``depends_on``."""
        packs = [self.holding("base", BASE_ID), self.holding("other", OTHER_ID)]
        parent = any(str(reference).startswith("parent::") for reference in references) \
            if not isinstance(references, str) else False
        if parent:
            packs.append(self.holding("parent", PARENT_ID))
        lists, edges = "", ""
        if source == EDGE:
            edges = "".join(f"- {{source: 'agent_profile:tester', target: '{reference}', relation: requires}}\n"
                            for reference in references)
        else:
            value = references if isinstance(references, str) else \
                "\n" + "".join(SOURCES[source].format(reference) for reference in references)
            key, _, inner = source.partition(".")
            lists = f"{key}:\n  {inner}:{textwrap.indent(value, '  ')}" if inner else f"{key}: {value}"
            lists = lists if lists.endswith("\n") else lists + "\n"
        fragment = ("nodes:\n- {id: tester, kind: agent_profiles, title: Tester, body_path: agent_profiles/tester.agent.yaml}\n"
                    + (f"edges:\n{edges}" if edges else "edges: []\n"))
        top = self.holding("top", TOP_ID, {**artifact("agent_profile", "tester", lists), "drg/fragment.yaml": fragment},
                           depends_on=(BASE_ID,), parent_pack=PARENT_ID if parent else None)
        return [*packs, top]

    def test_agent_profile_references_are_judged_by_pack_doctor(self) -> None:
        # Formerly test_pack_doctor_does_not_yet_judge_agent_profile_references, which pinned the f6f21e4c jar's
        # acceptance of every row. At the pin pack-doctor judges a profile's references as it judges a graph edge's
        # endpoints (#348, #356 item 4; ADR-0064 decision 11), so the schema pass keeps no copy of these rules.
        # One table of (case, source, references, expected), driven through referencing(); a row's expected is None when
        # the set is clean. The first row of each source writes every correct form on one profile: the same packs'
        # positive control for that source's refusals.
        def unqualified(reference: str) -> Refused:  # bare, and held only by base, another pack of the closure
            return Refused("pack_reference_unqualified", f"writes the bare reference `{reference}`, which resolves only "
                                                         f"in pack `base` ({BASE_ID}); a cross-pack reference is written "
                                                         "pack-qualified")

        def pack_missing(reference: str) -> Refused:  # qualified with a pack outside top's depends_on closure
            return Refused("pack_reference_pack_missing", f"writes the reference `{reference}`, but the compose holds no "
                                                          "pack named `other`")

        def artifact_missing(reference: str) -> Refused:  # qualified with base, which does not hold it
            kind_and_id = reference.split("::", 1)[1]
            return Refused("pack_reference_artifact_missing", f"writes the reference `{reference}`, but pack `base` "
                                                              f"({BASE_ID}) does not hold `{kind_and_id}`")

        def schema_error(pointer: str, says: str) -> Refused:  # refused at PACK: CLOSURE, REFERENCES, RELATIONS skipped
            return Refused("validation_failed", f"1 fault(s), the first at {pointer}", pointer=pointer,
                           violation="artifact_schema_error", says=says, checks=["PACK", "ROUND_TRIP"])

        operating = "collaboration.operating-procedures"
        table = (
            ("directive-references-clean", "directive-references",
             ("base::B_001", "base::directive:B_001", "T_001", "directive:T_001"), None),
            ("held-only-by-another", "directive-references", ("B_001",), unqualified("directive:B_001")),
            ("outside-the-closure", "directive-references", ("other::O_001",), pack_missing("other::directive:O_001")),
            # US4 scenario 2: parent is in top's closure through parent_pack, but outside its depends_on closure.
            ("outside-the-closure-parent-pack", "directive-references", ("parent::P_001",),
             Refused("pack_reference_pack_missing", f"writes the reference `parent::directive:P_001`, but pack `parent` "
                                                    f"({PARENT_ID}) is outside its depends_on closure")),
            ("not-held-by-the-named-pack", "directive-references", ("base::B_404",),
             artifact_missing("base::directive:B_404")),
            # FR-008, open-kitty/spec-kitty-charter#685: a bare reference no pack holds, and a reference qualified with
            # the profile's own pack, are accepted (the house rules that refused them retire by operator ruling
            # 01M8M3NHYPEKR3B1NMKQ0C0SPE). The sibling base::B_404 on the same profile is refused, and it is the only
            # problem, so the reference under test is judged and accepted. A REFERENCES problem carries no pointer at
            # this pin (one problem per reference, no violation), so the detail names the sibling's reference.
            ("held-by-no-pack", "directive-references", ("NOWHERE_001", "base::B_404"),
             artifact_missing("base::directive:B_404")),
            ("own-pack-qualifier", "directive-references", ("top::T_001", "base::B_404"),
             artifact_missing("base::directive:B_404")),
            # The same acceptance for a bare reference held only by a pack outside top's depends_on closure: O_001 is
            # held by other, which top does not depend on, and the jar accepts it (open-kitty/spec-kitty-charter#685;
            # ruling 01M8SJ36Y18B648M35W63E3MEB extends 01M8M3NHYPEKR3B1NMKQ0C0SPE to this case). The sibling
            # base::B_404 is again the only problem.
            ("held-only-outside-the-closure", "directive-references", ("O_001", "base::B_404"),
             artifact_missing("base::directive:B_404")),
            # The control kept from the old test: the jar reads the profile file, since a value that is not a list is
            # refused there, at PACK.
            ("not-a-list", "directive-references", "5",
             schema_error("agent_profiles/tester.agent.yaml#/directive-references",
                          "agent_profiles/tester.agent.yaml directive-references: expected a list")),
            (f"{EDGE}-clean", EDGE,
             ("base::directive:B_001", "directive:T_001", "base::tactic:base-tactic", "procedure:top-procedure"), None),
            ("edge-held-only-by-another", EDGE, ("directive:B_001",), unqualified("directive:B_001")),
            ("edge-outside-the-closure", EDGE, ("other::directive:O_001",), pack_missing("other::directive:O_001")),
            ("edge-not-held", EDGE, ("base::directive:B_404",), artifact_missing("base::directive:B_404")),
            # US4 scenario 4: the four refusals on two more lists, each read on its own path.
            (f"{operating}-clean", operating,
             ("base::base-procedure", "base::procedure:base-procedure", "top-procedure", "procedure:top-procedure"), None),
            ("procedure-held-only-by-another", operating, ("base-procedure",), unqualified("procedure:base-procedure")),
            ("procedure-outside-the-closure", operating, ("other::other-procedure",),
             pack_missing("other::procedure:other-procedure")),
            ("procedure-not-held-by-the-named-pack", operating, ("base::nowhere-procedure",),
             artifact_missing("base::procedure:nowhere-procedure")),
            ("procedure-outside-the-closure-parent-pack", operating, ("parent::parent-procedure",),
             Refused("pack_reference_pack_missing", "writes the reference `parent::procedure:parent-procedure`, but pack "
                                                    f"`parent` ({PARENT_ID}) is outside its depends_on closure")),
            ("tactic-references-clean", "tactic-references",
             ("base::base-tactic", "base::tactic:base-tactic", "top-tactic", "tactic:top-tactic"), None),
            ("tactic-held-only-by-another", "tactic-references", ("base-tactic",), unqualified("tactic:base-tactic")),
            ("tactic-outside-the-closure", "tactic-references", ("other::other-tactic",),
             pack_missing("other::tactic:other-tactic")),
            ("tactic-not-held-by-the-named-pack", "tactic-references", ("base::nowhere-tactic",),
             artifact_missing("base::tactic:nowhere-tactic")),
            ("tactic-outside-the-closure-parent-pack", "tactic-references", ("parent::parent-tactic",),
             Refused("pack_reference_pack_missing", "writes the reference `parent::tactic:parent-tactic`, but pack "
                                                    f"`parent` ({PARENT_ID}) is outside its depends_on closure")),
            # FR-009: a short code is no directive id, so the schema refuses it at PACK. The set has no foundation pack,
            # so base::003 stands in for the qualified form.
            ("short-code", "directive-references", ("'003'",),
             schema_error("agent_profiles/tester.agent.yaml#/directive-references/0/code",
                          "agent_profiles/tester.agent.yaml: 'code' does not match its pattern")),
            ("qualified-short-code", "directive-references", ("base::003",),
             schema_error("agent_profiles/tester.agent.yaml#/directive-references/0/code",
                          "agent_profiles/tester.agent.yaml: 'code' does not match its pattern")),
        )
        for case, source, references, expected in table:
            with self.subTest(case):
                report = self.judge(case, lambda: self.referencing(source, references),
                                    expected_checks=expected.checks if expected else None)
                if expected is None:
                    self.assert_clean(report)
                    continue
                self.assert_refused(report, expected.code, expected.detail, expected.pointer, expected.violation)
                if case in ("held-by-no-pack", "own-pack-qualifier", "held-only-outside-the-closure"):  # FR-008: the reference under test is in no problem
                    # By its id alone: the jar writes a reference in its long form (top::directive:T_001).
                    self.assertNotIn(references[0].rpartition("::")[2], json.dumps(report["problems"]))
                if expected.says is not None:
                    self.assertEqual([v["detail"] for v in report["problems"][0]["violations"]], [expected.says])

    # ------------------------------------------------------------------ RELATIONS: specializes_from cycles (FR-010)

    def specializing(self, name: str, pack_id: str, profiles: tuple[str, ...], edges: tuple[tuple[str, str], ...]) -> Path:
        """A pack holding ``profiles`` (each with its graph node) and a ``specializes_from`` edge from each
        ``(profile, endpoint)`` of ``edges``."""
        files: dict[str, str] = {}
        for profile in profiles:
            files.update(artifact("agent_profile", profile))
        nodes = "".join(f"- {{id: {profile}, kind: agent_profiles, title: {profile}, "
                        f"body_path: agent_profiles/{profile}.agent.yaml}}\n" for profile in profiles)
        written = "".join(f"- {{source: 'agent_profile:{profile}', target: '{endpoint}', relation: specializes_from}}\n"
                          for profile, endpoint in edges)
        files["drg/fragment.yaml"] = f"nodes:\n{nodes}" + (f"edges:\n{written}" if written else "edges: []\n")
        return self.pack(name, pack_id, files)

    def test_a_specializes_from_cycle_within_one_closure_is_specialization_cycle(self) -> None:
        # US4 scenario 6. One pack holds both profiles: a pack cannot qualify a reference into a pack that depends on it,
        # so a cycle split across two packs is refused at REFERENCES before RELATIONS judges it (ic03).
        opening = ("amy", "agent_profile:bob")
        self.assert_clean(self.judge("no-closing-edge", lambda: [self.specializing("a", A_ID, ("amy", "bob"), (opening,))]))
        report = self.judge("cycle", lambda: [self.specializing("a", A_ID, ("amy", "bob"),
                                                                (opening, ("bob", "agent_profile:amy")))])
        self.assert_refused(report, "specialization_cycle",
                            "specializes_from edges among agent profiles form a cycle: amy -> bob -> amy")

    def test_a_specializes_from_cycle_across_closures_passes_because_an_unheld_bare_endpoint_does(self) -> None:
        # US4 scenario 7, citing open-kitty/spec-kitty-charter#685. Packs a and b are never in one closure; their
        # profiles specialize each other with bare endpoints, a cycle only when ids are pooled unqualified. The set
        # passes with RELATIONS run, but not because the charter judged a cycle and tolerated it: from each root the
        # other pack's profile is not in the closure, so the bare endpoint names nothing that root holds, and the pinned
        # charter accepts an unheld bare endpoint whatever the relation (the DIV-007 family, which #685 asks about).
        # A qualified endpoint is refused at REFERENCES first (pack_reference_pack_missing), so a cycle across
        # closures cannot be written in a form RELATIONS judges. The control beside it is a dangling specialization
        # with no cycle: a charter that starts refusing unheld bare endpoints turns both red together.
        report = self.judge("across-closures", lambda: [
            self.specializing("a", A_ID, ("amy",), (("amy", "agent_profile:bob"),)),
            self.specializing("b", B_ID, ("bob",), (("bob", "agent_profile:amy"),))])
        self.assertIn("RELATIONS", report["checks"])
        self.assert_clean(report)
        dangling = self.judge("dangling-specialization", lambda: [
            self.specializing("a", A_ID, ("amy",), (("amy", "agent_profile:nobody"),))])
        self.assertIn("RELATIONS", dangling["checks"])
        self.assert_clean(dangling)

    # ------------------------------------------------------------------ the house rules: left to open-packs

    def test_house_rules_are_left_to_open_packs(self) -> None:
        # The four house rules the schema pass keeps, each with a tripwire here: when one fails, the pinned pack-doctor
        # judges that rule, and the Python copy can go. Three stand on their own above:
        # test_an_undeclared_prompt_slot_is_left_to_open_packs (the C38 slot),
        # test_a_graph_node_no_file_declares_is_left_to_open_packs (unlisted_nodes, decision 01M8BMA8) and
        # test_a_pack_without_a_manifest_is_left_to_open_packs (the missing manifest, decision 01M8HRXNHS6BR5NMN4JDW7FC7X).
        # The fourth is this one. The fifth, an id re-declared at another level, is the charter's now: see
        # test_a_bare_redefinition_is_the_charters below.
        def bare_endpoint() -> list[Path]:  # DIV-007: a bare endpoint no pack resolves
            return [self.pack("top", TOP_ID, {
                **artifact("directive", "T_001"),
                "drg/fragment.yaml": "nodes:\n- {id: T_001, kind: directives, title: T, body_path: directives/t-001.directive.yaml}\n"
                                     "edges:\n- {source: 'directive:T_001', target: 'directive:NOWHERE', relation: requires}\n"})]

        self.assert_clean(self.judge("bare-endpoint-no-pack-resolves", bare_endpoint))

    def test_a_bare_redefinition_is_the_charters(self) -> None:
        # The tripwire of the retired level house rule (ADR-0053 decision 6), inverted (#459). It asserted that pack-doctor
        # accepted an id re-declared by a pack of another level, so the Python copy had to stay. Under charter ADR-0095
        # (S2) the labels decide nothing, and `top`, which builds on `base` and holds its id with no overrides entry, is a
        # bare redefinition: pack-doctor refuses it pack_sibling_conflict, so the Python copy went.
        def redeclared() -> list[Path]:
            return [self.pack("base", BASE_ID, artifact("directive", "B_001"), level="built-in"),
                    self.pack("top", TOP_ID, artifact("directive", "B_001"), depends_on=(BASE_ID,))]

        self.case = "bare-redefinition"
        packs = redeclared()
        result = gate.run(gate.java_command(None), Path(os.environ["PACK_DOCTOR_JAR"]), packs,
                          self.scratch() / f"{self.case}.yaml")
        self.assertEqual(result.exit_code, 1, result.stderr[-2000:])
        self.assertEqual(gate.report_faults(result), [])
        self.assertIn("pack_sibling_conflict", gate.codes(result.report), gate.problem_lines(result.report))
        self.assertEqual(result.report["summary"]["exit_code"], 1)

    # ------------------------------------------------------------------ manifest_stale: pack-doctor's (#347)

    def test_a_stale_content_hash_or_manifest_hash_is_manifest_stale(self) -> None:
        # A changed content_hash changes the manifest's own fields too, so manifest_hash goes stale with it.
        for case, field, pointers in (
                ("stale-content-hash", "content_hash: 0083bf",
                 ["pack-manifest.yaml#/constituents/0/content_hash", "pack-manifest.yaml#/manifest_hash"]),
                ("stale-manifest-hash", "manifest_hash: 5f657b", ["pack-manifest.yaml#/manifest_hash"])):
            with self.subTest(case):
                def stale(field: str = field) -> list[Path]:
                    pack = self.scratch() / self.case / "example-pack"
                    shutil.copytree(ROOT / "tests" / "fixtures" / "valid" / "example-pack", pack)
                    manifest = pack / "pack-manifest.yaml"
                    text = manifest.read_text(encoding="utf-8")
                    self.assertEqual(text.count(field), 1, field)
                    manifest.write_text(text.replace(field, field.split(": ")[0] + ": 1111ff"), encoding="utf-8")
                    return [pack]
                report = self.judge(case, stale)
                violations = [(v["code"], v["pointer"]) for p in report["problems"] for v in p.get("violations") or []]
                self.assertEqual(violations, [("manifest_stale", pointer) for pointer in pointers], gate.problem_lines(report))
                self.assertEqual(report["summary"]["exit_code"], 1)

    # ------------------------------------------------------------------ the per-file rules: pack-doctor's PACK check
    # Ruling 01M8SJ3BTTP00SNQ9Y8FGBC6WB retires the schema pass's per-file copies of charter rules that PACK judges (C-003).
    # Each test below is a retired copy's proof: an in-test pack with the defect, which the jar refuses at PACK with the
    # charter's code, beside the same pack without it, which the jar accepts. The stray slot word, which the jar accepts,
    # was retired by ruling 01M8SNNQNV1398X8HQ7T98XS26; its test pins that acceptance.

    def assert_refused_at_pack(self, report: dict, violations: list[tuple[str, str, str]], consequence: bool = False) -> None:
        """Refused at PACK: one registration problem (``validation_failed``) whose violations are exactly ``violations``,
        as (code, pointer, a part of the detail). With ``consequence``, the only other problem is the round trip's, of
        files the refused one holds (``round_trip_red``, ``round_trip_written_unpaired``); else there is none."""
        problems = report["problems"]
        registration = [p for p in problems if p["detail"].startswith("The pack cannot be registered")]
        self.assertEqual(len(registration), 1, gate.problem_lines(report))
        self.assertEqual(registration[0]["code"], "validation_failed")
        found = [(v["code"], v["pointer"], v["detail"]) for v in registration[0]["violations"]]
        self.assertEqual([(code, pointer) for code, pointer, _ in found], [(code, pointer) for code, pointer, _ in violations],
                         gate.problem_lines(report))
        for (_, _, detail), (_, _, says) in zip(found, violations):
            self.assertIn(says, detail)
        rest = [p for p in problems if p is not registration[0]]
        if consequence:
            self.assertEqual(len(rest), 1, gate.problem_lines(report))
            self.assertTrue(rest[0]["detail"].startswith("The pack does not round-trip"), gate.problem_lines(report))
            self.assertLessEqual({v["code"] for v in rest[0]["violations"]}, {"round_trip_red", "round_trip_written_unpaired"})
        else:
            self.assertEqual(rest, [], gate.problem_lines(report))
        self.assertEqual(report["summary"]["exit_code"], 1)

    def test_a_preset_id_that_is_not_its_file_stem_is_artifact_schema_error(self) -> None:
        # The retired preset-id rule of validate_pack (spec pack-level-files FR-003).
        def preset(preset_id: str) -> list[Path]:
            return [self.pack("a", BASE_ID, {"presets/p.yaml": f"schema_version: '1.0'\nid: {preset_id}\ndescription: A preset.\n"})]
        self.assert_clean(self.judge("preset-stem", lambda: preset("p")))
        self.assert_refused_at_pack(self.judge("preset-not-stem", lambda: preset("q"), expected_checks=["PACK", "ROUND_TRIP"]),
                                    [("artifact_schema_error", "presets/p.yaml#/id", "preset id 'q' is not its file stem 'p'")])

    SIDECAR = "id: held\nmime: {}\npath: {}\ntitle: Held\n"

    def test_an_asset_sidecar_naming_no_payload_the_pack_holds_is_refused_as_asset(self) -> None:
        # The retired SidecarPayloads copy of validate_pack: a sidecar names, by a path relative to assets/, a payload the
        # pack holds. The named values are those the retired Python test refused, and ../templates/held.md, a file the
        # pack holds outside assets/.
        def sidecar(named: str) -> list[Path]:
            return [self.pack("a", BASE_ID, {
                "assets/kept/held.txt": "x\n", "templates/held.md": "# A template\n", "beside.txt": "x\n",
                "assets/t.tactic.yaml": "id: t2\nschema_version: '1.0'\nname: A tactic\nsteps:\n- title: Do the thing\n",
                # The mime fits the named extension, so the payload is the only fault (asset_mime_invalid else).
                "assets/kept/held.txt.asset.yaml": self.SIDECAR.format(
                    "text/markdown" if named.endswith(".md") else "text/plain", named)})]
        self.assert_clean(self.judge("sidecar-held", lambda: sidecar("kept/held.txt")))
        for named, says in (("gone.txt", "payload assets/gone.txt does not exist"),
                            ("held.txt", "payload assets/held.txt does not exist"),
                            ("assets/kept/held.txt", "payload assets/assets/kept/held.txt does not exist"),
                            ("kept", "payload assets/kept does not exist"),
                            ("t.tactic.yaml", "payload assets/t.tactic.yaml does not exist"),
                            ("templates/held.md", "payload assets/templates/held.md does not exist"),
                            ("../beside.txt", "asset path '../beside.txt' escapes the pack's assets/ root"),
                            ("../templates/held.md", "asset path '../templates/held.md' escapes the pack's assets/ root")):
            with self.subTest(named):
                report = self.judge(f"sidecar-{named.replace('/', '_')}", lambda: sidecar(named),
                                    expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, [("asset", "assets/kept/held.txt.asset.yaml", says)])

    def test_a_step_enhancement_id_slot_or_companion_fault_is_refused_at_pack(self) -> None:
        # The retired _step_enhancement_violations: the id is the file stem, a slot is filled once, a companion exists.
        # The clean control is enhanced(), which test_an_enhancement_whose_target_step_does_not_exist_... also judges.
        enhancements = "missions/dev/enhancements"

        def edited(change) -> list[Path]:
            base, top = self.enhanced()
            change(top / enhancements)
            return [base, top]

        def other_id(directory: Path) -> None:
            enhancement = directory / "enh.step-enhancement.yaml"
            enhancement.write_text(enhancement.read_text(encoding="utf-8").replace("id: enh", "id: other"), encoding="utf-8")

        def slot_twice(directory: Path) -> None:  # two companions, so only the slot is named twice
            (directory / "two.prompt-fragment.md").write_text("# More\n\nDo more.\n", encoding="utf-8")
            with (directory / "enh.step-enhancement.yaml").open("a", encoding="utf-8") as enhancement:
                enhancement.write("- slot: 'x:block'\n  path: two.prompt-fragment.md\n")

        def companion_gone(directory: Path) -> None:  # the file is gone, not left unnamed beside the enhancement
            (directory / "enh.prompt-fragment.md").unlink()

        def companion_directory(directory: Path) -> None:  # the name is held, by a directory
            (directory / "enh.prompt-fragment.md").unlink()
            (directory / "enh.prompt-fragment.md").mkdir()

        self.assert_clean(self.judge("enhancement", self.enhanced))
        enhancement = f"{enhancements}/enh.step-enhancement.yaml"
        gone = ("prompt_fragment_invalid", enhancement, f"the companion {enhancements}/enh.prompt-fragment.md does not exist")
        for case, change, violations, consequence in (
                ("enhancement-id-not-stem", other_id,
                 [("artifact_schema_error", f"{enhancement}#/id", "step_enhancement id 'other' is not its file stem 'enh'")],
                 True),
                ("enhancement-slot-twice", slot_twice,
                 [("prompt_fragment_invalid", enhancement, "the slot x:block is filled more than once")], True),
                ("enhancement-companion-missing", companion_gone, [gone], False),
                ("enhancement-companion-directory", companion_directory,
                 [gone, ("prompt_fragment_invalid", enhancement, "enh.prompt-fragment.md: is not a regular file")], False)):
            with self.subTest(case):
                report = self.judge(case, lambda: edited(change), expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, violations, consequence=consequence)

    def prompted(self, prompt: str, versioned: bool = True) -> list[Path]:
        """``base`` defines mission type ``dev``, whose step ``specify`` has the prompt ``prompt``; its descriptor is at
        schema_version 2.0 unless not ``versioned``."""
        base = self.pack("base", BASE_ID, {
            "missions/dev/dev.mission-type.yaml": "schema_version: '1.0'\nid: dev\ntitle: Dev\ndescription: Develop.\n"
                                                  "steps:\n- id: specify\n  title: Specify\n  prompt_path: steps/specify.prompt.md\n",
            "missions/dev/steps/specify.prompt.md": prompt,
            "drg/fragment.yaml": "nodes:\n- {id: dev, kind: mission_types, title: Dev, body_path: missions/dev/dev.mission-type.yaml}\n"
                                 "- {id: dev/specify, kind: actions, title: Specify}\n"
                                 "edges:\n- {source: 'mission_type:dev', target: 'action:dev/specify', relation: requires}\n"})
        if not versioned:
            descriptor = base / "pack.yaml"
            descriptor.write_text(descriptor.read_text(encoding="utf-8").replace("schema_version: '2.0'\n", ""), encoding="utf-8")
        return [base]

    def test_a_malformed_or_filled_prompt_slot_is_refused_at_pack(self) -> None:
        # The retired prompt_slot_violations (ADR-0066 decisions 2 and 8). The line is of the canonical text; the prompt
        # opens with "# S" and a blank line, so its first marker is on line 3.
        prompt = "missions/dev/steps/specify.prompt.md"
        malformed = "prompt_slot_malformed"
        with self.subTest("clean"):
            self.assert_clean(self.judge("slot-clean", lambda: self.prompted(
                "# S\n\n<!-- x:a:start -->\n<!-- x:a:end -->\n")))
        for case, markers, violations in (
                ("invalid-id", "<!-- X:a:start -->\n<!-- X:a:end -->",
                 [(malformed, prompt, "line 3 of the canonical text: the id 'X:a' does not match"),
                  (malformed, prompt, "line 4 of the canonical text: the id 'X:a' does not match")]),
                ("declared-twice", "<!-- x:a:start -->\n<!-- x:a:end -->\n<!-- x:a:start -->\n<!-- x:a:end -->",
                 [(malformed, prompt, "line 5 of the canonical text: the slot is declared more than once"),
                  (malformed, prompt, "line 6 of the canonical text: the end marker has no start before it")]),
                ("nested", "<!-- x:a:start -->\n<!-- x:b:start -->\n<!-- x:b:end -->\n<!-- x:a:end -->",
                 [(malformed, prompt, "line 4 of the canonical text: the slot opens inside the open slot x:a"),
                  (malformed, prompt, "line 5 of the canonical text: the end marker closes x:b while x:a is open"),
                  ("prompt_slot_not_empty", prompt, "line 3 of the canonical text: slot x:a holds text")]),
                ("invalid-id-with-suffix", "<!-- a b:end -->",
                 [(malformed, prompt, "line 3 of the canonical text: the id 'a b' does not match")]),
                ("ends-before-it-starts", "<!-- x:a:end -->",
                 [(malformed, prompt, "line 3 of the canonical text: the end marker has no start before it")]),
                ("closes-another-slot", "<!-- x:a:start -->\n<!-- x:b:end -->",
                 [(malformed, prompt, "line 4 of the canonical text: the end marker closes x:b while x:a is open"),
                  (malformed, prompt, "line 3 of the canonical text: the slot is opened and never closed")]),
                ("no-end-marker", "<!-- x:a:start -->",
                 [(malformed, prompt, "line 3 of the canonical text: the slot is opened and never closed")]),
                ("filled", "<!-- x:a:start -->\nlegacy\n<!-- x:a:end -->",
                 [("prompt_slot_not_empty", prompt, "line 3 of the canonical text: slot x:a holds text")])):
            with self.subTest(case):
                report = self.judge(f"slot-{case}", lambda: self.prompted(f"# S\n\n{markers}\n"),
                                    expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, violations)
        # An unversioned descriptor is refused outright (#459). Charter ADR-0095 decision 9, from the Operator's DC-12
        # ruling, requires schema_version "2.0" on every descriptor and reads no older shape, so ADR-0066's unversioned
        # slot path, where a filled slot was only warned of (prompt_slot_not_empty), is gone with it.
        with self.subTest("unversioned-descriptor"):
            self.case = "slot-unversioned"
            packs = self.prompted("# S\n\n<!-- x:a:start -->\n<!-- x:a:end -->\n", versioned=False)
            result = gate.run(gate.java_command(None), Path(os.environ["PACK_DOCTOR_JAR"]), packs,
                              self.scratch() / f"{self.case}.yaml")
            self.assertEqual(result.exit_code, 1, result.stderr[-2000:])
            self.assertEqual(gate.report_faults(result), [])
            self.assertIn("pack_unreadable", gate.codes(result.report), gate.problem_lines(result.report))

    def test_a_slot_marker_in_a_prompt_fragment_is_prompt_fragment_invalid(self) -> None:
        # The retired prompt_fragment_violations for a marker (ADR-0066 decision 7: "any marker counts").
        def fragment(text: str) -> list[Path]:
            base, top = self.enhanced()
            (top / "missions/dev/enhancements/enh.prompt-fragment.md").write_text(text, encoding="utf-8")
            return [base, top]
        self.assert_clean(self.judge("fragment-clean", lambda: fragment("# Guidance\n\nDo the thing.\n")))
        path = "missions/dev/enhancements/enh.prompt-fragment.md"
        for case, text in (("start", "# G\n\n<!-- x:block:start -->\nText.\n"), ("end", "# G\n\nText.\n<!-- y:z:end -->\n")):
            with self.subTest(case):
                report = self.judge(f"fragment-marker-{case}", lambda: fragment(text), expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, [("prompt_fragment_invalid", path, "the fragment holds a slot marker")])

    def test_a_slot_word_inside_a_comment_is_accepted_by_the_charter(self) -> None:
        # Ruling 01M8SNNQNV1398X8HQ7T98XS26 retired the schema pass's slot_word_comments. The charter's marker candidate
        # is a comment whose trimmed content ends in :start or :end (PromptSlots), so a comment that names one mid-text
        # is text, in a prompt and in a fragment, and the jar accepts both. A stricter charter turns this red: then the
        # ruling is to be revisited, not this test loosened.
        comment = "<!-- see x:end of the list -->"
        self.assert_clean(self.judge("slot-word-prompt", lambda: self.prompted(f"# S\n\n{comment}\n")))

        def fragment() -> list[Path]:
            base, top = self.enhanced()
            (top / "missions/dev/enhancements/enh.prompt-fragment.md").write_text(f"# G\n\nText.\n{comment}\n", encoding="utf-8")
            return [base, top]
        self.assert_clean(self.judge("slot-word-fragment", fragment))

    def test_a_symlinked_entry_is_refused_as_pack_entry_linked(self) -> None:
        # The proof for the schema pass's symlink guard (ruling 01M8SNNT5FWVS6TWVA55TCZC1W): the jar refuses a link at
        # PACK, whatever it points at, a file or a directory, inside the pack or outside it, without following it.
        # The guard itself stays for now: without it, the schema pass reads a linked file outside the pack.
        def linked(make=None) -> list[Path]:
            pack = self.pack("a", BASE_ID, artifact("directive", "D_001"))
            if make is not None:
                outside = self.scratch() / self.case / "outside"
                outside.mkdir()
                (outside / "o.directive.yaml").write_text("id: O_001\n", encoding="utf-8")
                try:
                    make(pack, outside)
                except OSError as exc:  # pragma: no cover - a platform without symlinks
                    self.skipTest(f"cannot create symlinks: {exc!r}")
            return [pack]
        self.assert_clean(self.judge("unlinked", linked))
        for case, pointer, make in (
                ("file-inside", "directives/link.directive.yaml",
                 lambda pack, _: (pack / "directives/link.directive.yaml").symlink_to("d-001.directive.yaml")),
                ("file-outside", "directives/o.directive.yaml",
                 lambda pack, outside: (pack / "directives/o.directive.yaml").symlink_to(outside / "o.directive.yaml")),
                ("directory-inside", "linked", lambda pack, _: (pack / "linked").symlink_to("directives", target_is_directory=True)),
                ("directory-outside", "directives/sub",
                 lambda pack, outside: (pack / "directives/sub").symlink_to(outside, target_is_directory=True))):
            with self.subTest(case):
                report = self.judge(f"linked-{case}", lambda: linked(make), expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, [("pack_entry_linked", pointer,
                                                      f"{pointer}: is a symbolic link; a pack holds no links")])
                self.assertEqual(report["problems"][0]["detail"],
                                 f"The pack cannot be registered: 1 fault(s), the first at {pointer}.")

    def remediated(self, files: dict[str, str]) -> Path:
        """``self.pack("a", BASE_ID, files)`` with the pack-manifest.yaml the jar's ``pack-doctor remediate`` writes."""
        pack = self.pack("a", BASE_ID, files)
        done = subprocess.run([gate.java_command(None), "-jar", os.environ["PACK_DOCTOR_JAR"], "remediate", str(pack)],
                              cwd=self.scratch(), env={**os.environ, "LC_ALL": "C.UTF-8"}, capture_output=True, text=True,
                              check=False)
        self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])
        self.assertIn(f"{pack}: rewritten", done.stdout.splitlines())
        self.assertTrue((pack / "pack-manifest.yaml").is_file())
        return pack

    def test_a_pack_with_a_readme_or_a_manifest_and_no_descriptor_is_pack_unreadable(self) -> None:
        # The retired "needs its descriptor" rule of validate_pack. The jar refuses any pack without a pack.yaml. The
        # manifest is the one remediate writes for the pack with its pack.yaml, so the descriptor is the only fault: the
        # same pack with it is clean.
        readme = {"README.md": "# A\n\nA pack.\n"}
        for case, build, consequence in (("readme", lambda: self.pack("a", BASE_ID, readme), True),
                                         ("manifest", lambda: self.remediated({}), False)):
            with self.subTest(case):
                self.assert_clean(self.judge(f"described-{case}", lambda: [build()]))

                def undescribed() -> list[Path]:
                    pack = build()
                    (pack / "pack.yaml").unlink()
                    return [pack]
                report = self.judge(f"undescribed-{case}", undescribed, expected_checks=["PACK", "ROUND_TRIP"])
                self.assert_refused_at_pack(report, [("pack_unreadable", "pack.yaml", "pack a has no pack.yaml")],
                                            consequence=consequence)

if __name__ == "__main__":
    unittest.main()
