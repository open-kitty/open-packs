"""The pin file and the charter service driver, off the service: everything that needs no running jar."""

from __future__ import annotations

import io
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))

import charter_lock as lock  # noqa: E402
import charter_service_check as check  # noqa: E402
import validate_pack_schemas as validator  # noqa: E402

COMMIT = "f4acac975522e4bf8d423d552672f9d1d78e8186"
DIGEST = "a" * 64
PACK_DOCTOR = "b" * 64
CONTRACT = "c" * 64


class CharterLock(unittest.TestCase):
    def read(self, text: str) -> dict[str, str]:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "charter.lock.yaml"
            path.write_text(text, encoding="utf-8")
            return lock.read(path)

    def test_the_repository_pin_is_a_full_commit_and_feeds_the_schema_validator(self) -> None:
        pin = lock.read()
        self.assertRegex(pin["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(validator.charter_commit(), pin["commit"])

    def test_a_commit_pin_reads_with_its_comments_and_empty_release_keys(self) -> None:
        pin = self.read(f"# why\ncommit: {COMMIT}  # the pin\nrelease_tag:\njar_sha256: ''\n")
        self.assertEqual(pin, {"commit": COMMIT, "release_tag": "", "jar_sha256": "", "pack_doctor_sha256": "",
                               "contract_tag": "", "contract_sha256": ""})

    def test_a_release_pin_needs_its_tag_both_digests_and_its_contract_release_together(self) -> None:
        contract = f"contract_tag: contract-packs-v1.0.0\ncontract_sha256: {CONTRACT}\n"
        both = f"jar_sha256: {DIGEST}\npack_doctor_sha256: {PACK_DOCTOR}\n"
        pin = self.read(f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}{contract}")
        self.assertEqual((pin["release_tag"], pin["pack_doctor_sha256"], pin["contract_tag"], pin["contract_sha256"]),
                         ("service-v1.2.3", PACK_DOCTOR, "contract-packs-v1.0.0", CONTRACT))
        self.read(f"commit: {COMMIT}\nrelease_tag: service-v1.2.3-rc.1\n{both}"
                  f"contract_tag: contract-packs-v1.0.0-rc.7\ncontract_sha256: {CONTRACT}\n")
        one = f"commit: {COMMIT}\nrelease_tag: v1.2.3\n{both}contract_sha256: {CONTRACT}\n"
        self.assertEqual(self.read(f"{one}contract_tag: v1.2.3\n")["contract_tag"], "v1.2.3")
        for text in (f"{one}contract_tag: v1.2.4\n", f"{one}contract_tag: contract-packs-v1.2.3\n",  # another release's contract
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}contract_tag: v1.2.3\n"
                     f"contract_sha256: {CONTRACT}\n",
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n", f"commit: {COMMIT}\njar_sha256: {DIGEST}\n",
                     # #252, #345: a release pin without the pack-doctor digest cannot verify the gate's jar.
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\njar_sha256: {DIGEST}\n{contract}",
                     f"commit: {COMMIT}\npack_doctor_sha256: {PACK_DOCTOR}\n",
                     # #524: a release pin reads its contract from the contract release, verified by its digest.
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}",
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}contract_tag: contract-packs-v1.0.0\n",
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}contract_sha256: {CONTRACT}\n",
                     f"commit: {COMMIT}\n{contract}",
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}contract_tag: service-v1.0.0\n"
                     f"contract_sha256: {CONTRACT}\n",
                     f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\n{both}contract_tag: contract-packs-v1.0.0\n"
                     f"contract_sha256: {'C' * 64}\n"):
            with self.subTest(text=text), self.assertRaises(lock.LockError):
                self.read(text)

    def test_anything_but_a_lowercase_full_commit_is_refused(self) -> None:
        for commit in ("main", "v1.0.0", COMMIT[:12], COMMIT.upper(), COMMIT + "0", "", "refs/heads/main"):
            with self.subTest(commit=commit), self.assertRaises(lock.LockError):
                self.read(f"commit: {commit}\n")
        with self.assertRaises(lock.LockError):  # no commit key at all
            self.read("release_tag:\n")

    def test_a_malformed_tag_digest_unknown_key_or_duplicate_is_refused(self) -> None:
        for text in (
            f"commit: {COMMIT}\nrelease_tag: v1.2.3\njar_sha256: {DIGEST}\n",
            f"commit: {COMMIT}\nrelease_tag: service-v1.2\njar_sha256: {DIGEST}\n",
            f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\njar_sha256: {'A' * 64}\npack_doctor_sha256: {PACK_DOCTOR}\n",
            f"commit: {COMMIT}\nrelease_tag: service-v1.2.3\njar_sha256: {DIGEST}\npack_doctor_sha256: {'b' * 63}\n",
            f"commit: {COMMIT}\nbranch: main\n",
            f"commit: {COMMIT}\ncommit: {COMMIT}\n",
            f"commit {COMMIT}\n",
        ):
            with self.subTest(text=text), self.assertRaises(lock.LockError):
                self.read(text)

    def test_a_missing_file_is_refused_and_the_validator_fails_closed_on_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(lock.LockError):
            lock.read(Path(tmp) / "absent.yaml")
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "charter.lock.yaml"
            bad.write_text("commit: main\n", encoding="utf-8")
            original, lock.LOCK_FILE = lock.LOCK_FILE, bad
            try:
                with self.assertRaises(validator.GateError):
                    validator.charter_commit()
            finally:
                lock.LOCK_FILE = original

    def test_the_cli_prints_a_key_and_exits_2_on_a_bad_name(self) -> None:
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "ci" / "charter_lock.py"), "commit"],
                              capture_output=True, text=True, check=False)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, lock.read()["commit"]))
        done = subprocess.run([sys.executable, str(ROOT / "scripts" / "ci" / "charter_lock.py"), "branch"],
                              capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 2)


