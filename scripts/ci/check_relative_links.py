"""Relative markdown links in a pack must resolve inside that pack.

A pack is installed on its own, so a relative link is only good if its target
ships in the same pack. A link that resolves to a missing file is broken; a link
that resolves outside the pack points at whatever surrounded the pack in the
repository it was authored in, which the reader does not have.

Not checked:

* links inside fenced or indented code blocks or inline code (examples of link
  syntax);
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
from urllib.parse import unquote

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s")
INLINE_CODE = re.compile(r"`[^`]*`")
#: An optional link title: ``"t"``, ``'t'`` or ``(t)``.
_TITLE = r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?"""
#: A link target: ``<...>`` (which may hold spaces) or a run without spaces.
_DEST = r"(<[^>\n]*>|[^\s()<>]+)"
#: An inline link or image; its text may hold one level of nested brackets.
LINK = re.compile(r"\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*" + _DEST + _TITLE + r"\s*\)")
#: A reference definition, ``[label]: target``; a footnote (``[^1]:``) is not one.
REFERENCE = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*" + _DEST + _TITLE + r"\s*$")
#: A URL with a scheme (``https:``, ``mailto:``), a protocol-relative URL, or an anchor.
NOT_A_PATH = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.-]*:|//|#)")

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
        ('quality-assurance/README.md', '../../docs/guides/use-a-charter-pack.md'),  # repository guide named for the configuration fields; ends when it links the published guide
        ('rust/README.md', '../../docs/guides/compose-packs.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
        ('rust/README.md', '../../docs/guides/use-a-charter-pack.md'),  # repository guide linked from the Adopt section; ends when it links the published guide
    }
)


def _rendered_elsewhere(rel: PurePosixPath) -> bool:
    parts = rel.parts
    return len(parts) > 2 and parts[1] == "missions" and "templates" in parts[2:-1]


def _targets(text: str) -> list[tuple[int, str]]:
    found: list[tuple[int, str]] = []
    fence = ""  # the fence that opened the current fenced block, if any
    in_list = False
    in_indented_code = False
    previous_blank = True
    for number, line in enumerate(text.splitlines(), start=1):
        opener = FENCE.match(line)
        if fence:
            # Only the same character, at least as long, closes a fence.
            if opener and opener.group(1).startswith(fence) and not line[opener.end() :].strip():
                fence = ""
            continue
        if opener:
            fence = opener.group(1)
            continue
        blank = not line.strip()
        indented = line.startswith(("    ", "\t"))
        # An indented code block starts after a blank line, outside a list, and runs
        # until a line that is not indented.
        if not blank:
            in_indented_code = indented and not in_list and (previous_blank or in_indented_code)
            if LIST_ITEM.match(line):
                in_list = True
            elif not indented:
                in_list = False
        previous_blank = blank
        if in_indented_code:
            continue
        line = INLINE_CODE.sub("", line)
        targets = LINK.findall(line) + REFERENCE.findall(line)
        found.extend((number, _unwrap(target)) for target in targets)
    return found


def _unwrap(target: str) -> str:
    """``<../x.md>`` is ``../x.md``."""
    if target.startswith("<") and target.endswith(">"):
        return target[1:-1].strip()
    return target


def offenders(pack_root: Path) -> dict[tuple[str, str], tuple[int, str]]:
    """Return ``{(pack-relative file, target): (line, reason)}`` for one pack."""
    root = pack_root.resolve()
    found: dict[tuple[str, str], tuple[int, str]] = {}
    for md in sorted(pack_root.rglob("*.md")):
        rel = PurePosixPath(md.relative_to(pack_root.parent).as_posix())
        if _rendered_elsewhere(rel):
            continue
        for number, target in _targets(md.read_text(encoding="utf-8")):
            if not target or NOT_A_PATH.match(target) or "{" in target or "}" in target:
                continue
            bare = unquote(re.split(r"[?#]", target, maxsplit=1)[0])
            if not bare:
                continue
            # An absolute path resolves against wherever the pack is installed, never inside it.
            resolved = (md.parent / bare).resolve()
            if bare.startswith("/") or (root not in resolved.parents and resolved != root):
                reason = "resolves outside the pack"
            elif not resolved.exists():
                reason = "target does not exist"
            else:
                continue
            found.setdefault((str(rel), target), (number, reason))
    return found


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
    args = parser.parse_args(argv)
    problems = check(args.packs_root)
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
