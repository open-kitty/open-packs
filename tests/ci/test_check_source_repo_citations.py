"""Tests for scripts/ci/check_source_repo_citations.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))

import check_source_repo_citations as citations  # noqa: E402

REPO_PACKS = Path(__file__).resolve().parents[2] / "packs"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class CitationCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.packs = Path(self._tmp.name) / "packs"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_repository_packs_pass(self) -> None:
        self.assertEqual(citations.check(REPO_PACKS), [])

    def test_a_source_repository_citation_in_a_consumer_pack_fails(self) -> None:
        _write(self.packs, "qa/tactics/x.tactic.yaml", "see src/specify_cli/status/store.py\n")
        _write(
            self.packs,
            "qa/templates/journey.md",
            "  - Recovered from spec-kitty core, src/charter/offering/templates/architecture/\n",
        )
        _write(self.packs, "qa/a.template", "load ./src/doctrine/x.yaml\n")
        _write(self.packs, "qa/b.feature", "Given tests\\architectural\\test_x.py\n")
        _write(self.packs, "qa/c.csv", "row,src/mission_runtime/x.py\n")
        _write(self.packs, "qa/d.md", "Ledger: someone/spec-kitty@623057f97 src/charter/x.yaml\n")
        cites = "cites the Spec Kitty source repository"
        self.assertEqual(
            citations.check(self.packs, allowed=frozenset()),
            [
                f"qa/a.template:1: {cites} (src/doctrine); consumers do not have it",
                f"qa/b.feature:1: {cites} (tests/architectural); consumers do not have it",
                f"qa/c.csv:1: {cites} (src/mission_runtime); consumers do not have it",
                f"qa/d.md:1: {cites} (src/charter); consumers do not have it",
                f"qa/tactics/x.tactic.yaml:1: {cites} (src/specify_cli); consumers do not have it",
                f"qa/templates/journey.md:1: {cites} (src/charter); consumers do not have it",
            ],
        )

    def test_the_in_house_pack_may_cite_the_source_repository(self) -> None:
        _write(
            self.packs,
            "spec-kitty-internal/procedures/x.md",
            "run tests/architectural/test_layer_rules.py\n",
        )
        self.assertEqual(citations.check(self.packs, allowed=frozenset()), [])

    def test_consumer_project_paths_are_not_citations(self) -> None:
        _write(
            self.packs,
            "qa/missions/x/templates/tasks.md",
            "Write `tests/integration/test_x.py` and `tests/unit/test_y.py`; record it in kitty-specs/<mission>/plan.md (WP01, FR-001).\n",
        )
        self.assertEqual(citations.check(self.packs, allowed=frozenset()), [])

    def test_commit_pinned_provenance_is_not_a_citation(self) -> None:
        # The former spec-kitty/<repo>@<sha> form stays accepted beside open-kitty/<repo>@<sha>.
        _write(
            self.packs,
            "qa/tactics/x.tactic.yaml",
            "notes: >\n"
            "  The import ledger, spec-kitty/spec-kitty@623057f97 src/doctrine/_reference/x.yaml, records it.\n"
            "  Provenance: spec-kitty/spec-kitty@623057f97\n"
            "  src/doctrine/_reference/y.yaml (folded onto the next line).\n"
            "  Also open-kitty/spec-kitty-charter@abcdef1 src/charter/z.yaml.\n",
        )
        self.assertEqual(citations.check(self.packs, allowed=frozenset()), [])

    def test_generated_graph_shards_are_skipped(self) -> None:
        _write(
            self.packs, "qa/directive.graph.yaml", "# generated from src/charter/drg\n"
        )
        self.assertEqual(citations.check(self.packs, allowed=frozenset()), [])

    def test_an_allowlisted_citation_passes_and_a_stale_entry_fails(self) -> None:
        _write(self.packs, "qa/x.md", "src/charter/offering/templates/\n")
        allowed = frozenset(
            {("qa/x.md", "src/charter"), ("qa/gone.md", "src/doctrine")}
        )
        problems = citations.check(self.packs, allowed=allowed)
        self.assertEqual(
            problems,
            ["qa/gone.md: no longer cites src/doctrine; remove it from ALLOWED"],
        )


if __name__ == "__main__":
    unittest.main()
