---
work_package_id: WP02
title: Implement, review, accept (#158, #222 review leg, #226)
dependencies: []
requirement_refs: [FR-002, FR-006, FR-007, FR-011, C-001, C-004]
owned_files:
- packs/foundation/missions/software-dev/steps/implement.prompt.md
- packs/foundation/missions/software-dev/steps/implement.guidelines.md
- packs/foundation/missions/software-dev/steps/review.prompt.md
- packs/foundation/missions/software-dev/steps/review.guidelines.md
- packs/foundation/missions/software-dev/steps/accept.prompt.md
role: implementer
tracker_refs: ['#158', '#222', '#226']
---
# WP02: Implement, review, accept

Read first: the Mission `spec.md` and `plan.md` (F2 sweep rules), then issues #158, #222 (its two comments
narrow it to the review leg), #226, and #164 (its 2026-12-19 comments: the three governance sources and the F2
ruling) via `gh api`.

## Outcomes
1. **#158** Implement: when in-scope contracts pin closed sets (discriminators, enum members, status/reason/
   diagnostic codes, payload discriminators, branch or lane names), load them and add a test comparing the exact
   values with the contract or a single source of truth. Review: a checklist item, every in-scope closed string
   set is accepted and emitted verbatim; at least one test compares implementation constants with the contract.
   Fold into the existing "Contract Round-Trip Check" wording if review has one; do not duplicate.
2. **#222 review leg** The review step asks: does this WP's diff add or change any path under
   `.github/workflows/`? If yes, approval needs a recorded successful real-runner run (run id or URL, outcome) in
   `kitty-specs/<mission>/workflow-evidence.md`, independent of any `[evidenced-by-run]` spec row. The accept
   step asks the same of the mission's whole diff (it is the mission-level gate in this pack; there is no separate
   mission-review step). Match the evidence location the implement step already names.
3. **#226** Implementer self-check and reviewer check: did this change invalidate prose next to it? Sweep the
   docstrings and comments of the symbols changed and of their callers' contracts; the four shapes (a stale pinned
   version, an abolished exclusion or invariant, an overclaimed guarantee, a contract callers violate). Tool- and
   repository-neutral; cite DIRECTIVE_037.
4. **F2** sweep of every owned file per plan.md. In particular the "Terminology Canon / Code Review Checklist /
   Regression Vigilance - from `.kittify/charter/charter.md`" bullets in implement and review: replace with
   neutral wording naming where governance comes from (guidance rendered into this step, direct Charter
   consultation, native guidance); a project charter's sections may be absent; do not present them as existing.
   Also `implement.prompt.md` ~292 `.kittify/charter-packs/` (example only).

## Constraints
ASCII only. Edit only owned files. Do not commit. No new steps. Run the tests.
