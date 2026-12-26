---
work_package_id: WP02
title: 'CI wiring: per-job cache, export, guard-1 proof, ls-remote retry'
dependencies:
- WP01
requirement_refs:
- FR-006
- FR-007
- FR-008
- C-001
- C-004
planning_base_branch: main
merge_target_branch: main
branch_strategy: Planning artifacts for this mission were generated on main. During /spec-kitty.implement this WP may branch from a dependency-specific base, but completed changes must merge back into main unless the human explicitly redirects the landing branch.
subtasks:
- T006
- T007
- T008
- T009
phase: Phase 2 - Wiring
history:
- at: '2026-12-26T10:00:00Z'
  actor: claude
  action: Prompt written from plan.md
agent_profile: implementer-ivan
authoritative_surface: .github/workflows/validate-packs.yml
create_intent: []
execution_mode: code_change
owned_files:
- .github/workflows/validate-packs.yml
- tests/ci/test_workflows.py
- scripts/ci/charter_release_asset.sh
- tests/ci/test_charter_pack_doctor.py
- docs/guides/validate-a-pack.md
role: implementer
tags: []
tracker_refs: []
---
# WP02: CI wiring

## Objective

Both jobs of `validate-packs.yml` resolve the contract once, from a cache keyed by the pin read after the move, and
every later step reads it through `CHARTER_CONTRACT_DIR`. The guard-1 proof runs unskipped. The release-tag
ls-remote survives a transient failure.

## Subtasks

- **T006 (red first).** `tests/ci/test_workflows.py`: in both jobs the contract step follows the move and precedes
  every consumer (`validate-packs.sh`, `unittest`, `charter_service_check.py`, `run_unskipped_tests`); the restore
  key is `charter-contract-v1-${{ steps.pin.outputs.commit }}`; `actions/cache/restore` and `/save` are pinned to
  `caa296126883cff596d87d8935842f9db880ef25 # v5.1.0`; save runs only on a miss; no workflow or `scripts/ci` file names
  `raw.githubusercontent.com`; a guard-1 step runs `run_unskipped_tests.py` on the guard-1 test. Extend the existing
  "no check after a failed move" test to cover the new steps.
- **T007.** The steps, per plan.md "Workflow". The `charter-service` job already has "Read the charter pin"; reuse it.
- **T008.** The guard-1 step in `validate`:
  `python3 scripts/ci/run_unskipped_tests.py tests.ci.test_research_inquiry.GuardBehaviourTest.test_the_request_the_guards_read_is_a_guard1_input`.
- **T009.** `require_tag_at_commit`: up to 4 attempts of `git ls-remote` (sleep 2, 8, 30 s); exhausted attempts print
  `::error::cannot list ... tags` and exit 1; a tag that resolves elsewhere is still refused as before. Test it in
  `tests/ci/test_charter_pack_doctor.py` beside the existing release-asset tests.

- **Also.** `docs/guides/validate-a-pack.md` says how CI resolves and caches the contract (shared with WP01 on the
  dependency path).

## Definition of done

- `python3 -m unittest discover -s tests/ci` passes; the new workflow tests fail on WP01's head without T007.
- Every consumer step runs after the contract step; no step sets `CHARTER_CONTRACT_DIR` other than the resolver step.

## Must not touch

The resolver (WP01), the actionlint step and setup-python pins (WP03).
