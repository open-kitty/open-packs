---
work_package_id: WP01
title: Tasks family (#230, #360, #176, #146, #158)
dependencies: []
requirement_refs: [FR-001, FR-002, FR-004, FR-008, FR-010, FR-011, C-001]
owned_files:
- packs/foundation/missions/software-dev/steps/tasks.prompt.md
- packs/foundation/missions/software-dev/steps/tasks-outline.prompt.md
- packs/foundation/missions/software-dev/steps/tasks-packages.prompt.md
- packs/foundation/missions/software-dev/steps/tasks-finalize.prompt.md
- packs/foundation/missions/software-dev/steps/tasks.guidelines.md
- packs/foundation/missions/software-dev/templates/task-prompt-template.md
- packs/foundation/missions/software-dev/templates/tasks-template.md
role: implementer
tracker_refs: ['#230', '#360', '#176', '#146', '#158']
---
# WP01: Tasks family

Read first: the Mission `spec.md` and `plan.md` (F2 sweep rules), then issues #230 (body and its 2026-11-14 comment),
#360, #176, #146, #158 with `gh api repos/open-kitty/open-packs/issues/<n>` and `.../comments`.

## Outcomes
1. **#230** One directory contract (flat `tasks/WP*.md`) everywhere in the owned files. Profile assignment happens
   before finalization; nothing tells the agent to edit WP frontmatter after the finalize commit. The tasks prompts
   defer WP body structure and frontmatter to `task-prompt-template.md` (resolved through the step's template
   resolution) instead of restating a subset that differs from it; reconcile anything left with the template's
   actual keys and sections. State once that `wps.yaml` is authoritative when present and `tasks.md` otherwise;
   fix `tasks.prompt.md` "Write tasks.md" / "Parse dependencies from tasks.md", and tasks-finalize's "This command
   will" list and its dependency-parsing source (the mission type gives tasks-finalize `wps.yaml` as input:
   `packs/foundation/missions/software-dev/software-dev.mission-type.yaml`).
2. **#360** Dependency-aware ownership rule in tasks, tasks-outline, tasks-packages (and its checklist item) and
   tasks-finalize 1b, worded like `analyze.prompt.md:122`. Drop "ONLY exemption ... never bypasses"; keep
   `codebase-wide` for overlap between WPs with no dependency path. Fix the "(the no-overlap rule above is the
   real guard against parallel-WP collisions)" parentheticals to match.
3. **#176** In the tasks and tasks-packages prompts (prompt composition / quality checkpoints): validate
   instructions by reading the code they touch and, where useful, running existing tests; never prototype,
   simulate or dry-run the change, in the repository or a scratch copy; that is the implement step's work and
   doing it here implements everything twice. Add to tasks-outline if it has a comparable checkpoint.
4. **#146** WP authoring guidance (tasks-packages and/or the WP template, and tasks.guidelines.md if it fits): a
   committed, repository-testable proof may not depend on a gitignored or otherwise uncommitted input (absent
   from lane worktrees and CI); the proof's authority is a committed artefact.
5. **#158 (WP template side)** When the mission has contracts pinning closed sets (event discriminators, enum
   members, status/reason/diagnostic codes, payload discriminators), the WP prompt template asks the implementer
   to load the in-scope contracts and add a test that compares the exact values with the contract or a single
   source of truth. Keep it generic.
6. **F2** sweep of every owned file per plan.md (outcome first; Core commands as examples; no `.kittify/charter`
   reads; executor `.kittify/` paths only inside examples; e.g. `tasks-packages.prompt.md` ~240
   `.kittify/charter-packs/agent_profiles/`, the template's `.kittify/charter/charter.md` link).

## Constraints
ASCII only. Edit only owned files. Do not commit. Keep the prompts' step behaviour (no new steps). Preserve
anything a test pins (run the tests). Prefer tightening over growth; remove duplicated text you reconcile.
