# Specification: Step-prompt content defects

**Mission**: `step-prompt-content-defects-01MA7GTJ` | **Type**: software-dev | **Date**: 2026-12-19
**Tracker**: open-kitty/open-packs #146, #158, #161, #176, #220, #222 (review leg only), #226, #230, #359, #360

## How this Mission runs

Released Spec Kitty RC9 refuses this repository (`This project was last upgraded by Spec Kitty 3.2.5`).
The Operator approved running the Mission by hand under open-packs' own rules (2026-12-19):
the spec, plan and work packages are authored directly in this directory, each WP is implemented by a
delegated implementer that owns a disjoint file set, and each WP is reviewed by an independent reviewer.
No lane worktrees, status events or `finalize-tasks` run; `tasks.md` records the WP state by hand.

## Governing ruling and Operator decisions

- **F2 (Operator, 2026-12-19, open-packs #164)**: a step prompt states the outcome it needs. A Core command
  may appear only as an example realisation, never as the required mechanism. Reads of inert `.kittify`
  paths are removed. Governance can come from three sources, all named neutrally: guidance rendered into
  the step, direct Charter consultation, and native guidance (skills and packs the harness loads itself).
  Severity rules belong to governance material, not to a step prompt.
- **F2 reach (Operator, 2026-12-19)**: F2 applies to every file this Mission edits, the whole file.
- **Scope edge (Operator, 2026-12-19)**: every surface an in-scope issue names is in scope, including
  `packs/writing/missions/documentation/` (#359), DIRECTIVE_037 and the adversarial-squad procedure (#226, #176).

## Functional requirements

| ID | Requirement | Issue |
| --- | --- | --- |
| FR-001 | Work-package authoring guidance says a committed, repository-testable proof may not depend on a gitignored or otherwise uncommitted input; the proof's authority is a committed artefact. | #146 |
| FR-002 | Implement and review guidance (and the WP prompt template) require exact round-trip checks for closed-set values an in-scope contract pins (discriminators, enum members, status and reason codes, diagnostic codes): at least one test compares the implementation's values with the contract or a single source of truth, and the reviewer checks each value is accepted and emitted verbatim. | #158 |
| FR-003 | Research step prompts cite directives by id (`DIRECTIVE_NNN`), not by slug. | #161 |
| FR-004 | Specify, plan and tasks prompts, and the adversarial-squad procedure's delegate rules, say instructions are validated by reading code and running existing tests, never by prototyping, simulating or dry-running the change (in the repository or a scratch copy). | #176 |
| FR-005 | The software-dev spec template carries four optional sections, each marked `(optional - delete if unused)` in ASCII: Clarifications (dated Q/A log), Out of scope / Non-goals, Provenance, Sizing. Their example text holds no requirement-id-shaped token. | #220 |
| FR-006 | The review step, and the mission-level acceptance step, ask whether the diff adds or changes a path under `.github/workflows/`; if so, approval needs a recorded successful real-runner run in `kitty-specs/<mission>/workflow-evidence.md`, whether or not a spec row is labelled `[evidenced-by-run]`. | #222 |
| FR-007 | "Did this change invalidate prose next to it?" is an explicit step: a DIRECTIVE_037 rule and validation criterion, an implementer self-check, a reviewer check, and a review lens in the adversarial-squad procedure. The wording stays tool- and repository-neutral. | #226 |
| FR-008 | The tasks prompts state one directory contract (flat `tasks/WP*.md`), one order (profiles assigned before finalization; the finalized metadata is not hand-edited after it, the implement/review role hand-off excepted), defer WP structure and frontmatter to `task-prompt-template.md` instead of restating a subset, and say `wps.yaml` is authoritative when present (`tasks.md` otherwise). | #230 |
| FR-009 | No step description in a mission type tells the agent to commit "to main branch"; each names the mission's branch (not `target_branch`, which is usually `main`). | #359 |
| FR-010 | The tasks prompts state the dependency-aware ownership rule: WPs that can run in parallel may not share `owned_files`; WPs linked by a dependency path may (which places them in one lane); `codebase-wide` is for overlap between WPs with no dependency path. | #360 |
| FR-011 | Every edited file follows F2 in full (see above). | F2 |

## Constraints

- C-001: software-dev mission content stays ASCII-only (`tests/ci/test_software_dev_ascii.py`).
- C-002: the CI gate stays green: pack validation, digests, vocabulary, generated pack pages, tooling tests.
- C-003: no step, artifact or graph change in a mission type beyond the nine step descriptions of FR-009.
- C-004: only the listed issues; where an edit lands on another issue's surface (F2 on the implement/review charter
  sections touches #164's), the PR says so and does not claim that issue.

## Out of scope

- Core's halves: the #222/#1271 CLI gate, the #158 generated-prompt snapshot in core, the #220 `setup-plan` gate and
  requirement-id parser checks (they run in core after a pin bump), #226's mechanical docstring gate.
- #222's implement leg (already delivered).
