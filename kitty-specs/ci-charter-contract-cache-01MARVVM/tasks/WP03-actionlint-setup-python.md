---
work_package_id: WP03
title: actionlint gate and setup-python on Node 24
dependencies:
- WP02
requirement_refs:
- FR-009
- FR-010
- C-004
planning_base_branch: main
merge_target_branch: main
branch_strategy: Planning artifacts for this mission were generated on main. During /spec-kitty.implement this WP may branch from a dependency-specific base, but completed changes must merge back into main unless the human explicitly redirects the landing branch.
subtasks:
- T010
- T011
- T012
- T013
phase: Phase 3 - Workflow hygiene
history:
- at: '2026-12-26T10:00:00Z'
  actor: claude
  action: Prompt written from plan.md
agent_profile: implementer-ivan
authoritative_surface: .github/workflows/
create_intent: []
execution_mode: code_change
owned_files:
- .github/workflows/release.yml
- .github/workflows/docs-site.yml
- .github/workflows/charter-track.yml
- docs/guides/contributing.md
- .github/workflows/validate-packs.yml
- tests/ci/test_workflows.py
role: implementer
tags: []
tracker_refs: []
---
# WP03: actionlint gate and setup-python on Node 24

## Objective

Workflow errors fail the PR gate instead of surfacing on `main` (#353), and no action of the gate runs on its Node 20
release (#501).

## Subtasks

- **T010.** In `validate-packs.yml`'s `validate` job (shared with WP02 on the dependency path), a step "Lint the workflows": download actionlint 1.7.12 `linux_amd64.tar.gz`, refuse it unless its
  SHA-256 is `8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8`, run it over `.github/workflows/` with
  the runner's shellcheck; any finding fails. A `test_workflows.py` test holds the version and digest pins.
- **T011.** Fix the 8 findings in `release.yml` (SC2035: `./*` globs; SC2012: `find` for `ls`) without changing
  what the steps do.
- **T012.** Every `actions/setup-python@a26af69...` becomes `@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6.3.0`
  (validate-packs 2, release 2, docs-site 2, charter-track 3).
- **T013.** `docs/guides/contributing.md` "What runs where" names the workflow lint.

## Definition of done

- actionlint 1.7.12 with shellcheck reports 0 findings over `.github/workflows/`.
- `git grep a26af69be951a213d495a4c3e4e4022e16d87065` is empty; `tests/ci` passes.
