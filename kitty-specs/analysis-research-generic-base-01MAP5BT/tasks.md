# Work Packages: analysis-research, a generic Analysis and research pack with research-inquiry

**Inputs:** spec.md, plan.md and research/ (proposal v3 is authoritative for the design).

## Work Package WP01: The generic pack and its content (Priority: P1)

**Goal:** analysis-research exists, depends on foundation and holds the following:
- research-inquiry;
- generic reviewer-renata and researcher-robbie;
- the moved method artefacts;
- the opposed-review tactic and the two templates.

planning-analysis holds the software specializations and the research Mission Type. foundation is without reviewer-renata and research, and its review-intent-and-risk-first is generalised.

**Independent Test:** pack-doctor rc.10 passes over foundation, analysis-research and planning-analysis with their closures.
**Prompt:** `tasks/WP01-generic-pack-and-content.md`
**Requirement Refs:** FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, NFR-002, NFR-003, C-003, C-004

### Included Subtasks

- T001 Create packs/analysis-research from packs/research-inquiry (new ULID, depends on foundation, README)
- T002 Move and generalise reviewer-renata and researcher-robbie; write the software specializations in planning-analysis
- T003 Move spike-timebox-policy, analysis-extract-before-interpret, domain-aware-decision-interview and 10 anti-patterns; replace their software examples
- T004 Add the opposed-review tactic and the two templates
- T005 Move foundation's research Mission Type to planning-analysis; generalise review-intent-and-risk-first in foundation
- T006 Re-home the graph edges; set the versions of foundation, planning-analysis and analysis-research

### Dependencies

- None.

## Work Package WP02: Dependents, versions, docs and validation (Priority: P1)

**Goal:**
- every other pack composes with the new layout;
- the lockstep versions and the general-purpose membership are set;
- docs and the changelog Breaking notes are written;
- everything is validated on rc.10.

**Independent Test:**
- validate-packs, charter_pack_doctor and charter_service_check against the rc.10 jars;
- the selection check with and without medium: source-code;
- the test suite.

**Prompt:** `tasks/WP02-dependents-versions-docs-validation.md`
**Requirement Refs:** FR-011, FR-012, FR-013, NFR-001, NFR-004, C-001, C-002, C-005

### Included Subtasks

- T007 Widen ranges and re-qualify references in every other pack
- T008 general-purpose: add the member, pin ==5.0.0, set version 7.0.0; lockstep members at 5.0.0
- T009 Regenerate manifests, digests and pages; update the READMEs and docs
- T010 Changelog: Added and Breaking sections with What to do (R4 in-flight research Missions, R5 risk)
- T011 Validate on rc.10 (pack-doctor, service, selection, research-inquiry read); tests

### Dependencies

- Depends on WP01.
