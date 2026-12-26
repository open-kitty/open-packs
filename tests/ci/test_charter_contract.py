"""scripts/ci/charter_contract.sh: the one resolver of the charter's pack contract (#519, #524).

On a release pin the contract is the versioned artifact the charter publishes: the ``contract_tag`` release's
``packs-contract.tar.gz``, refused unless its SHA-256 is the lock's ``contract_sha256`` and every file matches the
release's published sums. The release tests run the script with stand-in ``curl`` and ``git`` on the PATH, serving a
local release, so no test needs the network. On a main pin it is ``contracts/packs`` at ``commit`` by git: those tests
drive the script's test form (``<work-dir> <commit> <remote>``) against a local bare repository.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "ci" / "charter_contract.sh"
STAMP = ".charter-contract-pin"
TAG = "contract-packs-v1.0.0"
RELEASE = f"https://github.com/open-kitty/spec-kitty-charter/releases/download/{TAG}/"


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class ReleasePin(unittest.TestCase):
    """A release pin: the contract release's archive, checked against the lock and the release's published sums."""

    COMMIT = "c" * 40

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="charter-contract-release-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = self.tmp / "repo"
        (self.repo / "scripts" / "ci").mkdir(parents=True)
        for name in ("charter_contract.sh", "charter_release_asset.sh", "charter_lock.py"):
            shutil.copy2(ROOT / "scripts" / "ci" / name, self.repo / "scripts" / "ci" / name)
        self.served = self.tmp / "release"
        self.served.mkdir()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        # curl serves the release asset its URL names, from the local release, and logs what it was asked for.
        (self.bin / "curl").write_text(
            "#!/bin/sh\necho \"$*\" >> \"$LOG.args\"\n"
            "while [ $# -gt 0 ]; do [ \"$1\" = --output ] && out=\"$2\"; url=\"$1\"; shift; done\n"
            "echo \"$url\" >> \"$LOG\"\nname=${url##*/}\n"
            "[ -f \"$SERVED/$name\" ] || { echo \"curl: (22) 404 $url\" >&2; exit 22; }\ncp \"$SERVED/$name\" \"$out\"\n")
        # git ls-remote answers the contract tag with the commit it points at.
        (self.bin / "git").write_text(f"#!/bin/sh\nprintf '%s\\trefs/tags/{TAG}\\n' \"$TAGGED\"\n")
        for tool in ("curl", "git"):
            (self.bin / tool).chmod(0o755)
        self.files = {"packs-contract/file-kinds.yaml": b"files: []\n",
                      "packs-contract/schemas/tactic.schema.json": b"{}\n",
                      "packs-contract/RELEASE.json": json.dumps({"contract": "packs", "version": "1.0.0", "tag": TAG,
                                                                 "commit": self.COMMIT}).encode()}

    def publish(self, *, members: list[tarfile.TarInfo] | None = None, files: dict[str, bytes] | None = None,
                listed: dict[str, bytes] | None = None, archive_sum: str | None = None) -> str:
        """Publish a release of ``files`` (and any extra raw ``members``) with its two sums files; returns the archive's
        digest. ``listed`` is what packs-contract.sha256 states (default: the files as they are); ``archive_sum`` what
        packs-contract.tar.gz.sha256 states (default: the archive's real digest)."""
        files = self.files if files is None else files
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            directory = tarfile.TarInfo("packs-contract")
            directory.type = tarfile.DIRTYPE
            tar.addfile(directory)
            for name, data in files.items():
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tar.addfile(info, io.BytesIO(data))
            for member in members or []:
                tar.addfile(member, io.BytesIO(b"x" * member.size) if member.isfile() else None)
        archive = buffer.getvalue()
        (self.served / "packs-contract.tar.gz").write_bytes(archive)
        digest = sha256(archive)
        (self.served / "packs-contract.tar.gz.sha256").write_text(f"{archive_sum or digest}  packs-contract.tar.gz\n")
        listed = files if listed is None else listed
        (self.served / "packs-contract.sha256").write_text(
            "".join(f"{sha256(data)}  {name}\n" for name, data in sorted(listed.items())))
        return digest

    def resolve(self, digest: str, *, tagged: str | None = None) -> subprocess.CompletedProcess[str]:
        (self.repo / "charter.lock.yaml").write_text(
            f"commit: {self.COMMIT}\nrelease_tag: service-v1.0.0\njar_sha256: {'a' * 64}\n"
            f"pack_doctor_sha256: {'b' * 64}\ncontract_tag: {TAG}\ncontract_sha256: {digest}\n")
        env = dict(os.environ, PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}", SERVED=str(self.served),
                   LOG=str(self.tmp / "urls"), TAGGED=tagged or self.COMMIT, CHARTER_LS_REMOTE_RETRY_SLEEPS="")
        return subprocess.run(["bash", str(self.repo / "scripts" / "ci" / "charter_contract.sh"), str(self.tmp / "work")],
                              capture_output=True, text=True, env=env, check=False)

    def assert_refused(self, run: subprocess.CompletedProcess[str], why: str) -> None:
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(run.stdout, "")  # no path: nothing may read an unchecked contract
        self.assertIn(why, run.stderr)
        self.assertFalse((self.tmp / "work" / "contract").exists())
        self.assertFalse((self.tmp / "work" / "extract").exists())

    def test_the_pinned_release_is_verified_extracted_and_stamped(self) -> None:
        run = self.resolve(self.publish())
        self.assertEqual(run.returncode, 0, run.stderr)
        path = Path(run.stdout.strip().splitlines()[-1])
        self.assertEqual(path, (self.tmp / "work" / "contract").resolve())
        self.assertEqual((path / "file-kinds.yaml").read_bytes(), b"files: []\n")
        self.assertEqual((path / "schemas" / "tactic.schema.json").read_bytes(), b"{}\n")
        self.assertEqual((path / STAMP).read_text(encoding="utf-8"), f"{self.COMMIT}\n")
        # The pinned release's three assets, by name: never a floating "latest", and over https only.
        self.assertEqual((self.tmp / "urls").read_text().split(),
                         [RELEASE + name for name in ("packs-contract.tar.gz", "packs-contract.tar.gz.sha256",
                                                      "packs-contract.sha256")])
        for arguments in (self.tmp / "urls.args").read_text().splitlines():
            self.assertIn("--proto =https", arguments)
            self.assertIn("--proto-redir =https", arguments)

    def test_an_archive_with_another_digest_than_the_lock_is_refused(self) -> None:
        self.publish()
        run = self.resolve("d" * 64)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")
        self.assertIn("not the contract_sha256", run.stderr)
        self.assertFalse((self.tmp / "work" / "contract").exists())
        self.assertFalse((self.tmp / "work" / "packs-contract.tar.gz").exists())

    def test_a_published_archive_digest_that_disagrees_with_the_lock_is_refused(self) -> None:
        self.assert_refused(self.resolve(self.publish(archive_sum="e" * 64)), "packs-contract.tar.gz.sha256 states")

    def test_a_file_that_does_not_match_the_published_sums_is_refused(self) -> None:
        listed = dict(self.files, **{"packs-contract/file-kinds.yaml": b"files: [published]\n"})
        self.assert_refused(self.resolve(self.publish(listed=listed)),
                            "packs-contract/file-kinds.yaml has SHA-256")

    def test_a_file_the_published_sums_do_not_list_is_refused(self) -> None:
        files = dict(self.files, **{"packs-contract/schemas/planted.schema.json": b"{}\n"})
        self.assert_refused(self.resolve(self.publish(files=files, listed=self.files)),
                            "not listed ['packs-contract/schemas/planted.schema.json']")

    def test_a_listed_file_the_archive_lacks_is_refused(self) -> None:
        listed = dict(self.files, **{"packs-contract/schemas/gone.schema.json": b"{}\n"})
        self.assert_refused(self.resolve(self.publish(listed=listed)),
                            "missing ['packs-contract/schemas/gone.schema.json']")

    def test_a_member_outside_the_contract_directory_is_refused(self) -> None:
        for name in ("packs-contract/../escape.yaml", "/etc/escape.yaml", "elsewhere/escape.yaml"):
            with self.subTest(member=name):
                member = tarfile.TarInfo(name)
                member.size = 1
                self.assert_refused(self.resolve(self.publish(members=[member])), "outside packs-contract/")
                self.assertFalse((self.tmp / "escape.yaml").exists())

    def test_a_link_or_device_member_is_refused(self) -> None:
        for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.CHRTYPE):
            with self.subTest(kind=kind):
                member = tarfile.TarInfo("packs-contract/schemas/link.schema.json")
                member.type, member.linkname = kind, "/etc/passwd"
                self.assert_refused(self.resolve(self.publish(members=[member])), "neither a file nor a directory")

    def test_a_release_record_of_another_commit_or_tag_is_refused(self) -> None:
        for record in ({"tag": TAG, "commit": "f" * 40}, {"tag": "contract-packs-v9.9.9", "commit": self.COMMIT}, {}):
            with self.subTest(record=record):
                files = dict(self.files, **{"packs-contract/RELEASE.json": json.dumps(record).encode()})
                self.assert_refused(self.resolve(self.publish(files=files)), "RELEASE.json names")

    def test_a_contract_tag_at_another_commit_than_the_lock_is_refused(self) -> None:
        run = self.resolve(self.publish(), tagged="f" * 40)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")
        self.assertIn(f"tag {TAG} points at {'f' * 40}", run.stderr)
        self.assertFalse((self.tmp / "urls").exists())  # nothing is downloaded for a tag that names another charter

    def test_a_missing_asset_fails_closed(self) -> None:
        digest = self.publish()
        (self.served / "packs-contract.sha256").unlink()
        self.assert_refused(self.resolve(digest), "could not download")

    def test_a_contract_resolved_for_an_earlier_pin_is_replaced(self) -> None:
        stale = self.tmp / "work" / "contract"
        stale.mkdir(parents=True)
        (stale / "file-kinds.yaml").write_text("files: [stale]\n")
        (stale / "planted.yaml").write_text("x\n")
        run = self.resolve(self.publish())
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual((stale / "file-kinds.yaml").read_bytes(), b"files: []\n")
        self.assertFalse((stale / "planted.yaml").exists())


