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
    ("blocked", "in_progress"): ("unblock", []),
    ("in_progress", "for_review"): (None, ["implementation-ready", "spec-kitty-pre-review"]),
    ("for_review", "in_review"): ("start_review", []),
    ("in_review", "approved"): ("approve", ["implementation-ready", "review-approved", "review-independent"]),
    ("approved", "done"): ("complete", ["implementation-ready", "review-approved", "review-independent"]),
    ("for_review", "in_progress"): ("withdraw", ["review-ref"]),
    ("in_review", "in_progress"): ("changes_requested", ["review-ref"]),
    ("approved", "in_progress"): ("changes_requested", ["review-ref"]),
    ("in_progress", "planned"): ("reset", []),
    ("in_review", "planned"): ("reset", []),
    ("approved", "planned"): ("reset", ["review-ref"]),
    **{(lane, "blocked"): ("block", []) for lane in NON_TERMINAL if lane != "blocked"},
    **{(lane, "canceled"): ("cancel", []) for lane in NON_TERMINAL},
}

#: The review-independent entry every approving edge carries (Operator rulings of 26 and 27 Dec 2026).
REVIEW_INDEPENDENT_CONFIG = {
    "separation": [["role"], ["profile", "tool"]],
    "reviewer_events": ["start_review", "approve"],
    "implementer_events": ["claim", "start", "next"],
    "since_events": ["reset"],
}

