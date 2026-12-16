#!/usr/bin/env python3
"""Build the release assets for a ``vX.Y.Z`` tag (spec-kitty-open-packs#53).

For every pack directory under ``packs/`` this writes ``<pack>-vX.Y.Z.tar.gz``,
``<pack>-vX.Y.Z.tar.gz.sha256`` and ``<pack>-vX.Y.Z.source.yaml`` (the pack's recorded
tree digest, the exact bytes of ``packs/<pack>.source.yaml`` at the tagged commit), and it
writes the release notes taken from the matching ``CHANGELOG.md`` section. Core pins a
release by these archive digests, so the archives must be reproducible. A pack with no
sidecar at the tagged commit fails the build before any archive is written, so a tag cut
before every pack had a sidecar cannot be rebuilt:

- the content is read from the git tree of the tagged commit, never from the
  working tree, so untracked or modified files cannot leak in;
- entries are sorted, owner/group are blank with uid/gid 0, the mode is 0644 or
  0755, every mtime is the tagged commit's committer time, and there are no
  directory entries;
- the gzip header has no filename and mtime 0.

A symlink or submodule inside a pack fails the build: the archive must equal the
``packs/<pack>`` subtree, and neither has a portable byte form.

Stdlib only. Usage (from the repository root)::

    scripts/release/release_assets.py build vX.Y.Z --out dist
    scripts/release/release_assets.py notes vX.Y.Z > notes.md
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

TAG_RE = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PACKS_DIR = "packs"
SIDECAR_SUFFIX = ".source.yaml"


class ReleaseError(Exception):
    pass


def version_of(tag: str) -> str:
    if not TAG_RE.match(tag):
        raise ReleaseError(f"{tag!r} is not a vX.Y.Z release tag")
    return tag[1:]


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True).stdout


def _has_pack_yaml(repo: Path, rev: str, pack: str) -> bool:
    out = _git(repo, "ls-tree", "-z", f"{rev}:{PACKS_DIR}/{pack}", "pack.yaml")
    return out.split(b"\t", 1)[0].split()[1:2] == [b"blob"]


def list_packs(repo: Path, rev: str) -> list[str]:
    """Every directory directly under ``packs/`` at ``rev`` that holds a ``pack.yaml``.

    The same rule as ``scripts/ci/pack_digest.py discover_packs``: a directory without a
    ``pack.yaml`` is not a pack, has no sidecar and ships no archive.
    """
    out = _git(repo, "ls-tree", "-z", f"{rev}:{PACKS_DIR}")
    packs = []
    for entry in out.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        kind = meta.split()[1]
        if kind == b"tree":
            if _has_pack_yaml(repo, rev, name.decode()):
                packs.append(name.decode())
        elif kind != b"blob":
            raise ReleaseError(f"{PACKS_DIR}/{name.decode()} is a {kind.decode()}; a pack must be a directory")
    return sorted(packs)


def _pack_blobs(repo: Path, rev: str, pack: str) -> list[tuple[str, int, str]]:
    """``(path inside the pack, mode, blob sha)`` for every file, sorted by path."""
    prefix = f"{PACKS_DIR}/{pack}/"
    # List the pack's tree object, so the paths come back relative to the pack.
    out = _git(repo, "ls-tree", "-r", "-z", "--full-tree", f"{rev}:{PACKS_DIR}/{pack}")
    blobs = []
    for entry in out.split(b"\0"):
        if not entry:
            continue
        meta, path = entry.decode().split("\t", 1)
        mode, kind, sha = meta.split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ReleaseError(f"{prefix}{path} is a {kind} with mode {mode}; a pack may hold only regular files")
        blobs.append((path, 0o755 if mode == "100755" else 0o644, sha))
    if not blobs:
        raise ReleaseError(f"{prefix} has no files at {rev}")
    return sorted(blobs)


def _read_blobs(repo: Path, shas: list[str]) -> dict[str, bytes]:
    proc = subprocess.run(
        ["git", "-C", str(repo), "cat-file", "--batch"],
        input="".join(f"{sha}\n" for sha in shas).encode(),
        check=True,
        capture_output=True,
    )
    data, pos, blobs = proc.stdout, 0, {}
    for sha in shas:
        header_end = data.index(b"\n", pos)
        header = data[pos:header_end].split()
        if len(header) != 3 or header[0].decode() != sha or header[1] != b"blob":
            raise ReleaseError(f"git cat-file returned {data[pos:header_end]!r} for blob {sha}")
        size = header[2]
        start = header_end + 1
        blobs[sha] = data[start:start + int(size)]
        pos = start + int(size) + 1
    return blobs


def sidecar_bytes(repo: Path, rev: str, pack: str) -> bytes:
    """The committed bytes of ``packs/<pack>.source.yaml`` at ``rev``, read from the git tree."""
    path = f"{PACKS_DIR}/{pack}{SIDECAR_SUFFIX}"
    entry = _git(repo, "ls-tree", "-z", rev, "--", path).rstrip(b"\0")
    missing = (
        f"{path} is missing at {rev}; every released pack needs its recorded digest "
        "(run python3 scripts/ci/pack_digest.py --update)"
    )
    if not entry:
        raise ReleaseError(missing)
    mode, kind, sha = entry.split(b"\t", 1)[0].decode().split()
    if kind != "blob" or mode not in ("100644", "100755"):
        raise ReleaseError(f"{path} is a {kind} with mode {mode} at {rev}; it must be a regular file")
    return _read_blobs(repo, [sha])[sha]


def build_archive(repo: Path, rev: str, pack: str) -> bytes:
    """The deterministic ``.tar.gz`` of ``packs/<pack>`` at ``rev``, rooted at ``<pack>/``."""
    mtime = int(_git(repo, "log", "-1", "--format=%ct", rev).strip())
    files = _pack_blobs(repo, rev, pack)
    contents = _read_blobs(repo, [sha for _, _, sha in files])

    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for path, mode, sha in files:
            info = tarfile.TarInfo(f"{pack}/{path}")
            info.size, info.mode, info.mtime = len(contents[sha]), mode, mtime
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(contents[sha]))

    packed = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=packed, compresslevel=9, mtime=0) as gz:
        gz.write(raw.getvalue())
    return packed.getvalue()


def changelog_section(changelog: str, version: str) -> str:
    """The body of the ``## [version]`` section; a missing or empty section is an error."""
    heading = re.compile(rf"^## \[{re.escape(version)}\][^\n]*$", re.MULTILINE)
    match = heading.search(changelog)
    if not match:
        raise ReleaseError(f"CHANGELOG.md has no '## [{version}]' section")
    # The section ends at the next version heading or at the link-reference footer, which
    # Keep a Changelog keys by version ("[1.2.3]: https://..."), not at any "[x]:" line.
    following = re.compile(r"^## \[|^\[(?:Unreleased|\d+\.\d+\.\d+)\]: ", re.MULTILINE).search(changelog, match.end())
    body = changelog[match.end():following.start() if following else len(changelog)].strip()
    if not body:
        raise ReleaseError(f"CHANGELOG.md section '## [{version}]' is empty")
    return body + "\n"


