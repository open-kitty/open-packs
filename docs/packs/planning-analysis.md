---
title: planning-analysis pack reference
description: "Generated reference for the planning-analysis Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# planning-analysis pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/planning-analysis`
- **Label (`pack_level`, display only):** `built-in`
- **Declared version:** `5.0.0`
- **Content checksum (sha256):** `a1d7aed8bab434fa72336347ff24d9f22bf0e268643c9f5ec33e345c4d5ae0af`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

Planning, research and brownfield analysis: the planner and researcher profiles, the retrospective facilitator, situational assessment, legacy triage, spikes and the planning templates.

**Depends on:** [`architecture`](architecture.md) `==5.0.0`, [`foundation`](foundation.md) `==5.0.0`, [`analysis-research`](analysis-research.md) `==5.0.0`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `tactics` | 1 |
| `styleguides` | 1 |
| `paradigms` | 1 |
| `procedures` | 3 |
| `anti_patterns` | 12 |
| `agent_profiles` | 4 |
| `drg` | 1 |
| `missions` | 24 |
| **Total files** | **50** |

### Full listing

<details>
<summary><code>tactics</code> (1)</summary>

- `analysis/vertical-skeleton-first.tactic.yaml`

</details>

<details>
<summary><code>styleguides</code> (1)</summary>

- `planning-and-tracking.styleguide.yaml`

</details>

<details>
<summary><code>paradigms</code> (1)</summary>

- `brownfield-onboarding.paradigm.yaml`

</details>

<details>
<summary><code>procedures</code> (3)</summary>

- `issue-triage-state-machine.procedure.yaml`
- `legacy-codebase-triage.procedure.yaml`
- `situational-assessment.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (12)</summary>

- `blocking-on-the-optional-steps.anti-pattern.yaml`
- `child-ticket-checklist-in-the-epic-body.anti-pattern.yaml`
- `closing-a-community-duplicate-before-migrating-its-evidence.anti-pattern.yaml`
- `implementation-coupled-briefs.anti-pattern.yaml`
- `memory-only-rejection.anti-pattern.yaml`
- `meta-tracker-as-canonical-parent.anti-pattern.yaml`
- `multiple-active-state-labels.anti-pattern.yaml`
- `over-reading-squash-merged-history.anti-pattern.yaml`
- `skipping-the-exclusion-list.anti-pattern.yaml`
- `substituting-triage-for-deeper-investigation.anti-pattern.yaml`
- `treating-triage-as-a-verdict.anti-pattern.yaml`
- `vague-needs-info-questions.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (4)</summary>

- `planner-priti.agent.yaml`
- `researcher-robbie-software.agent.yaml`
- `retrospective-facilitator.agent.yaml`
- `reviewer-renata-software.agent.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>missions</code> (24)</summary>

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

</details>
