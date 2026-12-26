---
title: quality-assurance pack reference
description: "Generated reference for the quality-assurance Charter Pack: artifact inventory, per-kind counts, and content checksum."
doc_status: active
updated: '2026-11-12'
kind: Reference
related:
- packs
- architecture/docsite-design
- packs/catalog-proposal
generated:
  by: scripts/docs/gen_pack_reference.py
  at: '2026-11-12'
editUrl: false
---

# quality-assurance pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/quality-assurance`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `5.5.1`
- **Content checksum (sha256):** `4a6fc4e78dcf4afb7c2a6956427771bf46a3262ae00958b490accb8482ed93bf`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

An open Spec Kitty Charter Pack for running quality assurance as governed work, and for keeping
a product's acceptance tests tied to what the product promises.

It does two jobs:

1. **A `qa` mission type.** The seven canonical steps redefined in QA terms (discovery, test
   strategy, test plan, test design, test execution, test report review, acceptance), with five
   QA agent profiles, its steps' substeps, templates, and two evidence tools. Ported from
   `spec-kitty-qa-pack`; see the README's Provenance section.
2. **Description to acceptance CI.** A standing loop from a human-readable product description to
   an automated release gate:

   ```
   promise page (DocKitty)  ->  Given/When/Then scenario  ->  bound acceptance test  ->  CI gate
        ratified by product        @promise:<id>              project's own runner     trace lint + run
   ```

The pack names no test runner. Your project runs its own tests; the pack governs what they must
cover and how honestly they report.

**Depends on:** [`foundation`](foundation.md) `>=5.0,<6`, [`planning-analysis`](planning-analysis.md) `>=5.0,<6`, [`testing`](testing.md) `>=5.0,<6`, [`analysis-research`](analysis-research.md) `>=5.0,<6`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `directives` | 8 |
| `tactics` | 8 |
| `styleguides` | 1 |
| `toolguides` | 8 |
| `procedures` | 5 |
| `anti_patterns` | 2 |
| `agent_profiles` | 5 |
| `assets` | 6 |
| `glossaries` | 1 |
| `drg` | 1 |
| `missions` | 19 |
| `presets` | 1 |
| **Total files** | **68** |

### Full listing

<details>
<summary><code>directives</code> (8)</summary>

- `qa-001-traceability-mandatory.directive.yaml`
- `qa-002-defect-report-quality.directive.yaml`
- `qa-003-no-fake-green.directive.yaml`
- `qa-004-exit-criteria-precede-execution.directive.yaml`
- `qa-005-risk-based-prioritization.directive.yaml`
- `qa-006-exploratory-charters-timeboxed.directive.yaml`
- `qa-007-promise-traceability.directive.yaml`
- `qa-008-reproductions-gate-releases.directive.yaml`

</details>

<details>
<summary><code>tactics</code> (8)</summary>

- `qa-boundary-equivalence-partitioning.tactic.yaml`
- `qa-exploratory-charter-writing.tactic.yaml`
- `qa-flaky-test-quarantine.tactic.yaml`
- `qa-pairwise-test-reduction.tactic.yaml`
- `qa-promise-elicitation.tactic.yaml`
- `qa-regression-suite-selection.tactic.yaml`
- `qa-risk-based-test-prioritization.tactic.yaml`
- `qa-test-data-minimization.tactic.yaml`

</details>

<details>
<summary><code>styleguides</code> (1)</summary>

- `qa-promise-page.styleguide.yaml`

</details>

<details>
<summary><code>toolguides</code> (8)</summary>

- `qa-carrier-lint.guide.md`
- `qa-carrier-lint.toolguide.yaml`
- `qa-promise-trace-lint.guide.md`
- `qa-promise-trace-lint.toolguide.yaml`
- `qa-result-ingest.guide.md`
- `qa-result-ingest.toolguide.yaml`
- `sonar.guide.md`
- `sonar.toolguide.yaml`

</details>

<details>
<summary><code>procedures</code> (5)</summary>

- `qa-coverage-gap-analysis.procedure.yaml`
- `qa-defect-triage-ritual.procedure.yaml`
- `qa-description-to-acceptance-ci.procedure.yaml`
- `qa-go-no-go-readiness-review.procedure.yaml`
- `qa-test-plan-review-workshop.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (2)</summary>

- `rubber-stamp-sign-off.anti-pattern.yaml`
- `silent-acceptance-without-traceability-check.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (5)</summary>

- `qa-defect-triager-dmitri.agent.yaml`
- `qa-reporter-rhea.agent.yaml`
- `qa-strategist-quinn.agent.yaml`
- `qa-test-designer-tessa.agent.yaml`
- `qa-test-executor-elena.agent.yaml`

</details>

<details>
<summary><code>assets</code> (6)</summary>

- `qa_carrier_lint.py`
- `qa_carrier_lint.py.asset.yaml`
- `qa_promise_trace_lint.py`
- `qa_promise_trace_lint.py.asset.yaml`
- `qa_result_ingest.py`
- `qa_result_ingest.py.asset.yaml`

</details>

<details>
<summary><code>glossaries</code> (1)</summary>

- `qa-glossary.glossary.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>missions</code> (19)</summary>

- `qa/qa.mission-type.yaml`
- `qa/steps/accept.prompt.md`
- `qa/steps/discovery.prompt.md`
- `qa/steps/implement.prompt.md`
- `qa/steps/plan.prompt.md`
- `qa/steps/review.prompt.md`
- `qa/steps/specify.prompt.md`
- `qa/steps/tasks.prompt.md`
- `qa/templates/README.md`
- `qa/templates/defect-log-template.md`
- `qa/templates/exploratory-charter-template.md`
- `qa/templates/plan-field-declaration.yaml`
- `qa/templates/promise-page-template.md`
- `qa/templates/scenario-template.feature`
- `qa/templates/test-case-template.md`
- `qa/templates/test-plan-template.md`
- `qa/templates/test-report-template.md`
- `qa/templates/test-strategy-template.md`
- `qa/templates/test-suite-template.md`

</details>

<details>
<summary><code>presets</code> (1)</summary>

- `qa.yaml`

</details>
