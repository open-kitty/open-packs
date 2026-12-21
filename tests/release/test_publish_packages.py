"""Guards for pushing a release's packs to an OCI registry (#455), against a fake ``oras`` with a file-backed registry.

Run it with::

    python3 -m unittest discover -s tests/release
"""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import stat
import sys
import tempfile
import textwrap
import unittest.mock
import unittest
from pathlib import Path

_DIR = Path(__file__).resolve().parents[2] / "scripts" / "release"
_spec = importlib.util.spec_from_file_location("publish_packages", _DIR / "publish_packages.py")
publish_packages = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = publish_packages
_spec.loader.exec_module(publish_packages)

TAG = "v1.2.3"
NAMESPACE = "ghcr.io/example/open-packs"

#: A stand-in for oras: `manifest fetch REF` and `push REF --artifact-type T [--annotation k=v]... FILE:TYPE...`,
#: keeping one manifest per reference in $FAKE_REGISTRY and logging every call to $FAKE_REGISTRY/calls.
FAKE_ORAS = textwrap.dedent('''\
    #!/usr/bin/env python3
    import hashlib, json, os, sys
    from pathlib import Path
    registry = Path(os.environ["FAKE_REGISTRY"])
    with (registry / "calls").open("a") as log:
        log.write(" ".join(sys.argv[1:3]) + "\\n")
    if os.environ.get("FAKE_ORAS_BROKEN"):
        print("unauthorized: authentication required", file=sys.stderr); sys.exit(1)
    store = registry / "manifests"
    store.mkdir(exist_ok=True)
    def key(ref): return store / (hashlib.sha256(ref.encode()).hexdigest() + ".json")
    if sys.argv[1:3] == ["manifest", "fetch"]:
        path = key(sys.argv[3])
        if not path.exists():
            print(f"Error: {sys.argv[3]}: not found", file=sys.stderr); sys.exit(1)
        print(path.read_text()); sys.exit(0)
    if sys.argv[1] == "push":
        ref, args = sys.argv[2], sys.argv[3:]
        manifest = {"artifactType": None, "layers": [], "annotations": {}}
        i = 0
        while i < len(args):
            if args[i] == "--artifact-type": manifest["artifactType"] = args[i + 1]; i += 2
            elif args[i] == "--annotation":
                k, v = args[i + 1].split("=", 1); manifest["annotations"][k] = v; i += 2
            else:
                name, media = args[i].rsplit(":", 1)
                data = Path(name).read_bytes()
                manifest["layers"].append({"mediaType": media, "digest": "sha256:" + hashlib.sha256(data).hexdigest(),
                                           "annotations": {"org.opencontainers.image.title": name}})
                i += 1
        key(ref).write_text(json.dumps(manifest)); sys.exit(0)
    sys.exit(3)
''')