class ExpectedCode(unittest.TestCase):
    def fixture(self, text: str | None) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        fixture = Path(tmp.name) / "bad"
        fixture.mkdir()
        if text is not None:
            (fixture / "expected-code").write_text(text, encoding="utf-8")
        return fixture

    def test_both_paths_are_named_and_precheck_is_optional(self) -> None:
        parsed = check.parse_expected_code(self.fixture("# why\ncomposition: pack_unreadable  # c\nregistration: validation_failed\n"))
        self.assertEqual(parsed, {"composition": "pack_unreadable", "registration": "validation_failed"})
        parsed = check.parse_expected_code(self.fixture("composition: a_b\nregistration: c\nprecheck: accepted\n"))
        self.assertEqual(parsed["precheck"], "accepted")

    def test_a_missing_file_a_missing_path_or_a_malformed_line_fails_closed(self) -> None:
        for text in (None, "composition: pack_unreadable\n", "registration: x\n", "composition: Pack-Unreadable\nregistration: x\n",
                     "composition: a\nregistration: b\nprecheck: maybe\n", "composition: a\nregistration: b\nextra: c\n",
                     "composition a\nregistration: b\n", "composition:\nregistration: b\n"):
            with self.subTest(text=text), self.assertRaises(check.CannotRun):
                check.parse_expected_code(self.fixture(text))

    def test_every_invalid_fixture_of_the_repository_declares_its_codes(self) -> None:
        fixtures = check.pack_dirs(ROOT / "tests" / "fixtures" / "invalid")
        self.assertTrue(fixtures)
        for fixture in fixtures:
            with self.subTest(fixture=fixture.name):
                self.assertTrue(check.parse_expected_code(fixture))
        names = {fixture.name for fixture in fixtures}
        self.assertIn("legacy-shapes", names)
        self.assertEqual(check.parse_expected_code(ROOT / "tests" / "fixtures" / "invalid" / "legacy-shapes")["composition"], "pack_unreadable")

    def test_a_composition_refusal_is_read_from_a_refused_answer_or_from_the_refused_closures(self) -> None:
        refused = {"code": "pack_dependency_unknown", "detail": "…"}
        closure = {"root": "bad", "code": "pack_dependency_unknown", "detail": "…", "packs": [], "violations": []}
        # Before charter 0.2.0-rc.4, and for pack_unreadable since: the whole offering is refused.
        self.assertEqual(check.composition_refusal(422, refused, "bad"), "pack_dependency_unknown")
        # Since rc.4 (B3-3): 200, and the pack's own closure is named in refusedClosures.
        self.assertEqual(check.composition_refusal(200, {"packs": [], "refusedClosures": [closure]}, "bad"), "pack_dependency_unknown")
        # A closure rooted at another pack does not count for this one, and a clean offering refuses nothing.
        self.assertIsNone(check.composition_refusal(200, {"packs": [], "refusedClosures": [{**closure, "root": "other"}]}, "bad"))
        self.assertIsNone(check.composition_refusal(200, {"packs": [{"packId": "bad"}]}, "bad"))


