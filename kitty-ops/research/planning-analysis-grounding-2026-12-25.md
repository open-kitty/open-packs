# Is `planning-analysis` generic enough outside software development? Grounding and a split proposal

Op 01MAP42HVBSDP1ZTQGC6NGT758, 25 Dec 2026. A read-only grounding squad of three in-session subagents covered:
- (a) the content's software assumptions;
- (b) dependents and coupling;
- (c) research artefacts across packs, for reuse by research-inquiry.

Evidence is at open-packs `origin/main` plus this branch. Nothing has been restructured: the Operator rules first.

## Answer: no, not as it stands

`planning-analysis` holds 31 constituents: 3 profiles, 19 anti-patterns, 1 paradigm, 5 procedures, 1 styleguide,
2 tactics and 5 file-less template nodes. Classified:

- **About 6 generic as written:** the interview anti-patterns `batch-questioning` and `terminology-policing`, among
  others.
- **About 12 generic in method but framed with software examples.** The research core:
  - `researcher-robbie`: "technology-evaluation", "Does NOT implement production code", `kitty-specs/**`;
  - `spike-timebox-policy`: "not to build production code", "throwaway branch";
  - `analysis-extract-before-interpret`: every example is code;
  - `situational-assessment`: hard `requires` edges to DIRECTIVE_001 Architectural Integrity and
    `architecture::ammerse-impact-analysis`;
  - `domain-aware-decision-interview`: "cross-check claims against code and docs";
  - the spike and interview anti-patterns.
- **About 15 software-specific:**
  - the brownfield cluster: `brownfield-onboarding`, `legacy-codebase-triage` and 5 triage anti-patterns;
  - the tracker cluster: `issue-triage-state-machine`, `planning-and-tracking` (GitHub sub-issues, gh CLI) and the
    tracker anti-patterns;
  - `vertical-skeleton-first`;
  - `planner-priti`: sprints, work packages as development units, the implementer handoff;
  - `retrospective-facilitator`: Spec Kitty retrospective infrastructure.

Adopting the pack also brings in `architecture`, `refactoring`, `testing` and `writing`. Two of those are not in its
`depends_on`: they are reached through `architecture`.

**Defects found either way:**
- The README counts 1 tactic (there are 2) and omits the 19 anti-patterns.
- The 5 templates are graph nodes with no files.

**Outside the pack.** The generic research method content is scattered. The `foundation` tactics
`dialectic-research`, `safe-to-fail-experiment`, `premortem-risk-identification` and `stopping-conditions` are generic
in method, with software examples. `writing`'s `research-citation-discipline` has generic principles beside
code-citation ones. No generic opposed-reviewer profile exists anywhere: `reviewer-renata` is a code and PR reviewer,
and not an opposed one.

## Coupling

- **Depended on by:**
  - `general-purpose`, `==4.1.0`, as one of its six lockstep members;
  - `quality-assurance`, `>=4.0,<5`: two profiles name `planning-analysis::issue-triage-state-machine` and
    `::spike-timebox-policy`;
  - `spec-kitty-internal`, `>=4.0,<5`: 14 drg edges, all to tracker and triage artefacts, `planner-priti` and
    `brownfield-onboarding`.
- No preset names its ids. They are effective by default only through `general-purpose` membership.
- Most coupling runs outward. Its own `drg/fragment.yaml` hangs scope edges on foundation's `software-dev`, `plan`
  and `research` actions, and on writing's `documentation/retrospect`.
- Outside this repository:
  - Core (src) has no reference.
  - Charter's run-the-service guide lists the member archives, and its `.kittify` names the profiles by id.
  - Ids resolve by id, so an id that is kept survives a move.
- Under Charter S2, `pack_level` is a display label. A new pack can join `general-purpose` whatever its label; the
  older "built-in depends only on built-in" rule is retired (ADR-0095).

## Options

**A. Do nothing to `planning-analysis`.** research-inquiry stays its own opt-in pack, depending on foundation only,
with its scope edges trimmed to generic targets.
- Cost: none, and nothing breaks.
- Not met: no generic "Analysis and research" offering. The research method stays scattered and software-framed.

**B. Split (recommended).**
- **New pack `analysis-research`** ("Analysis and research"):
  - a new ULID, a member of `general-purpose`, depending on `foundation` and `writing`;
  - it holds research-inquiry: its Mission Type, its lifecycle and its two guards with their assets;
  - it holds the generic research cluster moved from `planning-analysis`, ids kept, software examples replaced:
    - `researcher-robbie`, without the technology-evaluation and production-code framing;
    - `spike-timebox-policy`;
    - `analysis-extract-before-interpret`;
    - `domain-aware-decision-interview`, with "code and docs" broadened to "sources";
    - the anti-patterns `budgetless-spike`, `rationalised-outcome`, `unwritten-finding`, `batch-questioning`,
      `over-interviewing`, `terminology-policing` and `premature-decision-records`;
    - real files for the `lightweight-prestudy` and `risk-identification-assessment` templates, or both left out;
  - it adds a new generic profile for role `reviewer`, an opposed reviewer, so that research-inquiry's challenge
    step does not route to a code reviewer. Inferring: it would be a new id, not a rename of `reviewer-renata`.
