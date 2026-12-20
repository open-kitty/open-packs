# Operation Forward Bearings: open-packs findings (2026-12-20)

**Status.** This is research advice for the Custodian Lab dispatcher
(dispatcher Op `01MA96N88CATPBWYS4QZTM3R8W`). It decides nothing: rulings are
the Architect's and the Operator's. No issue, PR, label or milestone was
touched. PR #429 and the standing triage of this repository belong to the
Cloud Kitty environment and are left alone.

**Pins.**
- open-packs `main` `aa0022e`
- Wayfinder `main` `01ab24c`; PR #97 head `e6b69e7` was read for overlap only
- Charter is known only through `git ls-remote`, issue text and PR #429

**How this was produced (disclosure).**
- Spec Kitty 4.0.0rc9 refuses this repository: "This project was last
  upgraded by Spec Kitty 3.2.5; this CLI works only on projects at 3.2.7 or
  later". Both `spec-kitty charter context --action research` and
  `spec-kitty dispatch … --profile researcher-robbie` refused.
- **No Op was opened and no Op record exists for this work.** I did not
  upgrade or reinitialise the project.
- The work ran ad hoc. I read the charter (`.kittify/charter/charter.md`) and
  the procedures at `89c55035`, and wrote the synthesis.
- Three read-only subagents did the research:
  - recovering the Clear Bearings traces;
  - tracing the Saving Grace relocation;
  - checking the consumer journeys.
- A fourth subagent was the opposed lens; its outcome is in
  [Opposed lens](#opposed-lens-and-what-it-changed).
- Claims the recommendations rest on were checked against the tree and are
  marked **checked**.

Labels: **[O]** observed, **[I]** inferred, **[C]** claimed by an issue or PR
and not verified.

## Bottom line

For Core 4.0.0, **Open Packs needs no substantial intervention** beyond keeping
its Charter qualification honest (R2). This holds provided a released Charter
can read foundation and writing as they stand. The consequential work is
elsewhere:

- settling how this repository is governed by the released instrument (R1);
- making the one mission type the 4.0.0 journey runs self-sufficient before
  Core stops inferring its behaviour (R3);
- making sure the material Core's Saving Grace cut deletes has a recipient
  (R4).

Everything else is ordinary backlog for the triage owner.

---

## Recommendations (in order)

### R1. Rule once on how open-packs is governed by the released instrument

- **Need.** RC9 refuses this repository because of its 3.2.5 project stamp.
  - #432's Mission ran "by hand".
  - This commission could not open an Op.
  - The house rule "choose the unit first … no Op records after the fact"
    cannot be honoured here. Neither can the repository's own procedures
    (semi-auto-delivery, cloud-session-dispatch, mission-wrap-up-sequence),
    which assume a working `spec-kitty dispatch` and `profile-invocation
    complete`.
  - #278 (stale `.kittify/memory` advice) belongs to the same unmanaged state.
  - [O] The refusal text was reproduced twice in this session.
- **Intended outcome.** One Operator ruling, taking one of two routes:
  - **Bring the project to an RC9-readable state.** The refusal names the
    route: 3.2.7 first, `spec-kitty upgrade`, commit, then RC9.
  - **Declare that Ops and Missions here run ad hoc**, with a disclosed record
    form.

  Either route is coherent; the current state is neither.
- **Architectural rationale.** The charter says this repository "aligns to the
  charter, not to core". The Core project stamp is therefore a tooling matter,
  not an alignment matter, and upgrading it does not re-couple packs to Core.
  Governed Ops are the house's unit of accountability (DIRECTIVE_056: the Op
  serves provenance, and a hand-written record that only imitates one does
  not).
- **Dependencies.** None external. This is not a 4.0.0 matter.
- **Consequence of deferral.** Every later recommendation is executed
  ungoverned, or governed only on paper. The provenance the procedures promise
  stays a claim.
