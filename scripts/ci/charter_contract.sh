#!/usr/bin/env bash
# Make the charter's pack contract (contracts/packs/ of open-kitty/spec-kitty-charter) available at the pin in
# charter.lock.yaml and print its path (the last line of stdout; every other message goes to stderr).
#
#   scripts/ci/charter_contract.sh <work-dir>
#
# The one way this repository reads the contract (#519): the schema pass, the service check and the tests all take the
# directory this prints, through $CHARTER_CONTRACT_DIR or validate_pack_schemas.pinned_contract_dir().
#
# - Miss (no clone in <work-dir>): a sparse, blobless git fetch of the pinned `commit` from github.com, then the
#   blobs of contracts/packs/ alone as the checkout asks for them; both retried with backoff on any failure (sleeps
#   $CHARTER_CONTRACT_RETRY_SLEEPS, default "2 8 30"), then fail closed.
# - Hit (<work-dir> holds a clone, for example restored by actions/cache): nothing of the cached clone is trusted but its
#   objects, which git addresses by their hash. A fresh repository is built around them, with configuration, refs, index
#   and worktree written here (so no cached hook, filter, replace ref or fsmonitor setting can take part); it must hold
#   the pinned commit and pass `git fsck --strict` with lazy fetching off. Anything that fails is discarded and fetched.
#
# Either way, every file under contracts/packs/ is then checked byte for byte against the pinned commit's tree, nothing
# else is left there, and the directory gets a stamp naming the commit (.charter-contract-pin), which
# validate_pack_schemas.contract_for checks against the pin. Exit 1 when the contract cannot be obtained or checked;
# no path is printed then.
#
# Tests only: `charter_contract.sh <work-dir> <commit> <remote>` takes the commit and the remote instead of the lock's.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
contract_path="contracts/packs"
stamp_name=".charter-contract-pin"

case $# in
  1) commit="$(python3 "$here/charter_lock.py" commit)"  # fails closed on a malformed pin
     remote="https://github.com/open-kitty/spec-kitty-charter.git" ;;
  3) commit="$2"; remote="$3" ;;
  *) echo "usage: $0 <work-dir>" >&2; exit 2 ;;
