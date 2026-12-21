#!/usr/bin/env python3
"""Run unittest names that must run here, and fail when any of them is skipped (#362).

Some proofs skip on purpose where their input is absent: ``RealPackDoctor`` skips unless ``PACK_DOCTOR_JAR`` names a
jar, so the plain "Pack validator tests" job can run ``tests/ci`` without one. In the Charter service validation job
the input is required, and a skip there would turn every real-jar proof into a pass: a renamed variable, a lost
``export`` or a new ``skipUnless`` would leave the gate green while proving nothing. This runner fails instead::

    PACK_DOCTOR_JAR="$jar" python3 scripts/ci/run_unskipped_tests.py tests.ci.test_charter_pack_doctor.RealPackDoctor

Exit 0 only when at least one test ran and every test ran to a pass: no skip, no expected failure, no unexpected
success, no failure and no error. Exit 1 otherwise, naming each skip and its reason. Exit 2 when a name cannot be
loaded, which judges nothing.
"""

from __future__ import annotations

import argparse
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run(names: list[str], stream=sys.stderr) -> int:
    """Load ``names`` as unittest names (relative to the repository root), run them, and judge the result."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    loader = unittest.TestLoader()
    try:
        suite = loader.loadTestsFromNames(names)
    except (ImportError, AttributeError) as exc:
        print(f"::error::cannot load {names}: {exc}", file=stream)
        return 2
    if loader.errors:
        for error in loader.errors:
            print(f"::error::cannot load {names}: {error.strip().splitlines()[-1]}", file=stream)
        return 2
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    faults = []
    if result.testsRun == 0:
        faults.append(f"no test ran from {', '.join(names)}")
    faults += [f"{test.id()} was skipped: {reason}" for test, reason in result.skipped]
    faults += [f"{test.id()} is an expected failure; a required proof must pass" for test, _ in result.expectedFailures]
    faults += [f"{test.id()} succeeded unexpectedly" for test in result.unexpectedSuccesses]
    for fault in faults:
        print(f"::error::{fault}", file=stream)
    if faults or not result.wasSuccessful():
        print(f"required tests did not all run and pass ({result.testsRun} run, {len(result.skipped)} skipped, "
              f"{len(result.failures)} failed, {len(result.errors)} errors)", file=stream)
        return 1
    print(f"ok: {result.testsRun} required test(s) ran and passed, none skipped", file=stream)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="+", help="unittest names (module, class or method) that must run and pass")
    return run(parser.parse_args(argv).names)


if __name__ == "__main__":
    sys.exit(main())
