# Tasks: CI reads the pinned Charter contract once, from a pin-keyed cache

**Mission**: `ci-charter-contract-cache-01MARVVM` | **Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

## Subtask Index

| ID | Description | WP | Parallel |
| --- | --- | --- | --- |
| T001 | Red-first: `contract_for` refuses a stamp for another commit; resolver tests against a local bare repo | WP01 | no |
| T002 | `scripts/ci/charter_contract.sh`: miss (git sparse fetch, retry, fail closed), hit (verify, restore), stamp | WP01 | no |
| T003 | `validate_pack_schemas.py`: `pinned_contract_dir()`, stamp check in `contract_for`, log the commit, drop raw | WP01 | no |
| T004 | `ClassifierConformance` reads `conformance/` from `pinned_contract_dir()` | WP01 | no |
| T005 | Prose: module docstring, `charter.lock.yaml` header, `docs/guides/validate-a-pack.md` | WP01 | no |
| T006 | Red-first workflow tests: contract step after the move and before consumers; key; SHA pins; no raw host; guard-1 step | WP02 | no |
| T007 | `validate-packs.yml`: pin read, cache restore, resolver, export, cache save in both jobs | WP02 | no |
| T008 | Guard-1 interface proof through `run_unskipped_tests.py` in the `validate` job | WP02 | no |
| T009 | `require_tag_at_commit`: retry `git ls-remote` with backoff; report a failed ls-remote as such | WP02 | no |
| T010 | Lint the workflows: actionlint (version and SHA-256 pinned) with shellcheck in the `validate` job; test | WP03 | no |
| T011 | Fix `release.yml`'s 8 shellcheck findings | WP03 | no |
| T012 | Every `actions/setup-python` to v6.3.0 (`ece7cb06...`, node24) | WP03 | no |
| T013 | `docs/guides/contributing.md` names the workflow lint among the gates | WP03 | no |

## WP01: One pin-verified contract resolver

Prompt: [tasks/WP01-contract-resolver.md](tasks/WP01-contract-resolver.md). Requirements: FR-001..FR-005, FR-011.
Subtasks: T001, T002, T003, T004, T005. Depends on: none.

## WP02: CI wiring

Prompt: [tasks/WP02-ci-wiring.md](tasks/WP02-ci-wiring.md). Requirements: FR-006, FR-007, FR-008.
Subtasks: T006, T007, T008, T009. Depends on: WP01.

## WP03: actionlint gate and setup-python on Node 24

Prompt: [tasks/WP03-actionlint-setup-python.md](tasks/WP03-actionlint-setup-python.md). Requirements: FR-009, FR-010.
Subtasks: T010, T011, T012, T013. Depends on: WP02 (same workflow file).

Closeout (not a WP): CHANGELOG `[Unreleased]`, `workflow-evidence.md` from the draft PR's real-runner run.
