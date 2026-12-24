#!/usr/bin/env python3
"""Write the registration index of a ``vX.Y.Z`` release: what a party needs to register its packs.

A pack is registered under the ``name`` its ``pack.yaml`` declares. Since #492 every pack directory, and so every asset
name, equals it (``packs/internal`` became ``packs/spec-kitty-internal``); the index records the name and the asset. A registration is refused while a pack it depends on is not held,
and dependencies are named by descriptor ``pack_id`` and a version range, not by location. So a party that registers
a release (a deployer, an aggregator, a person) needs, for each pack:

- the name to register it under, the asset and the asset's SHA-256;
- its descriptor ``pack_id`` and version, and its ``pack_level`` label as ``level`` when it declares one (a display
  label that decides nothing, charter ADR-0095; omitted when the pack declares none);
- its dependencies, each resolved to the name of the pack in this release that declares it;
- and an order in which every pack comes after the packs it depends on.

This script writes that as ``registration-index-vX.Y.Z.json`` next to the archives ``release_assets.py build``
wrote, reading each ``pack.yaml`` from the git tree of the tagged commit and each digest from the ``.sha256`` asset.
It describes the release; it names no service and grants no standing to any pack. The build fails on a dependency no
pack of the release declares, on two packs that declare the same ``name`` or the same ``pack_id``, and on a cycle.
A dependency's version ``range`` is recorded as declared and not checked against the version of the pack it resolves
to; a registration refuses a range that is not met.

Unlike ``release_assets.py``, this script needs PyYAML (the release job installs it before the build).

Usage (from the repository root, after ``release_assets.py build``)::

    scripts/release/registration_index.py vX.Y.Z --assets dist [--rev <commit>]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from release_assets import PACKS_DIR, ReleaseError, list_packs, version_of  # noqa: E402

INDEX_SCHEMA_VERSION = 1


def _pack_yaml(repo: Path, rev: str, pack: str) -> dict:
    text = subprocess.run(
        ["git", "-C", str(repo), "show", f"{rev}:{PACKS_DIR}/{pack}/pack.yaml"], check=True, capture_output=True
    ).stdout
    data = yaml.safe_load(text)
    for key in ("pack_id", "name", "pack_version"):
        if not data.get(key):
            raise ReleaseError(f"{PACKS_DIR}/{pack}/pack.yaml declares no {key}")
    return data


def _sha256(assets: Path, asset: str) -> str:
    path = assets / f"{asset}.sha256"
    try:
        digest, named = path.read_text().split()
    except (OSError, ValueError) as err:
        raise ReleaseError(f"{path} is missing or malformed; run release_assets.py build first") from err
    if named != asset:
        raise ReleaseError(f"{path} names {named}, not {asset}")
    return digest


def _in_registration_order(entries: dict[str, dict]) -> list[dict]:
    """Every pack after the packs it depends on; ties by name, so the order is reproducible.

    Each round places at least one pack, so at most ``len(entries)`` rounds are needed; the loop is bounded by that
    count, and what is left unplaced after it is a cycle.
    """
    ordered: list[dict] = []
    placed: set[str] = set()
    for _ in range(len(entries)):
        ready = sorted(
            name for name, entry in entries.items()
            if name not in placed and all(dep["name"] in placed for dep in entry["depends_on"])
        )
        if not ready:
            break
        for name in ready:
            ordered.append(entries[name])
            placed.add(name)
    if len(ordered) < len(entries):
        stuck = sorted(set(entries) - placed)
        raise ReleaseError(f"the dependencies of {', '.join(stuck)} form a cycle")
    return ordered


def _unique(packs: dict[str, dict], key: str) -> dict[str, str]:
    """Maps each declared ``key`` value to its pack directory; two packs declaring the same value fail the build."""
    seen: dict[str, str] = {}
    for pack, data in packs.items():
        value = data[key]
        if value in seen:
            raise ReleaseError(f"{PACKS_DIR}/{seen[value]} and {PACKS_DIR}/{pack} both declare {key} {value}")
        seen[value] = pack
    return seen


def build_index(repo: Path, rev: str, tag: str, assets: Path) -> dict:
    version_of(tag)
    packs = {pack: _pack_yaml(repo, rev, pack) for pack in list_packs(repo, rev)}
    _unique(packs, "name")
    by_descriptor = {pack_id: packs[pack]["name"] for pack_id, pack in _unique(packs, "pack_id").items()}
    entries: dict[str, dict] = {}
    for pack, data in packs.items():
        asset = f"{pack}-{tag}.tar.gz"
        depends_on = []
        for dependency in data.get("depends_on") or []:
            name = by_descriptor.get(dependency["pack_id"])
            if name is None:
                raise ReleaseError(
                    f"{PACKS_DIR}/{pack} depends on {dependency['pack_id']}, which no pack of this release declares"
                )
            depends_on.append({"descriptor_pack_id": dependency["pack_id"], "range": dependency.get("range"), "name": name})
        entry = {
            "name": data["name"],
            "asset": asset,
            "sha256": _sha256(assets, asset),
            "descriptor_pack_id": data["pack_id"],
            "version": str(data["pack_version"]),
        }
        if data.get("pack_level") is not None:  # the label, passed through unchanged; nothing reads it (charter ADR-0095)
            entry["level"] = data["pack_level"]
        entries[data["name"]] = {**entry, "depends_on": depends_on}
    commit = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", f"{rev}^{{commit}}"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return {"schema_version": INDEX_SCHEMA_VERSION, "tag": tag, "commit": commit, "packs": _in_registration_order(entries)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("tag")
    parser.add_argument("--assets", type=Path, default=Path("dist"))
    parser.add_argument("--rev", help="commit the release is built from (default: the tag)")
    args = parser.parse_args(argv)
    try:
        index = build_index(Path.cwd(), args.rev or args.tag, args.tag, args.assets)
    except ReleaseError as err:
        print(f"::error::{err}", file=sys.stderr)
        return 1
    out = args.assets / f"registration-index-{args.tag}.json"
    out.write_text(json.dumps(index, indent=2, sort_keys=False) + "\n")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
