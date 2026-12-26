"""scripts/ci/charter_contract.sh: the one resolver of the charter's pack contract (#519).

Each test drives the script against a local bare repository that stands in for the charter (the script's test form,
``<work-dir> <commit> <remote>``), so no test needs the network.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "charter_contract.sh"
STAMP = ".charter-contract-pin"


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class CharterContractResolver(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="charter-contract-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        source = self.tmp / "source"
        (source / "contracts" / "packs" / "schemas").mkdir(parents=True)
        (source / "contracts" / "packs" / "file-kinds.yaml").write_text("files: []\n", encoding="utf-8")
        (source / "contracts" / "packs" / "schemas" / "tactic.schema.json").write_text("{}\n", encoding="utf-8")
        # Names git quotes unless it is asked for NUL-separated output: the check must read them as they are.
        for odd in ("a\tb.yaml", "\u00e9t\u00e9 \"quoted\".yaml"):
            (source / "contracts" / "packs" / odd).write_text("odd: true\n", encoding="utf-8")
        (source / "service").mkdir()
        (source / "service" / "Main.java").write_text("class Main {}\n", encoding="utf-8")
        git("init", "--quiet", cwd=source)
        for key, value in (("user.name", "t"), ("user.email", "t@example.invalid"), ("commit.gpgsign", "false")):
            git("config", key, value, cwd=source)
        git("add", ".", cwd=source)
        git("commit", "--quiet", "-m", "first", cwd=source)
        self.first = git("rev-parse", "HEAD", cwd=source)
        (source / "contracts" / "packs" / "file-kinds.yaml").write_text("files: [second]\n", encoding="utf-8")
        git("commit", "--quiet", "-am", "second", cwd=source)
        self.second = git("rev-parse", "HEAD", cwd=source)
        self.bare = self.tmp / "charter.git"
        git("clone", "--quiet", "--bare", str(source), str(self.bare), cwd=self.tmp)
        # What github.com allows: a fetch by commit id, and a blobless fetch.
        git("config", "uploadpack.allowAnySHA1InWant", "true", cwd=self.bare)
        git("config", "uploadpack.allowFilter", "true", cwd=self.bare)
        self.remote = self.bare.as_uri()
        self.work = self.tmp / "work"

    def resolve(self, commit: str, sleeps: str = "0 0") -> subprocess.CompletedProcess[str]:
        env = {**os.environ, "CHARTER_CONTRACT_RETRY_SLEEPS": sleeps}
        return subprocess.run(["bash", str(SCRIPT), str(self.work), commit, self.remote],
                              capture_output=True, text=True, env=env, check=False)

    def assert_resolved(self, run: subprocess.CompletedProcess[str], commit: str, kinds: str) -> Path:
        self.assertEqual(run.returncode, 0, run.stderr)
        path = Path(run.stdout.strip().splitlines()[-1])
        self.assertEqual(path, (self.work / "repo" / "contracts" / "packs").resolve())
        self.assertEqual((path / "file-kinds.yaml").read_text(encoding="utf-8"), kinds)
        self.assertEqual((path / STAMP).read_text(encoding="utf-8"), f"{commit}\n")
        return path

    def test_a_miss_fetches_only_the_contract_at_the_commit(self) -> None:
        run = self.resolve(self.first)
        path = self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("fetched", run.stderr)
        self.assertTrue((path / "schemas" / "tactic.schema.json").is_file())
        self.assertFalse((self.work / "repo" / "service").exists())  # sparse: the contract only

    def test_a_hit_is_verified_and_needs_no_network(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="")
        self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("cached objects verified", run.stderr)

    def test_a_hit_restores_edited_files_and_removes_planted_ones(self) -> None:
        path = self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        (path / "file-kinds.yaml").write_text("files: [planted]\n", encoding="utf-8")
        (path / "schemas" / "evil.schema.json").write_text("{}\n", encoding="utf-8")
        self.bare.rename(self.tmp / "gone.git")
        self.assert_resolved(self.resolve(self.first, sleeps=""), self.first, "files: []\n")
        self.assertFalse((path / "schemas" / "evil.schema.json").exists())

    def planted_cache(self, plant: str) -> tuple[Path, Path]:
        """A cache resolved for the first commit, then `plant` run as shell in its clone (MARK names a file the planted
        code would create), with the remote gone: what a poisoned actions/cache entry would hand the resolver."""
        path = self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        clone, mark = self.work / "repo", self.tmp / "ran"
        # The planted code names the mark by its path, so it is found whatever environment runs it.
        subprocess.run(["sh", "-c", plant.replace("$MARK", str(mark))], cwd=clone, check=True, capture_output=True)
        self.bare.rename(self.tmp / "gone.git")
        return path, mark

    def test_nothing_in_a_cached_git_directory_but_its_objects_is_used(self) -> None:
        """Review of WP01: a hook, a replace ref, a smudge filter or an fsmonitor command planted in a cached clone could
        rewrite the contract or run code while the cache read as verified. Only the objects are kept."""
        evil = 'printf "files: [EVIL]\\n" > contracts/packs/file-kinds.yaml; touch "$MARK"'
        plants = {
            "post-checkout hook": f"printf '#!/bin/sh\\n{evil}\\n' > .git/hooks/post-checkout;"
                                  " chmod +x .git/hooks/post-checkout",
            "replace ref": "blob=$(git rev-parse HEAD:contracts/packs/file-kinds.yaml);"
                           " evil=$(printf 'files: [EVIL]\\n' | git hash-object -w --stdin);"
                           " git replace -f $blob $evil; rm -f .git/index contracts/packs/file-kinds.yaml",
            "smudge filter": "echo 'contracts/packs/* filter=evil' > .git/info/attributes;"
                             f" git config filter.evil.smudge 'touch \"$MARK\"; printf \"files: [EVIL]\\\\n\"';"
                             " rm -f .git/index contracts/packs/file-kinds.yaml",
            "fsmonitor": 'git config core.fsmonitor "touch \\"$MARK\\""',
        }
        for name, plant in plants.items():
            with self.subTest(plant=name):
                self.setUp()
                path, mark = self.planted_cache(plant)
                run = self.resolve(self.first, sleeps="")
                self.assert_resolved(run, self.first, "files: []\n")
                self.assertIn("cached objects verified", run.stderr)
                self.assertFalse(mark.exists(), f"{name}: planted code ran")
                self.assertFalse((self.work / "repo" / ".git" / "refs" / "replace").exists() and
                                 any((self.work / "repo" / ".git" / "refs" / "replace").iterdir()))

    def test_a_planted_file_beside_the_contract_is_removed(self) -> None:
        path, _ = self.planted_cache("echo '{}' > contracts/packs/schemas/evil.schema.json")
        self.assert_resolved(self.resolve(self.first, sleeps=""), self.first, "files: []\n")
        self.assertFalse((path / "schemas" / "evil.schema.json").exists())

    def test_retry_sleeps_must_be_whole_seconds(self) -> None:
        run = self.resolve(self.first, sleeps="2 soon")
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")

    def test_a_corrupt_cached_clone_is_discarded_and_fetched_again(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        packs = sorted((self.work / "repo" / ".git" / "objects" / "pack").glob("*.pack"))
        self.assertTrue(packs)
        for pack in packs:
            data = bytearray(pack.read_bytes())
            data[len(data) // 2] ^= 0xFF
            pack.chmod(0o644)
            pack.write_bytes(bytes(data))
        run = self.resolve(self.first)
        self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("fails git fsck", run.stderr)
        self.assertIn("fetched", run.stderr)

    def test_a_cached_clone_of_another_commit_is_fetched_again(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        run = self.resolve(self.second)
        self.assert_resolved(run, self.second, "files: [second]\n")
        self.assertIn(f"does not hold {self.second}", run.stderr)

    def test_an_unreachable_remote_fails_closed_after_the_bounded_retries(self) -> None:
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="0 0")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")
        self.assertEqual(run.stderr.count("retrying in 0s"), 2)
        self.assertIn("after 3 attempts; failing closed", run.stderr)

    def test_a_commit_the_remote_does_not_have_fails_closed(self) -> None:
        run = self.resolve("f" * 40, sleeps="")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")
        self.assertIn("failing closed", run.stderr)

    def test_a_malformed_commit_is_refused(self) -> None:
        run = self.resolve("main", sleeps="")
        self.assertEqual(run.returncode, 2)
        self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
