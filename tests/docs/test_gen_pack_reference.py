"""Regression guard for the pack-reference generator's determinism + checksum.

Runs through the real generator entry points (``build_reference`` /
``render_page`` / ``compute_checksum``) against a realistic on-disk fixture
pack, on stdlib ``unittest`` (the repo has no pytest harness) plus the
generator's own ``pyyaml``. Run it with::

    python3 -m unittest discover -s tests/docs

The single thing worth guarding here is the property the CI drift gate (WP05)
relies on: re-generating an unchanged pack yields byte-identical output, and the
content checksum is sensitive to both file bytes and file paths.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_GENERATOR_PATH = (
    Path(__file__).resolve().parents[2] / "scripts" / "docs" / "gen_pack_reference.py"
)
_spec = importlib.util.spec_from_file_location("gen_pack_reference", _GENERATOR_PATH)
assert _spec and _spec.loader
gen = importlib.util.module_from_spec(_spec)
# Register before executing so dataclass processing can resolve the module's
# namespace (dataclasses looks the module up in sys.modules at class creation).
sys.modules[_spec.name] = gen
_spec.loader.exec_module(gen)


def _make_pack(root: Path) -> Path:
    """Create a small but realistic pack (two kinds, a pack.yaml) on disk."""

    pack = root / "packs" / "built-in"
    (pack / "directives").mkdir(parents=True)
    (pack / "tactics").mkdir(parents=True)
    (pack / "directives" / "d-001.directive.yaml").write_text(
        "id: D_001\ntitle: First\n", encoding="utf-8"
    )
    (pack / "tactics" / "t-001.tactic.yaml").write_text(
        "id: T_001\ntitle: Tac\n", encoding="utf-8"
    )
    (pack / "pack.yaml").write_text(
        "name: built-in\npack_version: 1.0.0\n", encoding="utf-8"
    )
    (pack / "README.md").write_text(
        "# built-in\n"
        "\n"
        "The baseline pack every project starts with.\n"
        "\n"
        "## Details\n"
        "\n"
        "Section prose that must not render as the description.\n",
        encoding="utf-8",
    )
    return pack


def _every_file_on_disk(root: Path) -> list[str]:
    """Stand-in for ``git ls-files`` over a fixture tree in which every file is tracked."""

    return [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]


def _git(root: Path, *args: str) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, env=env)


class GeneratorDeterminismTest(unittest.TestCase):
    """The generator's own properties, on a fixture tree whose every file counts as tracked."""

    def setUp(self) -> None:
        patcher = mock.patch.object(gen, "tracked_files", _every_file_on_disk)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_regeneration_is_byte_identical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_pack(root)
            first = gen.render_page(gen.build_reference(root, "built-in", root / "packs" / "built-in"))
            second = gen.render_page(gen.build_reference(root, "built-in", root / "packs" / "built-in"))
            self.assertEqual(first, second)
            # The checksum must actually appear in the rendered page.
            checksum = gen.compute_checksum(root / "packs" / "built-in")
            self.assertIn(checksum, first)

    def test_anti_patterns_are_a_canonical_kind_after_procedures(self) -> None:
        # #350: anti-patterns are files of their own kind, listed in doctrine order, not among the extra directories.
        with tempfile.TemporaryDirectory() as tmp:
            pack = Path(tmp)
            for kind in ("zz-extra", "agent_profiles", "anti_patterns", "procedures"):
                (pack / kind).mkdir()
                (pack / kind / "x.yaml").write_text("id: x\n", encoding="utf-8")
            counts, _, total = gen.build_inventory(pack)
            self.assertEqual([kind for kind, _ in counts], ["procedures", "anti_patterns", "agent_profiles", "zz-extra"])
            self.assertEqual(total, 4)

    def test_check_gate_fails_closed_on_orphaned_generated_page(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            docs = root / "docs" / "packs"
            self.assertEqual(gen.generate(root, docs, check=False), 0)
            self.assertEqual(gen.generate(root, docs, check=True), 0)
            # Hand-authored pages that lack the generated banner must never be
            # flagged as orphans: not the reserved hub page, and not a
            # non-reserved page that merely mentions the word "generated". The
            # latter pins banner-EXACTNESS — a loose "generated"-substring match
            # would wrongly flag it and turn this red.
            (docs / "index.md").write_text("# Packs hub\n", encoding="utf-8")
            (docs / "my-notes.md").write_text(
                "# My notes\n\nHand-authored notes about the generated reference pages.\n",
                encoding="utf-8",
            )
            self.assertEqual(gen.generate(root, docs, check=True), 0)
            # A banner-bearing page whose pack no longer exists is drift.
            orphan = gen.render_page(gen.build_reference(root, "removed-pack", pack))
            (docs / "removed-pack.md").write_text(orphan, encoding="utf-8")
            self.assertNotEqual(gen.generate(root, docs, check=True), 0)

    def test_reserved_slug_collision_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_pack(root)
            # A discovered pack whose slug collides with a hand-authored
            # docs/packs page (index, catalog-proposal) must be rejected, not
            # silently overwrite the page.
            clash = root / "packs" / "index"
            (clash / "directives").mkdir(parents=True)
            (clash / "directives" / "d.directive.yaml").write_text(
                "id: D_009\ntitle: X\n", encoding="utf-8"
            )
            docs = root / "docs" / "packs"
            with self.assertRaises(ValueError):
                gen.generate(root, docs, check=False)

    def test_checksum_changes_with_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            baseline = gen.compute_checksum(pack)
            (pack / "directives" / "d-001.directive.yaml").write_text(
                "id: D_001\ntitle: Changed\n", encoding="utf-8"
            )
            self.assertNotEqual(baseline, gen.compute_checksum(pack))

    def test_checksum_is_path_sensitive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            baseline = gen.compute_checksum(pack)
            # Same bytes, different path -> different checksum.
            src = pack / "directives" / "d-001.directive.yaml"
            src.rename(pack / "directives" / "d-002.directive.yaml")
            self.assertNotEqual(baseline, gen.compute_checksum(pack))

    def test_pack_without_readme_falls_back_to_the_authored_context_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "README.md").unlink()
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertIn("No `purpose` is declared", page)
            self.assertIn("the [Packs hub](index.md)", page)

    def test_a_retired_pack_md_is_not_read_as_the_description(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "README.md").rename(pack / "pack.md")
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertNotIn("The baseline pack every project starts with.", page)
            self.assertIn("No `purpose` is declared", page)

    def test_readme_without_a_preamble_has_a_distinct_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "README.md").write_text(
                "# built-in\n\n## Details\n\nSection prose only.\n",
                encoding="utf-8",
            )
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertIn("This pack's `README.md` has no preamble", page)
            self.assertNotIn("authors no `README.md`", page)
            self.assertNotIn("Section prose only", page)

    def test_readme_preamble_is_rendered_under_purpose(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            # The authored README.md preamble is the page's Purpose prose...
            self.assertIn(
                "## Purpose\n\nThe baseline pack every project starts with.\n",
                page,
            )
            # ...while its frontmatter-free H1, H2 section and section prose are
            # not published as the description.
            self.assertNotIn("# built-in\n", page)
            self.assertNotIn("## Details", page)
            self.assertNotIn("Section prose that must not render", page)
            self.assertNotIn("No `purpose` is declared", page)

    def test_readme_preamble_ignores_frontmatter_and_skips_blank_lead(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "README.md").write_text(
                "---\ntitle: ignored frontmatter\n---\n"
                "\n"
                "# built-in\n"
                "\n"
                "Description after frontmatter.\n",
                encoding="utf-8",
            )
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertIn("## Purpose\n\nDescription after frontmatter.\n", page)
            self.assertNotIn("ignored frontmatter", page)

    def test_readme_preamble_ignores_h2_headings_inside_fences(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "README.md").write_text(
                "# built-in\n\n"
                "Description before the fences.\n\n"
                "```markdown\n## Inside a backtick fence\n```\n\n"
                "~~~text\n## Inside a tilde fence\n~~~\n\n"
                "## Details\n\nSection prose that must not render.\n",
                encoding="utf-8",
            )
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertIn(
                "## Purpose\n\nDescription before the fences.\n\n"
                "```markdown\n## Inside a backtick fence\n```\n\n"
                "~~~text\n## Inside a tilde fence\n~~~\n",
                page,
            )
            self.assertNotIn("Section prose that must not render", page)

    def test_level_and_dependencies_are_published_by_pack_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "pack.yaml").write_text(
                "pack_id: 01ARWG13C000000000000000FG\n"
                "name: built-in\n"
                "pack_version: 1.0.0\n"
                "pack_level: org\n"
                "depends_on:\n"
                "- pack_id: 01ARWG13C000000000000000AA\n"
                "  range: '>=1.0,<2'\n"
                "- {pack_id: 01ARWG13C000000000000000BB, range: '>=2.1,<3'}\n"
                "- {pack_id: null, range: '>=1.0'}\n",
                encoding="utf-8",
            )
            foundation = root / "packs" / "foundation"
            foundation.mkdir(parents=True)
            (foundation / "pack.yaml").write_text(
                "pack_id: 01ARWG13C000000000000000AA\nname: foundation\npack_level: built-in\n", encoding="utf-8"
            )
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            # A dependency this repository holds is named and linked; any other keeps its pack_id.
            self.assertIn(
                "**Depends on:** [`foundation`](foundation.md) `>=1.0,<2`, `01ARWG13C000000000000000BB` `>=2.1,<3`",
                page,
            )
            self.assertIn("- **Label (`pack_level`, display only):** `org`", page)
            self.assertNotIn("None", page)
            self.assertIn("- **Declared version:** `1.0.0`", page)
            self.assertIn("- **Label (`pack_level`, display only):** `built-in`",
                          gen.render_page(gen.build_reference(root, "foundation", foundation)))

    def test_the_page_records_no_validation_verdict(self) -> None:
        # CI's gates are the verdict; a page that recorded one could be committed failing and still pass --check.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pack = _make_pack(root)
            (pack / "stray.txt").write_text("not pack content\n", encoding="utf-8")
            page = gen.render_page(gen.build_reference(root, "built-in", pack))
            self.assertNotIn("## Validation", page)
            self.assertNotIn("validation status", page)
            self.assertNotIn(str(root), page)
            self.assertFalse(hasattr(gen, "validate_pack"))

    def test_the_page_does_not_invite_a_purpose_field_the_closed_schema_forbids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = gen.render_page(gen.build_reference(root, "built-in", _make_pack(root)))
            # The description comes from README.md, never from a pack.yaml prose
            # field the closed descriptor schema forbids.
            self.assertNotIn("in this pack's `pack.yaml`", page)
            self.assertNotIn("schema has no such field", page)

    def test_the_page_opts_out_of_the_edit_link(self) -> None:
        # A hand edit of a generated page fails the drift gate, so the page offers no "Edit page" link.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            page = gen.render_page(gen.build_reference(root, "built-in", _make_pack(root)))
            frontmatter = page.split("---\n", 2)[1]
            self.assertIn("\neditUrl: false\n", "\n" + frontmatter)


