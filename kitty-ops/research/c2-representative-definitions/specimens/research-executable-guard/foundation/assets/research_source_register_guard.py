"""guard/1 implementation: the research source register holds enough documented sources.

RESEARCH SPECIMEN, not proposed and not shipped (see ../../README.md). It checks
the rows of the register the research Mission writes (open-packs#472) instead of
hand-written ``source_documented`` events (spec-kitty#8454 A1). Kept as a future
qualification scenario for pack-provided executable assets (Charter #157 applies).
Standard library only.

Interface (Charter ADR-0054 decision 4): one JSON object on stdin; exit 0 pass,
1 fail, 2 could not evaluate; ``{"verdict", "findings"}`` on stdout.

Observed gap, no proposal: the contract does not name the request's keys, and
its prose list names the repository root but no Mission workspace, so a guard
cannot locate one Mission's register. This specimen reads ``repository_root``
(the reading Crossroads' probe guards made of the prose) and resolves ``register``
against it, which only fits a register at a fixed path. Without the key it
answers "could not evaluate" (exit 2), which blocks.

Config (checked against the guard's config_schema at load):
  min_sources     the floor, an integer >= 1 (required)
  count_statuses  the status values that count; default ["reviewed"]
  register        the register's path under the repository root;
                  default "research/source-register.csv"
"""
import csv
import json
import sys
from pathlib import Path

REQUIRED_COLUMNS = ("source_id", "citation", "url", "accessed_date", "relevance", "status")
RELEVANCE = {"high", "medium", "low"}
STATUS = {"reviewed", "pending", "archived"}


def finish(code, findings):
    verdict = {0: "pass", 1: "fail", 2: "indeterminate"}[code]
    print(json.dumps({"verdict": verdict, "findings": findings}))
    raise SystemExit(code)


def finding(message, path=None, severity=None):
    item = {"message": message}
    if path is not None:
        item["path"] = path
    if severity is not None:
        item["severity"] = severity
    return item


def main():
    try:
        request = json.load(sys.stdin)
        config = request.get("config") or {}
        floor = int(config["min_sources"])
        counted = set(config.get("count_statuses") or ["reviewed"])
        relative = config.get("register") or "research/source-register.csv"
        root = request.get("repository_root")
    except Exception as error:  # noqa: BLE001 - an unreadable request cannot be evaluated
        finish(2, [finding(f"unreadable guard/1 request: {error}")])
    if not root:
        finish(2, [finding("the request names no repository root, so the register cannot be located")])

    register = Path(root) / relative
    if not register.is_file():
        finish(1, [finding("the source register is missing", relative)])

    lines = [
        line
        for line in register.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    reader = csv.DictReader(lines)
    missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
    if missing:
        finish(1, [finding(f"the register lacks the columns {', '.join(missing)}", relative)])

    problems, seen, documented = [], set(), 0
    for number, row in enumerate(reader, start=2):
        source_id = (row.get("source_id") or "").strip()
        if not source_id:
            problems.append(finding(f"row {number}: no source_id", relative))
            continue
        if source_id in seen:
            problems.append(finding(f"row {number}: source_id {source_id} repeats", relative))
            continue
        seen.add(source_id)
        status = (row.get("status") or "").strip()
        if status not in STATUS:
            problems.append(finding(f"row {number}: status {status!r} is not one of {sorted(STATUS)}", relative))
        if (row.get("relevance") or "").strip() not in RELEVANCE:
            problems.append(finding(f"row {number}: relevance is not one of {sorted(RELEVANCE)}", relative))
        if not (row.get("citation") or "").strip():
            problems.append(finding(f"row {number}: no citation", relative))
            continue
        if status in counted:
            documented += 1

    if problems:
        finish(1, problems)
    if documented < floor:
        finish(1, [finding(f"{documented} documented sources with status in {sorted(counted)}; at least {floor} are needed", relative)])
    finish(0, [finding(f"{documented} documented sources (at least {floor} needed)", relative)])


if __name__ == "__main__":
    main()
