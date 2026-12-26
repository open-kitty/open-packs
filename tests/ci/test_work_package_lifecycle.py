"""The foundation work-package lifecycle names the guards core enforces on each transition (#291).

Operator ruling (2026-11-21): declare ``dependency-ready``, ``implementation-ready``,
``review-approved`` and ``review-ref`` where core's status model checks them; leave
``transition-context-complete`` undeclared; split the ``start`` and ``reset`` entries per source
lane so each guard sits only on the edges core checks.
"""

from __future__ import annotations

import re
import unittest
from collections import Counter
from pathlib import Path

import yaml

FOUNDATION = Path(__file__).resolve().parents[2] / "packs" / "foundation"
LIFECYCLE = FOUNDATION / "lifecycles" / "work-package.lifecycle.yaml"
GUARDS = FOUNDATION / "guards"

NON_TERMINAL = ("planned", "claimed", "in_progress", "for_review", "in_review", "approved", "blocked")

#: (from, to) -> (event, the guard refs); every entry blocks.
EXPECTED_EDGES: dict[tuple[str, str], tuple[str | None, list[str]]] = {
    ("planned", "claimed"): ("claim", ["dependency-ready"]),
    ("claimed", "in_progress"): ("start", ["dependency-ready"]),
    ("blocked", "in_progress"): ("start", []),
    ("in_progress", "for_review"): (None, ["implementation-ready", "spec-kitty-pre-review"]),
    ("for_review", "in_review"): ("start_review", []),
    ("in_progress", "approved"): ("approve", ["review-approved"]),
    ("in_review", "approved"): ("approve", ["review-approved"]),
    ("approved", "done"): ("complete", ["review-approved"]),
    ("in_review", "in_progress"): ("changes_requested", ["review-ref"]),
    ("approved", "in_progress"): ("changes_requested", ["review-ref"]),
    ("in_progress", "planned"): ("reset", []),
    ("in_review", "planned"): ("reset", []),
    ("approved", "planned"): ("reset", ["review-ref"]),
    **{(lane, "blocked"): ("block", []) for lane in NON_TERMINAL if lane != "blocked"},
    **{(lane, "canceled"): ("cancel", []) for lane in NON_TERMINAL},
}

#: Guard id -> (implementing built-in, on_indeterminate; absent means block).
EXPECTED_GUARD_FILES: dict[str, tuple[str, str]] = {
    "spec-kitty-pre-review": ("builtin:spec-kitty-pre-review", "pass"),
    "dependency-ready": ("builtin:dependency-ready", "block"),
    "implementation-ready": ("builtin:implementation-ready", "block"),
    "review-approved": ("builtin:review-approved", "block"),
    "review-ref": ("builtin:review-ref", "block"),
}


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _edges(lifecycle: dict) -> list[tuple[tuple[str, str], dict]]:
    edges = []
    for transition in lifecycle["transitions"]:
        sources = transition["from"]
        for source in [sources] if isinstance(sources, str) else sources:
            edges.append(((source, transition["to"]), transition))
    return edges


class WorkPackageLifecycleGuardsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.maxDiff = None
        self.edges = _edges(_load(LIFECYCLE))

    def test_each_edge_is_declared_once(self) -> None:
        dupes = [edge for edge, n in Counter(edge for edge, _ in self.edges).items() if n > 1]
        self.assertEqual(dupes, [], "an edge appears in more than one transition entry")

    def test_each_edge_has_its_event_and_the_blocking_guards_core_enforces_on_it(self) -> None:
        # blocking absent means true; a report-only entry would make the guard advisory. Ref order carries no meaning.
        actual = {edge: (t.get("event"), sorted((g["ref"], g.get("blocking", True)) for g in t.get("guard", []))) for edge, t in self.edges}
        expected = {edge: (event, sorted((ref, True) for ref in refs)) for edge, (event, refs) in EXPECTED_EDGES.items()}
        self.assertEqual(actual, expected)

    def test_only_approved_to_done_invokes_the_executors_landing(self) -> None:
        # Operator ruling of 25 Dec 2026: "land" is an authored invocation of the executor's landing capability on
        # approved -> done (on_transition executor_action land, charter ADR-0096), and on no other edge.
        actions = {key: entry.get("on_transition") for key, entry in self.edges if entry.get("on_transition")}
        self.assertEqual(actions, {("approved", "done"): [{"executor_action": "land"}]})

    def test_only_the_cancel_edges_declare_the_operator_authority(self) -> None:
        # Charter ADR-0097 decision 6: canceling a work package is an authored edge with its authority. The edge
        # names the kind (operator), never a holder; no other edge of this lifecycle declares one.
        authorities = {key: entry["authority"] for key, entry in self.edges if "authority" in entry}
        self.assertEqual(authorities, {(lane, "canceled"): "operator" for lane in NON_TERMINAL})

    def test_every_guard_file_is_the_builtin_it_is_named_for(self) -> None:
        files = {path.name.removesuffix(".guard.yaml"): _load(path) for path in GUARDS.glob("*.guard.yaml")}
        self.assertEqual(set(files), set(EXPECTED_GUARD_FILES))
        for guard_id, (implemented_by, on_indeterminate) in EXPECTED_GUARD_FILES.items():
            guard = files[guard_id]
            self.assertEqual(guard["implemented_by"], implemented_by, guard_id)
            self.assertEqual(guard.get("on_indeterminate", "block"), on_indeterminate, guard_id)


if __name__ == "__main__":
    unittest.main()


SOFTWARE_DEV = FOUNDATION / "missions" / "software-dev" / "software-dev.mission-type.yaml"
MOVE_TASK_TARGET = re.compile(r"move-task\s+\S+\s+--to\s+([a-z_]+)")


class SoftwareDevDeclaresOnlyLifecycleMovesTest(unittest.TestCase):
    """software-dev's declared work-package moves and completion stay inside the lifecycle it names (#502).

    A declared move that is not an edge, or a ``completes_when`` state the lifecycle lacks, is a definition no
    executor can honour; a step command that moves a work package to a lane its own declaration omits is the
    declaration drifting from the step.
    """

    def setUp(self) -> None:
        self.lifecycle = _load(LIFECYCLE)
        self.mission = _load(SOFTWARE_DEV)
        self.edges = {key for key, _ in _edges(self.lifecycle)}
        self.states = {state["id"] for state in self.lifecycle["states"]}

    def test_it_names_the_foundation_lifecycle(self) -> None:
        self.assertEqual(self.mission["work_package_lifecycle"], {"lifecycle": self.lifecycle["id"]})

    def test_every_declared_move_is_an_edge_and_every_completion_state_exists(self) -> None:
        for step in self.mission["steps"]:
            with self.subTest(step=step["id"]):
                for move in step.get("work_package_moves", []):
                    edge = (move["transition"]["from"], move["transition"]["to"])
                    self.assertIn(edge, self.edges, f"{step['id']} declares {edge}, which is not a lifecycle edge")
                for state in step.get("completes_when", {}).get("work_packages_in", []):
                    self.assertIn(state, self.states)

    def test_each_step_command_moves_only_to_a_lane_its_step_declares(self) -> None:
        for step in self.mission["steps"]:
            targets = {move["transition"]["to"] for move in step.get("work_package_moves", [])}
            for substep in step.get("substeps", []):
                for match in MOVE_TASK_TARGET.finditer(substep.get("command", "")):
                    with self.subTest(step=step["id"], substep=substep.get("id")):
                        self.assertIn(match.group(1), targets)
