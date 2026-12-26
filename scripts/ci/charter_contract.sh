#!/usr/bin/env bash
# Make the charter's pack contract available at the pin in charter.lock.yaml and print its path (the last line of
# stdout; every other message goes to stderr).
#
#   scripts/ci/charter_contract.sh <work-dir>
#
# The one way this repository reads the contract (#519): the schema pass, the service check and the tests all take the
# directory this prints, through $CHARTER_CONTRACT_DIR or validate_pack_schemas.pinned_contract_dir().
#
# - Release pin (`contract_tag` set): the versioned artifact the charter publishes (#524). The `contract_tag` release of
#   open-kitty/spec-kitty-charter must point at the lock's `commit`. Its packs-contract.tar.gz is refused unless its
#   SHA-256 is `contract_sha256`, and unless the release's published sums agree: packs-contract.tar.gz.sha256 must state
#   the same digest, and every file of the archive must be listed in packs-contract.sha256 with its digest, and nothing
#   listed may be missing. The archive may hold only directories and regular files under packs-contract/. Its
#   RELEASE.json must name the lock's `contract_tag` and `commit`.
# - Main pin (`contract_tag` empty): contracts/packs at `commit`, by one blobless, sparse git fetch of that commit
#   (fetch_pinned_commit, retried with backoff, then fail closed).
#
# The directory printed gets a stamp naming the commit (.charter-contract-pin), which validate_pack_schemas.contract_for
# checks against the pin. Exit 1 when the contract cannot be obtained or checked, 2 on a malformed pin or usage; no path
# is printed then.
#
# Tests only: `charter_contract.sh <work-dir> <commit> <remote>` fetches contracts/packs from <remote> by git, as on a
# main pin.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repository="open-kitty/spec-kitty-charter"
# shellcheck source=charter_release_asset.sh
source "$here/charter_release_asset.sh"
stamp_name=".charter-contract-pin"

lock() { python3 "$here/charter_lock.py" "$1"; }  # fails closed on a malformed pin
case $# in
  1) commit="$(lock commit)"; tag="$(lock contract_tag)"; digest="$(lock contract_sha256)"
     remote="https://github.com/$repository.git" ;;
  3) commit="$2"; tag=""; digest=""; remote="$3" ;;
  *) echo "usage: $0 <work-dir>" >&2; exit 2 ;;
esac
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::not a commit: '$commit'" >&2; exit 2; }
work="$1"
mkdir -p "$work"
dir="$work/contract"
rm -rf -- "$dir" "$work/repo" "$work/extract"

finish() {  # <dir>: the checked contract, stamped and printed
  [[ -f "$1/file-kinds.yaml" ]] || { echo "::error::the contract holds no file-kinds.yaml" >&2; exit 1; }
  printf '%s\n' "$commit" > "$1/$stamp_name"
  printf '%s\n' "$(cd "$1" && pwd)"
}

if [[ -z "$tag" ]]; then
  fetch_pinned_commit "$work/repo" "$remote" "$commit" contracts/packs
  [[ -d "$work/repo/contracts/packs" ]] || { echo "::error::contracts/packs is missing at $commit" >&2; exit 1; }
  echo "charter contract at $commit: fetched by git (a main pin)" >&2
  finish "$work/repo/contracts/packs"
  exit 0
fi

require_tag_at_commit "$repository" "$tag" "$commit"
base="https://github.com/$repository/releases/download/$tag"
archive="$work/packs-contract.tar.gz"
download_verified "$base/packs-contract.tar.gz" "$archive" "$digest" contract_sha256
download_text "$base/packs-contract.tar.gz.sha256" "$work/packs-contract.tar.gz.sha256"
download_text "$base/packs-contract.sha256" "$work/packs-contract.sha256"

# The archive's published digest must be the one the lock pins; then every member is checked as it is extracted, and
# the extracted files against the release's per-file sums. Python's tarfile reads the archive: nothing is extracted
# before every member has passed.
python3 -I - "$archive" "$work/packs-contract.tar.gz.sha256" "$work/packs-contract.sha256" "$work/extract" \
  "$digest" "$tag" "$commit" <<'PY' || { rm -rf -- "$work/extract"; exit 1; }
import hashlib, json, sys, tarfile
from pathlib import Path, PurePosixPath

archive, archive_sums, file_sums, out, digest, tag, commit = sys.argv[1:]
ROOT = "packs-contract"

def fail(message):
    print(f"::error::the packs contract {tag}: {message}", file=sys.stderr)
    sys.exit(1)

def read_sums(path):
    sums = {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        value, _, name = line.partition("  ")
        name = name.lstrip("*")
        if len(value) != 64 or any(c not in "0123456789abcdef" for c in value) or not name:
            fail(f"{Path(path).name} line {number} is not '<sha256>  <name>': {line[:120]!r}")
        if name in sums:
            fail(f"{Path(path).name} lists {name!r} twice")
        sums[name] = value
    return sums

published = read_sums(archive_sums)
if published != {"packs-contract.tar.gz": digest}:
    fail(f"packs-contract.tar.gz.sha256 states {published}, not the contract_sha256 {digest} of charter.lock.yaml")
listed = read_sums(file_sums)

members = {}
with tarfile.open(archive, "r:gz") as tar:
    for member in tar.getmembers():
        path = PurePosixPath(member.name)
        if path.is_absolute() or ".." in path.parts or not path.parts or path.parts[0] != ROOT:
            fail(f"the archive holds {member.name!r}, outside {ROOT}/")
        if not (member.isfile() or member.isdir()):
            fail(f"the archive holds {member.name!r}, which is neither a file nor a directory")
        if member.isfile():
            name = str(path)
            if name in members:
                fail(f"the archive holds {name!r} twice")
            members[name] = member
    if set(members) != set(listed):
        extra, missing = sorted(set(members) - set(listed)), sorted(set(listed) - set(members))
        fail(f"the archive and packs-contract.sha256 disagree: not listed {extra}, missing {missing}")
    for name, member in members.items():
        actual = hashlib.sha256(tar.extractfile(member).read()).hexdigest()
        if actual != listed[name]:
            fail(f"{name} has SHA-256 {actual}, not the {listed[name]} packs-contract.sha256 states")
    tar.extractall(out, members=list(members.values()), filter="data")

release = json.loads((Path(out) / ROOT / "RELEASE.json").read_text(encoding="utf-8")) if f"{ROOT}/RELEASE.json" in members else {}
if release.get("tag") != tag or release.get("commit") != commit:
    fail(f"RELEASE.json names {release.get('tag')!r} at {release.get('commit')!r}, not {tag} at {commit}")
PY

mv -- "$work/extract/packs-contract" "$dir"
rm -rf -- "$work/extract"
echo "charter contract $tag at $commit: verified against contract_sha256 and the release's published sums" >&2
finish "$dir"
