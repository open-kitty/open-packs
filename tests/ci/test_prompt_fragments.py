"""Validation of ADR-0066 prompt slots, fragment companions and composition."""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))

import validate_pack_schemas as validator  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GENERAL_PURPOSE_ID = "01ARWG13C000000000000000FG"
SPDD_ID = "01M6Y9ACNAAD96XPNQS0XWP2FF"


class PromptSlotValidation(unittest.TestCase):
    # The slot grammar is pack-doctor's (RealPackDoctor.test_a_malformed_or_filled_prompt_slot_is_refused_at_pack); the
    # schema pass reads the declared slots for the C38 house rule only.
    def test_empty_slot_is_declared(self) -> None:
        prompt = "before\n<!-- spdd:reasons-block:start -->\n \t\n<!-- spdd:reasons-block:end -->\nafter\n"
        self.assertEqual(validator.declared_prompt_slots(prompt), {"spdd:reasons-block"})

    def test_a_comment_naming_a_slot_suffix_mid_text_declares_no_slot(self) -> None:
        # The charter reads it as text and accepts it (ruling 01M8SNNQNV1398X8HQ7T98XS26;
        # RealPackDoctor.test_a_slot_word_inside_a_comment_is_accepted_by_the_charter).
        text = "<!-- see x:start of the list -->\n<!-- x:start. -->\n<!-- x:a:start -->\n<!-- x:a:end -->\n"
        self.assertEqual(validator.declared_prompt_slots(text), {"x:a"})


class PromptFragmentValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = validator.contract_for(None)
        cls.schema_validator = cls.contract.validators["prompt-fragment"]

    def test_plain_nonblank_markdown_passes(self) -> None:
        text = "\n### REASONS Guidance\n\nKeep the canvas current.\n\n"
        model = validator.parse_markdown(text)
        self.assertEqual(list(self.schema_validator.iter_errors(model)), [])

    def test_a_blank_fragment_or_one_with_frontmatter_is_refused_by_its_schema(self) -> None:
        # A slot marker in a fragment is pack-doctor's prompt_fragment_invalid
        # (RealPackDoctor.test_a_slot_marker_in_a_prompt_fragment_is_prompt_fragment_invalid).
        blank = " \n\t\n"
        self.assertTrue(list(self.schema_validator.iter_errors(validator.parse_markdown(blank))))
        frontmatter = "---\ndescription: no\n---\nText.\n"
        self.assertTrue(list(self.schema_validator.iter_errors(validator.parse_markdown(frontmatter))))