class Packs(unittest.TestCase):
    def make(self, root: Path, name: str, pack_id: str, level: str = "org", depends_on: tuple[str, ...] = ()) -> Path:
        pack = root / name
        (pack / "directives").mkdir(parents=True)
        entries = "".join(f"  - pack_id: {dep}\n    range: '>=1.0'\n" for dep in depends_on)
        (pack / "pack.yaml").write_text(
            f"# a comment\npack_id: {pack_id}\npack_version: 1.0.0\nparent_pack: null\nname: {name}\npack_level: {level}\n"
            + (f"depends_on:\n{entries}" if entries else ""), encoding="utf-8")
        (pack / "directives" / "d.directive.yaml").write_text("id: D\n", encoding="utf-8")
        return pack

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_the_descriptor_reader_takes_scalars_and_dependency_ids(self) -> None:
        pack = self.make(self.root, "dependent", "01AAA", depends_on=("01BBB", "01CCC"))
        descriptor = check.read_descriptor(pack)
        self.assertEqual((descriptor["pack_id"], descriptor["pack_level"], descriptor["name"]), ("01AAA", "org", "dependent"))
        self.assertEqual(descriptor["depends_on"], ["01BBB", "01CCC"])
        self.assertNotIn("parent_pack", descriptor)  # null is no value
        self.assertEqual(check.read_descriptor(self.root / "absent"), {"depends_on": []})

    def test_a_trailing_comment_on_a_dependency_id_is_not_part_of_the_id(self) -> None:
        """#73: descriptors name each dependency in a comment (`pack_id: <ULID>  # foundation`).
        Read as part of the id, it emptied depends_on and broke the registration order."""
        pack = self.make(self.root, "commented", "01AAA")
        (pack / "pack.yaml").write_text(
            "pack_id: 01AAA\nname: commented\npack_level: org\ndepends_on:\n"
            "  - pack_id: 01BBB  # foundation\n    range: '>=1.0,<2'\n"
            "  - pack_id: 01CCC # testing, no double space\n    range: '>=1.0,<2'\n", encoding="utf-8")
        self.assertEqual(check.read_descriptor(pack)["depends_on"], ["01BBB", "01CCC"])

    def test_dependencies_are_registered_first_whatever_the_order_found(self) -> None:
        base = self.make(self.root, "a-base", "01BASE")
        middle = self.make(self.root, "b-middle", "01MID", depends_on=("01BASE",))
        top = self.make(self.root, "c-top", "01TOP", depends_on=("01MID", "01BASE"))
        for given in ([top, middle, base], [middle, top, base], [base, middle, top]):
            order = check.registration_order(given)
            self.assertEqual([p.name for p in order], ["a-base", "b-middle", "c-top"])
        cyclic_a = self.make(self.root, "x", "01X", depends_on=("01Y",))
        cyclic_b = self.make(self.root, "y", "01Y", depends_on=("01X",))
        self.assertEqual(len(check.registration_order([cyclic_a, cyclic_b])), 2)  # a cycle is the service's to refuse

    def test_an_invalid_fixture_is_judged_beside_the_closure_it_names_and_no_label_chooses_it(self) -> None:
        # #459: the staging reads no pack_level; a fixture gets the packs it reaches over depends_on, transitively.
        base = self.make(self.root, "a-base", "01BASE", level="built-in")
        middle = self.make(self.root, "b-middle", "01MID", depends_on=("01BASE",))
        other = self.make(self.root, "c-other", "01OTHER", level="built-in")
        fixture = self.make(self.root / "invalid", "bad", "01BAD", depends_on=("01MID", "01NOWHERE"))
        self.assertEqual(check.dependency_closure(fixture, [base, middle, other]), [base, middle])
        self.assertEqual(check.dependency_closure(base, [base, middle, other]), [])
        cyclic = self.make(self.root, "x", "01X", depends_on=("01Y",))
        self.make(self.root, "y", "01Y", depends_on=("01X",))
        self.assertEqual([p.name for p in check.dependency_closure(cyclic, check.pack_dirs(self.root))], ["y"])

    def test_the_offering_level_only_echoes_the_label(self) -> None:
        # charter ADR-0095 decision 7, DC-23: OfferingPack.level echoes pack_level verbatim, and is omitted without one.
        self.assertIsNone(check.label_echo_fault({"pack_level": "org"}, {"level": "org"}))
        self.assertIsNone(check.label_echo_fault({}, {"packId": "p"}))
        self.assertIn("'org'", check.label_echo_fault({"pack_level": "org"}, {"level": "built-in"}))
        self.assertIn("'org'", check.label_echo_fault({"pack_level": "org"}, {}))
        self.assertIn("declares no pack_level", check.label_echo_fault({}, {"level": "org"}))

    def test_the_archive_is_the_real_tree(self) -> None:
        pack = self.make(self.root, "p", "01P")
        for name in ("README.md", "PROVENANCE.md", "org-charter.yaml", "stray.md",
                     "missions/m/templates/README.md", "missions/m/templates/plan-field-declaration.yaml",
                     "directives/README.md", ".git/HEAD"):
            (pack / name).parent.mkdir(parents=True, exist_ok=True)
            (pack / name).write_text("x\n", encoding="utf-8")
        with tarfile.open(fileobj=io.BytesIO(check.archive(pack)), mode="r:gz") as tar:
            names = set(tar.getnames())
        # The pinned charter excludes the template notes itself (and reports them file_not_held), so nothing
        # is held back but .git: a retired file is sent so the service refuses it, and a stray note so it reports it.
        # (A fixture's expected-code: test_the_archive_keeps_expected_code_outside_an_invalid_fixture.)
        self.assertEqual(names, {"pack.yaml", "README.md", "PROVENANCE.md", "org-charter.yaml", "directives",
                                 "directives/d.directive.yaml", "directives/README.md", "stray.md",
                                 "missions", "missions/m", "missions/m/templates", "missions/m/templates/README.md",
                                 "missions/m/templates/plan-field-declaration.yaml"})
        self.assertFalse(hasattr(check, "NOT_REGISTERED"))


    def test_two_directories_with_one_name_cannot_share_a_configuration_root(self) -> None:
        self.make(self.root / "one", "same", "01A")
        self.make(self.root / "two", "same", "01B")
        with self.assertRaises(check.CannotRun):
            check.pack_dirs(self.root / "one", self.root / "two")

    def test_staging_lays_packs_out_as_the_configuration_root_expects(self) -> None:
        pack = self.make(self.root / "fixtures" / "invalid", "p", "01P")
        (pack / "expected-code").write_text("composition: a\nregistration: b\n", encoding="utf-8")
        check.stage(self.root / "cfg", [pack])
        self.assertTrue((self.root / "cfg" / "packs" / "p" / "pack.yaml").is_file())
        self.assertFalse((self.root / "cfg" / "packs" / "p" / "expected-code").exists())