def write_assets(folder: Path, packs: tuple[str, ...] = ("foundation", "qa")) -> None:
    for pack in packs:
        archive = folder / f"{pack}-{TAG}.tar.gz"
        archive.write_bytes(f"archive of {pack}".encode())
        (folder / f"{archive.name}.sha256").write_text(
            f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n", encoding="utf-8")
        (folder / f"{pack}-{TAG}.source.yaml").write_text(f"pack: {pack}\n", encoding="utf-8")
    (folder / f"registration-index-{TAG}.json").write_text('{"packs": []}\n', encoding="utf-8")


class PublishPackages(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.assets, self.registry = root / "assets", root / "registry"
        self.assets.mkdir()
        self.registry.mkdir()
        write_assets(self.assets)
        self.oras = root / "oras"
        self.oras.write_text(FAKE_ORAS, encoding="utf-8")
        self.oras.chmod(self.oras.stat().st_mode | stat.S_IEXEC)
        patcher = unittest.mock.patch.dict(os.environ, {"FAKE_REGISTRY": str(self.registry)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def publish(self, tag: str = TAG) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.object(sys, "stdout", out), unittest.mock.patch.object(sys, "stderr", err):
            code = publish_packages.main([tag, "--assets", str(self.assets), "--namespace", NAMESPACE,
                                          "--source", "https://github.com/example/open-packs",
                                          "--revision", "a" * 40, "--oras", str(self.oras)])
        return code, out.getvalue() + err.getvalue()

    def manifest(self, name: str) -> dict:
        oras = publish_packages.Oras(str(self.oras))
        return oras.manifest(f"{NAMESPACE}/{name}:1.2.3")

    def calls(self, verb: str) -> int:
        path = self.registry / "calls"
        return sum(1 for line in path.read_text().splitlines() if line.startswith(verb)) if path.exists() else 0

    def test_every_pack_and_the_index_are_pushed_with_the_release_bytes(self) -> None:
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertIn("3 artifact(s) of v1.2.3", out)
        foundation = self.manifest("foundation")
        archive = (self.assets / f"foundation-{TAG}.tar.gz").read_bytes()
        self.assertEqual(foundation["artifactType"], publish_packages.PACK_TYPE)
        self.assertEqual([layer["mediaType"] for layer in foundation["layers"]],
                         [publish_packages.ARCHIVE_TYPE, publish_packages.SOURCE_TYPE])
        self.assertEqual(foundation["layers"][0]["digest"], "sha256:" + hashlib.sha256(archive).hexdigest())
        self.assertEqual(foundation["annotations"]["org.openkitty.pack.archive.sha256"],
                         hashlib.sha256(archive).hexdigest())
        self.assertEqual(foundation["annotations"]["org.opencontainers.image.version"], "1.2.3")
        self.assertEqual(foundation["annotations"]["org.opencontainers.image.revision"], "a" * 40)
        index = self.manifest("registration-index")
        self.assertEqual(index["artifactType"], publish_packages.INDEX_TYPE)

    def test_a_second_run_pushes_nothing(self) -> None:
        self.assertEqual(self.publish()[0], 0)
        pushes = self.calls("push")
        code, out = self.publish()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls("push"), pushes)
        self.assertEqual(out.count("is already published"), 3)

    def test_a_published_version_holding_other_bytes_is_refused_not_overwritten(self) -> None:
        self.assertEqual(self.publish()[0], 0)
        archive = self.assets / f"qa-{TAG}.tar.gz"
        archive.write_bytes(b"different bytes")
        (self.assets / f"{archive.name}.sha256").write_text(
            f"{hashlib.sha256(b'different bytes').hexdigest()}  {archive.name}\n", encoding="utf-8")
        pushes = self.calls("push")
        code, out = self.publish()
        self.assertEqual(code, 1, out)
        self.assertIn("never overwritten", out)
        self.assertEqual(self.calls("push"), pushes)

    def test_an_archive_that_does_not_match_its_sha256_pushes_nothing(self) -> None:
        (self.assets / f"qa-{TAG}.tar.gz").write_bytes(b"tampered")
        code, out = self.publish()
        self.assertEqual(code, 1, out)
        self.assertIn("does not match", out)
        self.assertEqual(self.calls("push"), 0)

    def test_missing_assets_judge_nothing(self) -> None:
        (self.assets / f"registration-index-{TAG}.json").unlink()
        self.assertEqual(self.publish()[0], 2)
        (self.assets / f"registration-index-{TAG}.json").write_text("{}", encoding="utf-8")
        (self.assets / f"qa-{TAG}.source.yaml").unlink()
        self.assertEqual(self.publish()[0], 2)
        self.assertEqual(self.calls("push"), 0)

    def test_a_tag_that_is_not_a_release_judges_nothing(self) -> None:
        self.assertEqual(self.publish("v1.2.3-rc1")[0], 2)
        self.assertEqual(self.publish("main")[0], 2)

    def test_a_registry_error_is_not_read_as_absent(self) -> None:
        with unittest.mock.patch.dict(os.environ, {"FAKE_ORAS_BROKEN": "1"}):
            code, out = self.publish()
        self.assertEqual(code, 1, out)
        self.assertIn("cannot read the manifest", out)
        self.assertEqual(self.calls("push"), 0)


if __name__ == "__main__":
    unittest.main()
