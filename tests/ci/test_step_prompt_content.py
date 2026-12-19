"""Guard the mission step-prompt contradictions fixed by mission step-prompt-content-defects-01MA7GTJ.

Each guard targets a defect class that shipped and contradicted another file in the same pack, so a later edit
could reintroduce it unnoticed: a step description committing to `main` (#359), the all-pairs ownership rule
the validator no longer applies (#360), directive slugs in research prompts (#161), a review gate that never
asks about workflow changes (#222), and reads of the retired local Charter path (F2, open-packs #164).
Tags as in test_analyze_readiness_prompts.py: "red-first" fails on the pre-change content; "control" proves a
check can see what it guards on synthetic text.
"""

from __future__ import annotations

import re
import unittest
from collections.abc import Iterator
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "packs"
MISSIONS = PACKS / "foundation" / "missions"
SOFTWARE_DEV_STEPS = MISSIONS / "software-dev" / "steps"
RESEARCH_STEPS = MISSIONS / "research" / "steps"

COMMIT_TO_MAIN = re.compile(r"\bto (?:the )?main branch\b", re.IGNORECASE)
ALL_PAIRS_OWNERSHIP = re.compile(
    r"no two WPs may (?:have )?overlap|non-overlapping across all WPs|codebase-wide`? is the ONLY exemption"
    r"|never bypasses the overlap",
    re.IGNORECASE,
)
DIRECTIVE_SLUG = re.compile(r"\b0\d{2}-[a-z]+(?:-[a-z0-9]+)+\b")
RETIRED_CHARTER_PATH = re.compile(r"\.kittify/charter/")
# Closed list: steps this Mission did not edit. Their charter-path reads are left to later work under the F2
# ruling recorded on open-packs #164. It takes no new entry; an entry leaves when its step is swept.
CHARTER_PATH_NOT_YET_SWEPT = {
    SOFTWARE_DEV_STEPS / "charter.prompt.md",  # the charter step authors the Charter itself
    SOFTWARE_DEV_STEPS / "analyze.prompt.md",
}


def step_descriptions(node: object) -> Iterator[str]:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "description" and isinstance(value, str):
                yield value
            else:
                yield from step_descriptions(value)
    elif isinstance(node, list):
        for item in node:
            yield from step_descriptions(item)


def offenders(paths: list[Path], pattern: re.Pattern[str]) -> list[str]:
    found = []
    for path in paths:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if pattern.search(line):
                found.append(f"{path.relative_to(ROOT)}:{number}: {line.strip()}")
    return found


class StepPromptContent(unittest.TestCase):
    def test_no_step_description_commits_to_main(self) -> None:
        """red-first (#359): a Mission commits to its own target branch."""
        mission_types = sorted(PACKS.rglob("*.mission-type.yaml"))
        self.assertTrue(mission_types)
        found = [
            f"{path.relative_to(ROOT)}: {text}"
            for path in mission_types
            for text in step_descriptions(yaml.safe_load(path.read_text(encoding="utf-8")))
            if COMMIT_TO_MAIN.search(text)
        ]
        self.assertEqual(found, [])

    def test_tasks_prompts_state_the_dependency_aware_ownership_rule(self) -> None:
        """red-first (#360): WPs linked by a dependency path may share owned_files."""
        prompts = sorted(SOFTWARE_DEV_STEPS.glob("tasks*.md"))
        self.assertEqual(offenders(prompts, ALL_PAIRS_OWNERSHIP), [])
        for name in ("tasks", "tasks-outline", "tasks-packages", "tasks-finalize"):
            with self.subTest(step=name):
                self.assertIn("dependency path", (SOFTWARE_DEV_STEPS / f"{name}.prompt.md").read_text(encoding="utf-8"))

    def test_research_prompts_cite_directive_ids_not_slugs(self) -> None:
        """red-first (#161)."""
        self.assertEqual(offenders(sorted(RESEARCH_STEPS.glob("*.md")), DIRECTIVE_SLUG), [])

    def test_review_and_accept_ask_about_workflow_changes(self) -> None:
        """red-first (#222): a review gate's own section asks about .github/workflows/ and names the evidence file."""
        for name in ("review.prompt.md", "accept.prompt.md"):
            text = (SOFTWARE_DEV_STEPS / name).read_text(encoding="utf-8")
            sections = [s for s in re.split(r"\n(?=#{2,4} )", text) if ".github/workflows/" in s]
            with self.subTest(step=name):
                self.assertTrue(any("workflow-evidence.md" in s for s in sections))

    def test_mission_content_does_not_read_the_retired_charter_path(self) -> None:
        """red-first (F2, #164): `.kittify/charter/` is the retired local Charter representation."""
        files = sorted(
            p
            for p in MISSIONS.rglob("*")
            if p.is_file() and p.suffix in {".md", ".yaml"} and p not in CHARTER_PATH_NOT_YET_SWEPT
        )
        self.assertEqual(offenders(files, RETIRED_CHARTER_PATH), [])


class Controls(unittest.TestCase):
    def test_patterns_see_what_they_guard(self) -> None:
        """control."""
        self.assertTrue(COMMIT_TO_MAIN.search("Commit the research spec to main branch"))
        self.assertFalse(COMMIT_TO_MAIN.search("Commit the research spec to the mission's branch"))
        self.assertTrue(ALL_PAIRS_OWNERSHIP.search("- `owned_files`: globs - no two WPs may overlap."))
        self.assertTrue(ALL_PAIRS_OWNERSHIP.search("No two WPs may have overlapping `owned_files`."))
        self.assertTrue(ALL_PAIRS_OWNERSHIP.search("`codebase-wide` is the ONLY exemption."))
        self.assertFalse(ALL_PAIRS_OWNERSHIP.search("The only exemption is a `planning_artifact` WP."))
        self.assertTrue(DIRECTIVE_SLUG.search("per the `029-agent-commit-signing-policy` directive"))
        self.assertFalse(DIRECTIVE_SLUG.search("per `DIRECTIVE_029` - Agent Commit Signing Policy"))
        self.assertTrue(RETIRED_CHARTER_PATH.search("from `.kittify/charter/charter.md`"))
        for path in CHARTER_PATH_NOT_YET_SWEPT:  # an entry leaves the list once its step is swept
            self.assertTrue(offenders([path], RETIRED_CHARTER_PATH), path)
        self.assertTrue(DIRECTIVE_SLUG.search("## Specification Fidelity (010-specification-fidelity-requirement)"))

    def test_description_walker_reaches_nested_steps(self) -> None:
        """control."""
        doc = {"steps": [{"id": "a", "description": "x"}, {"nested": {"description": "y"}}]}
        self.assertEqual(list(step_descriptions(doc)), ["x", "y"])


if __name__ == "__main__":
    unittest.main()
