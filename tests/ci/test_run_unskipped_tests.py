"""The runner the Charter service validation job uses for proofs that must not skip (#362)."""

from __future__ import annotations

import io
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))
import run_unskipped_tests as runner  # noqa: E402


class RunUnskippedTests(unittest.TestCase):
    def judge(self, body: str) -> tuple[int, str]:
        """Write a throwaway test module and run it through the runner; returns (exit code, output)."""
        with tempfile.TemporaryDirectory() as tmp:
            module = f"required_case_{abs(hash(body))}"
            (Path(tmp) / f"{module}.py").write_text(textwrap.dedent(body), encoding="utf-8")
            sys.path.insert(0, tmp)
            try:
                out = io.StringIO()
                code = runner.run([module], stream=out)
            finally:
                sys.path.remove(tmp)
                sys.modules.pop(module, None)
            return code, out.getvalue()

    def test_every_test_passing_passes(self) -> None:
        code, out = self.judge("""
            import unittest
            class Case(unittest.TestCase):
                def test_a(self): pass
                def test_b(self): pass
        """)
        self.assertEqual(code, 0, out)
        self.assertIn("2 required test(s) ran and passed", out)

    def test_a_skip_fails_and_is_named(self) -> None:
        code, out = self.judge("""
            import os, unittest
            @unittest.skipUnless(os.environ.get("NO_SUCH_VARIABLE_362"), "NO_SUCH_VARIABLE_362 names nothing")
            class Case(unittest.TestCase):
                def test_a(self): pass
        """)
        self.assertEqual(code, 1, out)
        self.assertIn("test_a was skipped: NO_SUCH_VARIABLE_362 names nothing", out)

    def test_one_skip_among_passes_fails(self) -> None:
        code, out = self.judge("""
            import unittest
            class Case(unittest.TestCase):
                def test_a(self): pass
                @unittest.skip("not here")
                def test_b(self): pass
        """)
        self.assertEqual(code, 1, out)

    def test_no_test_at_all_fails(self) -> None:
        code, out = self.judge("""
            import unittest
            class Case(unittest.TestCase):
                pass
        """)
        self.assertEqual(code, 1, out)
        self.assertIn("no test ran", out)

    def test_a_failure_fails(self) -> None:
        code, out = self.judge("""
            import unittest
            class Case(unittest.TestCase):
                def test_a(self): self.fail("red")
        """)
        self.assertEqual(code, 1, out)

    def test_an_expected_failure_fails(self) -> None:
        code, out = self.judge("""
            import unittest
            class Case(unittest.TestCase):
                @unittest.expectedFailure
                def test_a(self): self.fail("red")
        """)
        self.assertEqual(code, 1, out)

    def test_a_name_that_cannot_load_judges_nothing(self) -> None:
        out = io.StringIO()
        self.assertEqual(runner.run(["tests.ci.no_such_module_362"], stream=out), 2, out.getvalue())


if __name__ == "__main__":
    unittest.main()
