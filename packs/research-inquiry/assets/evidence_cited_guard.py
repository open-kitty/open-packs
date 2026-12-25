"""guard/1 implementation of the research-inquiry guard ``evidence-cited`` (Charter ADR-0054 decision 4).

Protocol, as ADR-0054 decision 4 states it: one JSON object on stdin; exit 0 pass, 1 fail, 2 could not
evaluate; ``{verdict, findings: [{message, path?}]}`` on stdout.

The stdin key names are not published (spec-kitty-charter #879). The ADR's prose lists "the work-package id
when there is one, the repository root, ... and the entry's config". This script reads these keys, each an
ASSUMPTION until #879 is settled:

- ``repository_root`` (ASSUMED): the absolute path of the repository the guard runs over.
- ``work_package_id`` (ASSUMED): the id of the Work Package, here one line of inquiry.
- ``mission_workspace`` (ASSUMED, and not in the ADR's list at all): the Mission's workspace directory, absolute
  or relative to ``repository_root``. The ADR names no Mission workspace; without one a guard cannot find one
  Mission's files, so this script asks for it rather than guessing (#879).
- ``config`` (ASSUMED): the transition entry's config; this guard takes none.

Any missing key, or an unreadable request, is "could not evaluate" (exit 2): the guard fails closed.

What it checks: ``<mission_workspace>/evidence/<work_package_id>.md`` exists and holds at least one line
``source: <non-empty citation>``. That is the presence of a citation, not the adequacy of the evidence, which
the opposed reviewer judges in the challenge step.
"""
import json
import re
import sys
from pathlib import Path

SOURCE_LINE = re.compile(r"^\s*source:\s*\S", re.MULTILINE)
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")


def finish(code: int, message: str, path: str | None = None) -> None:
    verdict = {0: "pass", 1: "fail", 2: "indeterminate"}[code]
    finding = {"message": message}
    if path:
        finding["path"] = path
    print(json.dumps({"verdict": verdict, "findings": [finding]}))
    raise SystemExit(code)


def workspace(request: dict) -> tuple[Path, Path]:
    root = Path(request["repository_root"])
    if not root.is_absolute():
        raise ValueError("repository_root is not an absolute path")
    space = Path(request["mission_workspace"])
    return root, space if space.is_absolute() else root / space


def main() -> None:
    try:
        request = json.load(sys.stdin)
        root, space = workspace(request)
        unit = str(request["work_package_id"])
        if not SAFE_ID.match(unit):
            raise ValueError(f"work_package_id {unit!r} is not a plain id")
    except Exception as error:  # noqa: BLE001 - any unreadable request is "could not evaluate"
        finish(2, f"unreadable guard/1 request: {error}")
    note = space / "evidence" / f"{unit}.md"
    shown = str(note.relative_to(root)) if note.is_relative_to(root) else str(note)
    if not note.is_file():
        finish(1, f"no evidence note for {unit}", shown)
    try:
        text = note.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        finish(2, f"cannot read the evidence note for {unit}: {error}", shown)
    if SOURCE_LINE.search(text):
        finish(0, f"the evidence note for {unit} cites a source", shown)
    finish(1, f"the evidence note for {unit} cites no source (no 'source:' line)", shown)


if __name__ == "__main__":
    main()