- **Mode / timing.** Qualification (of the repository's own tooling).
  **Immediate**; it is the cheapest item in the set.

### R2. Keep the packs-to-Charter qualification honest; pair a release only when Charter has a final one

- **Need.** CI is the only place packs are proven against Charter, and two
  things weaken it:
  - **Proofs can be skipped silently.** #362 records that CI does not fail
    when the RealPackDoctor proofs are skipped. A check that can pass
    vacuously qualifies nothing.
  - **No Open Packs release has been proven against a Charter release.**
    - `charter.lock.yaml` pins Charter `main` `68ec4a5f` with
      `release_tag: ""` (checked).
    - PR #429 moves the pin to `service-v0.1.0-rc.6`, a pre-release.
    - Only rc pre-releases of Charter exist.
    - v0.2.1 was proven against a `main` pin.
    - #432 has since changed the foundation step prompts and templates.
- **Intended outcome.**
  - **Now:** #362 fixed, so that a skipped proof fails the job.
  - **When Charter publishes its first final `service-v*` release:** the pin
    moves to it, and the next Open Packs release is cut through the existing
    `release.yml` gate, naming the Charter release it was proven against
    (#294's remaining criterion). #419 (v0.2.0 tagged, never published) is
    tidied at the same time.
  - **Deferred until Q7 is ruled:** a check that Charter *serves* the
    workflow surface (mission types, steps, templates), and any "named
    pairing" for 4.0.0 qualification.
- **Architectural rationale.**
  - ADR-0007's release condition "a Charter release that reads the packs it is
    released with" is **Charter's** condition.
  - ADR-0011 §5 (A2, Proposed) gates 4.0.0 on a released Charter, not on a
    published Open Packs release.
  - Wayfinder Q7 leaves "exact baseline selection and publication" to the
    Architect.

  Open Packs' part is therefore to stay readable by Charter releases, not to
  pre-qualify Core's reader, which is not yet written.
- **Dependencies.**
  - PR #429 (the other environment's).
  - A final Charter release, and Charter's contract version (D-11).
  - #287, #294, #362, #419.
- **Consequence of deferral.** If #362 is left, the green status that every
  later qualification will cite can be vacuous. Release pairing has no cost
  while Charter has no final release.
- **Mode / timing.** Qualification. **Immediate** for #362. **Subsequent** for
  the release, triggered by Charter's final release. **Deliberately deferred**
  for the served-surface check.

### R3. Make software-dev's definition self-sufficient before Core stops inferring it by name

- **Need.** Core's Saving Grace reader (Core #8316) is to stop inferring
  behaviour from mission-type names. The definitions do not yet declare what
  Core inferred.
  - #412 items 1–3: code-producing behaviour, the substantive-spec
    requirement and completion checks. Clear Bearings kept #412 as its
    keystone, with items 1–3 able to "proceed here".
  - Only `qa` has run end to end on the new reader [C, #412].
  - The software-dev step prompts still read the inert
    `.kittify/charter/charter.md`, against the Operator's F2 ruling of 19 Dec
    on #164 ("outcomes first … reads of inert `.kittify` paths are removed").
    They are `analyze.prompt.md:24` (checked: it calls it "non-negotiable"
    and conflicts "automatically CRITICAL"), `charter.prompt.md`,
    `implement.prompt.md` and `tasks-packages.prompt.md` (checked by grep).
  - #432's guard exempts `analyze.prompt.md` and `charter.prompt.md`
    (`tests/ci/test_step_prompt_content.py:37-38`).
  - The software-dev and plan prompts name `spk-practice-bulk-edit` and
    `spk-practice-show-me`, which no pack defines (checked, 5 files).
- **Intended outcome.**
  - The software-dev mission type, which is the one the governed 4.0.0
    journey runs, declares what a reader needs (#412 items 1–3). Where a field
    is missing from Charter's mission-type schema, it goes to Charter as a
    schema request, per the Clear Bearings ruling on #37.
  - Its step prompts make no inert `.kittify` reads and name no dangling
    skills.
  - The guard's exemptions are removed.
- **Not part of this.** These stay ordinary Ops for the triage owner, off the
  4.0.0 path:
  - the wider F2 sweep (84 files under `packs/` contain `spec-kitty charter`,
    checked; a census, not a defect count; Wayfinder D-8);
  - the other five mission types;
  - #427, #164's remainder, #168, #223, #231 and #236.
- **Architectural rationale.**
  - ADR-0007 §§1–2: Core executes a definition it is given. A definition that
    works only because the executor recognises its name is Core's knowledge
    disguised as pack content.
  - Charter ADR-0089 (Accepted 18 Dec) has the mission type reference its
    lifecycle; #412 is the Open Packs side.
- **Dependencies.**
  - Core #8316 and the timing of its removal of name-keyed inference.
  - The Charter schema.
  - #412 item 5 (`submachine`) stays held for Wayfinder roadmap §8.
- **Consequence of deferral.** When Core drops its name tables, software-dev
  can silently lose behaviour (the code-producing gates and the spec
  requirement), and its prompts direct agents to files that no longer
  govern. This happens in the very journey the 4.0.0 gate exercises.
- **Mode / timing.** Implementation, as one small Op or Mission, **immediate**,
  sequenced with Core #8316. If Core keeps its name tables through 4.0.0, this
  becomes subsequent.

### R4. Ask Core's Saving Grace cut to hand over an inventory of what it deletes; Open Packs receives

- **Need.** Saving Grace step 1 deletes Core's `src/charter` (Wayfinder
  `docs/research/governance-responsibility-transfer-2026-12/proposal.md`
  §9.5). Line 309 (B2) of that proposal sends "independently useful skills and
  templates into packs" (§4.10), and B5 sends the interview procedure to Open
  Packs. The proposal says this is "not verified per file". No open-packs
  issue tracks:
  - the `adversarial-squad` skill (only the procedure is in foundation);
  - the `spk-practice-*` and `spk-meta-*` skills;
  - the templates under `architecture/`, `diagrams/`, `guides/` and
    `triage/` (`packs/architecture/templates/` holds one file, checked).

  [O for the open-packs side; C for Core's tree, which was not read.]
  - Glossary: Wayfinder places the glossary pipeline in Core (proposal §2.1).
    The Operator rounds relayed in #431 retire it. The conflict and drift
    checks have no destination.
- **Intended outcome.** Core's Saving Grace Mission produces, as an exit
  artefact at its base SHA, one table of the retiring offering material. Each
  row is classified as one of:
  - disappears;
  - the guarantee stays and the implementation goes;
  - moves elsewhere (naming where);
  - stays but needs qualifying.

  Open Packs then receives the kept items through ordinary issues. #430 and
  #431 already exist. #434's 29 relayed needs are left to this repository's
  triage owner. Several of #434's "related" pointers name issues already
  closed (#219, #222, #227, #247), so some rows may already be met.
- **Architectural rationale.**
  - ADR-0007: authoring and offering are not Core's, so Core's material needs
    a recipient.
  - The party deleting holds the tree and the read access, so it is best
    placed to inventory it.
  - Git history keeps the bytes but not the knowledge that they were meant to
    be kept (DIRECTIVE_056: preserve the guarantees, not the files).
- **Dependencies.** Core's Saving Grace Mission (its owner must accept the
  request). The glossary ruling (Architect question 4).
- **Consequence of deferral.** After the cut, recovery depends on someone
  remembering that the material existed. Shipped prompts already name two
  skills that exist nowhere in packs.
- **Mode / timing.** Investigation, owned by Core's cut. **Immediate**, before
  step 1 lands. Absorption into packs is subsequent, item by item.

---

## Considered and not recommended

- **Building the interview successor or the starter arrangement now.**
  Both are recommended in the research as Open Packs work (D-6/B5 and
  D-4/B4), but they are undecided by the Architect. The interview's guarantee
  is already recorded: G-11 at `proposal.md:185`, and the open-decisions
  entry "Establishment by interview and synthesis". Neither gates 4.0.0
  (ADR-0011 §5, B4). See Architect questions 1–3.
- **Housekeeping, for the triage owner (not recommendations):**
  - F1 not carried out: `packs/writing/policy.yaml` is absent.
  - F4 not carried out: `.agents/skills/spec-kitty.tasks-packages/SKILL.md:276`
    still names `packs/built-in/agent_profiles/`.
  - F3 is used as a label twice (#232 and #153).
  - Open Operator questions on #282 (force-with-lease under DIRECTIVE_045)
    and #153 (a dogfooding role).
  - Whether F2 reaches the `command:` fields of the bootstrap substeps.
  - Stale branches, including `ops/review-independence-trace`.
  - PR #425 (commission-by-reference, orientation, rehydration) needs a rebase
    over #432. Wayfinder left the form of that guidance to Open Packs' review.

## Capabilities to preserve

- **Pack qualification machinery:**
  - the single Charter pin with digest-checked release jars
    (`charter.lock.yaml`);
  - pack-doctor `validate --round-trip --full` and Charter composition and
    registration in CI (`scripts/ci/charter_service_check.py`,
    `charter_pack_doctor.py`);
  - tree digests (`pack_digest.py`);
  - the non-vacuity fixtures (`tests/fixtures/invalid/`).

  Fix these (#362) rather than replace them.
- **The release workflow** (`release.yml`), gated on `validate-packs.yml`:
  per-pack archives with `.sha256` and a `registration-index` (v0.2.1, 58
  assets).
- **The #432 content guard** (`tests/ci/test_step_prompt_content.py`), to be
  extended rather than exempted.
- **The house procedures in `packs/internal`.** Core no longer loads them
  (#8331), so this repository is their only home.
- **Rulings as principles:** outcomes-first step prompts (F2) and per-pack
  mutability (F1).

## Cross-repository dependencies

| Depends on | Decision / artefact | Affects |
|---|---|---|
| Charter | A final `service-v*` release; contract version (D-11) | R2 |
| Charter | Mission-type schema fields for #412 items 1–3; `submachine` (item 5) | R3 |
| Charter | ADR-0065 D3 and #773 vs B5 default registration of foundation | Architect question 1 |
| Core | Saving Grace (#8316): the reader, removal of name tables, the cut of `src/charter`, repinning off open-packs `a79c3631` [C] | R3, R4 |
| Wayfinder | ADR-0011 acceptance; D-4, D-6, Q7, Q8; roadmap §8; glossary placement (proposal §2.1 vs #431) | R2, R4, questions |
| Wayfinder PR #97 (Open Reach) | No overlap: it judges an Open Packs MCP server unjustified and proposes no pack changes | none |

## Questions for the Architect

1. **B5 vs Charter ADR-0065 D3.** Foundation declares `pack_level: built-in`,
   and built-in-level packs cannot be registered. Open Packs CI only stages
   them from disk (`charter_service_check.py`, docstring §2, checked). For
   default foundation registration, does foundation stop being built-in level,
   or does Charter admit registration of built-in packs?
2. **D-6.** Is the interview successor an Open Packs procedure that drives
   Charter's interface (the research's B5 recommendation), Charter's own
   capability, or retired?
3. **D-4 / Q8.** Is the prepared arrangement a first Charter adopts an Open
   Packs preset? If so, should it establish unscoped governance for ordinary
   work? This is the Open Door referral "for Open Packs; soon", and #406 and
   #407 frame it.
4. **Glossary.** Wayfinder keeps the glossary pipeline in Core, while the
   Operator rounds relayed in #431 retire it. Which stands, and who owns
   conflict and drift detection?
5. **The 4.0.0 baseline (Q7).** Does 4.0.0 qualification name an Open Packs
   release, and who declares which releases of the pack format, Charter and
   Core work together?

## Opposed lens and what it changed

One subagent was asked to argue that each recommendation was unnecessary,
premature, someone else's, or a 4.0.0 prerequisite by implication.

**Accepted:**
- The interview and starter-arrangement recommendation is dropped. The
  guarantee is already recorded.
- The RC9 ruling moves from last to first.
- The release pairing is narrowed to #362 now, and a release after Charter's
  final one. The served-surface check is deferred to Q7, because it would
  pre-qualify a Core reader nobody has written.
- The definitions work is narrowed to software-dev; the F2 sweep is ordinary
  Ops.
- The inventory becomes Core's exit artefact, and #434 is left to the triage
  owner.
- The "no substantial intervention" null option is now stated explicitly.
- A remark about PR #429's history is removed.

**Rejected or corrected:**
- The reviewer claimed cave-kitty's `analyze.prompt.md` also reads
  `.kittify/charter`. It does not (checked). The underlying point held for
  another reason: `implement.prompt.md` and `tasks-packages.prompt.md` do.
- The reviewer said "git history keeps copies, so it is not lost". That is
  true of the bytes, not of the intent to keep them, so R4 stays, re-owned.

## Limitations and independence

- **Not read:** the Core repository, the Charter repository and its API, and
  Core #8316 and #8331. Core and Charter facts come from Wayfinder, issue
  bodies and `git ls-remote`. Core's pin to open-packs `a79c3631` is a
  subagent reading of Core `main` that I did not re-check.
- **Relayed only:** Operator rounds 7, 9 and 10, through #430 and #431.
- **Clear Bearings left no branch, session transcript or record file.** Its
  dispositions were rebuilt from 55 issue comments posted since 15 Dec, all
  dated 19 Dec. Its rulings F1–F4 are labelled Operator rulings, not Architect
  rulings. The "Clear Bearings dispatch §3.3" and "Architect A3" cited in
  PR #429 were not found under those names; ADR-0011's A-series answers are
  the likeliest source.
- **No consumer journey was run.** Statements about what CI proves come from
  reading the workflows and scripts, and from the latest `main` run being
  green.
- **Independence was limited:**
  - The research subagents were briefed with my questions.
  - The opposed lens saw my draft, so it was anchored on it, though it changed
    four of five recommendations.
  - All agents ran on the same model family.
  - No reviewer outside this session has seen the set.
