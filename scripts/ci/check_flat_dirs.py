#!/usr/bin/env python3
"""Advisory: point out a busy flat directory in a pack (Operator guidance, 27 Dec 2026).

Category subfolders inside a kind directory help people find their way when a directory holds many files
(docs/guides/author-a-charter-pack.md, "Subfolders"). There is no hard rule: a flat directory with more than
THRESHOLD files is a warning light to consider subdividing. This prints a GitHub ``::notice::`` for each such
directory and always exits 0. It never fails the gate.

Only the kinds a pack may subdivide are looked at. Charter matches each of them by suffix at any depth, and the
id comes from the file, not the folder. Kinds whose place Charter fixes (glossaries, guards, lifecycles,
anti-patterns, event registries, mission types, presets, toolguides with their guides), routing catalogs and
templates (path-derived ids) are left alone.

    python3 scripts/ci/check_flat_dirs.py [PACKS_DIR]
"""

from __future__ import annotations

import sys
from pathlib import Path

THRESHOLD = 15

#: Kind directories at a pack root whose files may be grouped into category subfolders.
SUBDIVIDABLE = ("directives", "tactics", "styleguides", "paradigms", "procedures", "agent_profiles", "assets", "skills")


def busy_flat_dirs(packs: Path, threshold: int = THRESHOLD) -> list[tuple[Path, int]]:
    """Every directory under a subdividable kind directory holding more than ``threshold`` files directly."""
    found = []
    for pack in sorted(p for p in packs.iterdir() if (p / "pack.yaml").is_file()):
        for kind in SUBDIVIDABLE:
            root = pack / kind
            if not root.is_dir():
                continue
            for directory in sorted([root, *(d for d in root.rglob("*") if d.is_dir())]):
                files = [f for f in directory.iterdir() if f.is_file() and f.name != "README.md" and not f.name.startswith(".")]
                if len(files) > threshold:
                    found.append((directory, len(files)))
    return found


def main(argv: list[str]) -> int:
    packs = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parents[2] / "packs"
    found = busy_flat_dirs(packs)
    for directory, count in found:
        shown = directory.relative_to(Path.cwd()) if directory.is_relative_to(Path.cwd()) else directory
        print(
            f"::notice file={shown}::{count} files in one flat directory (over {THRESHOLD}); "
            "consider grouping them into category subfolders (advisory, not a rule)"
        )
    print(f"flat-directory advisory: {len(found)} director{'y' if len(found) == 1 else 'ies'} over {THRESHOLD} files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
