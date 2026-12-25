# Mission Specification: analysis-research, a generic Analysis and research pack with research-inquiry

**Mission:** `analysis-research-generic-base-01MAP5BT` - **Mission type:** software-dev (pack content) - **Target:** `main`

**Sources of intent.** These are the Operator's rulings of 25 Dec 2026, relayed by the Custodian Lab dispatcher:

- **The commission.** "Author research-inquiry as a Mission Type that Core can actually execute ... The method decides ... No software-development vocabulary or assumptions ... Asset guards must be deterministic, bounded and fail closed ... No Core changes, and no release prerequisite."
- **Q1-Q4.**
  - "Existing pack: planning-analysis ... is the 'planning-analysis' pack sufficiently generic ...? If not: propose a new split".
  - "Keep as a presence check".
  - "A. Explicit key, passed in through generic parameters".
  - "Keep the specimen's conventions".
- **Structure.** "robbie moves to the generic pack, the software variation extends the generic pack ... pull renata up to the generic level ... Author the two templates".
- **v2.**
  - D1 "(b) Specializations instead".
  - D2 "(b) Keep the enhancer out of default".
  - "Do not move human-in-charge. This new pack depends on 'foundation'". D4 and D5 were approved.
  - "Inverse the dependency, move artefacts as needed".
- **v3.**
  - R1 "Keep in default, gated by applicability".
  - R2 "planning-analysis".
  - R3 "Keep in foundation; generalise there".
  - R4 "(c) Move to planning-analysis".
  - R5: mitigation by release note.

The research record is in `research/`: the grounding, proposals v2 and v3, and the profile drafts and their reviews.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Run research without software assumptions (Priority: P1)

A team that does a research inquiry, a policy analysis or another non-software undertaking adopts `analysis-research`. It gets:

- the runnable `research-inquiry` Mission Type, with its lifecycle and guards;
- a generic researcher (`researcher-robbie`) and a generic reviewer (`reviewer-renata`) who can hold an opposed stance;
- generic research method guidance.

Nothing in it assumes code, repositories or software delivery.

**Independent test:** register `foundation` and `analysis-research` alone on Charter rc.10. Then:

1. pack-doctor passes;
2. the running service composes them and serves the `research-inquiry` read with its lifecycle edges, guards, moves and completion;
3. selecting the roles `researcher` and `reviewer` answers the generic profiles.

**Acceptance scenarios:**
1. **Given** a closure of foundation and analysis-research, **when** role `reviewer` is selected for research-inquiry's challenge step, **then** `reviewer-renata` answers, with no software modes or doctrine.
2. **Given** a line of inquiry whose evidence note has no `source:` line, **when** `evidence-cited` runs under guard/1, **then** it exits 1 (fail), and it exits 2 when `details.inquiry_workspace` is absent.

### User Story 2 - Software projects keep their code reviewer and researcher (Priority: P1)

A software project takes `general-purpose`. Where its environment states `medium: source-code`, role `reviewer` answers the software reviewer specialization (planning-analysis). That specialization carries today's code-review identity, modes, capabilities, directives, tactics and procedure. Role `researcher` likewise answers the software researcher specialization.

**Independent test:** selection under an activation over general-purpose:

- with `env=medium:source-code`, it answers the specializations;
- with `env=medium:human-facing-text`, or with nothing stated, it answers the generic roots.

**Acceptance scenarios:**
1. **Given** general-purpose and `medium: source-code`, **when** `reviewer` is selected, **then** the software reviewer answers, carrying today's 8 directives and 7 tactics.
2. **Given** general-purpose and no `medium` stated, **when** `reviewer` is selected, **then** the generic `reviewer-renata` answers. This is documented as the R5 risk.

### User Story 3 - Existing consumers migrate by following the Breaking notes (Priority: P2)

A consumer that names `planning-analysis::researcher-robbie`, `foundation::reviewer-renata`, a moved procedure or tactic, or foundation's `research` Mission Type follows the changelog's "What to do" to re-qualify ids and register `analysis-research`. In-flight research Missions are covered in the notes.

### Edge Cases

- **A research-inquiry Mission with zero lines of inquiry** is legitimate: every `completes_when` holds vacuously.
- **A guard request without its keys, too large or symlinked** exits 2, so it fails closed.
- **An activation that pins `reviewer` to `reviewer-renata`** still sees its specializations, ranked by applicability (ADR-0078).
- **Foundation alone** answers `reviewer` with the fallback profile.

## Requirements *(mandatory)*

### Functional Requirements

