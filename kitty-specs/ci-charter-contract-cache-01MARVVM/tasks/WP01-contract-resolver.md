---
work_package_id: WP01
title: One pin-verified contract resolver
dependencies: []
requirement_refs:
- FR-001
- FR-002
- FR-003
- FR-004
- FR-005
- FR-011
- C-001
- C-002
- C-003
planning_base_branch: main
merge_target_branch: main
branch_strategy: Planning artifacts for this mission were generated on main. During /spec-kitty.implement this WP may branch from a dependency-specific base, but completed changes must merge back into main unless the human explicitly redirects the landing branch.
subtasks:
- T001
- T002
- T003
- T004
- T005
phase: Phase 1 - Resolver
history:
- at: '2026-12-26T10:00:00Z'
  actor: claude
  action: Prompt written from plan.md
agent_profile: python-pedro
authoritative_surface: scripts/ci/charter_contract.sh
create_intent:
- scripts/ci/charter_contract.sh
- tests/ci/test_charter_contract.py
execution_mode: code_change
owned_files:
- scripts/ci/charter_contract.sh
- scripts/ci/validate_pack_schemas.py
- tests/ci/test_charter_contract.py
- tests/ci/test_validate_pack_schemas.py
- charter.lock.yaml
- docs/guides/validate-a-pack.md
role: implementer
tags: []
tracker_refs: []
---
# WP01: One pin-verified contract resolver

## Objective

Every consumer gets `contracts/packs` at the pinned Charter commit from one resolver that fetches by git, verifies
against the commit, retries and fails closed. No code fetches from `raw.githubusercontent.com`.

## Subtasks

- **T001 (red first).** In `tests/ci/test_validate_pack_schemas.py`, a test that `contract_for(dir)` raises GateError
  for a directory whose `.charter-contract-pin` names another commit, and accepts an unstamped directory. In the new
  `tests/ci/test_charter_contract.py`, drive `charter_contract.sh` against a local bare repository standing in for the
  Charter (override the remote and the commit through environment variables the script documents for tests): miss,
  hit with no network, tampered pack (discarded and refetched), work dir at another commit, unreachable remote
  (fails closed after the bounded retries, prints no path; retry sleeps overridable to 0).
- **T002.** `scripts/ci/charter_contract.sh <work-dir>` per plan.md "Resolver"; style of `charter_service_jar.sh`
  (`set -euo pipefail`, `::error::` lines, last stdout line is the result).
- **T003.** In `validate_pack_schemas.py`: `pinned_contract_dir()` replaces `fetch_contract`; `contract_for` checks
  the stamp; the log line names the commit; `urllib` and `tempfile` leave the module if unused.
- **T004.** `ClassifierConformance.setUpClass` reads `conformance/classifier-cases.yaml` from
  `validator.pinned_contract_dir()`. This changes the test's input source, not its assertions.
- **T005.** Prose next to the change: the module docstring, the header of `charter.lock.yaml` (comments only; the four
  keys unchanged), and `docs/guides/validate-a-pack.md` (git is needed for a run without `--contract`).

## Definition of done

- `python3 -m unittest discover -s tests/ci` passes with `CHARTER_CONTRACT_DIR` unset (resolver path) and set.
- `git grep raw.githubusercontent.com -- scripts tests` is empty.
- No asserted expectation of an existing test changes.

## Must not touch

Workflows (WP02, WP03), `charter_release_asset.sh` (WP02), packs.