class MainPin(unittest.TestCase):
    """A main pin: contracts/packs at the commit, by one retried, sparse git fetch (fetch_pinned_commit, #523)."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="charter-contract-main-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        source = self.tmp / "source"
        (source / "contracts" / "packs" / "schemas").mkdir(parents=True)
        (source / "contracts" / "packs" / "file-kinds.yaml").write_text("files: []\n", encoding="utf-8")
        (source / "contracts" / "packs" / "schemas" / "tactic.schema.json").write_text("{}\n", encoding="utf-8")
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
        env = {**os.environ, "CHARTER_FETCH_RETRY_SLEEPS": sleeps}
        return subprocess.run(["bash", str(SCRIPT), str(self.work), commit, self.remote],
                              capture_output=True, text=True, env=env, check=False)

    def assert_resolved(self, run: subprocess.CompletedProcess[str], commit: str, kinds: str) -> Path:
        self.assertEqual(run.returncode, 0, run.stderr)
        path = Path(run.stdout.strip().splitlines()[-1])
        self.assertEqual(path, (self.work / "repo" / "contracts" / "packs").resolve())
        self.assertEqual((path / "file-kinds.yaml").read_text(encoding="utf-8"), kinds)
        self.assertEqual((path / STAMP).read_text(encoding="utf-8"), f"{commit}\n")
        return path

    def test_it_fetches_only_the_contract_at_the_commit(self) -> None:
        run = self.resolve(self.first)
        path = self.assert_resolved(run, self.first, "files: []\n")
        self.assertIn("fetched by git", run.stderr)
        self.assertTrue((path / "schemas" / "tactic.schema.json").is_file())
        self.assertFalse((self.work / "repo" / "service").exists())  # sparse: the contract only

    def test_each_run_fetches_afresh_at_the_pin_it_is_given(self) -> None:
        path = self.assert_resolved(self.resolve(self.first), self.first, "files: []\n")
        (path / "planted.yaml").write_text("x\n", encoding="utf-8")
        self.assert_resolved(self.resolve(self.second), self.second, "files: [second]\n")
        self.assertFalse((path / "planted.yaml").exists())

    def test_an_unreachable_remote_fails_closed_after_the_bounded_retries(self) -> None:
        self.bare.rename(self.tmp / "gone.git")
        run = self.resolve(self.first, sleeps="0 0")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")
        self.assertEqual(run.stderr.count("retrying in 0s"), 2)
        self.assertIn("after 3 attempts; failing closed", run.stderr)

    def test_retry_sleeps_must_be_whole_seconds(self) -> None:
        run = self.resolve(self.first, sleeps="2 soon")
        self.assertEqual(run.returncode, 2)
        self.assertIn("CHARTER_FETCH_RETRY_SLEEPS must be whole seconds", run.stderr)

    def test_a_commit_the_remote_does_not_have_fails_closed(self) -> None:
        run = self.resolve("0" * 40, sleeps="")
        self.assertEqual(run.returncode, 1)
        self.assertEqual(run.stdout, "")

    def test_a_malformed_commit_is_refused(self) -> None:
        run = self.resolve("main", sleeps="")
        self.assertEqual(run.returncode, 2)
        self.assertIn("not a commit", run.stderr)


if __name__ == "__main__":
    unittest.main()
