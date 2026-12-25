# Planning and analysis pack (`planning-analysis`)

The software extension of `analysis-research`: planning, tracking, brownfield analysis and research inside a software project. It holds the planner, the retrospective facilitator, and the code specializations of the generic researcher and reviewer. It also holds situational assessment, legacy triage, issue triage, the planning styleguide and the `research` Mission Type.

## Contents

- **Agent profiles:**
  - `planner-priti` and `retrospective-facilitator`.
  - `researcher-robbie-software` and `reviewer-renata-software`, which specialize `analysis-research`'s `researcher-robbie` and `reviewer-renata`. They apply where the environment states `foundation::medium` `source-code`, and carry the technology-evaluation research and the code review those profiles held before.
- **Mission type:** `research` (moved from `foundation`).
- **Doctrine:** the `brownfield-onboarding` paradigm; the `situational-assessment`, `legacy-codebase-triage` and `issue-triage-state-machine` procedures; the `planning-and-tracking` styleguide; the `vertical-skeleton-first` tactic; their anti-patterns; and templates. The generic research method moved to `analysis-research`.

## Who uses it

Teams that plan and research in depth, run operator-led retrospectives, or onboard brownfield code.

## Adopt

Register or place the pack with its dependencies (see `depends_on` in `pack.yaml`), or take it with `general-purpose`, then activate what you
need per project with `spec-kitty charter activate ...`. Reference its artifacts from another pack as
`planning-analysis::<kind>:<id>`.

## Provenance

Every artifact in this pack was carved out of `packs/built-in/` by #73 (mission
`kitty-specs/foundation-writing-split-01M75HV3/`), with `git mv`, so `git log --follow <file>` shows
its full history. The ids and content are unchanged; only cross-pack references were qualified and
graph edges re-homed (see that mission's `research.md`, D4 and D11).

`packs/built-in/` (renamed `packs/general-purpose/` by #459) was itself seeded from spec-kitty core
(`packs/built-in` at commit `f166339300dfe207ea7635a285e498beb877f1a0`, 2026-10-19) and has been authored in
this repository since; see `packs/general-purpose.source.yaml`.
