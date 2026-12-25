"""guard/1 implementation of the research-inquiry guard ``evidence-cited`` (Charter ADR-0054 decision 4).

Protocol, as ADR-0054 decision 4 states it: one JSON object on stdin; exit 0 pass, 1 fail, 2 could not
evaluate; ``{verdict, findings: [{message, path?}]}`` on stdout.

The stdin key names are not published (spec-kitty-charter #879). The ADR's prose lists "the work-package id
when there is one, the repository root, ... and the entry's config". This script reads these keys, each an
ASSUMPTION until #879 is settled:

- ``repository_root`` (ASSUMED): the absolute path of the repository the guard runs over.
- ``work_package_id`` (ASSUMED): the id of the Work Package, here one line of inquiry.
- ``details`` (ASSUMED): a generic key-value object of parameters the client passes through to the guard
  (Operator ruling of 25 Dec 2026: no Mission-specific guard/1 key; a generic field instead). Its name is assumed
  until spec-kitty-charter #879 publishes the input shape.
  - ``details.inquiry_workspace``: the key this pack names and publishes in its README and Mission Type, the
    research-inquiry Mission's directory, absolute or relative to ``repository_root``.
- ``config`` (ASSUMED): the transition entry's config; this guard takes none.

Any missing key, or an unreadable request, is "could not evaluate" (exit 2): the guard fails closed.

Bounded and deterministic: it reads one file of at most MAX_BYTES, follows no link out of the workspace and
reaches no network; a larger file is "could not evaluate". Its verdict is a function of the request and that file.

What it checks: ``<inquiry_workspace>/evidence/<work_package_id>.md`` exists and holds at least one line
``source: <non-empty citation>``. That is the presence of a citation, not the adequacy of the evidence, which
the opposed reviewer judges in the challenge step.
"""
import json
import re
import sys
from pathlib import Path

SOURCE_LINE = re.compile(r"^\s*source:\s*\S", re.MULTILINE)
DETAILS = "details"  # ASSUMED field name (#879)
WORKSPACE_KEY = "inquiry_workspace"  # published by this pack
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")
MAX_BYTES = 1_048_576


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
    space = Path(request[DETAILS][WORKSPACE_KEY])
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
        if note.is_symlink():
            raise OSError("the evidence note is a symbolic link")
        if note.stat().st_size > MAX_BYTES:
            raise OSError(f"the evidence note is larger than {MAX_BYTES} bytes")
        text = note.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        finish(2, f"cannot read the evidence note for {unit}: {error}", shown)
    if SOURCE_LINE.search(text):
        finish(0, f"the evidence note for {unit} cites a source", shown)
    finish(1, f"the evidence note for {unit} cites no source (no 'source:' line)", shown)


if __name__ == "__main__":
    main()
