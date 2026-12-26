# Research: CI reads the pinned Charter contract once (#519)

**Mission**: `ci-charter-contract-cache-01MARVVM` | **Date**: 2026-12-26 | **Base**: `main` c7a18c9

A pre-spec adversarial squad (`adversarial-squad-deployment`), each delegate profile-loaded by itself with
`spec-kitty agent profile show` and `charter context`, read-only, three distinct lenses:

| Lens | Profile | Question |
| --- | --- | --- |
| Related issues | `researcher-robbie` | Which open issues and recent CI failures share #519's mechanism? |
| Cause and fix | `debugger-debbie` | What fetches the contract, where, how often; what cache key? |
| Opposed | `reviewer-renata` | Argue against caching and bundling; can the fetch be removed or relocated? |

The orchestrator re-checked each load-bearing claim first-hand (marked **checked**).

## Failure evidence (related-issues lens)

500 runs, 16-26 Dec 2026; every failed job log in every attempt classified by hand.

- The raw contract fetch caused every network failure of the gate: 9 runs, 11 attempts. 503 `Backend.max_conn
  reached` (51599309358, 51612984257 on a `main` push, 51760147706, 51867849111, 51917981899, 51921855905 attempts
  1-3, 51923484653), 429 `Too Many Requests` (51565483792), `RemoteDisconnected` (49894783476). 8 of 9 fell on 24-26 Dec.
- Jar downloads (`curl --retry 3`), pip, npm, Gradle: 0 failures.
- #497 "Charter main fails the packs" is a 503 from this fetch (**checked**: its body quotes `cannot fetch
  .../file-kinds.yaml: <HTTPError 503: 'Backend.max_conn reached'>`, run 51923484653).

## Fetch inventory (cause-and-fix lens)

- `validate_pack_schemas.py::fetch_contract`: 1 + 29 per-file GETs, unauthenticated (the workflow sets no
  `GITHUB_TOKEN`, **checked**), no retry. `contract_for` caches only in memory, so every process fetches again.
- Processes per run that fetch (**checked**, `contract_for(None)` callers): `validate-packs.sh` (2), `tests/ci` (1,
  plus `ClassifierConformance`'s own raw fetch of `conformance/classifier-cases.yaml`), `charter_service_check.py`
  (1), `run_unskipped_tests ... RealPackDoctor` (1). About 150 raw GETs per run; one failure fails the gate.
- `test_research_inquiry`'s guard-1 test reads `$CHARTER_CONTRACT_DIR/interfaces/` and always skips in CI
  (**checked**).
- "Move the pin to the charter target" rewrites `charter.lock.yaml` mid-job on charter-track calls (**checked**), so a
  key computed before it names the wrong pin.
- `actions/cache` is used nowhere (**checked**); every action is pinned by SHA with a version comment.
- `require_tag_at_commit` runs `git ls-remote` with no retry (**checked**); no failure observed.

## Opposed lens: risks and the requirements they set

| Risk | Requirement (where met) |
| --- | --- |
| Key computed before the pin move restores the old pin's contract, and `CHARTER_CONTRACT_DIR` overrides the pin | Key read after the move; a stamped dir for another commit is refused (FR-004, FR-006) |
| Cold cache is the failure path (#517 failed on its first run, a cold run by definition) | The miss path is robust on its own: one git fetch, retried, fail-closed (FR-002) |
| `actions/cache` restores bytes unchecked; main-scoped jobs run Charter release code that could pre-seed a key | Verify on hit against the pin (git objects, fsck) and discard on failure (FR-003) |
| A cache in the old shape (file-kinds and schemas only) leaves the guard-1 test skipping | Layout version in the key (`v1`); cache the whole `contracts/packs`; guard-1 unskipped (FR-006, FR-007) |
| Keying on the tag (force-movable) or the whole lock hash | Key on `commit` only (FR-006) |
| Bundling widens unverified surface on paths a PR does not exercise | Operator chose to bundle (D3); actionlint lints the new steps (FR-009) |

Conceded by the opposed lens: fork PRs cannot poison `main`'s cache (`pull_request` only; PR caches are ref-scoped);
an empty or partial directory already fails closed in `load_contract`.

Relocation considered: the digest-checked service jar holds `file-kinds.yaml` and the schemas, byte-identical at the
pin, but not `conformance/` or `interfaces/`, and its layout is Charter packaging, not a published interface. Not
chosen (D2).

## Bundling (Operator decision D3)

| Issue | Disposition |
| --- | --- |
| #497 | Refs: the nightly symptom; closes itself on the next green nightly |
| #353 actionlint | Closes (FR-009); `main` has 8 shellcheck info findings in `release.yml` (**checked**, actionlint 1.7.12 with shellcheck 0.12.0), fixed here (D5) |
| #501 setup-python Node 20 | Closes (FR-010) |
| ls-remote retry | In scope (FR-008), unfiled |
| #421, #487, #441, #354, #461, #479, #23, #315 | Not bundled: other mechanisms |
