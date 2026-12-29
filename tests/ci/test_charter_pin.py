"""charter_pin.py: release ordering, the lock rewrite, the changelog entry and the API commit payload (#253).

No test touches the network: the resolvers are tested only where they refuse input before any call.
"""

from __future__ import annotations

import base64
import json
import os
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts" / "ci"))

import charter_lock  # noqa: E402
import charter_pin  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
COMMIT = "a" * 40
DIGEST = "b" * 64
PACK_DIGEST = "c" * 64
CONTRACT_DIGEST = "d" * 64


class ReleaseOrder(unittest.TestCase):
    def test_semantic_version_precedence_with_pre_releases(self) -> None:
        ordered = [
            "service-v0.1.0-1", "service-v0.1.0-alpha", "service-v0.1.0-alpha.1", "service-v0.1.0-rc.1",
            "service-v0.1.0-rc.2", "service-v0.1.0-rc.10", "service-v0.1.0", "service-v0.1.1-rc.1",
            "service-v0.2.0", "service-v0.10.0", "service-v1.0.0",
        ]
        self.assertEqual(sorted(reversed(ordered), key=charter_pin.precedence), ordered)

    def test_the_newest_counts_pre_releases_and_ignores_other_tags(self) -> None:
        tags = ["contract-packs-v9.9.9", "service-v0.1.0-rc.1", "service-v0.1.0-rc.2", "cli-v3.0.0", "service-v0.0.9"]
        self.assertEqual(charter_pin.newest(tags), "service-v0.1.0-rc.2")
        self.assertIsNone(charter_pin.newest(["cli-v1.0.0"]))

    def test_a_one_version_tag_follows_the_service_tags(self) -> None:
        # From 0.2.0 on, the charter releases everything under one v<version> tag. The track must see it as newer.
        tags = ["service-v0.1.0-rc.13", "v0.2.0-rc.1", "v0.2.0", "contract-packs-v0.1.0-rc.8"]
        self.assertEqual(charter_pin.newest(tags), "v0.2.0")
        self.assertLess(charter_pin.precedence("service-v0.1.0-rc.13"), charter_pin.precedence("v0.2.0-rc.1"))

    def test_hyphenated_pre_release_identifiers_are_tracked(self) -> None:
        self.assertEqual(charter_pin.newest(["service-v1.0.0-rc-1", "service-v0.9.0"]), "service-v1.0.0-rc-1")
        self.assertTrue(charter_lock.RELEASE_TAG.fullmatch("service-v1.0.0-rc-1"))
        self.assertLess(charter_pin.precedence("service-v1.0.0-rc-1"), charter_pin.precedence("service-v1.0.0"))

    def test_a_tag_outside_the_release_line_is_refused(self) -> None:
        with self.assertRaises(charter_pin.PinError):
            charter_pin.precedence("contract-packs-v0.1.0")


class NewestRelease(unittest.TestCase):
    def run_main(self, current: str, tags: list[str]) -> dict[str, str]:
        lock = {"commit": COMMIT, "release_tag": current, "jar_sha256": DIGEST if current else "",
                "pack_doctor_sha256": DIGEST if current else ""}
        out = io.StringIO()
        with mock.patch.object(charter_lock, "read", return_value=lock), \
             mock.patch.object(charter_pin, "release_tags", return_value=tags), redirect_stdout(out):
            self.assertEqual(charter_pin.main(["newest-release"]), 0)
        return dict(line.split("=", 1) for line in out.getvalue().splitlines())

    def test_newer_only_when_later_than_the_lock(self) -> None:
        tags = ["service-v0.1.0-rc.1", "service-v0.1.0-rc.2"]
        self.assertEqual(self.run_main("service-v0.1.0-rc.1", tags)["newer"], "true")
        self.assertEqual(self.run_main("service-v0.1.0-rc.2", tags)["newer"], "false")
        self.assertEqual(self.run_main("service-v0.1.0", tags)["newer"], "false")

    def test_a_main_pin_is_never_replaced_by_the_release_track(self) -> None:
        result = self.run_main("", ["service-v0.1.0-rc.2"])
        self.assertEqual((result["tag"], result["newer"]), ("service-v0.1.0-rc.2", "false"))


