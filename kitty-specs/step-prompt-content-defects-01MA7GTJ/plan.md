# Plan: Step-prompt content defects

**Spec**: `kitty-specs/step-prompt-content-defects-01MA7GTJ/spec.md`

## Approach

Content edits only, split by file ownership so WPs never edit the same file. Each WP applies its issue fixes
and the F2 sweep of every file it owns. The F2 shape to copy is already in the pack
(`packs/foundation/missions/research/steps/scoping.prompt.md`, "Bootstrap"): state the outcome, then
"With Spec Kitty, for example:" and the command. A command that the step's outcome depends on stays, as
that example; it does not disappear.

F2 sweep rules for every owned file:
1. A paragraph that mandates a Core command, flag or path is rewritten to state the outcome first; the command
   follows as an example realisation ("With Spec Kitty, for example: ...").
2. A read of `.kittify/charter/*` (the retired local Charter representation) is removed. Where the prompt needs
   governance, it names the three sources neutrally: guidance rendered into the step, direct Charter
   consultation, native guidance the harness loads. Per-section lists of charter headings a consumer may not
   have are not presented as existing.
3. Other `.kittify/` paths written by the executor (intake brief, ticket context, project packs) appear only
   inside an example of where Spec Kitty keeps the thing, never as the required location.
4. Severity and enforcement belong to governance; a step prompt does not invent a hard rule for them.

## Work packages

| WP | Owns | Issues |
| --- | --- | --- |
| WP01 Tasks family | `software-dev/steps/tasks*.md` (prompt, outline, packages, finalize, guidelines), `templates/task-prompt-template.md`, `templates/tasks-template.md` | #230, #360, #176, #146, #158 (WP template) |
| WP02 Implement, review, accept | `software-dev/steps/implement.*`, `review.*`, `accept.prompt.md` | #158, #222, #226 |
| WP03 Specify and plan | `software-dev/steps/specify.*`, `plan.*`, `templates/spec-template.md`, `templates/plan-template.md` (F2 only if needed) | #176, #220 |
| WP04 Research, mission types, directive, procedure | `research/steps/*`, `research/research.mission-type.yaml`, `writing/missions/documentation/documentation.mission-type.yaml`, `foundation/directives/037-*.yaml`, `foundation/procedures/adversarial-squad-deployment.procedure.yaml` | #161, #359, #226, #176 |
| WP05 Guards, digests, docs | `tests/ci/test_step_prompt_content.py`, regenerated digests and pack pages, `CHANGELOG` | all (red-first guards) |

WP01 to WP04 run in parallel; WP05 depends on all four.

## Verification

`scripts/ci/validate-packs.sh`, `scripts/ci/check-pack-digests.sh`, `python3 scripts/ci/check_vocabulary.py`,
`python3 scripts/docs/gen_pack_reference.py --check`, and `python3 -m unittest discover` over `tests/ci`,
`tests/docs`, `tests/vocabulary`, `tests/release`, `tests/assets`. The charter service job runs in CI only.

## Template parity decision (#220)

The research and documentation spec templates do not gain the four optional sections in this Mission: #220 asks
only for software-dev, and the research template already has its own scope and boundaries sections. The PR
records this decision.
