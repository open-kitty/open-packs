# Implementation Plan: analysis-research, a generic Analysis and research pack with research-inquiry

**Mission:** `analysis-research-generic-base-01MAP5BT` - **Spec:** `spec.md` - **Research:** `research/` (grounding, proposals v2 and v3, profile drafts and reviews)

## Summary

Add a generic pack, `analysis-research`, that depends on `foundation` and joins `general-purpose`. Into it go:

- the draft `research-inquiry` content, which is the Mission Type, its lifecycle, its guards and their assets;
- generic `reviewer-renata`, moved from foundation;
- generic `researcher-robbie`, moved from planning-analysis;
- the generic research method artefacts moved from planning-analysis, with their software examples replaced;
- a new `opposed-review` tactic;
- two templates.

`planning-analysis` becomes the software extension. It gains:

- a dependency on `analysis-research`;
- two software specializations (`specializes_from` the generic roots, each scoped by `foundation::medium` `source-code`);
- foundation's `research` Mission Type.

`review-intent-and-risk-first` is generalised in foundation, where it stays.

All lockstep members move to 5.0.0 and `general-purpose` to 7.0.0. Every other dependent widens its range and re-qualifies its references.

## Technical Context

- **Content:** Charter Pack YAML and Markdown, governed by the Charter `service-v0.1.0-rc.10` packs contract (`contract-packs-v0.1.0-rc.5`). Guard assets are Python 3.11.
- **Tooling:**
  - `scripts/ci/validate-packs.sh` (schema);
  - `scripts/ci/charter_pack_doctor.py` and `scripts/ci/charter_service_check.py` against the rc.10 jars;
  - `scripts/ci/pack_digest.py`;
  - `scripts/docs/gen_pack_reference.py`;
  - the manifest restamp (hash-only);
  - `pytest`.
- **Mechanisms relied on (rc.10):**
  - **Selection** (ADR-0078, as noted 2026-12-12): a candidate inapplicable in the environment is never selected, and an applicable one beats an undetermined one; within a group, depth decides. Unstated facet means undetermined.
  - **Facets:** `foundation::medium` declares `source-code`.
  - **Cross-pack edges:** an edge may name a node of a pack in the declaring pack's `depends_on` closure.
  - **Precedents in this repository:** `python-pedro` -> `implementer-ivan`, scoped by `foundation::language`; testing's edge sourced on a foundation profile.

## Charter Check

- **DIRECTIVE_018:** removed or moved ids raise the major, with upgrade guidance.
- **Lockstep:** the members and `general-purpose` move together (CONTRIBUTING versioning).
- **Generated pages:** never hand-edited; they are regenerated.
- **Identity:** one new ULID; every moved id is kept.
- **Changelog:** a  Breaking section with "What to do".
- **Tests:** they guard real behaviour, namely the definition, the guards' verdicts and the lockstep member list.

## Project Structure

```
packs/analysis-research/                 (new; from packs/research-inquiry/ on this branch)
  pack.yaml  README.md  pack-manifest.yaml  drg/fragment.yaml (or *.graph.yaml)
  missions/research-inquiry/  lifecycles/  guards/  assets/
  agent_profiles/{reviewer-renata,researcher-robbie}.agent.yaml
  procedures/{spike-timebox-policy,domain-aware-decision-interview}.procedure.yaml
  tactics/{analysis-extract-before-interpret,opposed-review}.tactic.yaml
  anti_patterns/*.anti-pattern.yaml     (10)
  templates/{lightweight-prestudy,risk-identification-assessment}.md
packs/planning-analysis/   + specializations, + missions/research (from foundation), - moved artefacts
packs/foundation/          - reviewer-renata, - missions/research; review-intent-and-risk-first generalised
packs/general-purpose/     + member analysis-research; pins ==5.0.0
other packs                ranges <6; re-qualified references
tests/ci/test_research_inquiry.py (paths)  tests/ci/test_charter_pack_doctor.py (member list)
docs/, README.md, packs/README.md, CHANGELOG
```

## Complexity Tracking

| Concern | Why it is needed | Simpler alternative rejected |
|---|---|---|
| Specializations instead of enhancers | An enhancer cannot change the purpose or description, and is not gated by applicability (proposal v2, D1). | Enhancers: the Operator ruled them out (v2 D1 (b)). |
| Lockstep major | foundation and planning-analysis lose ids. | Minor bumps: refused by DIRECTIVE_018. |

## Implementation Concern Map

### IC-01 - The generic pack and its content (WP01)

- **The new pack.** Create `analysis-research` from `packs/research-inquiry`. Mint the ULID once; set `depends_on` foundation `==5.0.0`.
- **Moves.** Move the profiles and the method artefacts (`git mv`, ids kept). Rewrite them generically: no code, PR, test-as-code or implementation examples. Re-home their graph edges into the new pack's fragment; edges to foundation stay qualified.
- **New content.** Add `opposed-review` and the two templates.
- **planning-analysis:**
  - add `depends_on` analysis-research;
  - add the software specializations, which carry today's content verbatim, `specializes_from`, `applicability` `foundation::medium` `source-code`, and the graph edges today's profiles have;
  - receive foundation's `research` Mission Type and its graph edges;
  - its own references to the moved ids are qualified `analysis-research::`.
- **foundation:** remove `reviewer-renata` and `research`, and generalise `review-intent-and-risk-first`.

### IC-02 - Dependents, versions, docs and validation (WP02)

- **Every other pack:** widen the ranges to `<6` and re-qualify the moved ids. These include:
  - qa's `qa-test-executor-elena`;
  - writing's styleguide edge;
  - testing's mutation edge from renata, moved to planning-analysis on the specialization;
  - spec-kitty-internal's `landing-contributor-prs`, pointed at the specialization;
  - the cave-kitty, qa and foundation prose that names packs.
- **`general-purpose`:** add the member; pins `==5.0.0`; 7.0.0; the default preset keeps activating `research`, now from planning-analysis.
- **Regenerate** the manifests (restamp), the digests and the pages.
- **Docs:** README tables, the docs hub, the compose and organisations guides, the ADR bundle table note, and the CHANGELOG Breaking section, covering the R4 in-flight note and the R5 risk.
- **Validation:** schema, pack-doctor rc.10 and service rc.10 for every pack; the research-inquiry resolved read; role selection with and without `medium: source-code` on the running service; the test suite.