class AtOrPast(unittest.TestCase):
    def run_main(self, current: str, tag: str) -> int:
        lock = {"commit": COMMIT, "release_tag": current, "jar_sha256": DIGEST if current else "",
                "pack_doctor_sha256": DIGEST if current else ""}
        with mock.patch.object(charter_lock, "read", return_value=lock):
            return charter_pin.main(["at-or-past", tag])

    def test_the_lock_settles_a_release_it_reached_or_passed(self) -> None:
        self.assertEqual(self.run_main("service-v0.2.0", "service-v0.2.0"), 0)
        self.assertEqual(self.run_main("service-v0.2.0", "service-v0.2.0-rc.1"), 0)
        self.assertEqual(self.run_main("service-v0.2.0-rc.1", "service-v0.2.0"), 1)
        self.assertEqual(self.run_main("", "service-v0.2.0"), 1)


class ReleaseListing(unittest.TestCase):
    def test_every_page_is_read_and_drafts_are_left_out(self) -> None:
        first = [{"tag_name": f"service-v0.0.{n}", "draft": False} for n in range(99)]
        first.append({"tag_name": "service-v9.0.0", "draft": True})
        second = [{"tag_name": "service-v0.1.0-rc.1", "draft": False, "prerelease": True}]
        pages = {1: first, 2: second}
        def fake(url: str, *, api: bool) -> bytes:
            self.assertTrue(api)
            page = int(url.rsplit("page=", 1)[1])
            return json.dumps(pages[page]).encode()
        with mock.patch.object(charter_pin, "_request", side_effect=fake):
            tags = charter_pin.release_tags()
        self.assertNotIn("service-v9.0.0", tags)
        self.assertEqual(charter_pin.newest(tags), "service-v0.1.0-rc.1")

    def test_an_annotated_tag_peels_to_its_commit(self) -> None:
        refs = {"refs/tags/service-v1.0.0": "1" * 40, "refs/tags/service-v1.0.0^{}": "2" * 40}
        with mock.patch.object(charter_pin, "ls_remote", return_value=refs):
            self.assertEqual(charter_pin.tag_commit("service-v1.0.0"), "2" * 40)
        with mock.patch.object(charter_pin, "ls_remote", return_value={"refs/tags/service-v1.0.0": "1" * 40}):
            self.assertEqual(charter_pin.tag_commit("service-v1.0.0"), "1" * 40)

    def test_the_digest_asset_must_name_the_jar(self) -> None:
        good = f"{DIGEST}  spec-kitty-charter-service-1.0.0.jar\n".encode()
        with mock.patch.object(charter_pin, "_request", return_value=good):
            self.assertEqual(charter_pin.jar_digest("service-v1.0.0"), DIGEST)
        for text in (f"{DIGEST}  other.jar\n", "not-a-digest  spec-kitty-charter-service-1.0.0.jar\n", ""):
            with self.subTest(text=text), mock.patch.object(charter_pin, "_request", return_value=text.encode()), \
                 self.assertRaises(charter_pin.PinError):
                charter_pin.jar_digest("service-v1.0.0")

    def test_the_jars_of_a_one_version_release_carry_the_version_without_the_v(self) -> None:
        with mock.patch.object(charter_pin, "_request", return_value=f"{DIGEST}  pack-doctor-1.0.0.jar\n".encode()) as get:
            self.assertEqual(charter_pin.jar_digest("v1.0.0", charter_pin.PACK_DOCTOR_JAR), DIGEST)
        self.assertTrue(get.call_args.args[0].endswith("/download/v1.0.0/pack-doctor-1.0.0.jar.sha256"))

    def test_the_pack_doctor_digest_comes_from_its_own_asset_and_must_name_its_jar(self) -> None:
        # #345: the gate's pack-doctor jar is pinned by the digest the release's pack-doctor-<version>.jar.sha256 states.
        urls = []
        def fake(url: str, *, api: bool) -> bytes:
            urls.append(url)
            return f"{PACK_DIGEST}  pack-doctor-1.0.0.jar\n".encode()
        with mock.patch.object(charter_pin, "_request", side_effect=fake):
            self.assertEqual(charter_pin.jar_digest("service-v1.0.0", charter_pin.PACK_DOCTOR_JAR), PACK_DIGEST)
        self.assertEqual(urls, ["https://github.com/open-kitty/spec-kitty-charter/releases/download/service-v1.0.0/"
                                "pack-doctor-1.0.0.jar.sha256"])
        with mock.patch.object(charter_pin, "_request",
                               return_value=f"{PACK_DIGEST}  spec-kitty-charter-service-1.0.0.jar\n".encode()), \
             self.assertRaises(charter_pin.PinError):
            charter_pin.jar_digest("service-v1.0.0", charter_pin.PACK_DOCTOR_JAR)

    def test_resolve_release_emits_both_digests_and_a_release_without_pack_doctor_cannot_resolve(self) -> None:
        def fake(url: str, *, api: bool) -> bytes:
            if url.endswith("/pack-doctor-1.0.0.jar.sha256"):
                return f"{PACK_DIGEST}  pack-doctor-1.0.0.jar\n".encode()
            if url.endswith("/contract-packs-v1.0.0/packs-contract.tar.gz.sha256"):
                return f"{CONTRACT_DIGEST}  packs-contract.tar.gz\n".encode()
            return f"{DIGEST}  spec-kitty-charter-service-1.0.0.jar\n".encode()
        contracts = {"refs/tags/contract-packs-v1.0.0": COMMIT}
        out = io.StringIO()
        with mock.patch.object(charter_pin, "_request", side_effect=fake), \
             mock.patch.object(charter_pin, "ls_remote", return_value=contracts), \
             mock.patch.object(charter_pin, "tag_commit", return_value=COMMIT), redirect_stdout(out):
            self.assertEqual(charter_pin.main(["resolve-release", "service-v1.0.0"]), 0)
        values = dict(line.split("=", 1) for line in out.getvalue().splitlines())
        self.assertEqual(values, {"commit": COMMIT, "release_tag": "service-v1.0.0", "jar_sha256": DIGEST,
                                  "pack_doctor_sha256": PACK_DIGEST, "contract_tag": "contract-packs-v1.0.0",
                                  "contract_sha256": CONTRACT_DIGEST})
        def missing(url: str, *, api: bool) -> bytes:
            if "pack-doctor" in url:
                raise charter_pin.PinError("404")
            return fake(url, api=api)
        with mock.patch.object(charter_pin, "_request", side_effect=missing), \
             mock.patch.object(charter_pin, "ls_remote", return_value=contracts), \
             mock.patch.object(charter_pin, "tag_commit", return_value=COMMIT), redirect_stdout(io.StringIO()), \
             redirect_stderr(io.StringIO()):
            self.assertEqual(charter_pin.main(["resolve-release", "service-v1.0.0"]), 2)


