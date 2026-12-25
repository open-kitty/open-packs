"""The research-inquiry Mission Type in the analysis-research pack: its definition, its lifecycle and its two guard/1 assets.

The definition is authored from Operation Crossroads' research-inquiry specimen (Wayfinder 3e3f779) in Charter
rc.10's contract. These tests pin what was authored and how the guard assets behave under guard/1: one JSON object
on stdin; exit 0 pass, 1 fail, 2 could not evaluate; a {verdict, findings} object on stdout. The stdin keys are
assumed (spec-kitty-charter #879), the workspace in a generic `details` field under the pack's own key; the guards fail closed without them.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

PACK = Path(__file__).resolve().parents[2] / "packs" / "analysis-research"
MISSION = PACK / "missions" / "research-inquiry" / "research-inquiry.mission-type.yaml"
LIFECYCLE = PACK / "lifecycles" / "research-inquiry.lifecycle.yaml"
ASSETS = PACK / "assets"


def _load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class LifecycleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.lifecycle = _load(LIFECYCLE)

    def test_states_and_terminal_outcomes(self) -> None:
        states = {s["id"]: s for s in self.lifecycle["states"]}
        self.assertEqual(list(states), ["proposed", "investigating", "challenged", "accepted", "rejected"])
        self.assertEqual(self.lifecycle["initial"], "proposed")
        terminal = {k: s.get("outcome") for k, s in states.items() if s.get("terminal")}
        self.assertEqual(terminal, {"accepted": "complete", "rejected": "complete-negative"})

    def test_edges_events_and_guards(self) -> None:
        edges = {
            (t["from"], t["to"]): (t.get("event"), [(g["ref"], g.get("config")) for g in t.get("guard", [])])
            for t in self.lifecycle["transitions"]
        }
        def opposed(verdict):
            return [("opposed-review-recorded", {"min_opposed": 1, "verdict": verdict})]
        self.assertEqual(edges, {
            ("proposed", "investigating"): ("start", []),
            ("proposed", "rejected"): ("out_of_scope", []),
            ("investigating", "challenged"): ("submit", [("evidence-cited", None)]),
            ("challenged", "investigating"): ("more_evidence", opposed("more-evidence")),
            ("challenged", "accepted"): ("sufficient", opposed("accept")),
            ("challenged", "rejected"): ("refuted", opposed("reject")),
        })


class MissionTypeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mission = _load(MISSION)
        self.steps = {s["id"]: s for s in self.mission["steps"]}
        lifecycle = _load(LIFECYCLE)
        self.edges = {(t["from"], t["to"]) for t in lifecycle["transitions"]}
        self.states = {s["id"] for s in lifecycle["states"]}

    def test_references_its_own_lifecycle(self) -> None:
        self.assertEqual(self.mission["work_package_lifecycle"], {"lifecycle": "research-inquiry"})

    def test_every_move_is_a_lifecycle_edge_and_every_completion_state_exists(self) -> None:
        for step in self.steps.values():
            for move in step.get("work_package_moves", []):
                edge = (move["transition"]["from"], move["transition"]["to"])
                self.assertIn(edge, self.edges, f"{step['id']} moves along {edge}, which the lifecycle lacks")
            for state in step.get("completes_when", {}).get("work_packages_in", []):
                self.assertIn(state, self.states, f"{step['id']} completes on unknown state {state}")

    def test_moves_completion_and_transitions_as_authored(self) -> None:
        moves = {k: [(m["transition"]["from"], m["transition"]["to"]) for m in s.get("work_package_moves", [])]
                 for k, s in self.steps.items()}
        self.assertEqual(moves, {
            "frame-question": [],
            "investigate": [("proposed", "investigating"), ("proposed", "rejected"), ("investigating", "challenged")],
            "challenge-findings": [("challenged", "investigating"), ("challenged", "accepted"),
                                   ("challenged", "rejected")],
            "publish-findings": [],
        })
        # Every lifecycle edge is performed by exactly one step.
        self.assertEqual(sorted(sum(moves.values(), [])), sorted(self.edges))
        completes = {k: s.get("completes_when", {}).get("work_packages_in") for k, s in self.steps.items()}
        self.assertEqual(completes, {
            "frame-question": None,
            "investigate": ["challenged", "accepted", "rejected"],
            "challenge-findings": ["investigating", "accepted", "rejected"],
            "publish-findings": ["accepted", "rejected"],
        })
        transitions = {k: [(t["to"], t.get("event")) for t in s.get("transitions", [])] for k, s in self.steps.items()}
        self.assertEqual(transitions, {
            "frame-question": [],
            "investigate": [],
            "challenge-findings": [("investigate", "reinvestigate"), ("publish-findings", "all_decided")],
            "publish-findings": [("end", "published"), ("investigate", "reinvestigate")],
        })
        self.assertEqual(self.steps["challenge-findings"]["role"], "reviewer")

    def test_only_the_question_and_the_findings_block(self) -> None:
        # A Mission with no lines of inquiry, or whose every line is out of scope, must still complete.
        blocking = sorted(
            a["path_pattern"]
            for step in self.steps.values()
            for key in ("expected_output_artifacts", "expected_input_artifacts")
            for a in step.get(key, [])
            if a.get("blocking")
        )
        self.assertEqual(set(blocking), {"question.md", "findings.md"})

    def test_every_prompt_exists(self) -> None:
        for step in self.steps.values():
            self.assertTrue((MISSION.parent / step["prompt_path"]).is_file(), step["prompt_path"])


class GuardFilesTest(unittest.TestCase):
    def test_each_guard_names_an_executable_asset_of_this_pack(self) -> None:
        expected = {"evidence-cited": "evidence-cited-guard", "opposed-review-recorded": "opposed-review-guard"}
        sidecars = {_load(p)["id"]: _load(p) for p in ASSETS.glob("*.asset.yaml")}
        for guard_id, asset_id in expected.items():
            guard = _load(PACK / "guards" / f"{guard_id}.guard.yaml")
            self.assertEqual(guard["interface"], "guard/1")
            self.assertEqual(guard["implemented_by"], f"asset:{asset_id}")
            self.assertEqual(guard.get("on_indeterminate"), "block", "the guards fail closed")
            self.assertIs(guard["limits"]["network"], False)
            executable = sidecars[asset_id]["executable"]
            self.assertEqual(executable["runtime"], "python")
            self.assertTrue((ASSETS / executable["entry"]).is_file())


def _run(script: str, request) -> tuple[int, dict]:
    stdin = request if isinstance(request, str) else json.dumps(request)
    done = subprocess.run([sys.executable, str(ASSETS / script)], input=stdin, capture_output=True, text=True,
                          timeout=30, check=False)
    verdict = json.loads(done.stdout)
    return done.returncode, verdict


class GuardBehaviourTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name).resolve()
        self.space = self.root / "kitty-specs" / "m"
        self.space.mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def request(self, **over) -> dict:
        base = {"repository_root": str(self.root), "details": {"inquiry_workspace": "kitty-specs/m"},
                "work_package_id": "WP01", "config": {"min_opposed": 1, "verdict": "accept"}}
        base.update(over)
        return {k: v for k, v in base.items() if v is not None}

    def write(self, relative: str, text: str) -> Path:
        path = self.space / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def evidence_hash(self) -> str:
        return hashlib.sha256((self.space / "evidence" / "WP01.md").read_bytes()).hexdigest()

    def review(self, name: str, verdict: str, digest: str | None = None, stance: str = "opposed") -> None:
        digest = digest or self.evidence_hash()
        self.write(f"challenges/WP01/{name}.review.md",
                   f"# Review\nstance: {stance}\nverdict: {verdict}\nevidence-sha256: {digest}\nThe source says otherwise.\n")

    def assertVerdict(self, outcome, code: int) -> None:  # noqa: N802 - unittest style
        returned, verdict = outcome
        self.assertEqual(returned, code, verdict)
        self.assertEqual(verdict["verdict"], {0: "pass", 1: "fail", 2: "indeterminate"}[code])
        self.assertTrue(verdict["findings"] and all("message" in f for f in verdict["findings"]))

    def test_evidence_cited(self) -> None:
        script = "evidence_cited_guard.py"
        self.assertVerdict(_run(script, self.request()), 1)  # no note
        self.write("evidence/WP01.md", "# Evidence\nThe source says so.\nsource:\n")
        self.assertVerdict(_run(script, self.request()), 1)  # an empty source line cites nothing
        self.write("evidence/WP01.md", "# Evidence\nsource:\n\nRFC 9110\n")
        self.assertVerdict(_run(script, self.request()), 1)  # a citation must sit on the source line itself
        self.write("evidence/WP01.md", "# Evidence\nsource: RFC 9110, section 15.5\n")
        self.assertVerdict(_run(script, self.request()), 0)
        absolute = self.request(details={"inquiry_workspace": str(self.space)})
        self.assertVerdict(_run(script, absolute), 0)

    def test_opposed_review_recorded(self) -> None:
        script = "opposed_review_guard.py"
        self.assertVerdict(_run(script, self.request()), 1)  # no evidence, no reviews
        self.write("evidence/WP01.md", "source: a\n")
        self.assertVerdict(_run(script, self.request()), 1)  # no reviews
        self.review("r-1", "accept", stance="supportive")
        self.assertVerdict(_run(script, self.request()), 1)  # not opposed
        self.review("r-2", "reject")
        self.assertVerdict(_run(script, self.request()), 1)  # opposed, but the wrong verdict for accepting
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 1, "verdict": "reject"})), 0)
        self.review("r-3", "accept")
        self.assertVerdict(_run(script, self.request()), 0)
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 2, "verdict": "accept"})), 1)
        self.write("evidence/WP01.md", "source: a\nsource: b, new evidence\n")
        self.assertVerdict(_run(script, self.request()), 1)  # the reviews are of earlier evidence
        self.review("r-4", "accept")
        self.assertVerdict(_run(script, self.request()), 0)

    def test_both_fail_closed_on_an_unreadable_or_unsafe_request(self) -> None:
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            with self.subTest(script=script):
                self.assertVerdict(_run(script, "not json"), 2)
                self.assertVerdict(_run(script, "x" * 70_000), 2)
                self.assertVerdict(_run(script, self.request(details=None)), 2)
                self.assertVerdict(_run(script, self.request(details={"other": "x"})), 2)
                self.assertVerdict(_run(script, self.request(details={"inquiry_workspace": ""})), 2)
                self.assertVerdict(_run(script, self.request(details={"inquiry_workspace": "../.."})), 2)
                self.assertVerdict(_run(script, self.request(details={"inquiry_workspace": str(outside)})), 2)
                self.assertVerdict(_run(script, self.request(work_package_id=None)), 2)
                self.assertVerdict(_run(script, self.request(work_package_id=7)), 2)
                self.assertVerdict(_run(script, self.request(repository_root=None)), 2)
                self.assertVerdict(_run(script, self.request(repository_root="relative/root")), 2)
                self.assertVerdict(_run(script, self.request(work_package_id="../escape")), 2)
        self.assertVerdict(_run("opposed_review_guard.py", self.request(config={"min_opposed": 0, "verdict": "accept"})), 2)
        self.assertVerdict(_run("opposed_review_guard.py", self.request(config={"min_opposed": 1})), 2)

    def test_both_are_bounded_and_follow_no_link(self) -> None:
        self.write("evidence/WP01.md", "source: x\n" + "y" * 1_048_577)
        self.assertVerdict(_run("evidence_cited_guard.py", self.request()), 2)
        self.write("evidence/WP01.md", "source: x\n")
        for n in range(201):
            self.review(f"r-{n:03}", "accept")
        self.assertVerdict(_run("opposed_review_guard.py", self.request()), 2)
        (self.space / "evidence" / "WP02.md").symlink_to(self.space / "evidence" / "WP01.md")
        self.assertVerdict(_run("evidence_cited_guard.py", self.request(work_package_id="WP02")), 2)
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        (outside / "WP03.md").write_text("source: x\n", encoding="utf-8")
        linked = self.root / "kitty-specs" / "n"
        linked.mkdir()
        (linked / "evidence").symlink_to(outside, target_is_directory=True)
        self.assertVerdict(_run("evidence_cited_guard.py", self.request(work_package_id="WP03", details={"inquiry_workspace": "kitty-specs/n"})), 2)


if __name__ == "__main__":
    unittest.main()
