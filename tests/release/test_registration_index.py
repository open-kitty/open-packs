"""Guards for the registration index of a release: names, digests, dependencies and registration order.

Builds a release from a throwaway git repository through the real entry points. Run it with::

    python3 -m unittest discover -s tests/release
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

_DIR = Path(__file__).resolve().parents[2] / "scripts" / "release"
sys.path.insert(0, str(_DIR))
_spec = importlib.util.spec_from_file_location("registration_index", _DIR / "registration_index.py")
index_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(index_module)
import release_assets  # noqa: E402  (on the path through the script's directory)


def _git(repo: Path, *args: str) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": os.devnull}
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


def _pack(pack_id: str, name: str, level: str | None, *depends_on: str) -> str:
    deps = "".join(f"- pack_id: {d}\n  range: ==1.0.0\n" for d in depends_on)
    return (f"pack_id: {pack_id}\nname: {name}\npack_version: 1.0.0\n" + (f"pack_level: {level}\n" if level else "")
            + (f"depends_on:\n{deps}" if deps else ""))


class RegistrationIndexTest(unittest.TestCase):
    TAG = "v1.2.3"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name) / "repo"
        self.dist = Path(self._tmp.name) / "dist"
        self._seed({
            # "internal" declares another name, and depends on "base" through "middle" too.
            "internal": _pack("ID-INTERNAL", "spec-kitty-internal", "org", "ID-MIDDLE", "ID-BASE"),
            "middle": _pack("ID-MIDDLE", "middle", "built-in", "ID-BASE"),
            "base": _pack("ID-BASE", "base", "built-in"),
        })

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _seed(self, packs: dict[str, str]) -> None:
        for directory, text in packs.items():
            (self.repo / "packs" / directory).mkdir(parents=True, exist_ok=True)
            (self.repo / "packs" / directory / "pack.yaml").write_text(text)
            (self.repo / "packs" / f"{directory}.source.yaml").write_text("tree_digest:\n  algorithm: a\n  value: 1\n")
        _git(self.repo, "init", "-q")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-qm", "seed")
        _git(self.repo, "tag", "-f", self.TAG)

    def _index(self) -> dict:
        release_assets.write_assets(self.repo, self.TAG, self.TAG, self.dist)
        return index_module.build_index(self.repo, self.TAG, self.TAG, self.dist)

    def test_every_pack_comes_after_the_packs_it_depends_on(self) -> None:
        names = [p["name"] for p in self._index()["packs"]]
        self.assertEqual(names, ["base", "middle", "spec-kitty-internal"])

    def test_a_pack_is_registered_under_its_declared_name_with_its_assets_digest(self) -> None:
        internal = self._index()["packs"][-1]
        self.assertEqual((internal["name"], internal["asset"]), ("spec-kitty-internal", "internal-v1.2.3.tar.gz"))
        recorded = (self.dist / "internal-v1.2.3.tar.gz.sha256").read_text().split()[0]
        self.assertEqual(internal["sha256"], recorded)
        self.assertEqual([d["name"] for d in internal["depends_on"]], ["middle", "base"])
        self.assertEqual(internal["level"], "org")

    def test_level_echoes_the_label_and_is_omitted_without_one(self) -> None:
        # #459: pack_level is an optional display label (charter ADR-0095); the index passes it through, never requires it.
        self._seed({"base": _pack("ID-BASE", "base", None)})
        by_name = {p["name"]: p for p in self._index()["packs"]}
        self.assertNotIn("level", by_name["base"])
        self.assertEqual(by_name["middle"]["level"], "built-in")

    def test_the_index_names_the_commit_it_was_built_from(self) -> None:
        head = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        self.assertEqual(self._index()["commit"], head.strip())

    def test_a_dependency_no_pack_of_the_release_declares_fails_the_build(self) -> None:
        self._seed({"internal": _pack("ID-INTERNAL", "spec-kitty-internal", "org", "ID-ELSEWHERE")})
        with self.assertRaisesRegex(release_assets.ReleaseError, "depends on ID-ELSEWHERE"):
            self._index()

    def test_a_cycle_fails_the_build(self) -> None:
        self._seed({"base": _pack("ID-BASE", "base", "built-in", "ID-MIDDLE")})
        with self.assertRaisesRegex(release_assets.ReleaseError, "form a cycle"):
            self._index()

    def test_two_packs_declaring_one_name_fail_the_build(self) -> None:
        self._seed({"other": _pack("ID-OTHER", "base", "org")})
        with self.assertRaisesRegex(release_assets.ReleaseError, "packs/base and packs/other both declare name base"):
            self._index()

    def test_two_packs_declaring_one_pack_id_fail_the_build(self) -> None:
        self._seed({"other": _pack("ID-BASE", "other", "org")})
        with self.assertRaisesRegex(release_assets.ReleaseError, "both declare pack_id ID-BASE"):
            self._index()

    def test_packs_that_are_ready_together_are_ordered_by_declared_name(self) -> None:
        # Directory order (aaa, zzz) is the reverse of declared-name order (aa-early, zz-late), so only a sort by
        # declared name gives this order.
        self._seed({"aaa": _pack("ID-AAA", "zz-late", "org", "ID-BASE"), "zzz": _pack("ID-ZZZ", "aa-early", "org", "ID-BASE")})
        names = [p["name"] for p in self._index()["packs"]]
        self.assertEqual(names, ["base", "aa-early", "middle", "zz-late", "spec-kitty-internal"])

    def test_a_missing_digest_fails_the_build(self) -> None:
        release_assets.write_assets(self.repo, self.TAG, self.TAG, self.dist)
        (self.dist / "base-v1.2.3.tar.gz.sha256").unlink()
        with self.assertRaisesRegex(release_assets.ReleaseError, "base-v1.2.3.tar.gz.sha256 is missing or malformed"):
            index_module.build_index(self.repo, self.TAG, self.TAG, self.dist)

    def test_a_digest_naming_another_asset_fails_the_build(self) -> None:
        release_assets.write_assets(self.repo, self.TAG, self.TAG, self.dist)
        (self.dist / "base-v1.2.3.tar.gz.sha256").write_text(f"{'0' * 64}  middle-v1.2.3.tar.gz\n")
        with self.assertRaisesRegex(release_assets.ReleaseError, "names middle-v1.2.3.tar.gz, not base-v1.2.3.tar.gz"):
            index_module.build_index(self.repo, self.TAG, self.TAG, self.dist)

    def test_the_entry_point_writes_the_index_next_to_the_archives(self) -> None:
        release_assets.write_assets(self.repo, self.TAG, self.TAG, self.dist)
        cwd = os.getcwd()
        try:
            os.chdir(self.repo)
            self.assertEqual(index_module.main([self.TAG, "--assets", str(self.dist)]), 0)
        finally:
            os.chdir(cwd)
        written = json.loads((self.dist / "registration-index-v1.2.3.json").read_text())
        self.assertEqual(written["schema_version"], 1)
        self.assertEqual(written["tag"], self.TAG)


if __name__ == "__main__":
    unittest.main()