class ContractRelease(unittest.TestCase):
    """#524: a service release's packs contract is the contract-packs-v* release at the same commit."""

    def fake(self, url: str, *, api: bool) -> bytes:
        self.urls.append(url)
        return f"{CONTRACT_DIGEST}  packs-contract.tar.gz\n".encode()

    def setUp(self) -> None:
        self.urls: list[str] = []

    def test_the_release_at_the_commit_is_chosen_with_the_digest_its_asset_states(self) -> None:
        refs = {"refs/tags/contract-packs-v0.9.0": "9" * 40,  # another commit
                "refs/tags/contract-packs-v1.0.0-rc.1": COMMIT,
                "refs/tags/contract-packs-v1.0.0": "e" * 40, "refs/tags/contract-packs-v1.0.0^{}": COMMIT,  # annotated
                "refs/tags/contract-packs-vbad": COMMIT}
        with mock.patch.object(charter_pin, "ls_remote", return_value=refs) as listing, \
             mock.patch.object(charter_pin, "_request", side_effect=self.fake):
            self.assertEqual(charter_pin.contract_release(COMMIT, "service-v1.0.0"), ("contract-packs-v1.0.0", CONTRACT_DIGEST))
        listing.assert_called_once_with("refs/tags/contract-packs-v*")
        self.assertEqual(self.urls, ["https://github.com/open-kitty/spec-kitty-charter/releases/download/"
                                     "contract-packs-v1.0.0/packs-contract.tar.gz.sha256"])

    def test_a_one_version_release_holds_its_own_contract(self) -> None:
        with mock.patch.object(charter_pin, "ls_remote") as listing, \
             mock.patch.object(charter_pin, "_request", side_effect=self.fake):
            self.assertEqual(charter_pin.contract_release(COMMIT, "v1.0.0"), ("v1.0.0", CONTRACT_DIGEST))
        listing.assert_not_called()
        self.assertEqual(self.urls, ["https://github.com/open-kitty/spec-kitty-charter/releases/download/"
                                     "v1.0.0/packs-contract.tar.gz.sha256"])

    def test_a_commit_with_no_contract_release_cannot_be_pinned(self) -> None:
        with mock.patch.object(charter_pin, "ls_remote", return_value={"refs/tags/contract-packs-v1.0.0": "9" * 40}), \
             mock.patch.object(charter_pin, "_request", side_effect=self.fake), \
             self.assertRaisesRegex(charter_pin.PinError, "no contract-packs-v\\* release at"):
            charter_pin.contract_release(COMMIT, "service-v1.0.0")
        self.assertEqual(self.urls, [])

    def test_an_asset_that_is_not_the_archives_digest_is_refused(self) -> None:
        refs = {"refs/tags/contract-packs-v1.0.0": COMMIT}
        for text in ("not a digest\n", f"{CONTRACT_DIGEST}  packs-contract.sha256\n", ""):
            with self.subTest(text=text), mock.patch.object(charter_pin, "ls_remote", return_value=refs), \
                 mock.patch.object(charter_pin, "_request", return_value=text.encode()), \
                 self.assertRaises(charter_pin.PinError):
                charter_pin.contract_release(COMMIT, "service-v1.0.0")


