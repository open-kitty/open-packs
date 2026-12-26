"""Consumer packs must not cite files of the Spec Kitty source repository.

Every pack except ``packs/spec-kitty-internal`` is installed into projects that do not have
the Spec Kitty source tree, so a citation such as ``src/specify_cli/...`` or
``tests/architectural/...`` sends a reader or an agent to a file that does not
exist where the pack is used. ``packs/spec-kitty-internal`` is in-house and may cite it.

Spec Kitty vocabulary that *does* exist in a consumer project is not a
citation: ``kitty-specs/<mission>/``, work package ids (``WP01``) and
requirement ids (``FR-001``) are left alone.

A path qualified by a commit-pinned Spec Kitty repository reference
(``open-kitty/spec-kitty@623057f97 src/doctrine/...``; the repository's former
``spec-kitty/<repo>@<sha>`` form, from before it moved to the open-kitty organisation,
is still accepted) is provenance, not a citation: it is a permalink into a published
repository and does not send the reader to a local file. An unpinned provenance line ("Recovered from spec-kitty
core, src/charter/...") is treated as a citation, and so is one pinned into any
other repository; pin it (``open-kitty/<repo>@<sha>``) or drop the path.

Citations present when this check landed sit in ``ALLOWED``, a closed
grandfathered list: it takes no new entry and only loses entries. A citation not
in ``ALLOWED`` fails and is fixed, not listed; an ``ALLOWED`` entry that no longer
matches anything fails too, so the list loses it.

Usage: python scripts/ci/check_source_repo_citations.py [--packs-root packs]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

#: Packs that never ship to consumers.
IN_HOUSE_PACKS = frozenset({"spec-kitty-internal"})

#: Directories that exist only in the Spec Kitty source repository. Generic
#: names a consumer project may have too (``src/runtime``, ``tests/unit``,
#: ``tests/integration``) are deliberately absent: templates use them as
#: examples of the consumer's own layout.
#: A path may start with ``./`` and may use ``\`` as its separator.
CITATION = re.compile(
    r"(?<![\w./\\-])(?:\.[/\\])?"
    r"(?P<root>src[/\\](?:specify_cli|charter|doctrine|mission_runtime)|src[/\\]runtime[/\\]next"
    r"|tests[/\\](?:architectural|charter|charter_offering|specify_cli))(?=[/\\\s`'\")\],.:;]|$)"
)

#: ``open-kitty/<repo>@<sha>`` (or the former ``spec-kitty/<repo>@<sha>``) immediately before
#: a path (whitespace, including a line break inside folded YAML or wrapped prose,
#: may separate them). A pin into any other repository, a fork included, is no
#: provenance for a Spec Kitty path.
PINNED_PREFIX = re.compile(r"(?<![\w.-])(?:spec|open)-kitty/[\w.-]+@[0-9a-f]{7,40}\s*[:,]?\s*$")

TEXT_SUFFIXES = frozenset(
    {".md", ".yaml", ".yml", ".py", ".txt", ".json", ".toml", ".template", ".feature", ".csv"}
)

#: Generated files are checked through their sources.
GENERATED_SUFFIXES = (".graph.yaml",)
GENERATED_NAMES = frozenset({"pack-manifest.yaml"})

#: Closed grandfathered list: (pack-relative file, cited source-repository root)
#: pairs present when this check landed. It takes no new entry. Each entry ends
#: when the file stops citing that root: reword the guidance to name the
#: behaviour or the command instead of the source file, pin the provenance, or
#: move the artifact to packs/spec-kitty-internal if it is in-house guidance.
ALLOWED: frozenset[tuple[str, str]] = frozenset(
    {
        ('architecture/templates/user-journey-template.md', 'src/charter'),  # unpinned provenance of the recovered template; ends when pinned to a commit
        ('foundation/missions/README.md', 'src/charter'),  # names where core keeps the mission logic modules; ends when reworded to name the package, not its path
        ('foundation/tactics/avoid-gold-plating.tactic.yaml', 'src/doctrine'),  # rationale ref to a never-shipped directive, pinned without an owner; ends when qualified as open-kitty/spec-kitty@<sha>
        ('writing/templates/stakeholder-persona-template.md', 'src/charter'),  # unpinned provenance of the recovered template; ends when pinned to a commit
    }
)


def _is_generated(path: Path) -> bool:
    return path.name in GENERATED_NAMES or path.name.endswith(GENERATED_SUFFIXES)


def _pinned(text: str, start: int) -> bool:
    """True when the match at ``start`` follows a commit-pinned repository reference."""
    window = text[max(0, start - 200) : start]
    # Folded YAML and wrapped prose may continue on the next line with indentation
    # and, in comments, a leading ``#``.
    window = re.sub(r"\n[ \t]*#?[ \t]*", " ", window)
    return PINNED_PREFIX.search(window) is not None


def citations(pack_root: Path) -> dict[tuple[str, str], list[int]]:
    """Return ``{(pack-relative file, cited root): [line numbers]}`` for one pack."""
    found: dict[tuple[str, str], list[int]] = {}
    for path in sorted(pack_root.rglob("*")):
        if (
            not path.is_file()
            or path.suffix not in TEXT_SUFFIXES
            or _is_generated(path)
        ):
            continue
        rel = path.relative_to(pack_root.parent).as_posix()
        text = path.read_text(encoding="utf-8")
        for match in CITATION.finditer(text):
            if _pinned(text, match.start()):
                continue
            line = text.count("\n", 0, match.start()) + 1
            root = match.group("root").replace("\\", "/")
            found.setdefault((rel, root), []).append(line)
    return found


def consumer_packs(packs_root: Path) -> list[Path]:
    return sorted(
        p for p in packs_root.iterdir() if p.is_dir() and p.name not in IN_HOUSE_PACKS
    )


def check(packs_root: Path, allowed: frozenset[tuple[str, str]] = ALLOWED) -> list[str]:
    """Return one message per new citation and per stale allowlist entry."""
    live: dict[tuple[str, str], list[int]] = {}
    for pack in consumer_packs(packs_root):
        live.update(citations(pack))
    problems = [
        f"{file}:{lines[0]}: cites the Spec Kitty source repository ({root}); consumers do not have it"
        for (file, root), lines in sorted(live.items())
        if (file, root) not in allowed
    ]
    problems += [
        f"{file}: no longer cites {root}; remove it from ALLOWED"
        for file, root in sorted(allowed - set(live))
    ]
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--packs-root", type=Path, default=Path("packs"))
    args = parser.parse_args(argv)
    problems = check(args.packs_root)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
