"""No path convention points at optional output (open-packs #521).

Spec Kitty Core reads every ``path_conventions`` value as a directory that must exist at acceptance. A convention that
names the location of an expected output artifact which is not blocking therefore turns a conditional artifact into a
universal requirement: software-dev's ``deliverables: contracts/`` did exactly that to ``evidence.contracts``, which the
plan step produces only when the Mission defines interfaces. This guard holds the invariant for every mission type in
every pack. Red-first: it fails on the software-dev definition before #521.

One output is outside the invariant (open-packs #584). The documentation type's pages are not conditional: every
documentation Mission writes them to the project's ``docs/``, which its conventions name. The output is not blocking
because Spec Kitty reads a declared output in the Mission directory, where these pages are not written. A definition
cannot yet say which root an output is read in (open-kitty/spec-kitty#8817); the entry goes when it can.
"""

from __future__ import annotations

import unittest
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
MISSION_TYPES = sorted(ROOT.glob("packs/*/missions/*/*.mission-type.yaml"))
_GLOB_CHARS = set("*?[")
# (pack, mission type, artifact_key) of output written to the project, not to the Mission directory (#584).
PROJECT_OUTPUT = {("writing", "documentation", "output.docs.generated")}


def _directory(path: str) -> str:
    return path.strip().strip("/")


def _artifact_directory(pattern: str) -> str | None:
    """The directory an artifact pattern denotes, or ``None`` when it names a single file.

    ``contracts/`` denotes ``contracts``; a glob over a directory's contents (``evidence/*.md``, ``docs/**/*.md``)
    denotes the directory before its first glob segment.
    """
    pattern = pattern.strip()
    if pattern.endswith("/"):
        return _directory(pattern) or None
    segments = pattern.split("/")
    for index, segment in enumerate(segments):
        if _GLOB_CHARS & set(segment):
            return "/".join(segments[:index]) or None
    return None


def _output_artifacts(definition: dict[str, Any]) -> Iterator[dict[str, Any]]:
    yield from definition.get("expected_output_artifacts") or []
    for step in [*(definition.get("steps") or []), *(definition.get("on_demand_steps") or [])]:
        yield from step.get("expected_output_artifacts") or []


def contradictions(definition: dict[str, Any]) -> list[tuple[str, str, str]]:
    """(convention, value, artifact_key) for each convention naming the directory of only-optional output."""
    blocking: dict[str, bool] = {}
    keys: dict[str, str] = {}
    for artifact in _output_artifacts(definition):
        directory = _artifact_directory(artifact["path_pattern"])
        if directory is None:
            continue
        blocking[directory] = blocking.get(directory, False) or bool(artifact.get("blocking", False))
        keys.setdefault(directory, artifact["artifact_key"])
    found = []
    for name, value in (definition.get("path_conventions") or {}).items():
        directory = _directory(value)
        if directory in blocking and not blocking[directory]:
            found.append((name, value, keys[directory]))
    return found


class PathConventionsNameNoOptionalOutputTest(unittest.TestCase):
    def test_mission_types_are_found(self) -> None:
        self.assertTrue(MISSION_TYPES, "no mission types matched packs/*/missions/*/*.mission-type.yaml")

    def test_no_path_convention_names_non_blocking_output(self) -> None:
        for path in MISSION_TYPES:
            pack, mission_type = path.parts[-4], path.parts[-2]
            definition = yaml.safe_load(path.read_text(encoding="utf-8"))
            with self.subTest(pack=pack, mission_type=mission_type):
                self.assertEqual(
                    [
                        f"{pack}/{mission_type}: path convention {name}: {value} names the location of "
                        f"non-blocking output artifact {key}; Core would require it to exist at acceptance"
                        for name, value, key in contradictions(definition)
                        if (pack, mission_type, key) not in PROJECT_OUTPUT
                    ],
                    [],
                )


if __name__ == "__main__":
    unittest.main()
