#!/usr/bin/env python3
"""Push a published release's pack archives to an OCI registry as versioned packages (#455).

The GitHub Release stays the source of truth. This pushes the **same bytes** beside it, so a pack can be found and
pulled as a package::

    python3 scripts/release/publish_packages.py vX.Y.Z --assets dist --namespace ghcr.io/open-kitty/open-packs \\
        --source https://github.com/open-kitty/open-packs --revision <tagged commit>

For every ``<pack>-vX.Y.Z.tar.gz`` in ``--assets`` (with its ``.sha256`` and ``.source.yaml``) it pushes
``<namespace>/<pack>:<X.Y.Z>``, and ``registration-index-vX.Y.Z.json`` as ``<namespace>/registration-index:<X.Y.Z>``:

* the archive is a layer of type ``application/vnd.openkitty.pack.archive.v1.tar+gzip``, so its layer digest *is* the
  sha256 the release's ``.sha256`` asset states (also recorded as the ``org.openkitty.pack.archive.sha256``
  annotation); the ``.source.yaml`` is a second layer, ``application/vnd.openkitty.pack.source.v1+yaml``;
* the artifact type is ``application/vnd.openkitty.pack.v1`` (``…registration-index.v1+json`` for the index), with
  the ``org.opencontainers.image.{source,version,revision,title}`` annotations.

It is idempotent and never overwrites: a version already in the registry is skipped when its first layer's digest is
the local file's, and refused when it is not (a published version is immutable, as a release tag is). Every archive is
checked against its ``.sha256`` before anything is pushed, and every push is read back and its digest compared.

It runs ``oras`` (``--oras``, default ``oras``), logged in beforehand. Exit 0 when every artifact is in the registry
with the expected digest, 1 when one is refused or a check fails, 2 when the assets cannot be judged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

TAG = re.compile(r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
#: An OCI repository path component: lower case, digits and single separators.
NAME = re.compile(r"[a-z0-9]+(?:[._-][a-z0-9]+)*")
PACK_TYPE = "application/vnd.openkitty.pack.v1"
ARCHIVE_TYPE = "application/vnd.openkitty.pack.archive.v1.tar+gzip"
SOURCE_TYPE = "application/vnd.openkitty.pack.source.v1+yaml"
INDEX_NAME = "registration-index"
INDEX_TYPE = "application/vnd.openkitty.registration-index.v1+json"
INDEX_LAYER_TYPE = "application/vnd.openkitty.registration-index.v1+json"


class Refused(Exception):
    """A check failed or the registry holds other bytes under the version: exit 1."""


class CannotJudge(Exception):
    """The assets are incomplete or malformed: exit 2."""


@dataclass(frozen=True)
class Artifact:
    name: str  # the repository's last path component
    artifact_type: str
    files: tuple[tuple[Path, str], ...]  # (file, media type); the first is the one whose digest is checked
    title: str


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def stated_digest(sidecar: Path, archive: Path) -> str:
    """The digest a ``.sha256`` asset states for ``archive`` (``<hex>  <name>``)."""
    fields = sidecar.read_text(encoding="utf-8").split()
    if len(fields) != 2 or fields[1].lstrip("*") != archive.name or not re.fullmatch(r"[0-9a-f]{64}", fields[0]):
        raise CannotJudge(f"{sidecar.name} does not state one sha256 for {archive.name}")
    return fields[0]


def artifacts(assets: Path, tag: str) -> list[Artifact]:
    """Every pack archive of ``tag`` in ``assets``, checked against its ``.sha256``, then the registration index."""
    suffix = f"-{tag}.tar.gz"
    archives = sorted(p for p in assets.iterdir() if p.name.endswith(suffix))
    if not archives:
        raise CannotJudge(f"{assets} holds no *{suffix}")
    found: list[Artifact] = []
    for archive in archives:
        pack = archive.name[: -len(suffix)]
        if not NAME.fullmatch(pack) or pack == INDEX_NAME:
            raise CannotJudge(f"{archive.name}: {pack!r} cannot name a package")
        sidecar, source = assets / f"{archive.name}.sha256", assets / f"{pack}-{tag}.source.yaml"
        for needed in (sidecar, source):
            if not needed.is_file():
                raise CannotJudge(f"{archive.name} has no {needed.name}")
        if sha256(archive) != stated_digest(sidecar, archive):
            raise Refused(f"{archive.name} does not match its {sidecar.name}")
        found.append(Artifact(pack, PACK_TYPE, ((archive, ARCHIVE_TYPE), (source, SOURCE_TYPE)), pack))
    index = assets / f"{INDEX_NAME}-{tag}.json"
    if not index.is_file():
        raise CannotJudge(f"{assets} holds no {index.name}")
    found.append(Artifact(INDEX_NAME, INDEX_TYPE, ((index, INDEX_LAYER_TYPE),), INDEX_NAME))
    return found


class Oras:
    def __init__(self, binary: str) -> None:
        self.binary = binary

    def _run(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
        return subprocess.run([self.binary, *args], capture_output=True, text=True, cwd=cwd)  # noqa: S603

    def manifest(self, reference: str) -> dict | None:
        """The manifest at ``reference``, or None when the registry has none; anything else refuses."""
        done = self._run("manifest", "fetch", reference)
        if done.returncode == 0:
            try:
                return json.loads(done.stdout)
            except json.JSONDecodeError as exc:
                raise Refused(f"{reference}: the registry answered a manifest that is not JSON") from exc
        if re.search(r"not found|manifest unknown|name unknown", done.stderr, re.IGNORECASE):
            return None
        raise Refused(f"{reference}: cannot read the manifest: {done.stderr.strip()}")

    def push(self, reference: str, artifact: Artifact, annotations: dict[str, str]) -> None:
        folder = artifact.files[0][0].parent
        args = ["push", reference, "--artifact-type", artifact.artifact_type]
        for key, value in annotations.items():
            args += ["--annotation", f"{key}={value}"]
        args += [f"{path.name}:{media}" for path, media in artifact.files]
        done = self._run(*args, cwd=folder)
        if done.returncode != 0:
            raise Refused(f"{reference}: push failed: {done.stderr.strip()}")


def first_layer_digest(manifest: dict, reference: str) -> str:
    layers = manifest.get("layers") or []
    if not layers or not isinstance(layers[0], dict) or not str(layers[0].get("digest", "")).startswith("sha256:"):
        raise Refused(f"{reference}: the registry's manifest has no sha256 layer")
    return layers[0]["digest"]


def publish(tag: str, assets: Path, namespace: str, source: str, revision: str, oras: Oras,
            out=None) -> None:
    out = out or sys.stdout
    if not TAG.fullmatch(tag):
        raise CannotJudge(f"{tag!r} is not a vX.Y.Z release tag")
    version = tag[1:]
    found = artifacts(assets, tag)
    for artifact in found:
        reference = f"{namespace}/{artifact.name}:{version}"
        expected = f"sha256:{sha256(artifact.files[0][0])}"
        existing = oras.manifest(reference)
        if existing is not None:
            held = first_layer_digest(existing, reference)
            if held != expected:
                raise Refused(f"{reference} already holds {held}, not {expected}; a published version is never "
                              "overwritten")
            print(f"ok: {reference} is already published ({expected})", file=out)
            continue
        annotations = {
            "org.opencontainers.image.source": source,
            "org.opencontainers.image.version": version,
            "org.opencontainers.image.revision": revision,
            "org.opencontainers.image.title": artifact.title,
        }
        if artifact.artifact_type == PACK_TYPE:
            annotations["org.openkitty.pack.archive.sha256"] = expected.removeprefix("sha256:")
        oras.push(reference, artifact, annotations)
        pushed = oras.manifest(reference)
        if pushed is None or first_layer_digest(pushed, reference) != expected:
            raise Refused(f"{reference}: the pushed artifact does not read back as {expected}")
        print(f"ok: pushed {reference} ({expected})", file=out)
    print(f"ok: {len(found)} artifact(s) of {tag} are in {namespace}", file=out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("tag")
    parser.add_argument("--assets", type=Path, required=True, help="the downloaded release assets")
    parser.add_argument("--namespace", required=True, help="e.g. ghcr.io/open-kitty/open-packs")
    parser.add_argument("--source", required=True, help="the repository URL, for org.opencontainers.image.source")
    parser.add_argument("--revision", required=True, help="the tagged commit")
    parser.add_argument("--oras", default="oras")
    args = parser.parse_args(argv)
    if args.namespace != args.namespace.lower():
        print(f"::error::{args.namespace} must be lower case", file=sys.stderr)
        return 2
    try:
        publish(args.tag, args.assets, args.namespace, args.source, args.revision, Oras(args.oras))
    except CannotJudge as exc:
        print(f"::error::cannot judge: {exc}", file=sys.stderr)
        return 2
    except Refused as exc:
        print(f"::error::{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