class LsRemoteRetry(unittest.TestCase):
    """#523: a failed listing is retried with backoff, then fails closed."""

    def run_listing(self, failures: int, sleeps: str = "0 0 0") -> tuple[object, int]:
        answers = [subprocess.CompletedProcess([], 128, "", "fatal: unable to access")] * failures + \
                  [subprocess.CompletedProcess([], 0, f"{COMMIT}\trefs/tags/x\n", "")]
        with mock.patch.dict(os.environ, {"CHARTER_LS_REMOTE_RETRY_SLEEPS": sleeps}), \
             mock.patch.object(charter_pin.subprocess, "run", side_effect=answers) as run, \
             mock.patch.object(charter_pin.time, "sleep") as sleep, redirect_stderr(io.StringIO()):
            try:
                result: object = charter_pin.ls_remote("refs/tags/x")
            except charter_pin.PinError as error:
                result = error
        self.assertEqual(sleep.call_count, min(failures, len(sleeps.split())))
        return result, run.call_count

    def test_a_listing_that_fails_three_times_is_retried_and_answers(self) -> None:
        self.assertEqual(self.run_listing(3), ({"refs/tags/x": COMMIT}, 4))

    def test_a_listing_that_keeps_failing_fails_closed(self) -> None:
        result, calls = self.run_listing(4)
        self.assertIsInstance(result, charter_pin.PinError)
        self.assertIn("after 4 attempts", str(result))
        self.assertEqual(calls, 4)

    def test_retry_sleeps_must_be_whole_seconds(self) -> None:
        with mock.patch.dict(os.environ, {"CHARTER_LS_REMOTE_RETRY_SLEEPS": "2 soon"}), \
             self.assertRaisesRegex(charter_pin.PinError, "whole seconds"):
            charter_pin.ls_remote("refs/tags/x")


class ResolveRef(unittest.TestCase):
    def test_a_full_commit_is_taken_as_is_without_a_call(self) -> None:
        with mock.patch.object(charter_pin, "ls_remote", side_effect=AssertionError("no call")):
            self.assertEqual(charter_pin.resolve_ref(COMMIT), COMMIT)

    def test_shell_and_revision_syntax_is_refused_before_any_call(self) -> None:
        with mock.patch.object(charter_pin, "ls_remote", side_effect=AssertionError("no call")):
            for ref in ("x;rm -rf /", "main..dev", "-upload-pack=x", "a b", "$(id)", "HEAD~1", "main^{}", ""):
                with self.subTest(ref=ref), self.assertRaises(charter_pin.PinError):
                    charter_pin.resolve_ref(ref)

    def test_a_branch_wins_over_a_tag_and_a_pull_ref_is_looked_up_as_such(self) -> None:
        refs = {"refs/heads/main": "1" * 40, "refs/tags/main": "2" * 40, "refs/pull/7/head": "3" * 40}
        with mock.patch.object(charter_pin, "ls_remote", side_effect=lambda *names: {n: refs[n] for n in names if n in refs}):
            self.assertEqual(charter_pin.resolve_ref("main"), "1" * 40)
            self.assertEqual(charter_pin.resolve_ref("pull/7/head"), "3" * 40)
            with self.assertRaises(charter_pin.PinError):
                charter_pin.resolve_ref("missing")