class SpddEnhancementsOnThePinnedContract(unittest.TestCase):
    """The spdd step enhancements and fragments, proven against the pinned charter contract (#177).

    The classification half pins that the pinned file-kinds.yaml maps every ``*.step-enhancement.yaml``
    and ``*.prompt-fragment.md`` of packs/spdd to its schema, so none is skipped as payload; the
    mutation half pins the contract's refusals on copies of the real pack. The over-long id case needs
    the id maxLength of 64 that the pinned commit 55c7d824 added: at the previous pin (465e3de2) the
    schema admits a 65-character id and that test fails, so the test guards the pin bump itself.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = validator.contract_for(None)
        cls.pack = ROOT / "packs" / "spdd"

    def mutated(self, mutate: Callable[[Path], None]) -> str:
        """The violations of a temporary copy of packs/spdd after ``mutate`` edited it."""
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "spdd"
            shutil.copytree(self.pack, copy)
            mutate(copy)
            report = validator.validate_pack(copy, self.contract)
            return "\n".join(report.violations)

    def test_every_enhancement_and_fragment_is_classified_and_validated(self) -> None:
        enhancements = sorted(self.pack.glob("missions/*/enhancements/*.step-enhancement.yaml"))
        fragments = sorted(self.pack.glob("missions/*/enhancements/*.prompt-fragment.md"))
        self.assertEqual(len(enhancements), 5)
        self.assertEqual(len(fragments), 5)
        for path, schema in [(path, "step-enhancement") for path in enhancements] + [
            (path, "prompt-fragment") for path in fragments
        ]:
            relative = f"spdd/{path.relative_to(self.pack).as_posix()}"
            with self.subTest(relative):
                kind, rule = validator.classify(self.contract, relative)
                self.assertEqual(kind, "file")
                self.assertEqual(rule.schema if rule else None, schema)
        report = validator.validate_pack(self.pack, self.contract)
        self.assertEqual(report.violations, [])
        self.assertEqual(report.warnings, [])

    def test_a_missing_schema_version_is_refused(self) -> None:
        def mutate(pack: Path) -> None:
            target = pack / "missions" / "software-dev" / "enhancements" / "spdd-specify.step-enhancement.yaml"
            # The line in any quoting (pack-doctor remediate writes it canonically, #347); a mutation that matches
            # nothing would make the test vacuous, so it must remove exactly one line.
            text, removed = re.subn(r"^schema_version:.*\n", "", target.read_text(encoding="utf-8"), flags=re.M)
            assert removed == 1, removed
            target.write_text(text, encoding="utf-8")

        found = self.mutated(mutate)
        self.assertIn("spdd-specify.step-enhancement.yaml: step-enhancement schema", found)
        self.assertIn("'schema_version' is a required property", found)

    def test_an_empty_prompt_fragments_list_is_refused(self) -> None:
        def mutate(pack: Path) -> None:
            target = pack / "missions" / "software-dev" / "enhancements" / "spdd-specify.step-enhancement.yaml"
            head, separator, _ = target.read_text(encoding="utf-8").partition("prompt_fragments:")
            assert separator
            target.write_text(head + "prompt_fragments: []\n", encoding="utf-8")

        self.assertIn("spdd-specify.step-enhancement.yaml: step-enhancement schema at /prompt_fragments", self.mutated(mutate))

    def test_a_fragment_with_frontmatter_is_refused(self) -> None:
        def mutate(pack: Path) -> None:
            target = pack / "missions" / "software-dev" / "enhancements" / "spdd-specify.prompt-fragment.md"
            target.write_text("---\nid: no\n---\n" + target.read_text(encoding="utf-8"), encoding="utf-8")

        found = self.mutated(mutate)
        self.assertIn("spdd-specify.prompt-fragment.md: prompt-fragment schema", found)
        self.assertIn("('frontmatter' was unexpected)", found)

    def test_an_id_longer_than_the_pinned_maximum_is_refused(self) -> None:
        def with_id_length(pack: Path, length: int) -> None:
            directory = pack / "missions" / "software-dev" / "enhancements"
            source = directory / "spdd-specify.step-enhancement.yaml"
            long_id = "a" * length
            text = source.read_text(encoding="utf-8").replace("id: spdd-specify", f"id: {long_id}")
            source.unlink()
            (directory / f"{long_id}.step-enhancement.yaml").write_text(text, encoding="utf-8")
            # A whole rename: the graph, preset and manifest entry follow the id. The manifest's hashes are
            # pack-doctor's to judge (manifest_stale, #347), so only its membership needs to follow here.
            for named in (pack / "drg" / "fragment.yaml", pack / "presets" / "spdd.yaml", pack / "pack-manifest.yaml"):
                named.write_text(named.read_text(encoding="utf-8").replace("spdd-specify", long_id), encoding="utf-8")

        found = self.mutated(lambda pack: with_id_length(pack, 65))
        self.assertIn("step-enhancement schema at /id", found)
        self.assertIn("is too long", found)
        self.assertEqual(self.mutated(lambda pack: with_id_length(pack, 64)), "")


class PromptFragmentComposition(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.base = root / "general-purpose"
        self.spdd = root / "spdd"
        (self.base / "missions" / "software-dev" / "steps").mkdir(parents=True)
        (self.spdd / "missions" / "software-dev" / "enhancements").mkdir(parents=True)
        (self.spdd / "drg").mkdir(parents=True)
        (self.base / "pack.yaml").write_text(f"pack_id: {GENERAL_PURPOSE_ID}\nname: general-purpose\n", encoding="utf-8")
        (self.spdd / "pack.yaml").write_text(
            f"pack_id: {SPDD_ID}\nname: spdd\ndepends_on:\n- {{pack_id: {GENERAL_PURPOSE_ID}, range: '>=1.0,<2'}}\n",
            encoding="utf-8",
        )
        (self.base / "missions" / "software-dev" / "software-dev.mission-type.yaml").write_text(
            "id: software-dev\nsteps:\n- id: specify\n  prompt_path: steps/specify.prompt.md\n", encoding="utf-8")
        (self.base / "missions" / "software-dev" / "steps" / "specify.prompt.md").write_text(
            "<!-- spdd:reasons-block:start -->\n<!-- spdd:reasons-block:end -->\n", encoding="utf-8")
        self.enhancement = self.spdd / "missions" / "software-dev" / "enhancements" / "spdd-specify.step-enhancement.yaml"
        self.enhancement.write_text(
            'schema_version: "1.0"\nid: spdd-specify\nprompt_fragments:\n'
            "- {slot: 'spdd:reasons-block', path: spdd-specify.prompt-fragment.md}\n", encoding="utf-8")
        self.fragment = self.spdd / "drg" / "fragment.yaml"
        self.fragment.write_text(
            "nodes: []\nedges:\n- {source: 'step_enhancement:spdd-specify', "
            "target: 'general-purpose::action:software-dev/specify', relation: enhances}\n", encoding="utf-8")

    def found(self) -> str:
        return "\n".join(validator.prompt_fragment_composition_violations([self.base, self.spdd]))

    def test_valid_target_and_slot_resolve_regardless_of_activation(self) -> None:
        self.assertEqual(self.found(), "")

    def test_fragment_validation_uses_shared_graph_edge_discovery(self) -> None:
        with mock.patch.object(validator, "graph_edges", wraps=validator.graph_edges) as graph_edges:
            self.assertEqual(self.found(), "")
        self.assertEqual(graph_edges.call_args_list, [mock.call(self.base), mock.call(self.spdd)])

    def test_missing_slot_is_refused(self) -> None:
        self.enhancement.write_text(self.enhancement.read_text().replace("spdd:reasons-block", "spdd:other"), encoding="utf-8")
        self.assertIn("prompt_slot_missing", self.found())

    def test_a_target_step_without_a_prompt_path_declares_no_slot(self) -> None:
        # The pinned mission-type schema writes prompt_path only "when the step has a prompt" and derives no default,
        # so a step without one declares no slot: the C38 house rule refuses every fragment aimed at it, even when a
        # file sits at steps/<id>.prompt.md. Pack-doctor accepts this pack (RealPackDoctor proves it on the jar), so
        # nothing else would refuse it.
        mission = self.base / "missions" / "software-dev" / "software-dev.mission-type.yaml"
        mission.write_text("id: software-dev\nsteps:\n- id: specify\n", encoding="utf-8")
        found = validator.prompt_fragment_composition_violations([self.base, self.spdd])
        self.assertEqual(found, [
            "spdd/missions/software-dev/enhancements/spdd-specify.step-enhancement.yaml: prompt_slot_missing at "
            "/prompt_fragments/0/slot: target 'general-purpose::action:software-dev/specify' declares no slot "
            "'spdd:reasons-block'",
        ])

    def test_what_the_service_refuses_is_not_judged_here(self) -> None:
        # A target that is not action:<type>/<step> and an enhancement without exactly one enhances edge are
        # pack_unreadable at composition and validation_failed at registration (charter_service_check.py).
        target = self.fragment.read_text()
        self.fragment.write_text(target.replace("general-purpose::action:software-dev/specify", "directive:DIRECTIVE_038"), encoding="utf-8")
        self.assertEqual(self.found(), "")
        self.fragment.write_text("nodes: []\nedges: []\n", encoding="utf-8")
        self.assertEqual(self.found(), "")


if __name__ == "__main__":
    unittest.main()
