"""guard/1 implementation of the research-inquiry guard ``opposed-review-recorded`` (Charter ADR-0054 decision 4).

Protocol, as ADR-0054 decision 4 states it: one JSON object on stdin; exit 0 pass, 1 fail, 2 could not evaluate;
``{verdict, findings: [{message, path?}]}`` on stdout.

Input keys, each PROVISIONAL until spec-kitty-charter #879 publishes guard/1 inputs: ``repository_root``
(absolute), ``work_package_id`` (the line of inquiry), ``details.inquiry_workspace`` (the Mission's directory inside
the repository; a generic key-value field, Operator ruling of 25 Dec 2026) and ``config``, the transition entry's
configuration, checked at load against the guard's config_schema: ``min_opposed`` (at least 1, default 1; a float
equal to a whole number is taken as that integer) and ``verdict`` (accept, reject or more-evidence; required). Any
missing, ill-typed or unsafe value is exit 2: the guard fails closed. So until a client passes these keys, every move
this guard protects blocks.

What it checks: at least ``min_opposed`` files ``<inquiry_workspace>/challenges/<work_package_id>/*.review.md`` each
hold, each on its own line, ``stance: opposed`` (and no other stance), ``verdict: <config.verdict>`` and
``evidence-sha256: <hash>`` equal to the SHA-256 of the line's current evidence note ``evidence/<work_package_id>.md``.
So a review counts only for the evidence it challenged and only towards the verdict it recorded: a review of earlier
evidence does not let revised evidence through unchallenged. If opposed reviews of the current evidence record
different verdicts, the guard fails for every verdict until the conflict is resolved (Operator ruling). It cannot
check that the reviewer is not the investigator: no published guard/1 input carries the performers
(spec-kitty-charter #882).

Bounded and deterministic: a request of at most MAX_STDIN characters; at most MAX_ENTRIES directory entries of any
kind in the challenges folder; review files read in sorted order, each of at most MAX_BYTES, opened once without
following a link and without blocking, and refused unless a regular file with a single link. The workspace path is
resolved, and containment in repository_root is checked on the resolved path; below the workspace no component may be
a symbolic link. No network, no subprocess.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path

# --- shared guard/1 block: begin (byte-identical in both guard assets; tests check it) ---
DETAILS = "details"  # ASSUMED field name (#879)
WORKSPACE_KEY = "inquiry_workspace"  # published by this pack
MAX_STDIN = 65_536
MAX_BYTES = 1_048_576
MAX_ENTRIES = 200
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")


class GuardError(Exception):
    """Anything that stops the guard from judging: it exits 2."""


def finish(code: int, message: str, path: str | None = None) -> None:
    verdict = {0: "pass", 1: "fail", 2: "indeterminate"}[code]
    finding = {"message": message}
    if path:
        finding["path"] = path
    print(json.dumps({"verdict": verdict, "findings": [finding]}))
    raise SystemExit(code)


def read_request() -> dict:
    raw = sys.stdin.read(MAX_STDIN + 1)
    if len(raw) > MAX_STDIN:
        raise GuardError(f"the request is larger than {MAX_STDIN} characters")
    request = json.loads(raw)
    if not isinstance(request, dict):
        raise GuardError("the request is not a JSON object")
    return request


def _text(request: dict, key: str) -> str:
    value = request.get(key)
    if not isinstance(value, str) or not value.strip():
        raise GuardError(f"{key} is missing or not a non-empty string")
    return value


def unit_id(request: dict) -> str:
    unit = _text(request, "work_package_id")
    if not SAFE_ID.match(unit):
        raise GuardError(f"work_package_id {unit!r} is not a plain id")
    return unit


def workspace(request: dict) -> tuple[Path, Path]:
    """The repository root and the Mission's workspace, both resolved; the workspace must lie inside the root."""
    root_text = _text(request, "repository_root")
    root = Path(root_text)
    if not root.is_absolute():
        raise GuardError("repository_root is not an absolute path")
    details = request.get(DETAILS)
    if not isinstance(details, dict):
        raise GuardError(f"{DETAILS} is missing or not an object")
    space_text = details.get(WORKSPACE_KEY)
    if not isinstance(space_text, str) or not space_text.strip():
        raise GuardError(f"{DETAILS}.{WORKSPACE_KEY} is missing or not a non-empty string")
    try:
        real_root = root.resolve(strict=True)
        space = Path(space_text)
        real_space = (space if space.is_absolute() else real_root / space).resolve(strict=True)
    except OSError as error:
        raise GuardError(f"cannot resolve the workspace: {error}") from error
    if real_space == real_root or not real_space.is_relative_to(real_root):
        raise GuardError("the inquiry workspace is not a directory inside repository_root")
    if not real_space.is_dir():
        raise GuardError("the inquiry workspace is not a directory")
    return real_root, real_space


