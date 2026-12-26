# Sourced by charter_pack_doctor_jar.sh, charter_service_jar.sh and charter_contract.sh: how this repository obtains
# what the pin names. A release artifact (each release jar, #252, and the packs contract, #524) passes two checks before
# a later step uses it: its tag points at the pinned commit, and its SHA-256 is the lock's. A main pin is fetched by git
# with one retried helper (#523). Not run on its own; the sourcing script sets `set -euo pipefail`.

# require_tag_at_commit <repository> <tag> <commit>
# Refuse a release tag that does not point at the lock's `commit` (an annotated tag is read through to its commit), so a
# hand-edited lock cannot judge the packs against two charters. A failed listing is retried with backoff (sleeps
# $CHARTER_LS_REMOTE_RETRY_SLEEPS, default "2 8 30") and then fails closed as a listing failure, not as a moved tag.
require_tag_at_commit() {
  local repository="$1" tag="$2" commit="$3" refs tagged attempt=0 sleeps pause
  read -r -a sleeps <<< "${CHARTER_LS_REMOTE_RETRY_SLEEPS-2 8 30}"
  for pause in "${sleeps[@]}"; do
    [[ "$pause" =~ ^[0-9]+$ ]] || { echo "::error::CHARTER_LS_REMOTE_RETRY_SLEEPS must be whole seconds: '$pause'" >&2; exit 2; }
  done
  until refs="$(git ls-remote "https://github.com/$repository.git" "refs/tags/$tag" "refs/tags/$tag^{}")"; do
    attempt=$((attempt + 1))
    if (( attempt > ${#sleeps[@]} )); then
      echo "::error::cannot list the tags of $repository after $attempt attempts; failing closed" >&2
      exit 1
    fi
    echo "listing the tags of $repository failed (attempt $attempt); retrying in ${sleeps[attempt - 1]}s" >&2
    sleep "${sleeps[attempt - 1]}"
  done
  tagged="$(awk -v peeled="refs/tags/$tag^{}" '$2 == peeled { print $1 }' <<< "$refs")"  # an annotated tag's commit
  [[ -n "$tagged" ]] || tagged="$(awk -v ref="refs/tags/$tag" '$2 == ref { print $1 }' <<< "$refs")"
  if [[ "$tagged" != "$commit" ]]; then
    echo "::error::$repository tag $tag points at ${tagged:-nothing}, not at the commit $commit of charter.lock.yaml; refusing a pin that names two charters" >&2
    exit 1
  fi
}

# download_verified <url> <dest> <sha256> <lock-key>
# Download over https to <dest> and keep it only when its SHA-256 is <sha256> (the lock's <lock-key>). The download goes
# to <dest>.part, so an unverified or partial file never carries the jar's name and never outlives a failure.
download_verified() {
  local url="$1" dest="$2" digest="$3" key="$4" actual
  part="$dest.part"
  trap 'rm -f -- "$part"' EXIT
  echo "downloading $url" >&2
  if ! curl --proto "=https" --proto-redir "=https" --fail --silent --show-error --location --retry 3 --output "$part" "$url"; then
    echo "::error::could not download $url; removed the partial download" >&2
    exit 1
  fi
  actual="$(sha256sum "$part" | cut -d' ' -f1)"
  if [[ "$actual" != "$digest" ]]; then
    echo "::error::$dest had SHA-256 $actual, not the $key $digest of charter.lock.yaml; deleted it, refusing to run it" >&2
    exit 1
  fi
  mv -f -- "$part" "$dest"
  echo "verified SHA-256 $digest" >&2
}

# fetch_pinned_commit <dir> <remote> <commit> [<sparse-path>]
# Make <dir> a checkout of <remote> at <commit>, by a depth-1 fetch of that commit alone (#523): the one way this
# repository fetches the pinned charter by git, on a main pin. A <dir> already checked out at <commit> is kept as it is,
# so the service and pack-doctor scripts share one checkout and its build; one with a changed tracked file is checked out
# again. With <sparse-path>, the fetch is blobless and
# only that path is checked out. A failed fetch is retried with backoff (sleeps $CHARTER_FETCH_RETRY_SLEEPS, default
# "2 8 30") and then fails closed; the checkout must then be at <commit>.
fetch_pinned_commit() {
  local dir="$1" remote="$2" commit="$3" sparse="${4-}" attempt=0 sleeps pause filter=()
  [[ "$commit" =~ ^[0-9a-f]{40}$ ]] || { echo "::error::not a commit: '$commit'" >&2; exit 2; }
  read -r -a sleeps <<< "${CHARTER_FETCH_RETRY_SLEEPS-2 8 30}"
  for pause in "${sleeps[@]}"; do
    [[ "$pause" =~ ^[0-9]+$ ]] || { echo "::error::CHARTER_FETCH_RETRY_SLEEPS must be whole seconds: '$pause'" >&2; exit 2; }
  done
  # A reused checkout runs the pin, never local edits: one with a changed tracked file is checked out again.
  if [[ -d "$dir/.git" && "$(git -C "$dir" rev-parse HEAD 2>/dev/null)" == "$commit" &&
        -z "$(git -C "$dir" status --porcelain --untracked-files=no 2>/dev/null)" ]]; then
    echo "$remote at $commit: already checked out in $dir" >&2
    return 0
  fi
  if [[ ! -d "$dir/.git" ]]; then
    git init --quiet "$dir" >&2
    git -C "$dir" remote add origin "$remote"
    if [[ -n "$sparse" ]]; then
      filter=(--filter=blob:none)
      git -C "$dir" sparse-checkout set --no-cone "/$sparse/" >&2
    fi
  fi
  echo "fetching $remote at $commit" >&2
  until git -C "$dir" fetch --quiet --no-tags --depth 1 "${filter[@]}" origin "$commit" >&2 &&
    git -C "$dir" -c advice.detachedHead=false checkout --quiet --force --detach "$commit" >&2; do
    attempt=$((attempt + 1))
    if (( attempt > ${#sleeps[@]} )); then
      echo "::error::cannot fetch $remote at $commit after $attempt attempts; failing closed" >&2
      exit 1
    fi
    echo "fetching $remote at $commit failed (attempt $attempt); retrying in ${sleeps[attempt - 1]}s" >&2
    sleep "${sleeps[attempt - 1]}"
  done
  [[ "$(git -C "$dir" rev-parse HEAD)" == "$commit" ]] || { echo "::error::the checkout is not at the pinned commit $commit" >&2; exit 1; }
}

# download_text <url> <dest>: a small published file (a .sha256 asset) over https only, retried by curl. Fails closed.
download_text() {
  echo "downloading $1" >&2
  if ! curl --proto "=https" --proto-redir "=https" --fail --silent --show-error --location --retry 3 --output "$2" "$1"; then
    rm -f -- "$2"
    echo "::error::could not download $1" >&2
    exit 1
  fi
}