#: Guard id -> (implementing built-in, on_indeterminate; absent means block).
EXPECTED_GUARD_FILES: dict[str, tuple[str, str]] = {
    "spec-kitty-pre-review": ("builtin:spec-kitty-pre-review", "pass"),
    "dependency-ready": ("builtin:dependency-ready", "block"),
    "implementation-ready": ("builtin:implementation-ready", "block"),
    "review-approved": ("builtin:review-approved", "block"),
    "review-independent": ("builtin:review-independent", "block"),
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

    def test_only_canceled_excludes_its_contribution_from_incorporation(self) -> None:
        # Architect ruling of 29 Dec 2026, charter ADR-0099: the lifecycle declares it; no reader infers it from the
        # state's name, its outcome or its edges.
        declared = {state["id"]: state["incorporation"] for state in _load(LIFECYCLE)["states"] if "incorporation" in state}
        self.assertEqual(declared, {"canceled": "excluded"})

    def test_only_cancel_withdraw_and_reset_declare_the_operator_authority(self) -> None:
        # Charter ADR-0097 decision 6: canceling a work package is an authored edge with its authority. The edge
        # names the kind (operator), never a holder; no edge but cancel, withdraw and the resets declares one.
        # Withdrawing a work package from for_review is an override too (S1b-α's request, as the Operator confirmed).
        authorities = {key: entry["authority"] for key, entry in self.edges if "authority" in entry}
        expected = {(lane, "canceled"): "operator" for lane in NON_TERMINAL}
        expected[("for_review", "in_progress")] = "operator"
        # Reopening an accepted work package is on operator authority (Operator ruling of 26 Dec 2026).
        expected[("approved", "planned")] = "operator"
        # Every reset restarts the history review-independent reads (since_events), so only an operator may take one
        # (Operator ruling of 27 Dec 2026, #531).
        expected[("in_progress", "planned")] = "operator"
        expected[("in_review", "planned")] = "operator"
        self.assertEqual(authorities, expected)

    def test_every_approving_edge_requires_the_implementation(self) -> None:
        # #531: a work package that was claimed and produced nothing must not be approved.
        for (source, target), entry in self.edges:
            if target in ("approved", "done"):
                with self.subTest(edge=(source, target)):
                    self.assertIn("implementation-ready", [g["ref"] for g in entry.get("guard", [])])

    def test_every_approving_edge_requires_an_independent_review(self) -> None:
        # #531, charter #897: the reviewer is separated from the implementer under the Operator's rule (roles differ
        # AND profile or tool differs; a role difference alone never separates), and every approving edge says so alike.
        lifecycle_events = {t.get("event", "next") for t in _load(LIFECYCLE)["transitions"]}
        for (source, target), entry in self.edges:
            if target not in ("approved", "done"):
                continue
            with self.subTest(edge=(source, target)):
                configs = [g.get("config") for g in entry.get("guard", []) if g["ref"] == "review-independent"]
                self.assertEqual(configs, [REVIEW_INDEPENDENT_CONFIG])
        named = {e for key in ("reviewer_events", "implementer_events", "since_events") for e in REVIEW_INDEPENDENT_CONFIG[key]}
        self.assertLessEqual(named, lifecycle_events)
        self.assertFalse(set(REVIEW_INDEPENDENT_CONFIG["reviewer_events"]) & set(REVIEW_INDEPENDENT_CONFIG["implementer_events"]))

    def test_the_review_independent_config_fits_the_pinned_contract(self) -> None:
        # The config schema of builtin:review-independent is the packs contract's, not the pack's; Charter checks the
        # config against it at load. Check it here too, against the pinned contract as every reader resolves it.
        import json
        import sys

        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
        import validate_pack_schemas

        schema_path = validate_pack_schemas.pinned_contract_dir() / "interfaces" / "builtin-review-independent.config.schema.json"
        if not schema_path.is_file():
            self.skipTest("no review-independent config schema in the pinned contract (it arrives with contract-packs rc.8)")
        import jsonschema

        validator = jsonschema.Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
        for key, entry in self.edges:
            for guard in entry.get("guard", []):
                if guard["ref"] == "review-independent":
                    with self.subTest(edge=key):
                        self.assertEqual([e.message for e in validator.iter_errors(guard.get("config", {}))], [])

    def test_every_approval_passes_a_recorded_review(self) -> None:
        # #531 (Operator ruling of 27 Dec 2026): approve is taken only from in_review, so every approval follows a
        # recorded next and start_review; the move out of blocked is unblock, which is neither an implementer nor a
        # reviewer event, so a reviewer who unblocks is not recorded as an implementer.
        into_approved = sorted(source for (source, target), _ in self.edges if target == "approved")
        self.assertEqual(into_approved, ["in_review"])
        events = {key: entry.get("event", "next") for key, entry in self.edges}
        self.assertEqual(events[("blocked", "in_progress")], "unblock")
        self.assertNotIn("unblock", REVIEW_INDEPENDENT_CONFIG["implementer_events"] + REVIEW_INDEPENDENT_CONFIG["reviewer_events"])

    def test_the_independence_guard_declares_no_config_schema(self) -> None:
        # Its config schema is the packs contract's (builtin-review-independent.config.schema.json); a guard
        # implemented by builtin:review-independent that declares one is refused at load.
        self.assertNotIn("config_schema", _load(GUARDS / "review-independent.guard.yaml"))

    def test_both_dependency_ready_edges_carry_the_same_config(self) -> None:
        # #531: the claim and the start from claimed judge dependencies alike.
        configs = [g.get("config") for edge, t in self.edges for g in t.get("guard", []) if g["ref"] == "dependency-ready"]
        self.assertEqual(len(configs), 2)
        self.assertIsNotNone(configs[0])
        self.assertEqual(configs[0], configs[1])

    def test_every_guard_file_is_the_builtin_it_is_named_for(self) -> None:
        files = {path.name.removesuffix(".guard.yaml"): _load(path) for path in GUARDS.glob("*.guard.yaml")}
        self.assertEqual(set(files), set(EXPECTED_GUARD_FILES))
        for guard_id, (implemented_by, on_indeterminate) in EXPECTED_GUARD_FILES.items():
            guard = files[guard_id]
            self.assertEqual(guard["implemented_by"], implemented_by, guard_id)
            self.assertEqual(guard.get("on_indeterminate", "block"), on_indeterminate, guard_id)


class GuardConfigNamesLifecycleStatesTest(unittest.TestCase):
    """Every state a name-free built-in guard's config names is a state of that lifecycle, in every pack (#531).

    Charter checks the config's shape, not that its states exist; a misspelled state would silently block claims.
    """

    STATE_LISTS = {"dependency-ready": ("satisfied_by", "satisfied_with_operator_reason"), "review-approved": ("review_states",)}

    def test_every_configured_state_exists_and_the_dependency_lists_do_not_overlap(self) -> None:
        for path in sorted(FOUNDATION.parent.glob("*/lifecycles/*.lifecycle.yaml")):
            lifecycle = _load(path)
            states = {state["id"] for state in lifecycle["states"]}
            for edge, transition in _edges(lifecycle):
                for entry in transition.get("guard", []):
                    keys = self.STATE_LISTS.get(entry["ref"].rsplit(":", 1)[-1])
                    if not keys or "config" not in entry:
                        continue
                    with self.subTest(lifecycle=path.name, edge=edge, guard=entry["ref"]):
                        lists = [entry["config"].get(key, []) for key in keys]
                        for named in lists:
                            self.assertLessEqual(set(named), states)
                        if len(lists) == 2:
                            self.assertFalse(set(lists[0]) & set(lists[1]))
                        if entry["ref"].endswith("dependency-ready"):
                            self.assertIn("satisfied_by", entry["config"])


class GuardConfigRefusesYamlWordsTest(unittest.TestCase):
    """A state a guard's config names cannot be a word a YAML 1.1 reader takes for a boolean or null (#532)."""

    STATE_LISTS = GuardConfigNamesLifecycleStatesTest.STATE_LISTS

    def test_yaml_words_are_refused_and_a_state_id_is_accepted(self) -> None:
        import jsonschema

        for guard_id, keys in self.STATE_LISTS.items():
            schema = _load(GUARDS / f"{guard_id}.guard.yaml")["config_schema"]
            validator = jsonschema.Draft202012Validator(schema)
            for key in keys:
                base = {"satisfied_by": ["approved"]} if guard_id == "dependency-ready" else {}
                with self.subTest(guard=guard_id, key=key):
                    self.assertTrue(validator.is_valid({**base, key: ["approved"]}))
                    for word in ("true", "false", "null", "yes", "off"):
                        self.assertFalse(validator.is_valid({**base, key: [word]}), word)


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
