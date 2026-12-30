"""The research-inquiry Mission Type in the analysis-research pack: its definition, its lifecycle and its two guard/1 assets.

The definition is authored from Operation Crossroads' research-inquiry specimen (Wayfinder 3e3f779) in Charter
rc.10's contract. These tests pin what was authored and how the guard assets behave under guard/1: one JSON object
on stdin; exit 0 pass, 1 fail, 2 could not evaluate; a {verdict, findings} object on stdout. The stdin keys are
the published guard/1 input (spec-kitty-charter #886): `interface`, `config` and three keys of `parameters`; the guards fail closed without them.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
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


LANDING = {("accepted", "consolidated"), ("rejected", "consolidated")}


def _edges(lifecycle: dict) -> list[tuple[str, str, dict]]:
    """Every (from, to, transition), with a list of source states expanded."""
    return [(source, t["to"], t) for t in lifecycle["transitions"]
            for source in (t["from"] if isinstance(t["from"], list) else [t["from"]])]


class LifecycleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.lifecycle = _load(LIFECYCLE)

    def test_states_and_terminal_outcomes(self) -> None:
        states = {s["id"]: s for s in self.lifecycle["states"]}
        self.assertEqual(list(states), ["proposed", "investigating", "challenged", "accepted", "rejected",
                                        "consolidated"])
        self.assertEqual(self.lifecycle["initial"], "proposed")
        terminal = {k: s.get("outcome") for k, s in states.items() if s.get("terminal")}
        self.assertEqual(terminal, {"consolidated": None})

    def test_edges_events_and_guards(self) -> None:
        edges = {
            (source, target): (t.get("event"), [(g["ref"], g.get("config")) for g in t.get("guard", [])])
            for source, target, t in _edges(self.lifecycle)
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
            ("accepted", "consolidated"): ("consolidate", []),
            ("rejected", "consolidated"): ("consolidate", []),
        })

    def test_both_decisions_land_and_no_state_is_excluded(self) -> None:
        # A refuted line is a finding too: findings.md cites its evidence, so a rejected line's record must reach the
        # target as an accepted line's does (charter ADR-0096 land, ADR-0099 incorporation).
        landing = {(source, target) for source, target, t in _edges(self.lifecycle)
                   if {"executor_action": "land"} in t.get("on_transition", [])}
        self.assertEqual(landing, LANDING)
        self.assertEqual([s["id"] for s in self.lifecycle["states"] if "incorporation" in s], [])


class MissionTypeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mission = _load(MISSION)
        self.steps = {s["id"]: s for s in self.mission["steps"]}
        lifecycle = _load(LIFECYCLE)
        self.edges = {(source, target) for source, target, _ in _edges(lifecycle)}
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
        # Every lifecycle edge is performed by exactly one step, except the landings, which the executor performs.
        self.assertEqual(sorted(sum(moves.values(), [])), sorted(self.edges - LANDING))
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

    def test_the_question_at_least_one_line_and_the_findings_block(self) -> None:
        # Every inquiry frames at least one line (Operator ruling: require a line), so no finding is published
        # without an opposed challenge; a Mission whose every line is out of scope must still complete.
        blocking = sorted(
            a["path_pattern"]
            for step in self.steps.values()
            for key in ("expected_output_artifacts", "expected_input_artifacts")
            for a in step.get(key, [])
            if a.get("blocking")
        )
        self.assertEqual(set(blocking), {"question.md", "inquiries/*.md", "findings.md"})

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


def _run(script: str, request, timeout: float = 30) -> tuple[int, dict]:
    stdin = request if isinstance(request, str) else json.dumps(request)
    done = subprocess.run([sys.executable, str(ASSETS / script)], input=stdin, capture_output=True, text=True,
                          timeout=timeout, check=False)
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

    PARAMETER_KEYS = ("repository_root", "work_package_id", "mission_directory")

    def request(self, **over) -> dict:
        """A guard/1 input object (contracts/packs/interfaces/guard-1.input.schema.json); the three parameter keys and
        config can be overridden, and None removes one."""
        params = {"repository_root": str(self.root), "work_package_id": "WP01", "mission_directory": "kitty-specs/m"}
        base = {
            "interface": "guard/1",
            "definition": {
                "guard": {"pack": "analysis-research", "id": "opposed-review-recorded"},
                "mission_type": {"pack": "analysis-research", "id": "research-inquiry"},
                "lifecycle": {"pack": "analysis-research", "id": "research-inquiry"},
                "from": "challenged", "to": "accepted", "event": "sufficient",
            },
            "config": {"min_opposed": 1, "verdict": "accept"},
            "parameters": params,
        }
        for key in self.PARAMETER_KEYS:
            if key in over:
                value = over.pop(key)
                if value is None:
                    params.pop(key)
                else:
                    params[key] = value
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

    def test_the_request_the_guards_read_is_a_guard1_input(self) -> None:
        # The tests drive the guards with the published guard/1 input (spec-kitty-charter #886). Validate the request
        # shape against the interface schema of the pinned contract, resolved as every other contract reader does it
        # ($CHARTER_CONTRACT_DIR in CI, scripts/ci/charter_contract.sh otherwise, #519).
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
        import validate_pack_schemas

        schema_path = validate_pack_schemas.pinned_contract_dir() / "interfaces" / "guard-1.input.schema.json"
        if not schema_path.is_file():
            self.skipTest("no guard-1.input schema in the pinned contract (it arrives with Charter rc.11)")
        import jsonschema

        validator = jsonschema.Draft202012Validator(json.loads(schema_path.read_text(encoding="utf-8")))
        self.assertEqual([e.message for e in validator.iter_errors(self.request())], [])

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
        absolute = self.request(mission_directory=str(self.space))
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
        (self.space / "challenges" / "WP01" / "r-2.review.md").unlink()
        self.review("r-3", "accept")
        self.assertVerdict(_run(script, self.request()), 0)
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 2, "verdict": "accept"})), 1)
        earlier = self.evidence_hash()
        self.write("evidence/WP01.md", "source: a\nsource: b, new evidence\n")
        self.assertVerdict(_run(script, self.request()), 1)  # the reviews are of earlier evidence
        self.review("r-4", "accept")
        self.assertVerdict(_run(script, self.request()), 0)
        self.review("r-5", "reject", digest=earlier)  # a different verdict on earlier evidence is no conflict
        self.assertVerdict(_run(script, self.request()), 0)

    def test_both_fail_closed_on_an_unreadable_or_unsafe_request(self) -> None:
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            with self.subTest(script=script):
                self.assertVerdict(_run(script, "not json"), 2)
                self.assertVerdict(_run(script, "x" * 70_000), 2)
                self.assertVerdict(_run(script, self.request(mission_directory=None)), 2)
                self.assertVerdict(_run(script, self.request(mission_directory="")), 2)
                self.assertVerdict(_run(script, self.request(mission_directory="../..")), 2)
                self.assertVerdict(_run(script, self.request(mission_directory=str(outside))), 2)
                self.assertVerdict(_run(script, self.request(parameters=None)), 2)
                self.assertVerdict(_run(script, self.request(interface="guard/0")), 2)
                self.assertVerdict(_run(script, self.request(interface=None)), 2)
                # The pre-#886 shape, with the keys at the top level and the workspace under details, is refused.
                legacy = {"repository_root": str(self.root), "work_package_id": "WP01",
                          "details": {"inquiry_workspace": "kitty-specs/m"}, "config": {"min_opposed": 1, "verdict": "accept"}}
                self.assertVerdict(_run(script, legacy), 2)
                # The top level must be a guard/1 input: no other key, a definition object, config an object.
                mixed = self.request()
                mixed.update({"repository_root": str(self.root), "details": {"inquiry_workspace": "kitty-specs/m"}})
                self.assertVerdict(_run(script, mixed), 2)
                self.assertVerdict(_run(script, self.request(definition=None)), 2)
                self.assertVerdict(_run(script, self.request(definition="guard")), 2)
                self.assertVerdict(_run(script, self.request(config=["min_opposed", 1])), 2)
                self.assertVerdict(_run(script, self.request(work_package_id=None)), 2)
                self.assertVerdict(_run(script, self.request(work_package_id=7)), 2)
                self.assertVerdict(_run(script, self.request(repository_root=None)), 2)
                self.assertVerdict(_run(script, self.request(repository_root="relative/root")), 2)
                self.assertVerdict(_run(script, self.request(work_package_id="../escape")), 2)
        self.assertVerdict(_run("opposed_review_guard.py", self.request(config={"min_opposed": 0, "verdict": "accept"})), 2)
        self.assertVerdict(_run("opposed_review_guard.py", self.request(config={"min_opposed": 1})), 2)

    def test_both_allow_parameters_they_do_not_read(self) -> None:
        # The schema allows other parameters (such as workspace); the guards ignore them, and config may be absent.
        self.write("evidence/WP01.md", "source: a\n")
        self.review("r-1", "accept")
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            with self.subTest(script=script):
                request = self.request()
                request["parameters"]["workspace"] = str(self.space)
                self.assertVerdict(_run(script, request), 0)
        self.assertVerdict(_run("evidence_cited_guard.py", self.request(config=None)), 0)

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
        self.assertVerdict(_run("evidence_cited_guard.py", self.request(work_package_id="WP03", mission_directory="kitty-specs/n")), 2)

    def test_conflicting_opposed_verdicts_on_the_current_evidence_block_every_move(self) -> None:
        script = "opposed_review_guard.py"
        self.write("evidence/WP01.md", "source: a\n")
        self.review("r-1", "accept")
        self.review("r-2", "reject")
        for verdict in ("accept", "reject", "more-evidence"):
            with self.subTest(verdict=verdict):
                code, outcome = _run(script, self.request(config={"min_opposed": 1, "verdict": verdict}))
                self.assertVerdict((code, outcome), 1)
                self.assertIn("conflict", outcome["findings"][0]["message"])
        (self.space / "challenges" / "WP01" / "r-2.review.md").unlink()
        self.assertVerdict(_run(script, self.request()), 0)  # resolved

    def test_a_review_counts_only_with_the_opposed_stance_alone(self) -> None:
        script = "opposed_review_guard.py"
        self.write("evidence/WP01.md", "source: a\n")
        self.write("challenges/WP01/r-1.review.md",
                   f"stance: supportive\nstance: opposed\nverdict: accept\nevidence-sha256: {self.evidence_hash()}\n")
        self.assertVerdict(_run(script, self.request()), 1)
        self.write("challenges/WP01/r-1.review.md",
                   f"stance: opposed\nverdict: accept\nevidence-sha256: {self.evidence_hash()}\n")
        self.assertVerdict(_run(script, self.request()), 0)

    def test_min_opposed_accepts_a_whole_float_only(self) -> None:
        script = "opposed_review_guard.py"
        self.write("evidence/WP01.md", "source: a\n")
        self.review("r-1", "accept")
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 1.0, "verdict": "accept"})), 0)
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 2.0, "verdict": "accept"})), 1)
        self.assertVerdict(_run(script, self.request(config={"min_opposed": 1.5, "verdict": "accept"})), 2)
        self.assertVerdict(_run(script, self.request(config={"min_opposed": True, "verdict": "accept"})), 2)

    def test_a_source_needs_a_letter_or_digit(self) -> None:
        script = "evidence_cited_guard.py"
        self.write("evidence/WP01.md", "source: \u200b\n")
        self.assertVerdict(_run(script, self.request()), 1)  # a zero-width space alone cites nothing
        self.write("evidence/WP01.md", "source: _-- \u200b\n")
        self.assertVerdict(_run(script, self.request()), 1)
        self.write("evidence/WP01.md", "source: \u2014 Smith 2024\n")
        self.assertVerdict(_run(script, self.request()), 0)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "needs FIFOs")
    def test_a_fifo_is_refused_without_hanging(self) -> None:
        (self.space / "evidence").mkdir()
        os.mkfifo(self.space / "evidence" / "WP01.md")
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            with self.subTest(script=script):
                self.assertVerdict(_run(script, self.request(), timeout=10), 2)
        os.unlink(self.space / "evidence" / "WP01.md")
        self.write("evidence/WP01.md", "source: a\n")
        (self.space / "challenges" / "WP01").mkdir(parents=True)
        os.mkfifo(self.space / "challenges" / "WP01" / "r-1.review.md")
        self.assertVerdict(_run("opposed_review_guard.py", self.request(), timeout=10), 2)

    def test_a_hard_linked_file_is_refused(self) -> None:
        outside = Path(tempfile.mkdtemp(dir=self.root))  # same filesystem, outside the workspace
        evidence = self.write("evidence/WP01.md", "source: a\n")
        digest = self.evidence_hash()
        os.link(evidence, outside / "copy.md")
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            with self.subTest(script=script):
                self.assertVerdict(_run(script, self.request()), 2)
        (outside / "copy.md").unlink()
        self.review("r-1", "accept", digest=digest)
        os.link(self.space / "challenges" / "WP01" / "r-1.review.md", outside / "review.md")
        self.assertVerdict(_run("opposed_review_guard.py", self.request()), 2)

    def test_linked_reviews_and_challenge_folders_are_refused(self) -> None:
        script = "opposed_review_guard.py"
        self.write("evidence/WP01.md", "source: a\n")
        outside = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(outside, ignore_errors=True))
        real = outside / "r.review.md"
        real.write_text(f"stance: opposed\nverdict: accept\nevidence-sha256: {self.evidence_hash()}\n", encoding="utf-8")
        folder = self.space / "challenges" / "WP01"
        folder.mkdir(parents=True)
        (folder / "r-1.review.md").symlink_to(real)
        self.assertVerdict(_run(script, self.request()), 2)  # a linked review file
        (folder / "r-1.review.md").unlink()
        folder.rmdir()
        (self.space / "challenges").rmdir()
        (outside / "WP01").mkdir()
        real.rename(outside / "WP01" / "r-1.review.md")
        (self.space / "challenges").symlink_to(outside, target_is_directory=True)
        self.assertVerdict(_run(script, self.request()), 2)  # a linked challenges folder

    def test_a_review_that_is_not_utf8_cannot_be_evaluated(self) -> None:
        self.write("evidence/WP01.md", "source: a\n")
        self.review("r-1", "accept")
        (self.space / "challenges" / "WP01" / "r-2.review.md").write_bytes(b"stance: opposed\n\xff\xfe\n")
        self.assertVerdict(_run("opposed_review_guard.py", self.request()), 2)

    def test_the_entry_cap_counts_every_entry(self) -> None:
        self.write("evidence/WP01.md", "source: a\n")
        self.review("r-1", "accept")
        for n in range(200):
            (self.space / "challenges" / "WP01" / f"note-{n:03}.txt").write_text("x", encoding="utf-8")
        self.assertVerdict(_run("opposed_review_guard.py", self.request()), 2)


SHARED = re.compile(r"^# --- shared guard/1 block: begin.*?^# --- shared guard/1 block: end ---$", re.MULTILINE | re.DOTALL)


class SharedBlockTest(unittest.TestCase):
    def test_the_shared_block_is_byte_identical_in_both_guards(self) -> None:
        blocks = []
        for script in ("evidence_cited_guard.py", "opposed_review_guard.py"):
            text = (ASSETS / script).read_bytes().decode("utf-8")
            found = SHARED.findall(text)
            self.assertEqual(len(found), 1, f"{script} must hold the shared block exactly once")
            blocks.append(found[0].encode("utf-8"))
        self.assertEqual(blocks[0], blocks[1])


PACKS = PACK.parent


def _references(pack: str, profile: str) -> tuple[set[str], set[str]]:
    """A profile's directive codes and tactic ids, each qualified with its pack when it is written unqualified."""
    data = _load(PACKS / pack / "agent_profiles" / f"{profile}.agent.yaml")
    def qualified(ref: str) -> str:
        return ref if "::" in ref else f"{pack}::{ref}"
    return ({qualified(d["code"]) for d in data.get("directive-references") or []},
            {qualified(t["id"]) for t in data.get("tactic-references") or []})


class ProfileSpecialisationTest(unittest.TestCase):
    def test_each_software_profile_keeps_its_generic_roots_references(self) -> None:
        pairs = {"reviewer-renata-software": "reviewer-renata", "researcher-robbie-software": "researcher-robbie"}
        for software, root in pairs.items():
            with self.subTest(profile=software):
                root_directives, root_tactics = _references("analysis-research", root)
                directives, tactics = _references("planning-analysis", software)
                self.assertLessEqual(root_directives, directives, f"{software} drops directives of {root}")
                self.assertLessEqual(root_tactics, tactics, f"{software} drops tactics of {root}")


if __name__ == "__main__":
    unittest.main()
