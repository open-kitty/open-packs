"""guard/1 implementation of the research-inquiry guard ``opposed-review-recorded`` (Charter ADR-0054
decision 4).

Protocol, as ADR-0054 decision 4 states it: one JSON object on stdin; exit 0 pass, 1 fail, 2 could not
evaluate; ``{verdict, findings: [{message, path?}]}`` on stdout.

The stdin key names are not published (spec-kitty-charter #879). This script reads these keys, each an
ASSUMPTION until #879 is settled:

- ``repository_root`` (ASSUMED): the absolute path of the repository the guard runs over.
- ``work_package_id`` (ASSUMED): the id of the Work Package, here one line of inquiry.
- ``details`` (ASSUMED): a generic key-value object of parameters the client passes through to the guard
  (Operator ruling of 25 Dec 2026: no Mission-specific guard/1 key; a generic field instead). Its name is assumed
  until spec-kitty-charter #879 publishes the input shape.
  - ``details.inquiry_workspace``: the key this pack names and publishes in its README and Mission Type, the
    research-inquiry Mission's directory, absolute or relative to ``repository_root``.
- ``config`` (ASSUMED): the transition entry's config, ``{min_opposed}``; the guard's config_schema checks it at
  load, and 1 applies when it is absent.

Any missing key, or an unreadable request, is "could not evaluate" (exit 2): the guard fails closed.

Bounded and deterministic: it reads at most MAX_REVIEWS files of at most MAX_BYTES each, in sorted order, follows
no link and reaches no network; more or larger files are "could not evaluate". Its verdict is a function of the
request and those files.

What it checks: at least ``min_opposed`` files ``<inquiry_workspace>/challenges/<work_package_id>/*.review.md``
hold a line ``stance: opposed``. It does not check that the reviewer differs from the investigator: no published
input carries the performers (spec-kitty-charter #882).
"""
import json
import re
import sys
from pathlib import Path

OPPOSED_LINE = re.compile(r"^\s*stance:\s*opposed\s*$", re.MULTILINE)
DETAILS = "details"  # ASSUMED field name (#879)
WORKSPACE_KEY = "inquiry_workspace"  # published by this pack
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")
MAX_BYTES = 1_048_576
MAX_REVIEWS = 200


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
        space = Path(request[DETAILS][WORKSPACE_KEY])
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
        if folder.is_symlink():
            raise OSError("the challenges folder is a symbolic link")
        reviews = sorted(folder.glob("*.review.md")) if folder.is_dir() else []
        if len(reviews) > MAX_REVIEWS:
            raise OSError(f"more than {MAX_REVIEWS} review files")
        opposed = []
        for review in reviews:
            if review.is_symlink() or not review.is_file():
                raise OSError(f"{review.name} is not a regular file")
            if review.stat().st_size > MAX_BYTES:
                raise OSError(f"{review.name} is larger than {MAX_BYTES} bytes")
            if OPPOSED_LINE.search(review.read_text(encoding="utf-8")):
                opposed.append(review)
    except (OSError, UnicodeDecodeError) as error:
        finish(2, f"cannot read the reviews of {unit}: {error}", shown)
    if len(opposed) >= needed:
        finish(0, f"{len(opposed)} opposed review(s) recorded for {unit}", shown)
    finish(1, f"{len(opposed)} opposed review(s) recorded for {unit}; {needed} needed", shown)


if __name__ == "__main__":
    main()
