# Open Packs Operational Readiness: scoping recommendation (22 Dec 2026)

Op 01MAFACXE68DSGRGAJDEWNG376 (RC9 dispatch, architect-alphonso), read-only. Evidence: Open Packs main c29d6da; Charter main plus the S2 lane-a/mission branches and the lifecycle-provision branch; Wayfinder main a2c93a2; Core PR #8446 body.

**Squad.** Three subagents of this session, each loaded with a profile: an architect lens (architect-alphonso: #459 and the #412 family), a curator lens (curator-carla: #164, #426, #469, #473 and the distribution issues) and an opposed lens (reviewer-renata: checked each issue's premise and argued for doing less).
- They ran in parallel, on the same model, in separate contexts, and none saw another's output. That makes them independent of each other's conclusions, but not independent reviewers.
- I reconciled where they disagreed (noted below) and spot-checked the deciding facts myself.

Full reports:
- `architect-report.md`, `curator-report.md` and `opposed-report.md`, in the scratchpad.

## Facts that shape the slices
- **S2 has no PR and no ADR yet.** No S2 PR is open. ADR-0095 is unwritten (WP06 has not started). WP05–08 are planned.
  - Lane a already carries the 2.0 schema, `drg-fragment`, the optional `pack_level` label (≤64 characters), the override forms and a migration script.
- **S2 changes no outcome inside Open Packs.** Open Packs has no same-id redefinition across 784 artefacts. No pack has `overrides` or `parent_pack`, and the 8 preset ids are distinct. The break falls on consumers' own packs, and the docs must explain it.
- **S4 now sits on Core 4.0.0's qualification path.** The Operator ruled on Core #8410 that S4 is qualified together with the Charter RC that carries S1 and S2. Anything added to S4 widens that qualification.
- **Released Core rc9 still has the old charter commands.** It still ships `charter activate/fetch/new/validate/generate/…` (checked locally). Saving Grace is merged in Core but not released. For today's consumer, the #426 command text is therefore not yet wrong.
- **#8446 is not ready to describe.** Core #8446 is a draft, labelled "rc10 minimum, no release".
- **The lifecycle provision changes the shape #470 assumed.** Charter #434 is the issue and #845 its draft PR. The provision replaces the step-level `submachine` with a mission-type-level `work_package_lifecycle`. It adds step `transitions` with guards, `work_package_moves`, `completes_when`, a terminal `outcome` and cross-pack references.
  - So #470's premise and #467's `code_producing` are superseded by the provision's design.
- **`requires_substantive_spec` is in the contract,** but only software-dev and research declare it (checked). #468's premise ("the only type without it") is false: plan, qa, cave-dev and documentation lack it too.
- **Charter #773 is closed by #843.** Proving the upstream release moved to Wayfinder KD10, which "waits". Charter #835 says nothing marks a pack as an upstream release, so #23 must not promise that proof.

## Proposed slices

| # | Unit | Outcome | Issues | Can start | Lands |
|---|---|---|---|---|---|
| **S4** | Mission | The packs compose under Charter S2: 19 descriptors at 2.0 (10 at 1.0, 9 undeclared), `drg-fragment`, the level house rule and level checks retired, the tier/level docs (~8) rewritten, the aggregator renamed, the #379 id rename, the lock pinned to the S1+S2 RC. **S4 carries nothing else.** | #459 (+#379) | Now: the name proposal, a docs draft, a fixture plan. The branch work starts when S2 opens a PR or freezes WP05–08 | Right after Charter tags the S1+S2 RC; release qualification uses that RC |
| **B1** | Op | Remove the demonstrably wrong guidance that is safe under rc9 and rc10. Remove the reads of inert `.kittify/charter` and move hard-coded severity out of step prompts (`analyze.prompt.md:24,86,235,418`; `internal/procedures/issue-to-mission-delivery.procedure.yaml:13`). Narrow the analyze exemption in `tests/ci/test_step_prompt_content.py:33-38`. Stop calling `charter pack validate` the validity check (author-a-charter-pack.md:18,195; use-a-charter-pack.md:15; artefacts/index.md:17; overview.md:47; docsite-design.md:123; plus #282 item 2). Reword the mark-status advice from #236 | #164, #426 (validity part), #469 (#236 item) | Now | Before S4, to keep `use-a-charter-pack.md` conflict-free |
| **B2** | Mission | Step guidance states outcomes. 28 bootstrap substeps (`command: spec-kitty charter context …`): drop `command` or keep it as an example (decision 3). Sweep the retired `spec-kitty charter …` subcommands (162 occurrences, 58 files; not `charter.prompt.md`, which is #466). Commands may appear only as examples. Add a zero-baseline rule adapted from `check_vocabulary.py` | #469, #426 (sweep) | Prepare now | After the Core release that removes the commands, and after S4 (shared files) |
| **B3** | Op | `tasks-finalize`, `tasks` and `analyze` describe coverage by the Mission Type's declared `requirement_kinds` (gated/reported/untracked, and the no-kinds notice). Name the new `parsed_spec_ids` keys only once Core ships them | #473 | The outcome-only wording now (true since v0.3.0) | The key shape after #8446 merges, ideally once released (rc10) |
| **C1** | Op | Definition content that is expressible today, with no new field. Mark documentation's `generate` output `blocking`. Set `requires_substantive_spec` where the authors intend it (decision 5). Confirm `writing` as the documentation type's home. Propose: close #468; narrow #467 to the no-field items; correct the #470 and #472 premises (ADR-0089, no research lifecycle exists) | #467, #468 | Now | Any time; not a gate |
| **C2** | Mission (prepared, not shipped) | Representative definitions that reference the WP lifecycle (`software-dev` first; then `qa` and `cave-dev`, which already depend on foundation). Feeds Core's receiving-side work as the Crossroads disposition describes. #472 decided here: rows or events, and whether to ship the first executable asset | #470, #472, (#412 parent) | Drafting against the #845 branch is allowed | Only after a Charter release carries the provision **and** a Core release consumes it (standing rule: do not ship a lifecycle before a released consumer reads it) |
| **D1** | Op | A release versioning and cadence policy: repo version vs `pack_version`, RCs (the workflow rejects them today), cadence tied to Charter releases. Must not become an S4 gate, but should exist when S4's breaking release is numbered | #458 | Now | Before S4 is tagged |
| **D2** | Op | A consumer verification guide for today's digests: release `.sha256` = ghcr layer digest, and `tree_digest`, with a versioned recipe. Drop the docsite checksum (retiring under #254). No upstream-provenance claim. Fix the neutrality defect at `use-a-charter-pack.md:116` | #23 | After B1/S4 touch `use-a-charter-pack.md` | Any time |
| **D3** | Mission (parked) | Release-side per-asset checksums and a per-pack SBOM. They must be release files, because Charter's asset schema forbids extra fields | #461 | Reopen trigger: the first shipped executable asset (C2/#472) or a consumer that verifies assets | Not a 4.0.0 prerequisite |

**Sequencing:**
1. Now: B1, C1, D1 and B3's outcome wording, run in parallel as Ops; S4 prepares naming and docs.
2. The Charter S1+S2 RC tags, then S4 lands and is qualified.
3. Then D2.
4. A Core release removes the commands, then B2.
5. A Charter provision release and its Core consumption arrive, then C2 ships and D3 is reconsidered.

## Where the lenses disagreed, and the call
- **B as one Mission (curator) or small Ops (opposed).** I split it. B1 is an Op for the items that are wrong today. B2 is a Mission timed to the Core release, because sweeping commands rc9 still ships would mislead current consumers.
- **#468: close at once (opposed) or after the `blocking` fix (architect).** Close after C1.
- **#467: fold into #470 (opposed) or partly do it now (architect).** Narrow it to C1's no-field items; the `code_producing` need is carried by #470/C2.

## Related issues found
- **Same class, inside the slices:** #282 item 2 (B1); #236 (closed into #469); #379 (absorbed into #459).
- **Adjacent, kept separate:**
  - #466 (the charter step's elicitation; holds the largest retired-command file);
  - #223 (optional ride-along in B2);
  - #232;
  - #231 (blocked on Core);
  - glossary: #435, #431, #305;
  - neutrality: #273, #274, #272;
  - #239 (research source-register path, which #472 depends on);
  - #433 (publication approval);
  - #453, #427, #180;
  - #254 (doc-kitty pages, which retire the docsite checksum).
- **Untracked gaps (proposed new issues, for the triagers):**
  - the `/spec-kitty.<cmd>` slash form, 71 occurrences in 31 files (RC9 uses `spec-kitty-<cmd>`);
  - the foundation glossary still defines retired Core machinery (`spec-kitty-core.glossary.yaml:659-673,1023`);
  - `.kittify/charter-packs/`, 17 occurrences;
  - Open Packs attests none of its own releases.
- **Stale issue text:**
  - #459's `.agents/skills/spec-kitty.tasks-packages/SKILL.md:276` no longer exists;
  - #164's title path is stale;
  - #23 cites #773, which is closed (the proof question moved to KD10);
  - #470 and #412 cite `submachine`.

## Retain / adapt / retire
- **Retain:**
  - `release.yml`: reproducible archives, `.sha256`, the tree-digest sidecar, the registration index, the same bytes on ghcr;
  - ADR 2026-10-20-1, "Which digest proves what" (fix the stale `:75`);
  - DIRECTIVE_018 and the lockstep CHANGELOG practice, as the basis for D1;
  - `foundation/lifecycles/work-package.lifecycle.yaml` and `guards/`, kept complete for C2;
  - the analyze step's own CRITICAL/HIGH scale for its report;
  - `check_vocabulary.py`, the ratchet pattern.
- **Adapt:**
  - `registration_index.py`, which requires `pack_level` (S4);
  - `charter_service_check.py`, whose level staging moves to the dependency closure;
  - `built-in.source.yaml`, whose text is stale ("Core fetches");
  - `test_step_prompt_content.py`, whose scope widens;
  - the test fixtures (to 2.0);
  - #23 and #467, narrowed.
- **Retire:**
  - the "re-declared at another level" house rule (`validate_pack_schemas.py:1185-1216` and its tests);
  - the tier/level docs;
  - the `code_producing` proposal;
  - `submachine` framing;
  - `checksums.json` and the docsite-checksum parts of #23.
  - ADR 2026-07-18-3 is still "Proposed"; supersede or withdraw it in D1/D2.

## Qualification journeys
- **S4:** register the renamed aggregator, plus a consumer pack, on the **actual** Charter S1+S2 RC service. Show the following:
  - activation and an effective read work through dependency closure;
  - a consumer's bare same-id redefinition is refused, and the explicit override accepted;
  - Core rc10 runs a software-dev Mission end to end against that composition (Core #8410's journey).
  - Schema validity alone does not count.
- **B1/B2/B3:** on that same composition, run an analyze step, a tasks-finalize step and an implement step under three conditions: with a provider, with direct Charter consultation, and ungoverned. Show the following:
  - no step points at a path or command that does not exist;
  - severity comes from the governance material;
  - B3's coverage wording matches what `finalize-tasks --json` prints.
- **C1:** a documentation Mission is refused completion without generated docs.
- **C2:** deferred. Core's receiving side exercises the definitions: unfamiliar graphs, rework, guard refusal.
- **D2:** a clean-room consumer follows the guide and recomputes each digest from a published release.
- **Available now:** technical evidence only (pack-doctor and service reads on rc.7). No consumer journey is possible until the S1+S2 RC and Core rc10 exist.

## Decisions for the Operator / Architect
1. **The aggregator's new name.**
   - Proposed criteria: no tier or authority connotation; no clash with Core, Charter or glossary terms; it describes a default selection; it is stable as an archive and ghcr package name.
   - Also: keep or replace its synthetic `pack_id`, which collides with Charter's example `built-in` fixture.
   - Unverified: whether kitty-stack or Core rc9 resolve `built-in` by name or path.
2. **S4's version number** (0.4.0 or 1.0.0), and whether release candidates are published. D1 records the rule.
3. **The 28 substep `command:` fields: drop them, or keep them as examples?** The contract makes `command` optional and has `guidance`. Core main carries substeps without interpreting them (not checked on a release). The curator lens recommends dropping them.
4. **When retired-command text goes.** May #426 split into "validity claim now" (B1) and "command sweep after the Core release" (B2)?
5. **`requires_substantive_spec` on qa and cave-dev (and plan).** Under #8446 this starts blocking `setup-plan` without a populated gated row, which changes behaviour for consumers.
6. **#473:** accept the outcome-only wording now, holding Core's JSON key layout until #8446 is released?
7. **#472, at C2:** check the CSV rows or Core's events, and whether Open Packs ships its first executable asset (asset trust is Charter #157, still open).
8. **`pack_level` labels in S4:** keep them as display labels, or drop them? This also sets what the release index's `level` field becomes.

## Questions for other sessions (via the dispatcher)
- **S2:**
  - Which branch is canonical, and when will a draft PR open?
  - Will ADR-0095 land before the tag?
  - Do WP05–08 add any further descriptor change?
  - Is a descriptor with no `pack_level` accepted?
  - Does the lifecycle provision ride the same RC?
  - Will the release name `built-in` pack ids?
- **Clockwork follow-up:** does Core (released and main) execute or only render substep `command:` fields? This bears on decision 3.
- **Triage session:** it holds the proposed closures (#468), narrowings (#467, #23, #426), premise corrections (#470, #472, #164 title) and the four untracked gaps. Labels and closures stay with it.

No product change, issue edit or push was made.
