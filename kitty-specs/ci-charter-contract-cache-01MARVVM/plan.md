# Implementation Plan: CI reads the pinned Charter contract once, from a pin-keyed cache

**Branch**: `kitty/mission-ci-charter-contract-cache-01MARVVM` | **Date**: 2026-12-26 | **Spec**: [spec.md](spec.md)

## Summary

Replace the three per-file `raw.githubusercontent.com` contract fetchers with one git-based resolver
(`scripts/ci/charter_contract.sh`) that is verified against the pinned commit, retried and fail-closed. Cache the
resolver's work dir per job with `actions/cache`, keyed by the commit read after the pin move, and export
`CHARTER_CONTRACT_DIR` to every later step. Bundle: run the guard-1 test unskipped, retry the release-tag ls-remote,
lint the workflows with actionlint, and move `actions/setup-python` to its Node 24 release.

## Technical context

- Bash (resolver, release-asset helper), Python 3.12 with pyyaml and jsonschema (validator, tests), GitHub Actions.
- Tests: `python3 -m unittest discover -s tests/ci` (fast tier, owns every changed module), `tests/release`.
- Pinned facts read first-hand on 26 Dec 2026:
  - `actions/cache` v5.1.0 = `caa296126883cff596d87d8935842f9db880ef25`; `restore/` and `save/` run on node24.
  - `actions/setup-python` v6.3.0 = `ece7cb06caefa5fff74198d8649806c4678c61a1`; runs on node24.
  - actionlint v1.7.12 `linux_amd64.tar.gz` SHA-256 `8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8`
    (matches the release's checksums file); `main` has 8 shellcheck findings, all in `release.yml`.
  - A `--depth 1 --filter=blob:none` sparse fetch of `contracts/packs` at the pin takes 0.4 s and 2 MB; `git fsck
    --strict --no-dangling` passes on it and exits 128 after one byte of a pack is flipped; `checkout --force` plus
    `clean -fdx` restores a rewritten file and removes a planted one.

## Design

### Resolver (`scripts/ci/charter_contract.sh <work-dir>`)

1. `commit = charter_lock.py commit` (fails closed on a bad lock).
2. Hit: `<work-dir>/repo/.git` exists. Verify: `git cat-file -e <commit>^{commit}`, `git fsck --strict --no-dangling`,
   `git checkout --force --detach <commit>`, `git clean -fdx -- contracts/packs`. Any failure discards `<work-dir>/repo`
   (a warning names why) and falls through to the miss.
3. Miss: `git init`, sparse `contracts/packs`, `git fetch --depth 1 --filter=blob:none origin <commit>` with up to 4
   attempts (sleep 2, 8, 30 s), then checkout as above. Exhausted attempts: `::error::`, exit 1.
4. Check the tree holds `file-kinds.yaml`; write the stamp `contracts/packs/.charter-contract-pin` (the commit); print
   the absolute `contracts/packs` path as the last line.

Integrity rests on git: the commit is fetched by its id and every object is hash-checked on receipt (miss) or by fsck
(hit). No lock field is added; charter-track's ad-hoc targets need no digest.

### Validator (`scripts/ci/validate_pack_schemas.py`)

- `fetch_contract` is replaced by `pinned_contract_dir()`: `$CHARTER_CONTRACT_DIR` if set, else run the resolver into
  `${XDG_CACHE_HOME:-~/.cache}/open-packs/charter-contract/<commit>` (local runs share CI's path; the work dir is
  per commit, so pins never mix). A resolver failure is a GateError.
- `contract_for` reads the stamp: a stamp naming another commit than `charter_commit()` is a GateError; an unstamped
  directory (a hand-made offline copy) is allowed and logged as such. The run's log line names the commit.
- `urllib` leaves the module.

### Consumers

- `ClassifierConformance` reads `conformance/` from `validator.pinned_contract_dir()`; no raw fallback.
- `charter_service_check.py` and the pack-doctor tests are unchanged: they call `contract_for(None)`.

### Workflow (`validate-packs.yml`, both jobs)

After "Move the pin to the charter target" (and setup-python): read the pin (`charter_lock.py commit`, step id `pin`),
`actions/cache/restore` path `${{ runner.temp }}/charter-contract` key `charter-contract-v1-<commit>`, run the
resolver and append `CHARTER_CONTRACT_DIR=<path>` to `$GITHUB_ENV`, then `actions/cache/save` when the restore missed.
The steps carry the existing "not after a failed move" condition. In `validate`, a step "Guard-1 interface proof" runs
`run_unskipped_tests.py tests.ci.test_research_inquiry.<class>.test_the_request_the_guards_read_is_a_guard1_input`,
and a step "Lint the workflows" downloads actionlint (version and SHA-256 pinned), and runs it with shellcheck.

`test_workflows.py` gains: the contract step follows the move and precedes every consumer in both jobs; the cache key
names `steps.pin.outputs.commit`; both cache actions are SHA-pinned; no workflow or script names
`raw.githubusercontent.com`; the guard-1 step exists.

## Work packages

| WP | Title | Requirements | Depends on |
| --- | --- | --- | --- |
| WP01 | One pin-verified contract resolver | FR-001..FR-005, FR-011 (lock header, guide, docstrings) | - |
| WP02 | CI wiring: per-job cache, export, guard-1 proof, ls-remote retry | FR-006..FR-008 | WP01 |
| WP03 | actionlint gate and setup-python on Node 24 | FR-009, FR-010 | WP02 (same workflow file) |

The CHANGELOG entry and `workflow-evidence.md` are written at closeout. The three WPs share `validate-packs.yml` or a
dependency path, so they run in one lane on the Mission branch.

## Test plan

- Red-first: a test that `contract_for` refuses a stamp for another commit (fails before WP01); a workflow test that a
  restore step exists after the move (fails before WP02); the actionlint step (fails on `main`'s 8 findings).
- Resolver: tests drive `charter_contract.sh` against a local bare repository (file:// remote) standing in for the
  Charter: miss, hit, a tampered pack (refetched), a wrong commit in the work dir, and exhausted retries (fail closed,
  no path printed).
- Fast tier: `tests/ci`, `tests/release`; actionlint locally with shellcheck; the real-runner run on the draft PR.

## Risks

- A partial clone could lazily fetch on a hit; the hit path checks out only objects fsck saw, so it needs none.
  `GIT_NO_LAZY_FETCH=1` is set on the hit path to make that a failure, not a silent network call.
- Two jobs miss together on a new pin; one save loses the reservation race harmlessly.
- PR-scoped caches are invisible to `main`, so the first push after a bump misses once (one 0.4 s git fetch).