| ID | Title | User Story | Priority | Status | Delivery | No-op passable? |
|----|-------|------------|----------|--------|----------|-----------------|
| FR-001 | New pack analysis-research | As a research team, I want a generic pack `analysis-research` (new ULID, depends on foundation, member of general-purpose) so that research and analysis have a home free of software assumptions. | High | Open | build | no |
| FR-002 | research-inquiry inside analysis-research | As Core's rebuild, I want the research-inquiry Mission Type, lifecycle, two guards and two assets inside analysis-research, with moves, completion and transitions as authored, so that I can run a method-faithful definition. | High | Open | build | no |
| FR-003 | Generic reviewer-renata | As a research team, I want `reviewer-renata` moved to analysis-research in a generic form (any work product; opposed review; independence from the work's author) so that it serves a challenge step. | High | Open | build | no |
| FR-004 | Generic researcher-robbie | As a research team, I want `researcher-robbie` moved to analysis-research in a generic form so that research is not framed as technology evaluation. | High | Open | build | no |
| FR-005 | Software specializations | As a software project, I want software reviewer and researcher specializations in planning-analysis (`specializes_from` the generic roots, own identity, today's content, applicability `foundation::medium` `source-code`) so that I keep today's code review and research. | High | Open | build | no |
| FR-006 | Generic method artefacts move | As a research team, I want spike-timebox-policy (with the anti-patterns it rejects), analysis-extract-before-interpret, domain-aware-decision-interview and the generic anti-patterns moved to analysis-research with software examples replaced, ids kept. | High | Open | build | no |
| FR-007 | opposed-review tactic | As an opposed reviewer, I want a tactic for one reviewer taking the stance against one finding so that the method is guidance, not only prompt text. | Medium | Open | build | no |
| FR-008 | Two templates | As a researcher, I want the lightweight-prestudy and risk-identification-assessment templates authored as files, not graph-only nodes. | Medium | Open | build | no |
| FR-009 | Generalise review-intent-and-risk-first in foundation | As a generic reviewer, I want review-intent-and-risk-first's examples and categories generalised where it is (foundation) so that it serves any work product. | Medium | Open | build | no |
| FR-010 | research Mission Type moves | As the Operator, I want foundation's `research` Mission Type moved to planning-analysis, with general-purpose `default` still activating it, so that foundation carries no research type with software assumptions. | High | Open | build | no |
| FR-011 | Dependency direction and references | As a pack consumer, I want planning-analysis to depend on analysis-research, and every reference to a moved artefact re-qualified, so that every pack composes. | High | Open | build | no |
| FR-012 | Versions, changelog and Breaking notes | As a consumer, I want the lockstep bumps (members 5.0.0, general-purpose 7.0.0), range widening, and a Breaking section with "What to do" (moves, research type, R5 risk, in-flight research Missions) so that I can migrate. | High | Open | build | no |
| FR-013 | Charter needs recorded | As the Charter owner, I want what the method needs and Charter cannot express recorded on #879-#884, and left out of the definition. | Medium | Open | folded | yes |

### Non-Functional Requirements

| ID | Title | Requirement | Category | Priority | Status |
|----|-------|-------------|----------|----------|--------|
| NFR-001 | Charter rc.10 validity | pack-doctor rc.10 reports 0 violations over every pack; the running rc.10 service composes and registers every pack; every invalid fixture is refused as before. | Reliability | High | Open |
| NFR-002 | Guards bounded and deterministic | Each guard reads at most one file or 200 reviews of at most 1 MiB, uses no network and a 30 s limit, and exits 2 on anything unreadable. | Security | High | Open |
| NFR-003 | No software vocabulary in analysis-research | The pack's content names no code, repository, PR, test-as-code, build or implementation concept, except the guard/1 protocol key `repository_root`. | Usability | High | Open |
| NFR-004 | Repository gates | The schema pass, digests, generated pages, vocabulary, links, docs freshness and the test suite are all green. | Reliability | High | Open |

### Constraints

| ID | Title | Constraint | Category | Priority | Status |
|----|-------|------------|----------|----------|--------|
| C-001 | No Core changes | No change to Spec Kitty Core, and no release prerequisite. | Technical | High | Open |
| C-002 | Not executed by Core | The PR states that research-inquiry is authored and validated, not executed by Core. | Business | High | Open |
| C-003 | Method decides | Where Charter cannot express a method need, leave it out and record it on the Charter issue; never approximate it. | Technical | High | Open |
| C-004 | Ids kept | Moved artefacts keep their ids; pack_ids are never re-minted; the new pack's ULID is minted once. | Technical | High | Open |
| C-005 | Landing | A draft PR, marked ready when green, goes to Cloud Kitty's Open Packs lander through the dispatcher; the Operator merges. The 0.5.0 release PR follows. | Business | High | Open |

### Key Entities

- **Pack `analysis-research`:** a new ULID; depends on `foundation`; a member of `general-purpose`.
- **Mission Type `research-inquiry`:** its lifecycle `research-inquiry` (proposed, investigating, challenged, accepted/complete, rejected/complete-negative); its guards `evidence-cited` and `opposed-review-recorded`; its guard/1 key `details.inquiry_workspace`.
- **Profiles:** the generic roots `reviewer-renata` and `researcher-robbie`; their software specializations in planning-analysis.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001:** pack-doctor rc.10 reports 0 violations, and the rc.10 service composes and registers all 21 packs.
- **SC-002:** The rc.10 service's read of `research-inquiry` serves 5 states, 6 edges with guards on 3, moves on 2 steps, and `completes_when` on 3 steps.
- **SC-003:** Role selection answers the generic roots without `medium: source-code`, and the specializations with it, verified against the running rc.10 service.
- **SC-004:** The test suite passes, and the new tests pin the definition and the guards' verdicts.