class NotHeld(unittest.TestCase):
    """A succeeded registration's diagnostics: each printed; a file_not_held file the shared policy does not allow fails."""

    CONTRACT = validator.Contract(
        files=[validator.Rule(validator.glob_to_regex(g), g, schema="x") for g in ("*/pack.yaml", "*/README.md")],
        exclusions=[validator.Rule(validator.glob_to_regex(g), g, reason="notes")
                    for g in ("*/missions/*/templates/**/README.md", "**/templates/plan-field-declaration.yaml", "*/assets/**/.*")],
        retired=[], payloads=[],
        ignored=[validator.Rule(validator.glob_to_regex("**/*.md"), "**/*.md", reason="Author aid")],
    )

    @staticmethod
    def result(*diagnostics: object) -> dict:
        return {"state": "succeeded", "result": {"outcome": "created", "diagnostics": [
            {"code": d[0], "detail": d[1]} if isinstance(d, tuple) else d for d in diagnostics]}}

    def findings(self, files: list[str], *diagnostics: object) -> tuple[list[str], list[str]]:
        return check.not_held_findings(self.result(*diagnostics), "p", set(files), self.CONTRACT)

    def test_every_file_the_charter_leaves_out_is_a_notice_and_only_a_drifted_mirror_fails(self) -> None:
        # Operator ruling R34 (#331): a stray file the charter leaves out (file_not_held) is a notice, never a
        # failure, so authors may keep notes. Only a reported file the mirror takes for held content fails: that is
        # the mirror drifting from the pin, not a stray file.
        left_out = ["agent_profiles/README.md", "missions/m/templates/README.md",
                    "missions/m/templates/plan-field-declaration.yaml", "assets/.gitkeep",
                    "docs/notes.md", "skills/orphan.skill.md", "directives/.draft.md", "logs/run.log"]
        notices, failures = self.findings(
            [*left_out, "pack.yaml", "missions/m/steps/s.md"],
            *[("file_not_held", f"{f}: not held (a reason: with a colon)") for f in [*left_out, "pack.yaml"]],
            ("prompt_slot_not_empty", "missions/m/steps/s.md: legacy text in slot a:b"),
        )
        self.assertEqual(len(notices), len(left_out) + 2)
        self.assertIn("prompt_slot_not_empty: missions/m/steps/s.md: legacy text in slot a:b", notices)
        self.assertEqual(len(failures), 1)
        self.assertTrue(failures[0].startswith("pack.yaml: not held"))
        self.assertIn("this repository's mirror classifies it as file", failures[0])

    def test_an_unmodelled_file_not_held_since_charter_554_is_a_notice_not_a_failure(self) -> None:
        notices, failures = self.findings(
            ["notes.txt"], ("file_not_held", "notes.txt: not held (no pack file kind models this file)"))
        self.assertEqual(failures, [])
        self.assertEqual(notices, ["notes.txt: not held (no pack file kind models this file)"])

    def test_the_file_is_the_longest_uploaded_name_the_detail_starts_with(self) -> None:
        # "README.md" alone is held content (a drifted mirror would fail); the longer name is a note the charter
        # leaves out. Picking the longest name gives a notice, picking the shorter one would fail.
        tricky = "README.md: not held (y).md"
        _, failures = self.findings([tricky, "README.md"], ("file_not_held", f"{tricky}: not held (Author aid)"))
        self.assertEqual(failures, [])

    def test_an_unreadable_diagnostic_fails_closed_and_none_is_quiet(self) -> None:
        self.assertEqual(self.findings([]), ([], []))
        self.assertEqual(check.not_held_findings({"state": "succeeded", "result": {}}, "p", set(), self.CONTRACT), ([], []))
        for bad in (("file_not_held", "no path named here"), ("file_not_held", "gone.md: not held (x)"), "oops"):
            with self.subTest(bad):
                _, failures = self.findings(["README.md"], bad)
                self.assertEqual(len(failures), 1)

    def test_the_archive_keeps_expected_code_outside_an_invalid_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for parent, kept in ((Path(tmp) / "packs", True), (Path(tmp) / "fixtures" / "invalid", False)):
                pack = parent / "p"
                pack.mkdir(parents=True)
                (pack / "pack.yaml").write_text("pack_id: 01P\n", encoding="utf-8")
                (pack / "expected-code").write_text("x\n", encoding="utf-8")
                with tarfile.open(fileobj=io.BytesIO(check.archive(pack)), mode="r:gz") as tar:
                    self.assertEqual("expected-code" in tar.getnames(), kept)


if __name__ == "__main__":
    unittest.main()
