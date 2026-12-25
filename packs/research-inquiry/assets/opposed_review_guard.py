"""guard/1 implementation of the research-inquiry guard ``opposed-review-recorded`` (Charter ADR-0054
decision 4).

Protocol, as ADR-0054 decision 4 states it: one JSON object on stdin; exit 0 pass, 1 fail, 2 could not
evaluate; ``{verdict, findings: [{message, path?}]}`` on stdout.

The stdin key names are not published (spec-kitty-charter #879). This script reads these keys, each an
ASSUMPTION until #879 is settled:

- ``repository_root`` (ASSUMED): the absolute path of the repository the guard runs over.
- ``work_package_id`` (ASSUMED): the id of the Work Package, here one line of inquiry.
- ``mission_workspace`` (ASSUMED, and not in the ADR's list at all): the Mission's workspace directory, absolute
  or relative to ``repository_root`` (#879).
- ``config`` (ASSUMED): the transition entry's config, ``{min_opposed}``; the guard's config_schema checks it at
  load, and 1 applies when it is absent.

Any missing key, or an unreadable request, is "could not evaluate" (exit 2): the guard fails closed.

What it checks: at least ``min_opposed`` files ``<mission_workspace>/challenges/<work_package_id>/*.review.md``
hold a line ``stance: opposed``. It does not check that the reviewer differs from the investigator: no published
input carries the performers (spec-kitty-charter #882).
"""
import json
import re
import sys
from pathlib import Path

OPPOSED_LINE = re.compile(r"^\s*stance:\s*opposed\s*$", re.MULTILINE)
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")


def finish(code: int, message: str, path: str | None = None) -> None:
    verdict = {0: "pass", 1: "fail", 2: "indeterminate"}[code]
    finding = {"message": message}
    if path:
        finding["path"] = path
    print(json.dumps({"verdict": verdict, "findings": [finding]}))
    raise SystemExit(code)


def main() -> None:
    try:
        request = json.load(sys.stdin)
        root = Path(request["repository_root"])
        if not root.is_absolute():
            raise ValueError("repository_root is not an absolute path")
        space = Path(request["mission_workspace"])
        space = space if space.is_absolute() else root / space
        unit = str(request["work_package_id"])
        if not SAFE_ID.match(unit):
            raise ValueError(f"work_package_id {unit!r} is not a plain id")
        config = request.get("config") or {}
        needed = config.get("min_opposed", 1)
        if not isinstance(needed, int) or isinstance(needed, bool) or needed < 1:
            raise ValueError(f"config.min_opposed {needed!r} is not an integer of at least 1")
    except Exception as error:  # noqa: BLE001 - any unreadable request is "could not evaluate"
        finish(2, f"unreadable guard/1 request: {error}")
    folder = space / "challenges" / unit
    shown = str(folder.relative_to(root)) if folder.is_relative_to(root) else str(folder)
    try:
        reviews = sorted(folder.glob("*.review.md")) if folder.is_dir() else []
        opposed = [p for p in reviews if OPPOSED_LINE.search(p.read_text(encoding="utf-8"))]
    except (OSError, UnicodeDecodeError) as error:
        finish(2, f"cannot read the reviews of {unit}: {error}", shown)
    if len(opposed) >= needed:
        finish(0, f"{len(opposed)} opposed review(s) recorded for {unit}", shown)
    finish(1, f"{len(opposed)} opposed review(s) recorded for {unit}; {needed} needed", shown)


if __name__ == "__main__":
    main()
