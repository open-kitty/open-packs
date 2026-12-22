# C2 preparation: representative Mission Type definitions (drafts, not shipped)

**Status.** Research drafts, prepared 22 Dec 2026 in Op `01MAFGM16ZFVXBRWFM2FKN5GB4` (architect-alphonso). Nothing here
ships: the folder is outside `packs/`, and no pack, test, script or pin changes. These drafts wait for **both** a
Charter release that carries the lifecycle provision (charter#434, draft PR #845) **and** a Core release that consumes
it (Core's receiving-side work). Until then they are unsupported definitions and must not be copied into `packs/`.
Operator, 22 Dec: "We will release the ecosystem when it works."

**Purpose.** Core #8454 says Mission Types without Work Packages cannot complete today (A1–A4). The fix runs from
Charter's provision, to Core consuming it, to exercising materially different definitions. These drafts are inputs
for that third step: each shape is different on purpose, and each names what a consumer must do for it to complete.

## Layout

Each file is a whole pack file, at the path it would take in the pack (`draft/<pack>/...` mirrors `packs/<pack>/...`).

| Path | What |
|---|---|
| `draft/foundation/missions/software-dev/` | (a) references `work-package`; moves on implement and review; `completes_when` |
| `draft/foundation/missions/research/` | (b) no WPs; **Option A**: guard over the source register's rows, publication decided at an operator step |
| `draft/foundation/missions/plan/` | (c) no WPs; a step named `review` that ends the Mission by a declared transition |
| `draft/writing/missions/documentation/` | (d) no WPs, no implement step, acceptance step `accept`, back-edges to `generate` |
| `draft/foundation/lifecycles/work-package.lifecycle.yaml` | shipped lifecycle plus optional `outcome` on `done` (`complete`) and `canceled` (`abandoned`) only |
| `draft/foundation/guards/research-sources-documented.guard.yaml`, `draft/foundation/assets/research_source_register_guard.py{,.asset.yaml}` | the guard Option A needs: `guard/1`, an executable asset (stdlib Python), `config_schema` |
| `alternatives/research-option-b/` | (b) **Option B**: no executable asset; an operator decision step `assess-sources` |
| `alternatives/research-strands/` | (e) research with optional per-strand WPs on a light `research-strand` lifecycle (gathering → assessed / dropped) |
| `validate.py`, `pack_doctor_check.sh`, `validation.txt` | the two checks and their recorded output, with commands |

The drafts are copies of the files at open-packs `81a242b`, with additions only, except in research (below).
`diff packs/<path> draft/<path>` shows each change.

## Mapping to Core #8454

A1: research needs hand-written events. A2: accept needs a step named `review`. A3: no route to an end. A4: an `implement`
step that was never issued is recorded completed. Code locations are #8454's (Core main `fc3e5231`), not re-read here.

| Draft | Exercises | For it to complete, a consumer must |
|---|---|---|
| (a) software-dev | Control. A4's converse: WP iteration is declared by `work_package_lifecycle` and `work_package_moves`, not by the step id `implement` | evaluate moves and `completes_when` from the definition; relate consolidation (`approved → done`, which no step declares) to the definition (K5) |
| (b) research, Option A | A1, A2, A3, A4 (no implement step) | run the declared asset guard on `gathering → synthesis` instead of counting `source_documented` events; apply no name-keyed guard to steps still called `gathering` and `output`; let an operator issue `approve`/`revise` at `accept`; treat `accept → end` as the end with no review step, `lanes.json` or merge |
| (b') research, Option B | A1 without an executable asset, A2, A3 | as (b), with `sufficient`/`gather_more` issued at `assess-sources` instead of running a guard |
| (c) plan | A2's control: has `review`, but ends through `review → end` on `approve`, which is declared, not inferred from the name; A3 | end the Mission on the declared transition; accept it because it reached `end`, not because a step is named `review` |
| (d) documentation | A2 (no `review`), A4 (no implement, no WPs; `generate` produces the output), A3 | as (c), with `accept → end` on `accepted`; never treat `generate` as a WP step |
| (e) research strands | A4's converse on a step not named `implement`; `completes_when` with zero WPs (ADR-0089 d5) | iterate WPs because the type references a lifecycle; hold `completes_when` when there are no strands; require no `finalize-tasks`/`lanes.json` when none were made |

## Research: two options, the Operator's choice

The sources: #472 (row checks as a guard asset), the 22 Dec ruling ("Existing template, asset and guard artefact kinds
… Recover these mechanisms before proposing new ones"; capabilities "invoked by the applicable authored definition"),
and the guard and asset schemas at `2caef3fc`. No built-in guard fits: the six `builtin:` ids are Core's lane checks
(ADR-0054 d6; `guard.schema.json` `implemented_by`; `packs/foundation/guards/`).

- **Option A (drafted).** Source count: a pack guard over the register's rows, bound on the declared transition
  `gathering → synthesis`, `config: {min_sources: 3, count_statuses: [reviewed]}`, its column and enum rules taken
  from #472. Tried on the shipped template register: 3 reviewed rows pass, a floor of 4 fails, no workspace is
  indeterminate (exit 2, which blocks). Publication approval is a person's decision, so it is an operator step
  (`accept`, `role: operator`, `approve → end`, `revise → synthesis`). A guard over an approval file was rejected,
  because an agent could write that file, which is the defect hand-written events have.
  Cost: Open Packs' first executable asset, which Core does not run today (Crossroads, as #472 records) and which needs execution authority.
- **Option B.** No asset: an operator step `assess-sources` (`sufficient → synthesis`, `gather_more → gathering`), and
  `accept` as in A. Nothing in the definition checks the floor any more, which leaves it to a person's judgement.
  Its prompt is not written.

Both drop the `gate-publication-approved` substep and the event wording (spec-kitty#8454 A1; prompts are #469). The
step prompts still describe events and are not redrafted here.

## Schema fields used (Charter `origin/lifecycle` = `2caef3fc`)

| Field (schema) | Used by |
|---|---|
| `work_package_lifecycle.lifecycle` (mission-type) | (a), (e) |
| step `transitions[].{to, event, guard[].{ref, config}}` (mission-type) | all drafts; `to: end` in (b), (b'), (c), (d) |
| step `work_package_moves[].transition.{from, to}` (mission-type) | (a) implement, review; (e) gathering |
| step `completes_when.work_packages_in` (mission-type) | (a) review, accept; (e) gathering |
| `states[].outcome` (lifecycle) | work-package draft; research-strand |
| `config_schema`, `limits` (guard); `executable` (asset) | Option A, (e); on Charter main already |

`role` is an existing field; the value `operator` is new to these types. Not used: `add_guards`, `add_lifecycle_guards`,
anything for actions or emits. Schema blobs are listed in `validation.txt`.

## Validation

Recorded in `validation.txt`, with the commands used.

1. **JSON Schema** (jsonschema 4.26.0, draft 2020-12) against the four schemas at `2caef3fc`, plus the helper's own
   approximations of ADR-0089 d7's refusals. Result: all 11 files `ok`, exit 0. Six planted faults were each refused.
2. **Charter's pack-doctor**, built from `origin/lifecycle` (`git archive`, then `./gradlew :pack-doctor:packDoctorJar`),
   `validate --round-trip --full` over foundation and writing with each draft overlaid (manifests restamped in
   scratch). Result: draft, Option B and strands all exit 0 with checks PACK, CLOSURE, REFERENCES, RELATIONS and
   ROUND_TRIP, 0 violations, and the same 17 warnings as unchanged `81a242b`. `remediate` rewrote none of the
   files, so the files here are in canonical form. Planted faults (a non-edge move, a config below `minimum`) were
   refused with `artifact_schema_error`.
3. **The guard script**, run by hand on the shipped template register: pass at 3, fail at 4, indeterminate (exit 2)
   with no workspace.

Shipping would also need:

- restamped manifests;
- for Option B, an `action:research/assess-sources` node and `requires` edge (`mission_step_unlinked` without them)
  and its prompt;
- removing `action:research/output`'s scope edges that only the dropped substep used;
- prompts redrafted (#469);
- descriptors at 2.0 (S4, #459).

## Open questions

**For Charter (#845):**

1. `guard/1`'s request keys are prose (ADR-0054 d4) and name no Mission workspace. The research guard needs one; it
   reads a proposed `mission_workspace` and otherwise answers indeterminate. Crossroads' probe guard made the same
   note (`evidence_cited_guard.py`). Should the contract name the keys, with the workspace among them?
2. A Mission without WPs has no outcome (C-004 leaves undertaking outcomes undecided), so the drafts declare no
   "abandon" route to `end`: it would be indistinguishable from completion. Is that intended for now?
3. `completes_when` needs `work_package_lifecycle` (d7). For types without WPs, the drafts state completion with
   transitions, guards and blocking artifacts. Is that the intended form?

**For Core's receiving side:**

- K1. How does an operator issue a declared event (`approve`, `revise`, `gather_more`, `sufficient`, `replan`,
  `accepted`)? `next --result` takes `success` or `blocked`.
- K2. Does Core enforce `role: operator` for who may take a decision step? If not, an agent can approve, and A1's
  defect reappears in another form.
- K3. Running an asset guard: execution authority and trust (Wayfinder's executable-asset rulings) before Option A
  can work.
- K4. `completes_when` with zero WPs must hold (e).
- K5. `approved → done` is consolidation's, and no step declares it. Can the Mission reach `end` with WPs in
  `approved`?
- K6. A3: once a type with no `work_package_lifecycle` reaches `end`, how is it finished (close, archive) without
  merge or `lanes.json`?
- K7. Name-keyed behaviour (`gathering`/`output` guards, `review` for accept, `implement` as the WP switch) must not
  apply where the definition declares its own (Crossroads disposition Q3: "No additional method-name
  specialisations").

## Unverified

- The `mission_workspace` request key and the role value `operator` are proposals, not contract.
- No Core run was made: what any Core build does with these drafts is not known.
- #8454's code locations and Core's behaviour are taken from the issue text.