esac
[[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::not a commit: '$commit'" >&2; exit 2; }
work="$1"
repo="$work/repo"
read -r -a sleeps <<< "${CHARTER_CONTRACT_RETRY_SLEEPS-2 8 30}"
for pause in "${sleeps[@]}"; do
  [[ "$pause" =~ ^[0-9]+$ ]] || { echo "::error::CHARTER_CONTRACT_RETRY_SLEEPS must be whole seconds: '$pause'" >&2; exit 2; }
done
mkdir -p "$work"

# Every git call runs with no hook, no fsmonitor and no replacement object; on the files it checks out, with no lazy
# download of a missing object (git 2.45 and later; an older git may fetch it, and the tree check below still holds).
export GIT_NO_REPLACE_OBJECTS=1
g() { git -C "$1" -c core.hooksPath=/dev/null -c core.fsmonitor=false -c core.commitGraph=false -c core.multiPackIndex=false "${@:2}"; }

# new_repo <dir>: an empty repository with this script's own configuration: the remote, a blobless partial clone of it,
# and a sparse checkout of the contract.
# Every step fails explicitly: from_cache calls it where `set -e` does not apply.
new_repo() {
  rm -rf "$1" &&
    git init --quiet "$1" >&2 &&
    g "$1" remote add origin "$remote" &&
    g "$1" config core.repositoryformatversion 1 &&
    g "$1" config extensions.partialClone origin &&
    g "$1" config remote.origin.promisor true &&
    g "$1" config remote.origin.partialclonefilter blob:none &&
    g "$1" sparse-checkout set --no-cone "/$contract_path/" >&2
}

# checkout <dir>: the pinned commit's files from the objects at hand, into a fresh index and worktree.
checkout() {
  GIT_NO_LAZY_FETCH=1 g "$1" -c advice.detachedHead=false checkout --quiet --force --detach "$commit" >&2
}

# A cached clone: keep its objects (and its shallow list, which only names commits), never anything else. It is called
# as `from_cache || fetch`, where `set -e` does not apply, so every step fails explicitly. A link anywhere in the cached
# path or among its objects is refused, never followed: the steps below copy and delete inside the cache, and through a
# link they would reach outside the work directory.
from_cache() {
  local part link
  for part in "$repo" "$repo/.git" "$repo/.git/objects"; do
    if [[ -L "$part" ]]; then
      echo "::warning::the cached charter contract's ${part#"$work/"} is a symbolic link; fetching it again" >&2
      return 1
    fi
  done
  [[ -d "$repo/.git/objects" ]] || return 1
  link="$(find "$repo/.git/objects" -type l -print -quit)" || return 1
  if [[ -n "$link" ]]; then
    echo "::warning::the cached charter contract's ${link#"$work/"} is a symbolic link; fetching it again" >&2
    return 1
  fi
  local fresh="$work/repo.$$"
  new_repo "$fresh" || return 1
  rm -rf "$fresh/.git/objects" || return 1
  cp -RP "$repo/.git/objects" "$fresh/.git/objects" || return 1
  rm -rf "$fresh/.git/objects/info/alternates" "$fresh/.git/objects/info/http-alternates" || return 1
  if [[ -f "$repo/.git/shallow" && ! -L "$repo/.git/shallow" ]]; then
    cp -P "$repo/.git/shallow" "$fresh/.git/shallow" || return 1
  fi
  local why=""
  if ! GIT_NO_LAZY_FETCH=1 g "$fresh" cat-file -e "$commit^{commit}" 2>/dev/null; then
    why="does not hold $commit"
  elif ! GIT_NO_LAZY_FETCH=1 g "$fresh" fsck --strict --no-dangling >/dev/null 2>&1; then
    why="fails git fsck"
  elif ! checkout "$fresh" 2>/dev/null; then
    why="cannot be checked out at $commit"
  fi
  if [[ -n "$why" ]]; then
    rm -rf "$fresh"
    echo "::warning::the cached charter contract $why; fetching it again" >&2
    return 1
  fi
  if ! { rm -rf "$repo" && mv "$fresh" "$repo"; }; then
    rm -rf "$fresh"
    echo "::warning::the cached charter contract cannot be replaced in $work; fetching it again" >&2
    return 1
  fi
  echo "charter contract at $commit: cached objects verified" >&2
}

fetch() {
  local fresh="$work/repo.$$" attempt=0
  new_repo "$fresh"
  while true; do
    attempt=$((attempt + 1))
    if g "$fresh" fetch --quiet --no-tags --depth 1 --filter=blob:none origin "$commit" >&2 &&
      g "$fresh" -c advice.detachedHead=false checkout --quiet --force --detach "$commit" >&2; then
      break
    fi
    if (( attempt > ${#sleeps[@]} )); then
      rm -rf "$fresh"
      echo "::error::cannot fetch $contract_path of $remote at $commit after $attempt attempts; failing closed" >&2
      exit 1
    fi
    echo "fetching $contract_path at $commit failed (attempt $attempt); retrying in ${sleeps[attempt - 1]}s" >&2
    sleep "${sleeps[attempt - 1]}"
  done
  if ! { rm -rf "$repo" && mv "$fresh" "$repo"; }; then
    rm -rf "$fresh"
    echo "::error::cannot move the fetched charter contract into $repo; failing closed" >&2
    exit 1
  fi
  echo "charter contract at $commit: fetched" >&2
}

# check: the worktree's contracts/packs holds exactly the pinned tree's files, byte for byte, and nothing else. Names are
# read NUL-separated, so a name with a tab, a quote or a non-ASCII character is compared as it is.
check() {
  [[ "$(g "$repo" rev-parse HEAD)" == "$commit" ]] || { echo "::error::the contract checkout is not at $commit" >&2; return 1; }
  local entry meta path mode type id listed=0 held=0
  while IFS= read -r -d '' entry; do
    meta="${entry%%$'\t'*}"; path="${entry#*$'\t'}"
    read -r mode type id <<< "$meta"
    if [[ "$type" != blob || ( "$mode" != 100644 && "$mode" != 100755 ) ]]; then
      echo "::error::$path at $commit is a $type of mode $mode, not a regular file" >&2; return 1
    fi
    [[ -f "$repo/$path" && ! -L "$repo/$path" ]] || { echo "::error::$path is missing from the checkout" >&2; return 1; }
    [[ "$(g "$repo" hash-object --no-filters -- "$path")" == "$id" ]] || { echo "::error::$path is not the pinned file" >&2; return 1; }
    listed=$((listed + 1))
  done < <(GIT_NO_LAZY_FETCH=1 g "$repo" ls-tree -r -z --full-tree "$commit" -- "$contract_path")
  (( listed > 0 )) || { echo "::error::$contract_path is empty at $commit" >&2; return 1; }
  # Every pinned file is there; so nothing else is, the count of entries must match.
  while IFS= read -r -d '' path; do held=$((held + 1)); done < <(cd "$repo" && find "$contract_path" ! -type d -print0)
  (( held == listed )) || { echo "::error::$contract_path holds $held entries, the pinned tree $listed" >&2; return 1; }
}

from_cache || fetch
check || { rm -rf "$repo"; exit 1; }

dir="$repo/$contract_path"
[[ -f "$dir/file-kinds.yaml" ]] || { echo "::error::$contract_path/file-kinds.yaml is missing at $commit" >&2; exit 1; }
printf '%s\n' "$commit" > "$dir/$stamp_name"
printf '%s\n' "$(cd "$dir" && pwd)"
