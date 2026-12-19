---
work_package_id: WP03
title: Specify and plan (#176, #220)
dependencies: []
requirement_refs: [FR-004, FR-005, FR-011, C-001]
owned_files:
- packs/foundation/missions/software-dev/steps/specify.prompt.md
- packs/foundation/missions/software-dev/steps/specify.guidelines.md
- packs/foundation/missions/software-dev/steps/plan.prompt.md
- packs/foundation/missions/software-dev/steps/plan.guidelines.md
- packs/foundation/missions/software-dev/templates/spec-template.md
- packs/foundation/missions/software-dev/templates/plan-template.md
role: implementer
tracker_refs: ['#176', '#220']
---
# WP03: Specify and plan

Read first: the Mission `spec.md` and `plan.md` (F2 sweep rules), then issues #176 and #220 via `gh api`.

## Outcomes
1. **#176** Specify and plan prompts: validate what you write by reading the code it touches and, where useful,
   running existing tests; never prototype, simulate or dry-run the change (not in the repository, not in a
   scratch copy); that belongs to the implement step.
2. **#220** `spec-template.md` gains four optional sections, each headed with the marker
   `(optional - delete if unused)` (ASCII hyphen): Clarifications (dated Q/A log), Out of scope / Non-goals,
   Provenance (source tickets and briefs), Sizing (expected WP and PR count). Example text must contain no
   requirement-id-shaped token (FR-001, NFR-001, C-001, SC-001 and the like) so core's requirement-id parser gains
   nothing, and the sections must read as scaffold (placeholders/comments in the template's existing style) so an
   untouched template stays non-substantive. If the template already has an equivalent section (for example an
   existing out-of-scope or clarifications block), extend it instead of duplicating, and say so in your report.
3. **F2** sweep of every owned file per plan.md. specify.prompt.md is large: its intake-brief block
   (`ls .kittify/mission-brief.md`, `.kittify/ticket-context.md`, `.kittify/brief-source.yaml`, the
   `rm -f .kittify/...` cleanup) becomes outcome-first: use the mission's intake brief or ticket context if one
   exists; with Spec Kitty, for example, `spec-kitty intake --show` shows it and `spec-kitty intake --clear`
   removes it (the files live under `.kittify/`). plan.prompt.md ~303 reads `.kittify/charter/charter.md`:
   replace with the three governance sources (rendered step guidance, direct Charter consultation, native
   guidance). `tests/ci/test_analyze_readiness_prompts.py` reads specify.prompt.md: keep what it pins.

## Constraints
ASCII only. Edit only owned files. Do not commit. No new steps. Run the tests.
