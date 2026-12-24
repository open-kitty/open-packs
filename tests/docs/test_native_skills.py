"""The native skill directories under ``skills/`` are generated from their pack skills and kept fresh.

``scripts/docs/render_native_skills.py`` writes them; a hand edit, a pack-skill edit without a re-render, or a
stray file fails here. Stdlib ``unittest`` only::

    python3 -m unittest discover -s tests/docs
"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/docs/render_native_skills.py"


class NativeSkills(unittest.TestCase):
    def test_native_skills_are_fresh(self) -> None:
        run = subprocess.run([sys.executable, str(SCRIPT), "--check"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_each_native_skill_has_name_and_description(self) -> None:
        for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
            text = skill.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), skill)
            front = yaml.safe_load(text.split("---\n", 2)[1])
            self.assertEqual(front["name"], skill.parent.name)
            self.assertTrue(front["description"].strip())


if __name__ == "__main__":
    unittest.main()
