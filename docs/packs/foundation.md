---
title: foundation pack reference
description: "Generated reference for the foundation Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# foundation pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/foundation`
- **Label (`pack_level`, display only):** `built-in`
- **Declared version:** `4.1.0`
- **Content checksum (sha256):** `f8eaa19dc98192ca3ca40bb66127dd7079c17bbf283bc54d8531a1141f82bc3a`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

The basis of every Spec Kitty project, and a member of the `general-purpose` pack: the fallback
profile (Generic Giannis), the implementer, reviewer and analyst profiles, and the human-performed
`human-in-charge` profile (role `operator`); the
software-dev, plan and research mission types, with their steps' substeps, and templates; every
cross-cutting directive with the procedures, tactics and toolguides that make it actionable (git
workflow, execution lanes and adversarial-review squads included); and the spec-kitty-core
glossary.

## Artifact inventory

| Kind | Count |
| --- | --- |
| `directives` | 35 |
| `tactics` | 63 |
| `styleguides` | 1 |
| `toolguides` | 14 |
| `paradigms` | 2 |
| `procedures` | 44 |
| `anti_patterns` | 30 |
| `agent_profiles` | 6 |
| `assets` | 4 |
| `glossaries` | 1 |
| `guards` | 5 |
| `lifecycles` | 1 |
| `missions` | 60 |
| `routing_catalogs` | 1 |
| `skills` | 2 |
| **Total files** | **287** |

### Full listing

<details>
<summary><code>directives</code> (35)</summary>

- `001-architectural-integrity-standard.directive.yaml`
- `003-decision-documentation-requirement.directive.yaml`
- `010-specification-fidelity-requirement.directive.yaml`
- `018-doctrine-versioning-requirement.directive.yaml`
- `024-locality-of-change.directive.yaml`
- `025-boy-scout-rule.directive.yaml`
- `028-search-tool-discipline.directive.yaml`
- `029-agent-commit-signing-policy.directive.yaml`
- `030-test-and-typecheck-quality-gate.directive.yaml`
- `031-context-aware-design.directive.yaml`
- `032-conceptual-alignment.directive.yaml`
- `033-targeted-staging-policy.directive.yaml`
- `034-test-first-development.directive.yaml`
- `035-bulk-edit-occurrence-classification.directive.yaml`
- `036-black-box-integration-testing.directive.yaml`
- `037-living-documentation-sync.directive.yaml`
- `039-lynn-cole-engineering-culture.directive.yaml`
- `040-recurring-bug-structural-intervention.directive.yaml`
- `041-tests-as-scaffold-not-friction.directive.yaml`
- `043-close-defect-class-by-construction.directive.yaml`
- `044-canonical-sources-and-unification.directive.yaml`
- `045-prs-only-and-read-intent.directive.yaml`
- `046-readable-consistent-prs.directive.yaml`
- `048-version-governance.directive.yaml`
- `049-agent-declaration-and-self-introduction.directive.yaml`
- `050-credential-handling-discipline.directive.yaml`
- `051-supply-chain-install-safety.directive.yaml`
- `052-prefer-durable-fixes.directive.yaml`
- `053-choose-op-or-mission-before-starting.directive.yaml`
- `054-mock-only-at-the-responsibility-boundary.directive.yaml`
- `055-build-identity-contract.directive.yaml`
- `056-purpose-before-proxy.directive.yaml`
- `disciplined-refactoring.directive.yaml`
- `reconcile-change-scope-tensions.directive.yaml`
- `red-main-release-discipline.directive.yaml`

</details>

<details>
<summary><code>tactics</code> (63)</summary>

