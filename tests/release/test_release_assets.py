"""Guards for the release assets core pins by digest (spec-kitty-open-packs#53).

Builds archives from a throwaway git repository through the real entry points.
Stdlib ``unittest`` only. Run it with::

    python3 -m unittest discover -s tests/release
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "release" / "release_assets.py"
_spec = importlib.util.spec_from_file_location("release_assets", _SCRIPT)
release = importlib.util.module_from_spec(_spec)
sys.modules["release_assets"] = release
_spec.loader.exec_module(release)


def _git(repo: Path, *args: str) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": os.devnull}
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)


class ReleaseAssetsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        files = {
            "packs/quality-assurance/pack.yaml": "name: quality-assurance\n",
            "packs/quality-assurance/directives/b.yaml": "id: b\n",
            "packs/quality-assurance/directives/a.yaml": "id: a\n",
            "packs/quality-assurance/assets/gate.sh": "#!/bin/sh\n",
            "packs/general-purpose/pack.yaml": "name: general-purpose\n",
            "packs/README.md": "not a pack\n",
            "packs/quality-assurance.source.yaml": "# quality-assurance digest\ntree_digest:\n  algorithm: a\n  value: 1\n",
            "packs/general-purpose.source.yaml": "# general-purpose digest\ntree_digest:\n  algorithm: a\n  value: 2\n",
        }
        for rel, text in files.items():
            (self.repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / rel).write_text(text)
        (self.repo / "packs/quality-assurance/assets/gate.sh").chmod(0o755)
        _git(self.repo, "init", "-q")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-qm", "seed")
        _git(self.repo, "tag", "v1.2.3")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_every_pack_directory_is_released(self) -> None:
        self.assertEqual(release.list_packs(self.repo, "v1.2.3"), ["general-purpose", "quality-assurance"])
        self._add_gitlink("packs/vendored")  # a pack that is not a directory must fail, not vanish
        with self.assertRaisesRegex(release.ReleaseError, "packs/vendored is a commit"):
            release.list_packs(self.repo, "HEAD")

    def _add_gitlink(self, path: str) -> None:
        head = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        _git(self.repo, "update-index", "--add", "--cacheinfo", f"160000,{head},{path}")
        _git(self.repo, "commit", "-qm", f"gitlink {path}")

    def test_archive_is_reproducible(self) -> None:
        first = release.build_archive(self.repo, "v1.2.3", "quality-assurance")
        os.utime(self.repo / "packs/quality-assurance/pack.yaml", (0, 0))  # working-tree state must not matter
        self.assertEqual(first, release.build_archive(self.repo, "v1.2.3", "quality-assurance"))

    def test_archive_equals_the_tagged_subtree(self) -> None:
        (self.repo / "packs/quality-assurance/untracked.yaml").write_text("stray\n")
        (self.repo / "packs/quality-assurance/pack.yaml").write_text("modified after the tag\n")
        with tarfile.open(fileobj=io.BytesIO(release.build_archive(self.repo, "v1.2.3", "quality-assurance"))) as tar:
            members = tar.getmembers()
            self.assertEqual(
                [m.name for m in members],
                ["quality-assurance/assets/gate.sh", "quality-assurance/directives/a.yaml", "quality-assurance/directives/b.yaml", "quality-assurance/pack.yaml"],
            )
            self.assertTrue(all(m.isfile() and m.uid == 0 and m.uname == "" for m in members))
            self.assertEqual(members[0].mode, 0o755)
            self.assertEqual(tar.extractfile("quality-assurance/pack.yaml").read(), b"name: quality-assurance\n")

    def test_symlink_or_submodule_in_a_pack_fails(self) -> None:
        os.symlink("pack.yaml", self.repo / "packs/quality-assurance/link.yaml")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-qm", "link")
        with self.assertRaisesRegex(release.ReleaseError, "packs/quality-assurance/link.yaml"):
            release.build_archive(self.repo, "HEAD", "quality-assurance")
        self._add_gitlink("packs/general-purpose/vendor")
        with self.assertRaisesRegex(release.ReleaseError, "packs/general-purpose/vendor is a commit"):
            release.build_archive(self.repo, "HEAD", "general-purpose")

    def _shown(self, rev: str, path: str) -> bytes:
        return subprocess.run(["git", "-C", str(self.repo), "show", f"{rev}:{path}"], check=True, capture_output=True).stdout

    def test_every_pack_ships_its_sidecar(self) -> None:
        out = self.repo / "dist"
        written = release.write_assets(self.repo, "v1.2.3", "v1.2.3", out)
        sidecars = sorted(p.name for p in written if p.name.endswith(".source.yaml"))
        self.assertEqual(sidecars, ["general-purpose-v1.2.3.source.yaml", "quality-assurance-v1.2.3.source.yaml"])
        for pack in ("general-purpose", "quality-assurance"):
            self.assertEqual((out / f"{pack}-v1.2.3.source.yaml").read_bytes(), self._shown("v1.2.3", f"packs/{pack}.source.yaml"))

    def test_sidecar_comes_from_the_tag_not_the_working_tree(self) -> None:
        tagged = self._shown("v1.2.3", "packs/quality-assurance.source.yaml")
        (self.repo / "packs/quality-assurance.source.yaml").write_text("edited after the tag\n")
        out = self.repo / "dist"
        release.write_assets(self.repo, "v1.2.3", "v1.2.3", out)
        self.assertEqual((out / "quality-assurance-v1.2.3.source.yaml").read_bytes(), tagged)

    def test_a_pack_without_a_sidecar_fails_the_release_before_any_archive(self) -> None:
        _git(self.repo, "rm", "-q", "packs/quality-assurance.source.yaml")
        _git(self.repo, "commit", "-qm", "drop the quality-assurance sidecar")
        _git(self.repo, "tag", "v1.2.4")
        out = self.repo / "dist"
        with self.assertRaisesRegex(release.ReleaseError, "packs/quality-assurance.source.yaml is missing at v1.2.4"):
            release.write_assets(self.repo, "v1.2.4", "v1.2.4", out)
        self.assertFalse(list(out.glob("*")) if out.exists() else [])
        _git(self.repo, "checkout", "-q", "v1.2.3", "--", "packs/quality-assurance.source.yaml")  # positive control
        _git(self.repo, "commit", "-qm", "restore the quality-assurance sidecar")
        _git(self.repo, "tag", "v1.2.5")
        written = release.write_assets(self.repo, "v1.2.5", "v1.2.5", out)
        self.assertIn(out / "quality-assurance-v1.2.5.source.yaml", written)

    def test_a_sidecar_that_is_not_a_regular_file_fails(self) -> None:
        _git(self.repo, "rm", "-q", "packs/quality-assurance.source.yaml")
        (self.repo / "packs/quality-assurance.source.yaml").symlink_to("general-purpose.source.yaml")
        _git(self.repo, "add", "packs/quality-assurance.source.yaml")
        _git(self.repo, "commit", "-qm", "symlinked sidecar")
        with self.assertRaisesRegex(release.ReleaseError, "packs/quality-assurance.source.yaml is a blob with mode 120000"):
            release.sidecar_bytes(self.repo, "HEAD", "quality-assurance")

    def test_a_directory_without_pack_yaml_is_not_a_pack(self) -> None:
        (self.repo / "packs/scratch").mkdir()
        (self.repo / "packs/scratch/notes.md").write_text("not a pack\n")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-qm", "scratch dir")
        self.assertEqual(release.list_packs(self.repo, "HEAD"), ["general-purpose", "quality-assurance"])

    def test_sha256_file_matches_its_archive(self) -> None:
        out = self.repo / "dist"
        release.write_assets(self.repo, "v1.2.3", "v1.2.3", out)
        digest, name = (out / "quality-assurance-v1.2.3.tar.gz.sha256").read_text().split()
        self.assertEqual(name, "quality-assurance-v1.2.3.tar.gz")
        self.assertEqual(digest, hashlib.sha256((out / name).read_bytes()).hexdigest())

    def test_changelog_section_is_extracted(self) -> None:
        changelog = ("# Changelog\n\n## [Unreleased]\n\n## [1.2.3] - 2026-10-20\n\n- Shipped, see [ADR].\n\n"
                     "[ADR]: docs/adr.md\n\n## [1.2.2]\n\n- Old.\n\n[1.2.3]: https://example.test/v1.2.3\n")
        self.assertEqual(release.changelog_section(changelog, "1.2.3"), "- Shipped, see [ADR].\n\n[ADR]: docs/adr.md\n")
        self.assertEqual(release.changelog_section(changelog, "1.2.2"), "- Old.\n")

    def test_release_notes_stay_under_githubs_body_limit(self) -> None:
        def changelog(body: str) -> str:
            return f"# Changelog\n\n## [Unreleased]\n\n## [1.2.3] - 2026-10-20\n\n{body}\n## [1.2.2]\n\n- Old.\n"

        # An ordinary section, and one exactly at the limit, are the release body unchanged.
        ordinary = changelog("Lead.\n\n### Added\n\n- One.\n")
        self.assertEqual(release.release_notes(ordinary, "1.2.3", "v1.2.3"), release.changelog_section(ordinary, "1.2.3"))
        head = "Lead.\n\n### Added\n\n- "
        at_limit = changelog(head + "x" * (release.NOTES_LIMIT - len(head) - 1) + "\n")
        self.assertEqual(len(release.changelog_section(at_limit, "1.2.3")), release.NOTES_LIMIT)
        self.assertEqual(release.release_notes(at_limit, "1.2.3", "v1.2.3"), release.changelog_section(at_limit, "1.2.3"))
        # Over it (the v0.2.0 publish failed with 192k characters): the lead, a count per heading and a link.
        entry = "- " + "y" * 998 + "\n"
        over = changelog("The first release.\n\n### 💥 Breaking\n\n" + entry * 70 + "\n### 🐛 Fixed\n\n" + entry * 60 + "  more\n")
        notes = release.release_notes(over, "1.2.3", "v1.2.3", "open-kitty/open-packs")
        self.assertLess(len(notes), release.NOTES_LIMIT)
        self.assertTrue(notes.startswith("The first release.\n"))
        self.assertIn("- 💥 Breaking: 70 entries\n- 🐛 Fixed: 60 entries\n", notes)
        self.assertIn("(https://github.com/open-kitty/open-packs/blob/v1.2.3/docs/changelog/CHANGELOG.md)", notes)

    def test_missing_changelog_section_fails(self) -> None:
        with self.assertRaisesRegex(release.ReleaseError, r"no '## \[1.2.3\]'"):
            release.changelog_section("# Changelog\n\n## [Unreleased]\n\n- Pending.\n", "1.2.3")
        with self.assertRaisesRegex(release.ReleaseError, "is empty"):
            release.changelog_section("## [1.2.3] - 2026-10-20\n\n## [1.2.2]\n\n- Old.\n", "1.2.3")

    def test_tag_must_be_semver(self) -> None:
        for tag in ("1.2.3", "v1.2", "v01.2.3", "v1.2.3-rc1"):
            with self.assertRaises(release.ReleaseError, msg=tag):
                release.version_of(tag)


if __name__ == "__main__":
    unittest.main()
