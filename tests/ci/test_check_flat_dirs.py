"""The flat-directory advisory points out busy directories and never fails (Operator guidance, 27 Dec 2026)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "check_flat_dirs.py"
sys.path.insert(0, str(SCRIPT.parent))

import check_flat_dirs  # noqa: E402


def _pack(root: Path, name: str) -> Path:
    pack = root / name
    pack.mkdir()
    (pack / "pack.yaml").write_text("name: x\n", encoding="utf-8")
    return pack


def _files(directory: Path, count: int, suffix: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    for n in range(count):
        (directory / f"f{n}{suffix}").write_text("x", encoding="utf-8")


class FlatDirAdvisoryTest(unittest.TestCase):
    def test_a_busy_flat_kind_directory_is_pointed_out_and_a_quiet_one_is_not(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = _pack(Path(tmp), "p")
            _files(pack / "tactics", 16, ".tactic.yaml")
            _files(pack / "directives", 15, ".directive.yaml")
            (pack / "directives" / "README.md").write_text("x", encoding="utf-8")
            found = check_flat_dirs.busy_flat_dirs(Path(tmp))
            self.assertEqual(found, [(pack / "tactics", 16)])

    def test_subfolders_are_counted_on_their_own(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = _pack(Path(tmp), "p")
            _files(pack / "tactics" / "a", 10, ".tactic.yaml")
            _files(pack / "tactics" / "b", 10, ".tactic.yaml")
            self.assertEqual(check_flat_dirs.busy_flat_dirs(Path(tmp)), [])

    def test_kinds_whose_place_charter_fixes_are_left_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pack = _pack(Path(tmp), "p")
            for kind, suffix in (("toolguides", ".toolguide.yaml"), ("glossaries", ".glossary.yaml"), ("presets", ".yaml")):
                _files(pack / kind, 20, suffix)
            self.assertEqual(check_flat_dirs.busy_flat_dirs(Path(tmp)), [])

    def test_it_never_fails_the_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            _files(_pack(Path(tmp), "p") / "tactics", 30, ".tactic.yaml")
            run = subprocess.run([sys.executable, str(SCRIPT), tmp], capture_output=True, text=True, check=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("::notice", run.stdout)


if __name__ == "__main__":
    unittest.main()