- `adversarial-qa-handoff.tactic.yaml`
- `analysis/bounded-context-identification.tactic.yaml`
- `analysis/dialectic-research.tactic.yaml`
- `analysis/forensic-repository-audit.tactic.yaml`
- `analysis/planning-corpus-consistency.tactic.yaml`
- `analysis/premortem-risk-identification.tactic.yaml`
- `analysis/product-coherence-review.tactic.yaml`
- `analysis/requirement-quality-ears.tactic.yaml`
- `analysis/requirements-validation-workflow.tactic.yaml`
- `analysis/reverse-speccing.tactic.yaml`
- `analysis/safe-to-fail-experiment.tactic.yaml`
- `analysis/split-brain-authority-detection.tactic.yaml`
- `analysis/wp-prompt-readiness-review.tactic.yaml`
- `architectural-gate-non-vacuity.tactic.yaml`
- `architecture/deepening-opportunity-assessment.tactic.yaml`
- `architecture/dependency-hygiene.tactic.yaml`
- `architecture/interface-variation-design.tactic.yaml`
- `architecture/language-driven-design.tactic.yaml`
- `architecture/problem-decomposition.tactic.yaml`
- `autonomous-operation-protocol.tactic.yaml`
- `avoid-gold-plating.tactic.yaml`
- `build-identity-stamp-verify-guard.tactic.yaml`
- `canonical-source-unification.tactic.yaml`
- `change-apply-smallest-viable-diff.tactic.yaml`
- `clean-linear-commit-history.tactic.yaml`
- `code-review-incremental.tactic.yaml`
- `communication/adr-drafting-workflow.tactic.yaml`
- `communication/decision-marker-capture.tactic.yaml`
- `communication/glossary-curation-interview.tactic.yaml`
- `communication/traceable-decisions.tactic.yaml`
- `communication/usage-examples-sync.tactic.yaml`
- `easy-to-change.tactic.yaml`
- `eisenhower-prioritisation.tactic.yaml`
- `five-paradigm-parallel-debugging.tactic.yaml`
- `focused-function-complexity-check.tactic.yaml`
- `frozen-baseline-shrink-only-ratchet.tactic.yaml`
- `generated-code-stewardship.tactic.yaml`
- `input-validation-fail-fast.tactic.yaml`
- `lane-recovery.tactic.yaml`
- `model-task-routing.tactic.yaml`
- `moscow-scoping-lens.tactic.yaml`
- `occurrence-classification-workflow.tactic.yaml`
- `op-or-mission-selection.tactic.yaml`
- `ownership-map-leeway.tactic.yaml`
- `pr-agent-worktree-isolation.tactic.yaml`
- `review-intent-and-risk-first.tactic.yaml`
- `reviewer-implementer-role-separation.tactic.yaml`
- `secure-design-checklist.tactic.yaml`
- `secure-regex-catastrophic-backtracking.tactic.yaml`
- `security/supply-chain-install-safety.tactic.yaml`
- `stopping-conditions.tactic.yaml`
- `testing/acceptance-criteria-non-vacuity.tactic.yaml`
- `testing/acceptance-test-first.tactic.yaml`
- `testing/black-box-integration-testing.tactic.yaml`
- `testing/delete-the-assertion-not-the-test.tactic.yaml`
- `testing/function-over-form-testing.tactic.yaml`
- `testing/quality-gate-verification.tactic.yaml`
- `testing/tdd-red-green-refactor.tactic.yaml`
- `testing/test-boundaries-by-responsibility.tactic.yaml`
- `testing/test-readability-clarity-check.tactic.yaml`
- `testing/test-scaffolding-as-design-smell.tactic.yaml`
- `testing/testing-select-appropriate-level.tactic.yaml`
- `work-package-completion-validation.tactic.yaml`

</details>

<details>
<summary><code>styleguides</code> (1)</summary>

- `boring-code-review.styleguide.yaml`

</details>

<details>
<summary><code>toolguides</code> (14)</summary>

- `charter-service.guide.md`
- `charter-service.toolguide.yaml`
- `efficient-local-tooling.guide.md`
- `efficient-local-tooling.toolguide.yaml`
- `execution-lanes.guide.md`
- `execution-lanes.toolguide.yaml`
- `git-agent-commit-signing.guide.md`
- `git-agent-commit-signing.toolguide.yaml`
- `git-worktree-pr-workflow.guide.md`
- `git-worktree-pr-workflow.toolguide.yaml`
- `github-tracker.guide.md`
- `github-tracker.toolguide.yaml`
- `powershell-syntax.guide.md`
- `powershell-syntax.toolguide.yaml`

</details>

<details>
<summary><code>paradigms</code> (2)</summary>

- `tests-as-scaffold-not-friction.paradigm.yaml`
- `trunk-based.paradigm.yaml`

</details>

<details>
<summary><code>procedures</code> (44)</summary>

