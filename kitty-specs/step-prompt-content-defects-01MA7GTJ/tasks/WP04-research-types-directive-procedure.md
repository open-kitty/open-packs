---
work_package_id: WP04
title: Research prompts, mission-type descriptions, DIRECTIVE_037, squad procedure (#161, #359, #226, #176)
dependencies: []
requirement_refs: [FR-003, FR-004, FR-007, FR-009, FR-011]
owned_files:
- packs/foundation/missions/research/steps/*
- packs/foundation/missions/research/research.mission-type.yaml
- packs/writing/missions/documentation/documentation.mission-type.yaml
- packs/foundation/directives/037-living-documentation-sync.directive.yaml
- packs/foundation/procedures/adversarial-squad-deployment.procedure.yaml
role: implementer
tracker_refs: ['#161', '#359', '#226', '#176']
---
# WP04: Research, mission types, directive, procedure

Read first: the Mission `spec.md` and `plan.md` (F2 sweep rules), then issues #161, #359, #226, #176 via `gh api`.

## Outcomes
1. **#161** Research step prompts and guidelines cite directives by id, `DIRECTIVE_NNN` (optionally followed by
   the title, as software-dev does: "`DIRECTIVE_010` - Specification Fidelity Requirement"), never by slug such
   as `029-agent-commit-signing-policy`.
2. **#359** The nine "Commit ... to main branch" step descriptions (two in research.mission-type.yaml, seven in
   documentation.mission-type.yaml) name the mission's target branch instead. Change only those descriptions.
3. **#226** DIRECTIVE_037: add a concrete integrity rule and validation criterion: a behaviour change sweeps the
   docstrings and comments of the symbols it touches and of their callers' contracts; prose that a change made
   false is fixed in the same change. Tool- and repo-neutral. Respect the directive schema (run validate-packs).
   The adversarial-squad-deployment procedure: where it lists review lenses, add a stale-adjacent-prose lens.
4. **#176** The adversarial-squad-deployment procedure's delegate rules say explicitly: delegates do not
   prototype, simulate or dry-run the change, in the repository or a scratch copy.
5. **F2** sweep of the research step files (outcome first; Core commands as examples; no `.kittify/charter`
   reads). The scoping "Bootstrap" is already the target shape; the per-file "always pass --mission <handle> to
   every spec-kitty command" line becomes conditional on using Spec Kitty commands. The Operator chose whole-file
   F2 for every file this Mission edits, so also sweep the two mission-type YAMLs, the directive and the procedure
   for mandated Core commands or `.kittify` reads (change only text F2 requires; leave step ids, graph and schema
   structure alone).

## Constraints
Edit only owned files. Do not commit. Keep schemas valid. Run the tests.
