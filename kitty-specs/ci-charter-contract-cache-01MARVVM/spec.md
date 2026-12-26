# Specification: CI reads the pinned Charter contract once, from a pin-keyed cache

**Mission**: `ci-charter-contract-cache-01MARVVM` | **Type**: software-dev | **Date**: 2026-12-26
**Branch**: `kitty/mission-ci-charter-contract-cache-01MARVVM` | **Target**: `main`
**Tracker**: open-kitty/open-packs #519 (fixes), #497 (refs: the nightly symptom), #353 (closes), #501 (closes)

## Purpose

The Validate packs gate fails when `raw.githubusercontent.com` answers 503, 429 or drops the connection, although
nothing in the change under test is involved (#519). Every network failure in the gate from 16 to 26 Dec 2026 (9 runs,
11 attempts) came from this one mechanism; jar, pip, npm and Gradle downloads had none. The nightly Charter track
reports the same failure as "Charter main fails the packs" (#497). The gate keeps its guarantee (packs are judged
against the pinned Charter contract and a fetch failure fails closed) while no longer depending on ~150 unauthenticated
per-file requests per run.

## Operator decisions (26 Dec 2026, in this session)

- **D1 (#519 disposition, relayed by the Root Dispatcher):** cache the pinned contract, keyed by the pin; do not vendor
  it into the repository.
- **D2 (fix shape):** one resolver used by every consumer: a git sparse fetch of `contracts/packs` at the pinned commit,
  verified by git against the commit, with retry, failing closed; cached per job with `actions/cache`, keyed
  `charter-contract-v1-<commit>`, the key read after the pin move; `CHARTER_CONTRACT_DIR` exported to later steps; a
  stamped directory for another commit is refused.
- **D3 (bundle):** #497, #353 (actionlint), #501 (setup-python off Node 20), and a retry on the release-tag `git
  ls-remote`.
- **D4 (guard-1 test):** once the contract directory is present, the guard-1 interface test runs through
  `run_unskipped_tests.py`, so a skip fails the gate.
- **D5 (#353 severity):** actionlint findings fail the gate at every severity; the 8 shellcheck findings on `main`
  (`release.yml`: 7 SC2035, 1 SC2012) are fixed in this change.

## Functional requirements

| ID | Requirement | Source |
| --- | --- | --- |
| FR-001 | One resolver, `scripts/ci/charter_contract.sh <work-dir>`, makes `contracts/packs` of the Charter repository available at the commit `charter_lock.py commit` names, and prints its path as the last stdout line. | #519, D2 |
| FR-002 | On a miss the resolver fetches by git (`--depth 1 --filter=blob:none`, sparse `contracts/packs`) at the commit, never per file over raw; it retries transient failures with backoff and then fails closed (non-zero exit, no path printed). | #519, D2 |
| FR-003 | On a hit (work dir already holds a clone) the resolver verifies offline that the clone holds the pinned commit and that its objects are intact, restores the tracked files from the verified objects and removes untracked ones; a clone that fails the check is discarded and fetched again, never used. | D2, opposed lens |
| FR-004 | The resolver writes a stamp naming the commit into the directory it prints. `contract_for` refuses (GateError, exit 2) a stamped directory whose commit is not `charter_commit()`; an unstamped directory given by `--contract` or `$CHARTER_CONTRACT_DIR` stays allowed for offline use, and the log names the commit the contract was judged at. | D2 |
| FR-005 | Every consumer reads the contract through `CHARTER_CONTRACT_DIR` or the resolver: `validate_pack_schemas.py`, `charter_service_check.py`, the `tests/ci` suites, including `ClassifierConformance`, which no longer fetches `conformance/` from raw. No code in the repository fetches from `raw.githubusercontent.com`. | #519 |
| FR-006 | Both jobs of `validate-packs.yml` (`validate`, `charter-service`) restore the work dir with `actions/cache/restore`, run the resolver, export `CHARTER_CONTRACT_DIR` through `$GITHUB_ENV`, and save with `actions/cache/save` on a miss; the key is `charter-contract-v1-<commit>` with the commit read after "Move the pin to the charter target"; both cache actions are pinned by SHA with a version comment. A test in `tests/ci/test_workflows.py` holds the order (move, then pin read, then cache and resolver, then every consumer). | #519, D2 |
| FR-007 | The guard-1 interface test runs in CI through `run_unskipped_tests.py` with the contract present. | D4 |
| FR-008 | `require_tag_at_commit` retries `git ls-remote` with backoff before failing closed, and an ls-remote failure is reported as such, not as "points at nothing". | D3 |
| FR-009 | The `validate` job lints every file under `.github/workflows/` with actionlint (version pinned, download verified by SHA-256) and shellcheck; any finding fails the gate. `main`'s 8 findings are fixed. CONTRIBUTING names the check among the gates. | #353, D5 |
| FR-010 | Every `actions/setup-python` use is pinned by SHA, with its version comment, to a release that targets Node 24. | #501 |
| FR-011 | Prose next to the change says what the code now does: `charter.lock.yaml`'s header, `docs/guides/validate-a-pack.md`, the docstrings of the changed functions, and CHANGELOG `[Unreleased]`. | DIRECTIVE_037 |

## Constraints

- C-001: no fail-open path. A missing, partial or mismatched contract fails the gate (exit 2, "cannot judge"); retries
  are bounded; a cache restore never replaces verification.
- C-002: no test is skipped, disabled or retried to green; the existing asserted expectations are kept. New coverage is
  added; changed test inputs (the conformance test's contract source) are named in the PR.
- C-003: the Charter contract is not vendored (D1); the released RC9 and the Charter-provisioned governance are not
  touched.
- C-004: every third-party action is pinned by SHA with a version comment (repository convention).

## Success criteria

- SC-001: a gate run makes no request to `raw.githubusercontent.com` (log and `grep` of the tree).
- SC-002: on a warm cache the contract step makes no network request; on a cold cache, one git fetch per job.
- SC-003: the draft PR's Validate packs gate passes on a real runner, with the guard-1 test reported as run, and
  actionlint reporting 0 findings; the run is recorded in `workflow-evidence.md`.

## Out of scope

- Caching the release jars (0 observed failures; they are digest-checked with `curl --retry 3`).
- #421 (exit-status aggregation in `validate-packs.sh`), #487, #441 and the release-publishing issues.
- Reading the contract out of the Charter service jar (couples to Charter packaging internals; not chosen, D2).
- Making the charter-track report tell "cannot judge" from "red" (file only if fetch failures persist).

## Discovery

- Similar surfaces: three contract fetchers (`fetch_contract`, `ClassifierConformance.setUpClass`, the env-only guard-1
  read), all in scope (FR-005, FR-007); `require_tag_at_commit` (FR-008); jar downloads, out of scope with reason.
- Related issues: #497 refs (closes itself on the next green nightly); #353 and #501 closed here (D3); #421 related,
  not claimed.