class TrackedFilesOnlyTest(unittest.TestCase):
    """#440: only git-tracked files reach a page; a local build artefact never does."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pack = _make_pack(self.root)
        _git(self.root, "init", "-q")
        _git(self.root, "add", "-A")

    def _page(self) -> str:
        return gen.render_page(gen.build_reference(self.root, "built-in", self.pack))

    def test_untracked_and_ignored_files_leave_the_page_unchanged(self) -> None:
        before = self._page()
        (self.pack / "__pycache__").mkdir()
        (self.pack / "__pycache__" / "x.cpython-313.pyc").write_bytes(b"\x00junk")
        (self.pack / "directives" / "draft.directive.yaml").write_text("id: D_002\n", encoding="utf-8")
        (self.root / ".gitignore").write_text("*.bak\n", encoding="utf-8")
        (self.pack / "tactics" / "t-001.tactic.yaml.bak").write_text("backup\n", encoding="utf-8")
        self.assertEqual(before, self._page())
        counts, _, total = gen.build_inventory(self.pack)
        self.assertEqual(dict(counts), {"directives": 1, "tactics": 1})
        self.assertEqual(total, 4)

    def test_a_file_counts_once_it_is_added(self) -> None:
        before = gen.compute_checksum(self.pack)
        (self.pack / "directives" / "d-002.directive.yaml").write_text("id: D_002\n", encoding="utf-8")
        self.assertEqual(before, gen.compute_checksum(self.pack))
        _git(self.root, "add", "-A")
        self.assertNotEqual(before, gen.compute_checksum(self.pack))

    def test_a_tracked_file_deleted_on_disk_is_left_out(self) -> None:
        (self.pack / "tactics" / "t-001.tactic.yaml").unlink()
        counts, _, total = gen.build_inventory(self.pack)
        self.assertEqual(dict(counts), {"directives": 1})
        self.assertEqual(total, 3)

    def test_a_pack_directory_with_no_tracked_file_is_not_discovered(self) -> None:
        (self.root / "packs" / "local-only" / "directives").mkdir(parents=True)
        (self.root / "packs" / "local-only" / "directives" / "d.directive.yaml").write_text("id: D_9\n", encoding="utf-8")
        self.assertEqual([slug for slug, _ in gen.discover_packs(self.root)], ["built-in"])


if __name__ == "__main__":
    unittest.main()
