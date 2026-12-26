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
import zlib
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

    # --- Review of #522: a cached clone is refused, never followed, when it is not a plain directory of objects -------

    def snapshot(self, root: Path) -> dict[str, bytes | str]:
        """Every entry under `root`, with a file's bytes and a link's target, so any change to it shows."""
        held: dict[str, bytes | str] = {}
        for entry in sorted(root.rglob("*")):
            name = str(entry.relative_to(root))
            if entry.is_symlink():
                held[name] = f"-> {os.readlink(entry)}"
            elif entry.is_file():
                held[name] = entry.read_bytes()
            else:
                held[name] = "dir"
        return held

    def test_a_symlinked_cache_is_refused_and_nothing_outside_the_work_dir_is_touched(self) -> None:
        """A restored cache entry could hold a link to anywhere on the runner. The resolver copies and deletes inside
        the cache, so following a link would let it delete (or write) outside its work directory."""
        for linked in (".git/objects", ".git", ""):
            with self.subTest(linked=linked or "the clone itself"):
                self.setUp()
                self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
                real = self.work / "repo" / linked
                outside = self.tmp / "outside"
                shutil.move(str(real), str(outside))
                real.symlink_to(outside, target_is_directory=True)
                # Markers the resolver would delete or overwrite if it followed the link.
                objects = outside if linked == ".git/objects" else outside / ".git" / "objects" if linked == "" \
                    else outside / "objects"
                (objects / "info").mkdir(exist_ok=True)
                (objects / "info" / "alternates").write_text("marker\n", encoding="utf-8")
                (outside / "marker").write_text("keep me\n", encoding="utf-8")
                before = self.snapshot(outside)
                run = self.resolve(self.first)
                self.assertEqual((objects / "info" / "alternates").read_text(encoding="utf-8"), "marker\n")
                self.assertEqual(self.snapshot(outside), before)
                self.assert_resolved(run, self.first, "files: []\n")
                self.assertIn("is a symbolic link", run.stderr)
                self.assertIn("fetched", run.stderr)
                self.assertNotIn("cached objects verified", run.stderr)

    def test_a_symlink_inside_the_cached_objects_is_refused(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "marker").write_text("keep me\n", encoding="utf-8")
        (self.work / "repo" / ".git" / "objects" / "info" / "elsewhere").symlink_to(outside, target_is_directory=True)
        run = self.resolve(self.first)
        self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("is a symbolic link", run.stderr)
        self.assertEqual(self.snapshot(outside), {"marker": b"keep me\n"})

    def strip_blob(self, path: str) -> str:
        """Repack the cached clone without the blob of contract file `path` (as a promisor pack, so `git fsck` allows
        the gap), and return that blob's id."""
        clone = self.work / "repo"
        blob = git("rev-parse", f"{self.first}:{path}", cwd=clone)
        ids = git("cat-file", "--batch-all-objects", "--batch-check=%(objectname)", cwd=clone).split()
        self.assertIn(blob, ids)
        pack_dir = clone / ".git" / "objects" / "pack"
        old = list(pack_dir.iterdir())
        name = subprocess.run(["git", "pack-objects", "--quiet", str(pack_dir / "pack")], cwd=clone, check=True,
                              input="".join(f"{i}\n" for i in ids if i != blob), capture_output=True, text=True)
        for entry in old:
            entry.chmod(0o644)
            entry.unlink()
        (pack_dir / f"pack-{name.stdout.strip()}.promisor").write_text("", encoding="utf-8")
        for loose in (clone / ".git" / "objects").glob("[0-9a-f][0-9a-f]"):
            shutil.rmtree(loose)
        ids = git("cat-file", "--batch-all-objects", "--batch-check=%(objectname)", cwd=clone).split()
        self.assertNotIn(blob, ids)
        return blob

    def test_a_cached_clone_missing_a_contract_blob_fails_closed_without_the_remote(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        self.strip_blob("contracts/packs/schemas/tactic.schema.json")
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        self.assertNotIn("cached objects verified", run.stderr)
        self.assertIn("failing closed", run.stderr)

    def test_planted_alternates_are_not_honoured(self) -> None:
        """An alternates file would let objects from anywhere on the runner stand in for the cache's own."""
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        self.strip_blob("contracts/packs/schemas/tactic.schema.json")
        elsewhere = self.tmp / "elsewhere.git"
        shutil.copytree(self.bare, elsewhere)  # holds every object, the stripped blob included
        info = self.work / "repo" / ".git" / "objects" / "info"
        info.mkdir(exist_ok=True)
        (info / "alternates").write_text(f"{elsewhere / 'objects'}\n", encoding="utf-8")
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        self.assertIn("failing closed", run.stderr)

    def test_a_planted_alternates_directory_is_dropped(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        planted = self.work / "repo" / ".git" / "objects" / "info" / "alternates"
        planted.mkdir(parents=True)
        (planted / "inside").write_text(f"{self.bare / 'objects'}\n", encoding="utf-8")
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="")
        self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("cached objects verified", run.stderr)
        self.assertFalse(planted.exists())

    def test_a_loose_object_that_no_longer_matches_its_hash_fails_closed_without_the_remote(self) -> None:
        self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        clone = self.work / "repo"
        blob = git("rev-parse", f"{self.first}:contracts/packs/file-kinds.yaml", cwd=clone)
        # A well-formed loose object under the blob's name, holding other bytes.
        loose = clone / ".git" / "objects" / blob[:2] / blob[2:]
        loose.parent.mkdir(exist_ok=True)
        payload = b"files: [EVIL]\n"
        loose.write_bytes(zlib.compress(b"blob %d\0" % len(payload) + payload))
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        self.assertIn("fails git fsck", run.stderr)
        self.assertIn("failing closed", run.stderr)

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
