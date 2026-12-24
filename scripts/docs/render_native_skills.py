#!/usr/bin/env python3
"""Render chosen pack skills as native skill directories under ``skills/``.

A pack skill reaches a harness only once a Charter (and a consumer such as Spec Kitty core) serves its pack. A
few skills must be usable before any Charter is configured, so this repository also publishes them as native
skill directories that an agent or a person copies as they are, for example into ``~/.claude/skills/`` or
``~/.agents/skills/`` (Operator decision, 24 December 2026, Front Door III S1).

The pack skill stays the one source. For each skill in ``NATIVE``, this script writes ``skills/<id>/SKILL.md``
from the skill's YAML (``name``, ``description``) and its body, and copies every file of the same pack that the
body links to by a relative path into ``skills/<id>/references/``, rewriting the link. A copied reference may
not itself hold a relative link, and no two linked files may share a basename. A link may carry a double-quoted
title; other title forms are not supported. The output is deterministic.

Usage (from the repository root; needs pyyaml):
  python3 scripts/docs/render_native_skills.py           # write the native skills
  python3 scripts/docs/render_native_skills.py --check   # exit 1 if any is missing or stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skills"

# Pack skills published natively, by their YAML file under packs/.
NATIVE = [
    "packs/foundation/skills/administer-charter.skill.yaml",
]

LINK = re.compile(r'\]\((?!https?://|#|mailto:)([^)\s#]+)(#[^)\s]*)?(\s+"[^"]*")?\)')


def _quote(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(skill_yaml: Path) -> dict[Path, str]:
    """Answer every file of one native skill directory, keyed by its path under ROOT."""
    spec = yaml.safe_load(skill_yaml.read_text(encoding="utf-8"))
    pack = skill_yaml.parents[1]
    body_file = skill_yaml.parent / spec["body_path"]
    body = body_file.read_text(encoding="utf-8")
    target = OUT / spec["id"]
    files: dict[Path, str] = {}
    sources: dict[str, Path] = {}

    def relink(match: re.Match[str]) -> str:
        source = (body_file.parent / match.group(1)).resolve()
        if pack.resolve() not in source.parents or not source.is_file():
            raise SystemExit(f"{body_file.relative_to(ROOT)}: link {match.group(1)} does not name a file of its pack")
        if sources.setdefault(source.name, source) != source:
            raise SystemExit(
                f"{body_file.relative_to(ROOT)}: {sources[source.name].relative_to(ROOT)} and "
                f"{source.relative_to(ROOT)} would both be references/{source.name}"
            )
        text = source.read_text(encoding="utf-8")
        if LINK.search(text):
            raise SystemExit(f"{source.relative_to(ROOT)}: a native skill reference may hold no relative link")
        files[target / "references" / source.name] = text
        return f"](references/{source.name}{match.group(2) or ''}{match.group(3) or ''})"

    body = LINK.sub(relink, body)
    source_rel = skill_yaml.relative_to(ROOT).as_posix()
    head = (
        "---\n"
        f"name: {_quote(spec['id'])}\n"
        f"description: {_quote(' '.join(spec['description'].split()))}\n"
        "---\n\n"
        f"<!-- Generated from {source_rel} by scripts/docs/render_native_skills.py. "
        "Edit the pack skill, then re-run the script. -->\n\n"
    )
    files[target / "SKILL.md"] = head + body
    return files


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="report missing, stale or stray files; write nothing")
    args = parser.parse_args(argv)

    wanted: dict[Path, str] = {}
    for rel in NATIVE:
        wanted.update(render(ROOT / rel))

    # skills/README.md is authored: it says what the directory is and how to install a skill from it.
    present = {p for p in OUT.rglob("*") if p.is_file() and p != OUT / "README.md"} if OUT.exists() else set()
    stray = sorted(present - wanted.keys())
    stale = sorted(p for p, text in wanted.items() if not p.is_file() or p.read_text(encoding="utf-8") != text)

    if args.check:
        for p in stale:
            print(f"stale or missing: {p.relative_to(ROOT)}")
        for p in stray:
            print(f"not generated from a pack skill: {p.relative_to(ROOT)}")
        if stale or stray:
            print("Run: python3 scripts/docs/render_native_skills.py")
            return 1
        return 0

    for p in stray:
        p.unlink()
    for p, text in wanted.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