- `adversarial-squad-deployment.procedure.yaml`
- `agent-commit-signing.procedure.yaml`
- `agent-self-declaration.procedure.yaml`
- `black-box-integration-test-design.procedure.yaml`
- `bounded-context-alignment.procedure.yaml`
- `bulk-edit-occurrence-mapping.procedure.yaml`
- `canonical-source-discipline.procedure.yaml`
- `change-scope-tension-resolution.procedure.yaml`
- `commission-by-reference.procedure.yaml`
- `component-boundary-definition.procedure.yaml`
- `credential-exposure-prevention.procedure.yaml`
- `decision-record-keeping.procedure.yaml`
- `defect-class-construction-gate.procedure.yaml`
- `disciplined-refactoring-cycle.procedure.yaml`
- `doctrine-version-change.procedure.yaml`
- `durable-fix-investigation.procedure.yaml`
- `example-mapping-workshop.procedure.yaml`
- `failing-test-triage.procedure.yaml`
- `five-paradigm-structural-intervention.procedure.yaml`
- `git-flow.procedure.yaml`
- `keep-change-local.procedure.yaml`
- `land-changes-via-pull-request.procedure.yaml`
- `living-documentation-sync.procedure.yaml`
- `local-tooling-selection.procedure.yaml`
- `observable-contract-test-authoring.procedure.yaml`
- `op-or-mission-lifecycle.procedure.yaml`
- `orient-on-entering-work.procedure.yaml`
- `post-merge-arch-gate-adjudication.procedure.yaml`
- `read-intent-before-high-risk-operation.procedure.yaml`
- `readable-pr-preparation.procedure.yaml`
- `red-first-bug-reproduction.procedure.yaml`
- `red-main-handling.procedure.yaml`
- `rehydrate-an-undertaking.procedure.yaml`
- `small-explicit-code-shaping.procedure.yaml`
- `specification-traceability-check.procedure.yaml`
- `targeted-staging.procedure.yaml`
- `tech-debt-point-cut-triage.procedure.yaml`
- `term-interpretation-alignment.procedure.yaml`
- `test-and-typecheck-gate-run.procedure.yaml`
- `test-first-cycle.procedure.yaml`
- `tidy-first-campsite-clean.procedure.yaml`
- `touched-area-cleanup.procedure.yaml`
- `unfake-an-over-mocked-test.procedure.yaml`
- `version-freshness-check.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (30)</summary>

- `assert-on-internal-field-values.anti-pattern.yaml`
- `assert-on-mock-interactions.anti-pattern.yaml`
- `asserting-instead-of-handling-a-missing-or-invalid-value.anti-pattern.yaml`
- `averaging-divergent-verdicts.anti-pattern.yaml`
- `blocking-a-merge-on-a-confirmed-pre-existing-failure.anti-pattern.yaml`
- `casting-by-habit.anti-pattern.yaml`
- `clever-over-direct.anti-pattern.yaml`
- `comparing-against-the-lane-base-instead-of-the-mission-base.anti-pattern.yaml`
- `concluding-flake-without-running-ci-only-shards-locally.anti-pattern.yaml`
- `duplicated-business-rules-called-acceptable-repetition.anti-pattern.yaml`
- `example-theater.anti-pattern.yaml`
- `floating-point-money.anti-pattern.yaml`
- `happy-path-only.anti-pattern.yaml`
- `hard-wiring-the-squad-as-a-gate.anti-pattern.yaml`
- `implementation-leakage.anti-pattern.yaml`
- `indirection-to-remove-a-few-repeated-lines.anti-pattern.yaml`
- `mock-owned-logic-to-pin-a-call-contract.anti-pattern.yaml`
- `model-tier-mismatch.anti-pattern.yaml`
- `persona-without-profile.anti-pattern.yaml`
- `resolved-on-paper.anti-pattern.yaml`
- `reviewing-the-wrong-tree.anti-pattern.yaml`
- `ruling-on-an-unreachable-test.anti-pattern.yaml`
- `silently-dropped-finding.anti-pattern.yaml`
- `single-shard-inspection.anti-pattern.yaml`
- `skipping-the-activity-log-record.anti-pattern.yaml`
- `storage-or-wire-format-on-domain-types.anti-pattern.yaml`
- `trusting-a-biased-delegate.anti-pattern.yaml`
- `unbounded-squad.anti-pattern.yaml`
- `unowned-asynchronous-work.anti-pattern.yaml`
- `unvalidated-examples.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (6)</summary>