# GitHub refuses a release body over 125,000 characters (HTTP 422 "body is too long"), which is what
# stopped the v0.2.0 publish: a first release's section held every entry since the repository began.
NOTES_LIMIT = 125_000
DEFAULT_REPOSITORY = "open-kitty/open-packs"


def release_notes(changelog: str, version: str, tag: str, repository: str = DEFAULT_REPOSITORY) -> str:
    """The release body: the ``## [version]`` section, or a summary of it when it is over ``NOTES_LIMIT``.

    The summary keeps the section's lead (the text before its first ``###`` heading), counts the
    entries under each heading, and links the full section in the changelog at the tag."""
    section = changelog_section(changelog, version)
    if len(section) <= NOTES_LIMIT:
        return section
    lead, _, _ = section.partition("\n### ")
    counts: list[str] = []
    for block in section.split("\n### ")[1:]:
        heading, _, entries = block.partition("\n")
        count = sum(1 for line in entries.splitlines() if line.startswith("- "))
        counts.append(f"- {heading.strip()}: {count} {'entry' if count == 1 else 'entries'}")
    url = f"https://github.com/{repository}/blob/{tag}/docs/changelog/CHANGELOG.md"
    notes = "\n".join([
        lead.strip(),
        "",
        f"The changelog section for {version} is {len(section):,} characters, more than a GitHub release can hold, "
        f"so it is summarised here. Read it in full in [docs/changelog/CHANGELOG.md at {tag}]({url}).",
        "",
        *counts,
    ]) + "\n"
    if len(notes) > NOTES_LIMIT:
        raise ReleaseError(f"the summary of CHANGELOG.md section '## [{version}]' is still over {NOTES_LIMIT} characters")
    return notes


def write_assets(repo: Path, rev: str, tag: str, out: Path) -> list[Path]:
    """Write every pack's archive, ``.sha256`` and recorded-digest sidecar into ``out``.

    Every sidecar is read first, so a pack without one fails the build before any archive is
    built. An error later (a symlink in a pack) leaves the earlier files in ``out``; the workflow
    fails the job."""
    version_of(tag)
    packs = list_packs(repo, rev)
    sidecars = {pack: sidecar_bytes(repo, rev, pack) for pack in packs}
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for pack in packs:
        archive = out / f"{pack}-{tag}.tar.gz"
        archive.write_bytes(build_archive(repo, rev, pack))
        digest = out / f"{archive.name}.sha256"
        digest.write_text(f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n")
        sidecar = out / f"{pack}-{tag}{SIDECAR_SUFFIX}"
        sidecar.write_bytes(sidecars[pack])
        written += [archive, digest, sidecar]
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="write every pack's archive, .sha256 and recorded-digest sidecar")
    build.add_argument("tag")
    build.add_argument("--rev", help="commit to archive (default: the tag)")
    build.add_argument("--out", type=Path, default=Path("dist"))
    notes = sub.add_parser("notes", help="print the release notes for the tag: its CHANGELOG.md section, summarised when too long")
    notes.add_argument("tag")
    args = parser.parse_args(argv)

    repo = Path.cwd()
    try:
        if args.command == "build":
            for path in write_assets(repo, args.rev or args.tag, args.tag, args.out):
                print(path)
        else:
            repository = os.environ.get("GITHUB_REPOSITORY", DEFAULT_REPOSITORY)
            sys.stdout.write(release_notes((repo / "CHANGELOG.md").read_text(), version_of(args.tag), args.tag, repository))
    except ReleaseError as err:
        print(f"::error::{err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
