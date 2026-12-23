#!/usr/bin/env python3
"""Compatibility entry point for the tree digest of packs/general-purpose/.

Kept, under the name it had while that pack was ``packs/built-in`` (until #459), for external callers
(kitty-stack ``open-packs digest``); the implementation for every pack lives in ``pack_digest.py``.

    python3 scripts/ci/built_in_digest.py            # print the digest (one hex line)
    python3 scripts/ci/built_in_digest.py --check    # fail unless it equals the recorded one
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pack_digest import PACKS, check, snapshot_sha256  # noqa: E402

AGGREGATOR = "general-purpose"
GENERAL_PURPOSE = PACKS / AGGREGATOR
#: The name this module exported before #459; kept for importers.
BUILT_IN = GENERAL_PURPOSE

__all__ = ["BUILT_IN", "GENERAL_PURPOSE", "main", "snapshot_sha256"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help=f"compare with packs/{AGGREGATOR}.source.yaml")
    if parser.parse_args(argv).check:
        return check(PACKS, [AGGREGATOR])
    print(snapshot_sha256(GENERAL_PURPOSE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
