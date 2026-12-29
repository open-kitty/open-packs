#!/usr/bin/env python3
"""Read and check ``charter.lock.yaml``, the one pin of the charter this repository validates against.

Standard library only, so a CI step reads the pin without installing anything::

    python3 scripts/ci/charter_lock.py commit        # the 40-hex commit
    python3 scripts/ci/charter_lock.py release_tag   # vX.Y.Z (service-vX.Y.Z up to 0.1.0), or empty
    python3 scripts/ci/charter_lock.py jar_sha256    # 64-hex digest, or empty
    python3 scripts/ci/charter_lock.py pack_doctor_sha256  # 64-hex digest of the release's pack-doctor jar, or empty
    python3 scripts/ci/charter_lock.py contract_tag     # the release that holds the packs contract, or empty
    python3 scripts/ci/charter_lock.py contract_sha256  # 64-hex digest of its packs-contract.tar.gz, or empty

The file is read fail-closed (exit 2, a message on stderr): ``commit`` must be 40 lowercase hex
characters, never a branch or a tag; ``release_tag`` is empty, ``vX.Y.Z[-pre]`` or ``service-vX.Y.Z[-pre]``;
``jar_sha256``, ``pack_doctor_sha256`` and ``contract_sha256`` are empty or 64 lowercase hex characters;
``contract_tag`` is empty, the same ``vX.Y.Z[-pre]`` tag, or ``contract-packs-vX.Y.Z[-pre]`` beside a ``service-v`` one;
a release tag needs both jar digests and the contract release with its digest, and each of them needs the release tag; no
other key is allowed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LOCK_FILE = Path(__file__).resolve().parents[2] / "charter.lock.yaml"
KEYS = ("commit", "release_tag", "jar_sha256", "pack_doctor_sha256", "contract_tag", "contract_sha256")
COMMIT = re.compile(r"[0-9a-f]{40}")
#: From 0.2.0 on, one ``v<version>`` tag releases the service, pack-doctor and the packs contract together. Before that,
#: the service (with pack-doctor) and the contract each had their own tag.
RELEASE_TAG = re.compile(r"(?:service-)?v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?")
#: The packs contract release the pinned charter publishes at ``commit`` (#524): its ``packs-contract.tar.gz`` is how the
#: contract is read on a release pin.
CONTRACT_TAG = re.compile(r"(?:contract-packs-)?v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?")
SHA256 = re.compile(r"[0-9a-f]{64}")


class LockError(Exception):
    """The pin file is missing or malformed; nothing may be judged against it."""


def parse(text: str) -> dict[str, str]:
    """The ``key: value`` lines of the lock. A flat file: one scalar per key, ``#`` comments, optional quotes."""
    found: dict[str, str] = {}
    for number, raw in enumerate(text.splitlines(), start=1):
        line = re.sub(r"(^|\s)#.*$", "", raw).strip()
        if not line:
            continue
        key, separator, value = (part.strip() for part in line.partition(":"))
        if not separator or key not in KEYS:
            raise LockError(f"line {number}: expected one of {', '.join(KEYS)} as 'key: value', got {raw!r}")
        if key in found:
            raise LockError(f"line {number}: {key} is set twice")
        found[key] = value.strip("'\"")
    return found


def read(path: Path | None = None) -> dict[str, str]:
    """The checked pin: every key present as a string (empty when unset)."""
    path = path or LOCK_FILE
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise LockError(f"cannot read {path}: {error}") from error
    return check(parse(text))


def check(lock: dict[str, str]) -> dict[str, str]:
    """The checked pin of parsed ``key: value`` pairs: every key present as a string (empty when unset)."""
    commit = lock.get("commit", "")
    if not COMMIT.fullmatch(commit):
        raise LockError(f"commit must be 40 lowercase hex characters (never a branch or a tag), got {commit!r}")
    tag, digest = lock.get("release_tag", ""), lock.get("jar_sha256", "")
    pack_doctor = lock.get("pack_doctor_sha256", "")
    if tag and not RELEASE_TAG.fullmatch(tag):
        raise LockError(f"release_tag must be empty, vX.Y.Z[-pre] or service-vX.Y.Z[-pre], got {tag!r}")
    contract_tag, contract = lock.get("contract_tag", ""), lock.get("contract_sha256", "")
    if contract_tag and not CONTRACT_TAG.fullmatch(contract_tag):
        raise LockError(f"contract_tag must be empty, vX.Y.Z[-pre] or contract-packs-vX.Y.Z[-pre], got {contract_tag!r}")
    for key, value in (("jar_sha256", digest), ("pack_doctor_sha256", pack_doctor), ("contract_sha256", contract)):
        if value and not SHA256.fullmatch(value):
            raise LockError(f"{key} must be empty or 64 lowercase hex characters, got {value!r}")
    if not bool(tag) == bool(digest) == bool(pack_doctor) == bool(contract_tag) == bool(contract):
        raise LockError("release_tag, jar_sha256, pack_doctor_sha256, contract_tag and contract_sha256 are set together "
                        "or not at all: each release artifact (the service, pack-doctor and the packs contract) is "
                        "verified by its digest")
    if tag and (contract_tag != tag if tag.startswith("v") else contract_tag.startswith("v")):
        raise LockError(f"release_tag {tag!r} and contract_tag {contract_tag!r} do not belong together: a v<version> release "
                        "holds its own packs contract, a service-v<version> release needs a contract-packs-v<version> one")
    return {"commit": commit, "release_tag": tag, "jar_sha256": digest, "pack_doctor_sha256": pack_doctor,
            "contract_tag": contract_tag, "contract_sha256": contract}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or args[0] not in KEYS:
        print(f"usage: charter_lock.py {'|'.join(KEYS)}", file=sys.stderr)
        return 2
    try:
        print(read()[args[0]])
    except LockError as error:
        print(f"::error::charter.lock.yaml: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
