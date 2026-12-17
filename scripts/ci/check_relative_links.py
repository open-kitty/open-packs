"""Relative markdown links in a pack must resolve inside that pack.

A pack is installed on its own, so a relative link is only good if its target
ships in the same pack. A link that resolves to a missing file is broken; a link
that resolves outside the pack points at whatever surrounded the pack in the
repository it was authored in, which the reader does not have.

Not checked:

* links inside fenced code blocks or inline code (examples of link syntax);
* targets carrying a ``{placeholder}``;
* ``missions/**/templates/**``: mission templates are rendered into a consumer's
  Mission directory, so their relative links resolve there (``research.md`` next
  to ``plan.md``), not in the pack.

Offenders present when this check landed sit in ``ALLOWED``, a closed
grandfathered list: it takes no new entry and only loses entries. A new offender
fails and is fixed, not listed; an ``ALLOWED`` entry that no longer occurs fails
too, so the list loses it.

Usage: python scripts/ci/check_relative_links.py [--packs-root packs]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path, PurePosixPath

FENCE = re.compile(r"^\s*(?:```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
NOT_RELATIVE = ("http://", "https://", "mailto:", "#", "<", "/")

#: Closed grandfathered list: (pack-relative file, link target) pairs present
#: when this check landed. It takes no new entry. Each entry ends when the link
#: is removed, replaced by an absolute URL to published documentation, or its
#: target is added to the pack.
ALLOWED: frozenset[tuple[str, str]] = frozenset(
    {
        ('foundation/missions/README.md', '../../../docs/artefacts/index.md'),  # repository docs page linked from the pack README; ends when it links the published artefacts page
        ('foundation/missions/README.md', '../../../docs/glossary/index.md'),  # repository docs page linked from the pack README; ends when it links the published glossary
        ('go/README.md', '../../docs/guides/compose-packs.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
        ('go/README.md', '../../docs/guides/use-a-charter-pack.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
        ('qa/README.md', '../../docs/guides/use-a-charter-pack.md'),  # repository guide named for the configuration fields; ends when it links the published guide
        ('rust/README.md', '../../docs/guides/compose-packs.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
        ('rust/README.md', '../../docs/guides/use-a-charter-pack.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
    }
)


def _rendered_elsewhere(rel: PurePosixPath) -> bool:
    parts = rel.parts
    return len(parts) > 2 and parts[1] == "missions" and "templates" in parts[2:-1]


def _targets(text: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        found.extend(
            (number, target) for target in LINK.findall(INLINE_CODE.sub("", line))
        )
    return found


def offenders(pack_root: Path) -> dict[tuple[str, str], tuple[int, str]]:
    """Return ``{(pack-relative file, target): (line, reason)}`` for one pack."""
    root = pack_root.resolve()
    found: dict[tuple[str, str], tuple[int, str]] = {}
    for md in sorted(pack_root.rglob("*.md")):
        rel = PurePosixPath(md.relative_to(pack_root.parent).as_posix())
        if _rendered_elsewhere(rel):
            continue
        for number, target in _targets(md.read_text(encoding="utf-8")):
            if target.startswith(NOT_RELATIVE) or "{" in target or "}" in target:
                continue
            bare = target.split("#", 1)[0]
            if not bare:
                continue
            resolved = (md.parent / bare).resolve()
            if root not in resolved.parents and resolved != root:
                reason = "resolves outside the pack"
            elif not resolved.exists():
                reason = "target does not exist"
            else:
                continue
            found.setdefault((str(rel), target), (number, reason))
    return found


def live_pairs(packs_root: Path) -> set[tuple[str, str]]:
    """Every offending ``(file, item)`` pair under ``packs_root``."""
    pairs: set[tuple[str, str]] = set()
    for pack in sorted(p for p in packs_root.iterdir() if p.is_dir()):
        pairs.update(offenders(pack))
    return pairs


def allowed_literal(pairs: set[tuple[str, str]]) -> str:
    """Render ``pairs`` as the ``ALLOWED`` assignment to paste into this file."""
    body = "".join(f"        ({file!r}, {item!r}),\n" for file, item in sorted(pairs))
    return f"ALLOWED: frozenset[tuple[str, str]] = frozenset(\n    {{\n{body}    }}\n)"


def check(packs_root: Path, allowed: frozenset[tuple[str, str]] = ALLOWED) -> list[str]:
    """Return one message per new offender and per stale allowlist entry."""
    live: dict[tuple[str, str], tuple[int, str]] = {}
    for pack in sorted(p for p in packs_root.iterdir() if p.is_dir()):
        live.update(offenders(pack))
    problems = [
        f"{file}:{line}: link {target!r} {reason}"
        for (file, target), (line, reason) in sorted(live.items())
        if (file, target) not in allowed
    ]
    problems += [
        f"{file}: link {target!r} is gone; remove it from ALLOWED"
        for file, target in sorted(allowed - set(live))
    ]
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--packs-root", type=Path, default=Path("packs"))
    parser.add_argument(
        "--print-allowed",
        action="store_true",
        help="print an ALLOWED literal for the current offenders (to freeze them once)",
    )
    args = parser.parse_args(argv)
    if args.print_allowed:
        print(allowed_literal(live_pairs(args.packs_root)))
        return 0
    problems = check(args.packs_root)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
