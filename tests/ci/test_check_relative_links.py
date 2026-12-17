"""Tests for scripts/ci/check_relative_links.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))

import check_relative_links as links  # noqa: E402

REPO_PACKS = Path(__file__).resolve().parents[2] / "packs"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class RelativeLinkCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.packs = Path(self._tmp.name) / "packs"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_repository_packs_pass(self) -> None:
        self.assertEqual(links.check(REPO_PACKS), [])

    def test_a_link_to_a_file_in_the_pack_passes(self) -> None:
        _write(self.packs, "qa/tactics/b.md", "target\n")
        _write(self.packs, "qa/tactics/my file.md", "target\n")
        _write(
            self.packs,
            "qa/tactics/a.md",
            "See [b](b.md#section), [raw](b.md?plain=1), [space](my%20file.md)"
            " and [web](https://example.org).\n"
            "\n"
            "    [indented code](missing.md)\n"
            "\n"
            "```\n"
            "~~~\n"
            "[still fenced](gone.md)\n"
            "```\n",
        )
        self.assertEqual(links.check(self.packs, allowed=frozenset()), [])

    def test_a_link_to_a_missing_file_fails(self) -> None:
        _write(self.packs, "qa/tactics/a.md", "See [b](missing.md).\n")
        self.assertEqual(
            links.check(self.packs, allowed=frozenset()),
            ["qa/tactics/a.md:1: link 'missing.md' target does not exist"],
        )

    def test_a_link_out_of_the_pack_fails_even_when_the_target_exists(self) -> None:
        for name in ("doc", "a b", "c", "d", "e", "f"):
            _write(self.packs, f"other/{name}.md", "exists\n")
        _write(
            self.packs,
            "qa/a.md",
            "See [doc](../other/doc.md).\n"
            "[absolute](/other/doc.md)\n"
            "[angle](<../other/a b.md>)\n"
            "[quoted](../other/c.md 'title')\n"
            "[parenthesised](../other/d.md (title))\n"
            "[see [nested] text](../other/e.md)\n"
            "[ref]: ../other/f.md\n",
        )
        self.assertEqual(
            links.check(self.packs, allowed=frozenset()),
            [
                "qa/a.md:3: link '../other/a b.md' resolves outside the pack",
                "qa/a.md:4: link '../other/c.md' resolves outside the pack",
                "qa/a.md:5: link '../other/d.md' resolves outside the pack",
                "qa/a.md:1: link '../other/doc.md' resolves outside the pack",
                "qa/a.md:6: link '../other/e.md' resolves outside the pack",
                "qa/a.md:7: link '../other/f.md' resolves outside the pack",
                "qa/a.md:2: link '/other/doc.md' resolves outside the pack",
            ],
        )

    def test_code_examples_and_placeholders_are_skipped(self) -> None:
        _write(
            self.packs,
            "qa/a.md",
            "```\n[x](missing.md)\n```\nUse `[x](missing.md)` or [y]({mission}/plan.md).\n",
        )
        self.assertEqual(links.check(self.packs, allowed=frozenset()), [])

    def test_mission_templates_are_rendered_elsewhere_and_skipped(self) -> None:
        _write(
            self.packs,
            "qa/missions/qa/templates/plan.md",
            "See [research](research.md).\n",
        )
        self.assertEqual(links.check(self.packs, allowed=frozenset()), [])

    def test_an_allowlisted_link_passes_and_a_stale_entry_fails(self) -> None:
        _write(self.packs, "qa/a.md", "See [doc](../../docs/x.md).\n")
        allowed = frozenset({("qa/a.md", "../../docs/x.md"), ("qa/gone.md", "y.md")})
        self.assertEqual(
            links.check(self.packs, allowed=allowed),
            ["qa/gone.md: link 'y.md' is gone; remove it from ALLOWED"],
        )


if __name__ == "__main__":
    unittest.main()