class WriteLock(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.lock = self.tmp / "charter.lock.yaml"
        shutil.copyfile(ROOT / "charter.lock.yaml", self.lock)
        patcher = mock.patch.object(charter_lock, "LOCK_FILE", self.lock)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_release_pin_and_a_main_pin_read_back_and_keep_the_comments(self) -> None:
        comments = [line for line in self.lock.read_text(encoding="utf-8").splitlines() if line.startswith("#")]
        charter_pin.write_lock(COMMIT, "service-v9.0.0-rc.1", DIGEST, PACK_DIGEST, "contract-packs-v9.0.0-rc.1",
                               CONTRACT_DIGEST)
        self.assertEqual(charter_lock.read(self.lock),
                         {"commit": COMMIT, "release_tag": "service-v9.0.0-rc.1", "jar_sha256": DIGEST,
                          "pack_doctor_sha256": PACK_DIGEST, "contract_tag": "contract-packs-v9.0.0-rc.1",
                          "contract_sha256": CONTRACT_DIGEST})
        charter_pin.write_lock(COMMIT, "", "", "")
        self.assertEqual(charter_lock.read(self.lock),
                         {"commit": COMMIT, "release_tag": "", "jar_sha256": "", "pack_doctor_sha256": "",
                          "contract_tag": "", "contract_sha256": ""})
        kept = [line for line in self.lock.read_text(encoding="utf-8").splitlines() if line.startswith("#")]
        self.assertEqual(kept, comments)

    def test_a_malformed_pin_is_refused_and_the_file_is_left_alone(self) -> None:
        before = self.lock.read_text(encoding="utf-8")
        for commit, tag, digest, pack_doctor in (
                ("main", "", "", ""), (COMMIT, "v1.0.0", DIGEST, PACK_DIGEST), (COMMIT, "service-v1.0.0", "", ""),
                (COMMIT, "service-v1.0.0", "x" * 64, PACK_DIGEST), (COMMIT, "service-v1.0.0", DIGEST, ""),
                (COMMIT, "service-v1.0.0", DIGEST, "x" * 64), (COMMIT, "", "", PACK_DIGEST)):
            with self.subTest(commit=commit, tag=tag, digest=digest, pack_doctor=pack_doctor), \
                 self.assertRaises(charter_pin.PinError):
                charter_pin.write_lock(commit, tag, digest, pack_doctor)
        self.assertEqual(self.lock.read_text(encoding="utf-8"), before)


class Changelog(unittest.TestCase):
    def write(self, text: str) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        path = tmp / "CHANGELOG.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_entry_is_first_under_unreleased_changed_and_the_page_is_dated(self) -> None:
        path = self.write("---\nupdated: '2026-01-01'\n---\n# Changelog\n\n## [Unreleased]\n\n### ✨ Added\n\n- a\n\n"
                          "### 🔄 Changed\n\n- older\n\n## [0.1.0] - 2026-01-01\n\n### 🔄 Changed\n\n- released\n")
        charter_pin.changelog_entry("service-v0.2.0", COMMIT, "service-v0.1.0", "2026-11-18", path)
        text = path.read_text(encoding="utf-8")
        self.assertIn("updated: '2026-11-18'", text)
        unreleased = text.split("## [0.1.0]")[0]
        self.assertIn("### 🔄 Changed\n\n- **The packs are pinned to charter release `service-v0.2.0`**", unreleased)
        self.assertLess(unreleased.index("service-v0.2.0"), unreleased.index("- older"))
        self.assertIn(COMMIT, unreleased)
        self.assertEqual(text.split("## [0.1.0]")[1].count("service-v0.2.0"), 0)

    def test_a_missing_changed_heading_is_made_inside_unreleased(self) -> None:
        path = self.write("---\nupdated: '2026-01-01'\n---\n## [Unreleased]\n\n### ✨ Added\n\n- a\n\n## [0.1.0]\n")
        charter_pin.changelog_entry("service-v0.2.0", COMMIT, "", "2026-11-18", path)
        unreleased = path.read_text(encoding="utf-8").split("## [0.1.0]")[0]
        self.assertIn("### 🔄 Changed\n\n- **The packs are pinned", unreleased)

    def test_the_repository_changelog_takes_the_entry(self) -> None:
        path = self.write(charter_pin.CHANGELOG.read_text(encoding="utf-8"))
        charter_pin.changelog_entry("service-v0.2.0", COMMIT, "service-v0.1.0-rc.1", "2026-11-18", path)
        self.assertIn("service-v0.2.0", path.read_text(encoding="utf-8").split("\n## [")[1])


class CommitPayload(unittest.TestCase):
    def test_it_carries_every_changed_deleted_and_new_file(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        git = lambda *args: subprocess.run(["git", "-c", "commit.gpgsign=false", *args], cwd=tmp, check=True,  # noqa: E731
                                           capture_output=True, text=True).stdout.strip()
        git("init", "-q")
        (tmp / "keep.txt").write_text("a\n", encoding="utf-8")
        (tmp / "gone.txt").write_text("b\n", encoding="utf-8")
        git("add", ".")
        git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "base")
        head = git("rev-parse", "HEAD")
        (tmp / "keep.txt").write_text("changed\n", encoding="utf-8")
        (tmp / "gone.txt").unlink()
        (tmp / "new.txt").write_text("derived\n", encoding="utf-8")  # a manifest the re-derivation created
        with mock.patch.object(charter_pin, "ROOT", tmp):
            payload = charter_pin.commit_payload("charter/x", head, "headline", "body")
        self.assertEqual(payload["expectedHeadOid"], head)
        self.assertEqual(payload["fileChanges"]["deletions"], [{"path": "gone.txt"}])
        added = {entry["path"]: base64.b64decode(entry["contents"]) for entry in payload["fileChanges"]["additions"]}
        self.assertEqual(added, {"keep.txt": b"changed\n", "new.txt": b"derived\n"})
        git("reset", "-q", "--hard")
        git("clean", "-qfd")
        with mock.patch.object(charter_pin, "ROOT", tmp), self.assertRaises(charter_pin.PinError):
            charter_pin.commit_payload("charter/x", head, "headline", "body")


#: A stand-in ``java`` for ``java -jar <jar> remediate <pack>...``: records its argv, working directory and locale in
#: $JAVA_LOG, then answers as the charter's Remediate does: one outcome line per pack on standard output (alpha
#: rewritten with a repaired quoted number, the others unchanged), then the JSON report; $JAVA_EXIT=1 refuses alpha
#: (its faults indented below), $JAVA_EXIT=2 is a usage fault with nothing on standard output.
FAKE_JAVA = """#!/usr/bin/env python3
import json, os, sys
open(os.environ["JAVA_LOG"], "w").write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(),
                                                     "lc_all": os.environ.get("LC_ALL")}))
code = int(os.environ.get("JAVA_EXIT", "0"))
if code == 2:
    print("pack-doctor: remediate: no pack given", file=sys.stderr)
    sys.exit(2)
for pack in sys.argv[4:]:
    if pack.endswith("alpha"):
        print(f"{pack}: refused" if code else f"{pack}: rewritten, 1 quoted number repaired")
        if code:
            print("  pack.yaml#/pack_version: pack_version_invalid: 'nope' is not a PEP 440 version")
    else:
        print(f"{pack}: unchanged")
print(json.dumps({"tool": {"name": "pack-doctor"}, "repairs": []}))
print("warning: beta: file_not_held notes.txt: not held", file=sys.stderr)
sys.exit(code)
"""


class Rederive(unittest.TestCase):
    """#347: ``apply`` restamps every pack with the pinned jar's ``remediate``, not the schema pass's derivation."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        for pack in ("packs/alpha", "packs/beta", "tests/fixtures/valid/example"):
            (self.tmp / pack).mkdir(parents=True)
            (self.tmp / pack / "pack.yaml").write_text("pack_version: 1.0.0\n")
        (self.tmp / "packs" / "notes").mkdir()  # no pack.yaml: not a pack
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        (self.bin / "java").write_text(FAKE_JAVA)
        (self.bin / "java").chmod(0o755)
        self.log = self.tmp / "java.json"
        env = {"PATH": f"{self.bin}:{os_environ()['PATH']}", "JAVA_LOG": str(self.log), "LC_ALL": "C"}
        self.ran: list[tuple[str, ...]] = []
        for patcher in (mock.patch.object(charter_pin, "ROOT", self.tmp),
                        mock.patch.object(charter_pin, "_run", side_effect=lambda *c: self.ran.append(c)),
                        mock.patch.dict("os.environ", env), mock.patch.dict("os.environ", {}, clear=False)):
            patcher.start()
            self.addCleanup(patcher.stop)
        os_unset("JAVA_HOME")

    def test_remediate_runs_once_over_every_pack_from_the_root_under_a_utf8_locale(self) -> None:
        with redirect_stderr(io.StringIO()) as err:
            charter_pin.rederive("/jars/pack-doctor.jar")
        seen = json.loads(self.log.read_text())
        self.assertEqual(seen["argv"], ["-jar", "/jars/pack-doctor.jar", "remediate", "packs/alpha", "packs/beta",
                                        "tests/fixtures/valid/example"])
        self.assertEqual(Path(seen["cwd"]).resolve(), self.tmp.resolve())
        self.assertEqual(seen["lc_all"], "C.UTF-8")
        # The charter's own line for a pack with a repaired quoted number is a rewrite, not a missing outcome.
        self.assertIn("packs/alpha: rewritten", err.getvalue())
        self.assertIn("packs/beta: unchanged", err.getvalue())
        self.assertNotIn("::warning::", err.getvalue())
        # The schema pass no longer derives manifests: the digests and the pack pages follow remediate.
        self.assertEqual([c[1:] for c in self.ran], [("scripts/ci/pack_digest.py", "--update"),
                                                     ("scripts/docs/gen_pack_reference.py",)])
        self.assertFalse(any("validate_pack_schemas.py" in part for command in self.ran for part in command))

    def test_every_outcome_line_the_charter_prints_is_read(self) -> None:
        for line, outcome in (("packs/a: unchanged", "unchanged"), ("packs/a: rewritten", "rewritten"),
                              ("packs/a: rewritten, 1 quoted number repaired", "rewritten"),
                              ("packs/a: rewritten, 12 quoted numbers repaired", "rewritten"),
                              ("packs/a: refused", "refused")):
            with self.subTest(line=line):
                self.assertEqual(charter_pin.REMEDIATE_OUTCOME.match(line)["outcome"], outcome)
        for line in ("packs/a: rewritten, some", "  pack.yaml: pack_version_invalid", "warning: a: file_not_held x"):
            with self.subTest(line=line):
                self.assertIsNone(charter_pin.REMEDIATE_OUTCOME.match(line))

    def test_a_red_restamp_fails_the_derive_unless_red_is_allowed(self) -> None:
        # Exit 1 (a pack refused): a bump or a hand-run apply never carries a red tree, so the derive fails...
        with mock.patch.dict("os.environ", {"JAVA_EXIT": "1"}), redirect_stderr(io.StringIO()) as err, \
             self.assertRaises(charter_pin.PinError) as raised:
            charter_pin.rederive("/jars/pack-doctor.jar")
        self.assertIn("exited 1 (refused: packs/alpha)", str(raised.exception))
        self.assertIn("pack_version_invalid", err.getvalue())
        self.assertEqual(self.ran, [])
        # ...while the gate's check jobs (apply --allow-red) go on, and their pack-doctor step judges and reports it.
        with mock.patch.dict("os.environ", {"JAVA_EXIT": "1"}), redirect_stderr(io.StringIO()) as err:
            charter_pin.rederive("/jars/pack-doctor.jar", allow_red=True)
        self.assertIn("::warning::charter_pin.py: pack-doctor remediate exited 1 (refused: packs/alpha)", err.getvalue())
        self.assertEqual(len(self.ran), 2)

    def test_apply_passes_allow_red_through(self) -> None:
        with mock.patch.object(charter_pin, "write_lock"), mock.patch.object(charter_pin, "rederive") as rederive:
            charter_pin.main(["apply", "--commit", COMMIT])
            charter_pin.main(["apply", "--commit", COMMIT, "--allow-red"])
        self.assertEqual([c.kwargs for c in rederive.call_args_list], [{"allow_red": False}, {"allow_red": True}])

    def test_pack_doctors_own_stderr_is_passed_on(self) -> None:
        # Its warnings, and its "delete it" for an old copy of a rewritten pack that could not be removed.
        with redirect_stderr(io.StringIO()) as err:
            charter_pin.rederive("/jars/pack-doctor.jar")
        self.assertIn("warning: beta: file_not_held notes.txt: not held", err.getvalue())

    def test_a_usage_fault_fails_the_derive_and_prints_its_output(self) -> None:
        with mock.patch.dict("os.environ", {"JAVA_EXIT": "2"}), redirect_stderr(io.StringIO()) as err, \
             self.assertRaises(charter_pin.PinError) as raised:
            charter_pin.rederive("/jars/pack-doctor.jar")
        self.assertIn("remediate exited 2", str(raised.exception))
        self.assertIn("no pack given", err.getvalue())
        self.assertEqual(self.ran, [])  # nothing after a restamp that judged nothing

    def test_a_pack_without_an_outcome_line_fails_the_derive(self) -> None:
        (self.bin / "java").write_text(FAKE_JAVA.replace('print(f"{pack}: unchanged")', 'pass'))
        with redirect_stderr(io.StringIO()), self.assertRaises(charter_pin.PinError) as raised:
            charter_pin.rederive("/jars/pack-doctor.jar")
        self.assertIn("no outcome for packs/beta, tests/fixtures/valid/example", str(raised.exception))

    def test_java_home_is_honoured(self) -> None:
        home = self.tmp / "jdk"
        (home / "bin").mkdir(parents=True)
        shutil.copy2(self.bin / "java", home / "bin" / "java")
        (self.bin / "java").write_text("#!/bin/sh\nexit 3\n")  # the PATH java must not run
        with mock.patch.dict("os.environ", {"JAVA_HOME": str(home)}), redirect_stderr(io.StringIO()):
            charter_pin.rederive("/jars/pack-doctor.jar")
        self.assertTrue(self.log.is_file())

    def test_the_jar_work_dir_is_the_gate_steps_and_never_the_repository(self) -> None:
        with mock.patch.dict("os.environ", {"RUNNER_TEMP": "/runner/tmp"}):
            os_unset("CHARTER_WORK_DIR")
            self.assertEqual(charter_pin._work_dir("/scratch"), "/runner/tmp/charter-service")
            with mock.patch.dict("os.environ", {"CHARTER_WORK_DIR": "/w"}):
                self.assertEqual(charter_pin._work_dir("/scratch"), "/w")
        os_unset("RUNNER_TEMP")
        os_unset("CHARTER_WORK_DIR")
        self.assertEqual(charter_pin._work_dir("/scratch"), "/scratch")


def os_unset(name: str) -> None:
    import os
    os.environ.pop(name, None)


def os_environ() -> dict:
    import os
    return dict(os.environ)


class Cli(unittest.TestCase):
    def test_the_retired_pack_check_key_and_flag_are_refused(self) -> None:
        # FR-002: a lock still holding pack_check_sha256 is refused as an unknown key, and so is the old flag.
        with self.assertRaises(charter_lock.LockError) as raised:
            charter_lock.check(charter_lock.parse(f"commit: {COMMIT}\npack_check_sha256: {PACK_DIGEST}\n"))
        self.assertIn("pack_check_sha256", str(raised.exception))
        with redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as exited:
            charter_pin.main(["apply", "--commit", COMMIT, "--pack-check-sha256", PACK_DIGEST])
        self.assertEqual(exited.exception.code, 2)
        self.assertIn("--pack-check-sha256", err.getvalue())

    def test_an_unresolvable_target_exits_2_with_an_annotation(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(charter_pin.main(["resolve-ref", "a;b"]), 2)
        self.assertIn("::error::charter_pin.py resolve-ref", err.getvalue())


if __name__ == "__main__":
    unittest.main()