- **`planning-analysis` keeps its name and pack_id** as the software-specific planning, tracking, brownfield and
  retrospective pack:
  - it keeps `planner-priti`, `retrospective-facilitator`, the brownfield and tracker clusters,
    `vertical-skeleton-first`, `planning-and-tracking` and `issue-triage-state-machine`;
  - `situational-assessment` stays with it, because of its architecture requirements.
  - Every `spec-kitty-internal` reference survives.
- **`foundation` keeps** `dialectic-research`, `safe-to-fail-experiment`, `premortem-risk-identification` and
  `stopping-conditions`. The new pack references them; re-exampling them is a separate change.
- **Where research-inquiry goes inside B.** I recommend inside `analysis-research`, which is the Operator's
  "generic Analysis and research offering". The trade-off: every `general-purpose` project then carries two
  executable guards. Core still runs them only from packs the project trusts, and only when the research-inquiry
  type is used. The alternative is to keep `research-inquiry` as an opt-in pack that depends on `analysis-research`.

**C. Split without moving `researcher-robbie`.** As B, but the profile stays in `planning-analysis` and the new pack
gets a new generic researcher profile. That means fewer prose edits (foundation, cave-kitty and qa name it "from
planning-analysis"), but two researcher profiles.

## Consequences of B (versioning, D1 policy and DIRECTIVE_018)

- **Packs:**
  - `planning-analysis` loses ids, so its major rises: 5.0.0.
  - Lockstep takes every general-purpose member to 5.0.0 (foundation, writing, testing, refactoring, architecture,
    planning-analysis) and `general-purpose` to 7.0.0, with its `==` pins rewritten and `analysis-research` added
    as the eighth member.
  - `analysis-research` starts at 5.0.0 to join the lockstep, or keeps its own version if the lockstep rule is
    amended. That is the Operator's choice.
- **`quality-assurance`:** adds `depends_on` analysis-research, since `qa-test-executor-elena` names
  `spike-timebox-policy`, and re-qualifies the reference. That is a major by the #73 precedent: 6.0.0.
- **`spec-kitty-internal`:** widens its range to `<6`. Its references stay valid. That is a minor by the 0.4.0
  precedent.
- **Prose to update:**
  - foundation's research prompts, cave-kitty and qa, which name `researcher-robbie` "from planning-analysis";
  - the READMEs, `docs/packs/index.md`, compose-packs, the glossary and organisations pages;
  - the bundle table of ADR 2026-11-11-1;
  - the `general-purpose` member list in `tests/ci/test_charter_pack_doctor.py` and every "six members" text.
- **Release:** breaking, so 0.5.0 under D1 (0.x: breaking or added bumps the minor).
- **Outside the repository:**
  - Charter's run-the-service guide lists the member archives and would need the new one (a Charter docs change).
  - Core's fetch of member archives is not checked here.

### Breaking notes (draft)

- **The generic research method moves from `planning-analysis` to a new pack, `analysis-research`**, a member of
  `general-purpose`. Moved, with ids unchanged:
  - `researcher-robbie`, `spike-timebox-policy`, `analysis-extract-before-interpret` and
    `domain-aware-decision-interview`;
  - the anti-patterns `budgetless-spike`, `rationalised-outcome`, `unwritten-finding`, `batch-questioning`,
    `over-interviewing`, `terminology-policing` and `premature-decision-records`.
  - **What to do:**
    - if you take `general-purpose`, register `analysis-research` with it: nothing else changes;
    - otherwise, replace `planning-analysis::<id>` with `analysis-research::<id>` for the moved ids, and add
      `analysis-research` to `depends_on`.
- **`planning-analysis` is now the software-specific planning, tracking and brownfield pack** (5.0.0). What it keeps
  is unchanged. **What to do:** widen `depends_on` ranges on it, and on every `general-purpose` member, to `>=5,<6`.
- **`quality-assurance` 6.0.0 depends on `analysis-research`.** **What to do:** register `analysis-research` with it.

## Questions for the Operator

1. **B, A or C?**
2. **If B, where does research-inquiry go:** inside `analysis-research` (recommended) or as an opt-in pack on top of
   it?
3. **The name `analysis-research`:** or another?
4. **The new opposed-reviewer profile.** Is a new generic profile for role `reviewer` wanted? Or does challenge
   accept `reviewer-renata`'s code-review framing for now?
5. **The template nodes.** Should the two generic file-less templates be authored, or dropped?
