# C2 research record: experimental lifecycle definitions for Mission Types

**What this is.** A research record of experimental Mission Type and lifecycle definitions. It is kept as citable
engineering material for Core's Undertaking II and for later qualification. It is **not** part of any shipped pack, and
nothing here is a supported production capability. The folder sits outside `packs/`, so no pack, test, script or pin
reads it. Any of these definitions works only once a Charter release carries the lifecycle provision (charter#434,
#845) **and** a Core release consumes it. Even then, moving a definition into `packs/` is a separate, deliberate
change. The Operator merged the folder on these terms on 22 Dec 2026 ("Merge the experimental lifecycle definitions
as a clearly identified research record … Do not include them in shipped packs or imply that they represent
supported production capabilities").

Prepared in Ops `01MAFGM16ZFVXBRWFM2FKN5GB4` and `01MAFJQNPJ0R2E8TJCERJTXG91` (architect-alphonso). It answers Core
#8454: Mission Types without Work Packages cannot complete today (A1–A4). The fix runs in three stages: Charter's
provision, then Core's consumption, then exercising materially different definitions. These definitions are for that
third stage.

## Layout

Each file is a whole pack file at the path it would take in a pack: `draft/<pack>/...` mirrors `packs/<pack>/...`.

| Path | What |
|---|---|
| `draft/foundation/missions/software-dev/` | (a) references `work-package`; moves on implement and review; `completes_when` |
| `draft/foundation/missions/research/` | (b) no WPs; two decision steps: evidential sufficiency (`assess-sources`) and publication authorization (`authorize-publication`); no count |
| `draft/foundation/missions/plan/` | (c) no WPs; a step named `review` that ends the Mission by a declared transition |
| `draft/writing/missions/documentation/` | (d) no WPs, no implement step, acceptance step `accept`, back-edges to `generate` |
| `draft/foundation/lifecycles/work-package.lifecycle.yaml` | the shipped lifecycle plus an optional `outcome` on `done` (`complete`) and `canceled` (`abandoned`) |
| `alternatives/research-strands/` | (e) (b) with optional per-strand WPs on a light `research-strand` lifecycle (gathering → assessed / dropped) |
| `specimens/research-executable-guard/` | a research specimen, **not proposed**: the asset-backed guard variant (see its README) |
| `validate.py`, `pack_doctor_check.sh`, `validation.txt` | the two checks and their recorded output, with commands |

The drafts copy the files at open-packs `81a242b` and add to them. Research is the exception: it also drops the event
wording, the `gate-publication-approved` substep and its `accept` step. `diff packs/<path> draft/<path>` shows
each change.

## Research: decisions, not a count (Operator, 22 Dec)

"Proceed with the decision-based lifecycle variant for now. Distinguish assessment of evidential sufficiency from
authorisation to publish … Do not introduce a mandatory source-count proxy for research adequacy."

- `assess-sources`, `role: reviewer`: are the registered sources sufficient for the research question?
  `sufficient → synthesis` or `gather_more → gathering`.
- `authorize-publication`, `role: operator`, the last step: `approve → end` or `revise → synthesis`.
- Each role is a token that the project's delegation resolves to a profile, not a named person. The `reviewer` role
  has foundation's `reviewer-renata` profile. The `operator` role is held by `human-in-charge`, "a human performs this
  work … remains accountable"; this means whoever holds publication authority, not the Operator personally. The two
  roles differ, so the assessor need not be the publisher.
- Nothing counts sources. The register stays a blocking output of `gathering`.

The executable guard variant is kept as `specimens/research-executable-guard/`. It is a future qualification scenario
for pack-provided executable assets; Charter #157 applies.

**Option 4, a possible later step, not decided and not drafted.** A count-free format check on the source register
(the required columns and allowed values #472 lists), added as a guard once the guard contract can locate a Mission's
files and Charter #157 (executable-asset trust) is settled. #472 stays open as it is.

## Mapping to Core #8454

A1: research needs hand-written events. A2: accept needs a step named `review`. A3: there is no route to an end. A4: an
`implement` step that was never issued is recorded as completed. Code locations are #8454's (Core main `fc3e5231`),
not re-read here.

| Definition | Exercises | For it to complete, a consumer must |
|---|---|---|
| (a) software-dev | Control. A4's converse: WP iteration is declared by `work_package_lifecycle` and `work_package_moves`, not by the step id `implement` | evaluate moves and `completes_when` from the definition; relate consolidation (`approved → done`, which no step declares) to the definition (K4) |
| (b) research | A1 (no events; two declared decisions), A2 (no `review`), A3, A4 (no implement) | let the authorised roles issue `sufficient`/`gather_more` and `approve`/`revise`; apply no name-keyed check to the steps still called `gathering` and `output`; treat `authorize-publication → end` as the end, with no review step, `lanes.json` or merge |
| (c) plan | A2's control: it has `review`, but ends through the declared `review → end` on `approve`; A3 | end on the declared transition; accept because the Mission reached `end`, not because a step is named `review` |
| (d) documentation | A2 (no `review`), A4 (no implement, no WPs; `generate` produces the output), A3 | as (c), with `accept → end` on `accepted`; never treat `generate` as a WP step |
| (e) research strands | A4's converse on a step not named `implement`; `completes_when` with zero WPs (ADR-0089 d5) | iterate WPs because the type references a lifecycle; hold `completes_when` when there are no strands; require no `finalize-tasks`/`lanes.json` when there are none |

## Schema fields used (Charter `origin/lifecycle` = `2caef3fc`)

| Field (schema) | Used by |
|---|---|
| `work_package_lifecycle.lifecycle` (mission-type) | (a), (e) |
| step `transitions[].{to, event}` (mission-type) | all; `to: end` in (b), (c), (d), (e) |
| step `transitions[].guard[].{ref, config}` (mission-type) | the specimen only |
| step `work_package_moves[].transition.{from, to}` (mission-type) | (a) implement, review; (e) gathering |
| step `completes_when.work_packages_in` (mission-type) | (a) review, accept; (e) gathering |
| `states[].outcome` (lifecycle) | work-package draft; research-strand |

`role` is an existing field. Not used: `add_guards`, `add_lifecycle_guards`, and anything for actions or emits. The
schema blob ids are in `validation.txt`.

## Validation

Recorded in `validation.txt`, with the commands used.

1. **JSON Schema** (jsonschema 4.26.0, draft 2020-12) against the four schemas at `2caef3fc`, plus the helper's own
   approximations of ADR-0089 d7's refusals. All files are `ok`. Six planted faults were each refused.
2. **Charter's pack-doctor**, built from `origin/lifecycle`, running `validate --round-trip --full` over foundation
   and writing with each root overlaid in scratch. Each root got stand-in wiring: graph nodes, `requires` edges and
   prompts for the two new research steps, and `accept` removed. Draft, strands and specimen each exit 0, with checks
   PACK, CLOSURE, REFERENCES, RELATIONS and ROUND_TRIP, 0 violations, and the same 17 warnings as unchanged `81a242b`.
   `remediate` rewrote no file here.
3. **Repository checks.** No repository check reads `kitty-ops/`: the pack checks and the vocabulary scan cover
   `packs/`. Locally, `check_vocabulary.py` passes and `tests/docs` and `tests/assets` are OK. `tests/ci` and
   `validate-packs.sh` cannot fetch the pinned contract from raw.githubusercontent.com in this sandbox (404), which
   says nothing about this folder.

Shipping any of this would also need:

- the two research prompts;
- the graph wiring above;
- retiring research's `accept` prompt and its scope edges;
- restamped manifests;
- prompts redrafted (#469);
- descriptors at 2.0 (S4, #459).

## Open questions

**For Charter (#845):**

1. **Observed gap, no proposal.** `guard/1`'s request keys are prose only (ADR-0054 d4), and the list has no Mission
   workspace, so no guard can locate one Mission's files. The specimen and option 4 both meet this gap.
2. A Mission without WPs has no outcome (C-004 leaves undertaking outcomes undecided), so the drafts declare no
   "abandon" route to `end`: it could not be told apart from completion. Is that intended for now?
3. `completes_when` needs `work_package_lifecycle` (d7). Types without WPs state completion with transitions and
   blocking artifacts. Is that the intended form?

**For Core's receiving side:**

- K1. How does an authorised role issue a declared event (`sufficient`, `gather_more`, `approve`, `revise`,
  `replan`, `accepted`)? `next --result` takes only `success` or `blocked`.
- K2. Does Core resolve and enforce the step's `role` through the applicable delegation? Without that, an agent could
  take a decision that belongs to someone else, which is A1's defect in another form.
- K3. `completes_when` with zero WPs must hold (e).
- K4. `approved → done` belongs to consolidation, and no step declares it. Can the Mission reach `end` while WPs are
  in `approved`? (a)
- K5. A3: once a type with no `work_package_lifecycle` reaches `end`, how is it finished (close, archive) without a
  merge or `lanes.json`?
- K6. Name-keyed behaviour (the `gathering`/`output` guards, `review` for accept, `implement` as the WP switch) must
  not apply where the definition declares its own (Crossroads disposition Q3: "No additional method-name
  specialisations").

## Unverified

- No Core run was made: what any Core build does with these definitions is not known.
- #8454's code locations and Core's behaviour come from the issue text.
- That `operator` and `reviewer` resolve through a project's delegation as described is the profiles' stated intent,
  not observed behaviour.