- `README.md`
- `analyst-annie.agent.yaml`
- `generic-agent.agent.yaml`
- `human-in-charge.agent.yaml`
- `implementer-ivan.agent.yaml`
- `reviewer-renata.agent.yaml`

</details>

<details>
<summary><code>assets</code> (4)</summary>

- `exemplar-slicing-user-registration.md`
- `exemplar-slicing-user-registration.md.asset.yaml`
- `exemplar-unfake-an-over-mocked-test.md`
- `exemplar-unfake-an-over-mocked-test.md.asset.yaml`

</details>

<details>
<summary><code>glossaries</code> (1)</summary>

- `spec-kitty-core.glossary.yaml`

</details>

<details>
<summary><code>guards</code> (5)</summary>

- `dependency-ready.guard.yaml`
- `implementation-ready.guard.yaml`
- `review-approved.guard.yaml`
- `review-ref.guard.yaml`
- `spec-kitty-pre-review.guard.yaml`

</details>

<details>
<summary><code>lifecycles</code> (1)</summary>

- `work-package.lifecycle.yaml`

</details>

<details>
<summary><code>missions</code> (60)</summary>

- `README.md`
- `plan/README.md`
- `plan/plan.mission-type.yaml`
- `plan/steps/plan.prompt.md`
- `plan/steps/research.prompt.md`
- `plan/steps/review.prompt.md`
- `plan/steps/specify.prompt.md`
- `plan/templates/.gitkeep`
- `plan/templates/README.md`
- `plan/templates/plan-plan-skeleton.md`
- `plan/templates/plan-spec-skeleton.md`
- `research/README.md`
- `research/research.mission-type.yaml`
- `research/steps/accept.prompt.md`
- `research/steps/gathering.guidelines.md`
- `research/steps/gathering.prompt.md`
- `research/steps/methodology.guidelines.md`
- `research/steps/methodology.prompt.md`
- `research/steps/output.guidelines.md`
- `research/steps/output.prompt.md`
- `research/steps/retrospect.prompt.md`
- `research/steps/scoping.guidelines.md`
- `research/steps/scoping.prompt.md`
- `research/steps/synthesis.guidelines.md`
- `research/steps/synthesis.prompt.md`
- `research/templates/README.md`
- `research/templates/data-model-template.md`
- `research/templates/research-plan-template.md`
- `research/templates/research-spec-template.md`
- `research/templates/research-template.md`
- `research/templates/research/README.md`
- `research/templates/research/evidence-log.csv`
- `research/templates/research/source-register.csv`
- `research/templates/task-prompt-template.md`
- `research/templates/tasks-template.md`
- `software-dev/README.md`
- `software-dev/software-dev.mission-type.yaml`
- `software-dev/steps/accept.prompt.md`
- `software-dev/steps/analyze.prompt.md`
- `software-dev/steps/charter.prompt.md`
- `software-dev/steps/discovery.prompt.md`
- `software-dev/steps/implement.guidelines.md`
- `software-dev/steps/implement.prompt.md`
- `software-dev/steps/plan.guidelines.md`
- `software-dev/steps/plan.prompt.md`
- `software-dev/steps/retrospect.prompt.md`
- `software-dev/steps/review.guidelines.md`
- `software-dev/steps/review.prompt.md`
- `software-dev/steps/specify.guidelines.md`
- `software-dev/steps/specify.prompt.md`
- `software-dev/steps/tasks-finalize.prompt.md`
- `software-dev/steps/tasks-outline.prompt.md`
- `software-dev/steps/tasks-packages.prompt.md`
- `software-dev/steps/tasks.guidelines.md`
- `software-dev/steps/tasks.prompt.md`
- `software-dev/templates/README.md`
- `software-dev/templates/plan-template.md`
- `software-dev/templates/spec-template.md`
- `software-dev/templates/task-prompt-template.md`
- `software-dev/templates/tasks-template.md`

</details>

<details>
<summary><code>routing_catalogs</code> (1)</summary>

- `default.routing-catalog.yaml`

</details>

<details>
<summary><code>skills</code> (2)</summary>

- `administer-charter.skill.md`
- `administer-charter.skill.yaml`

</details>
