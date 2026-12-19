# Tasks: Step-prompt content defects

Hand-maintained state (RC9 refuses this repository; no status events are written).

| WP | Title | Depends on | State | Review |
| --- | --- | --- | --- | --- |
| WP01 | Tasks family | - | done | changes requested (12 findings, incl. missing `dependencies`/`requirement_refs` template keys and an overstated finalize refusal, checked against core `3eb1a379`); all addressed |
| WP02 | Implement, review, accept | - | done | changes requested (12 findings, mostly F2 leftovers and the workflow-evidence record shape); 1-10 addressed, 11-12 nits accepted as is |
| WP03 | Specify and plan | - | done | changes requested (blocking: the `intake --show` example lost ticket context and packet ids, checked against core); all addressed |
| WP04 | Research, mission types, directive, procedure | - | done | changes requested (blocking: the research WP template was half-swept); all addressed |
| WP05 | Guards, digests, docs | WP01-WP04 | done | covered by the pre-PR squad |

WP prompts: `tasks/WP0N-*.md`.

## Notes

- #176's procedure leg was already on `main` (`adversarial-squad-deployment.procedure.yaml`, delegates do not
  prototype, from `d9c63a2`); this Mission adds the planning-prompt legs.
- Implementer questions settled by the coordinator: review checklists keep their own FAIL verdicts (F2's severity
  rule covers governance-alignment severity, not a step's approval criteria); mission-type `command:` fields stay
  (schema data, C-003); process headings keep "(mandatory)".
- Surfaces shared with issues outside this Mission, not claimed by it: #164 (implement/review governance sections),
  #168 (specify intake cleanup now uses `intake --clear` as the example), #231 and #236 (tasks prompts, template).
- Left for later F2 work: `software-dev/steps/charter.prompt.md` and `analyze.prompt.md` still read
  `.kittify/charter/`; the guard's closed exclusion list names them.
- Local validation: the raw download of the pinned charter contract returns 404 in this sandbox, so checks ran with
  `CHARTER_CONTRACT_DIR` pointing at a git checkout of `spec-kitty-charter@68ec4a5`.

## Pre-PR squad (three lenses: aggregate correctness, F2 and architecture, opposed)

Folded in: the finalize rule now covers the finalized metadata only, with the implement/review role hand-off as the
one later frontmatter edit (it contradicted implement step 6 and review's rejection path); #359's descriptions say
"the mission's branch" (a mission's `target_branch` is usually `main`); `ownership-map-leeway` no longer states the
all-pairs rule; leftover slash-command mandates and a severity claim in tasks-finalize; three-source guideline intros;
pack manifests restamped with the pinned charter's `pack-doctor remediate`; stronger guards (positive checks,
section-scoped workflow check, unbacked directive slugs, a self-enforcing exclusion list); a changelog entry.

Not folded in, raised with the Operator: the mission-type YAMLs' `bootstrap` substeps keep
`command: spec-kitty charter context ...` (and documentation's structural-lint `command:`), which the F2 lens reads as a
mandated mechanism. They are step-contract data, so changing them is a contract change, not prose.
Recorded, not changed: the prompts grew (outcome-first framing adds "With Spec Kitty, for example" asides).