def no_link_between(top: Path, target: Path) -> None:
    """Refuse a symbolic link on any component from top (exclusive) down to target (inclusive)."""
    current = top
    for part in target.relative_to(top).parts:
        current = current / part
        if current.is_symlink():
            raise GuardError(f"{current.name} is a symbolic link")


def read_file(top: Path, path: Path) -> bytes | None:
    """The file's bytes, at most MAX_BYTES, opened once without following a link; None when it does not exist."""
    no_link_between(top, path.parent)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        return None
    except OSError as error:
        raise GuardError(f"cannot open {path.name}: {error}") from error
    try:
        status = os.fstat(fd)
        if not stat.S_ISREG(status.st_mode):
            raise GuardError(f"{path.name} is not a regular file")
        if status.st_nlink > 1:
            raise GuardError(f"{path.name} has more than one hard link")
        data = os.read(fd, MAX_BYTES + 1)
    finally:
        os.close(fd)
    if len(data) > MAX_BYTES:
        raise GuardError(f"{path.name} is larger than {MAX_BYTES} bytes")
    return data


def text_of(data: bytes, name: str) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise GuardError(f"{name} is not UTF-8: {error}") from error


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def lines(text: str) -> list[str]:
    """Physical lines, so that a key and its value are matched on one line only."""
    return text.splitlines()


def shown(root: Path, path: Path) -> str:
    return str(path.relative_to(root))
# --- shared guard/1 block: end ---


STANCE = re.compile(r"^[ \t]*stance:[ \t]*(.*?)[ \t]*$")
VERDICT = re.compile(r"^[ \t]*verdict:[ \t]*(accept|reject|more-evidence)[ \t]*$")
EVIDENCE = re.compile(r"^[ \t]*evidence-sha256:[ \t]*([0-9a-f]{64})[ \t]*$")
VERDICTS = ("accept", "reject", "more-evidence")


def reviews(space: Path, folder: Path) -> list[Path]:
    no_link_between(space, folder)
    if not folder.exists():
        return []
    if not folder.is_dir():
        raise GuardError(f"{folder.name} is not a directory")
    names = []
    seen = 0
    with os.scandir(folder) as entries:
        for entry in entries:
            seen += 1
            if seen > MAX_ENTRIES:
                raise GuardError(f"more than {MAX_ENTRIES} entries in {folder.name}")
            if entry.name.endswith(".review.md"):
                names.append(entry.name)
    return [folder / name for name in sorted(names)]


def main() -> None:
    try:
        request = read_request()
        root, space = workspace(request)
        unit = unit_id(request)
        config = request.get("config") or {}
        if not isinstance(config, dict):
            raise GuardError("config is not an object")
        needed = config.get("min_opposed", 1)
        if isinstance(needed, float) and needed.is_integer():
            needed = int(needed)
        if not isinstance(needed, int) or isinstance(needed, bool) or needed < 1:
            raise GuardError(f"config.min_opposed {needed!r} is not an integer of at least 1")
        wanted = config.get("verdict")
        if wanted not in VERDICTS:
            raise GuardError(f"config.verdict {wanted!r} is not one of {', '.join(VERDICTS)}")
        evidence = read_file(space, space / "evidence" / f"{unit}.md")
        current = None if evidence is None else sha256(evidence)
        folder = space / "challenges" / unit
        counted = 0
        recorded: set[str] = set()  # verdicts of opposed reviews of the current evidence
        for review in reviews(space, folder):
            data = read_file(space, review)
            if data is None:
                raise GuardError(f"{review.name} vanished while being read")
            text = lines(text_of(data, review.name))
            stances = {m.group(1) for line in text if (m := STANCE.match(line))}
            verdicts = {m.group(1) for line in text if (m := VERDICT.match(line))}
            hashes = {m.group(1) for line in text if (m := EVIDENCE.match(line))}
            if stances == {"opposed"} and current is not None and hashes == {current}:
                recorded |= verdicts
                if verdicts == {wanted}:
                    counted += 1
    except Exception as error:  # noqa: BLE001 - anything unreadable is "could not evaluate"
        finish(2, f"could not evaluate: {error}")
    where = shown(root, folder)
    if current is None:
        finish(1, f"no evidence note for {unit}, so no review can be of it", where)
    if len(recorded) > 1:
        finish(1, f"opposed reviews of the current evidence of {unit} conflict (verdicts {', '.join(sorted(recorded))});"
                  " the conflict must be resolved before any move", where)
    if counted >= needed:
        finish(0, f"{counted} opposed review(s) with verdict {wanted} recorded for the current evidence of {unit}", where)
    finish(1, f"{counted} opposed review(s) with verdict {wanted} for the current evidence of {unit}; {needed} needed", where)


if __name__ == "__main__":
    main()
