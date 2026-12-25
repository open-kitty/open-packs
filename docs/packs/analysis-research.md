---
title: analysis-research pack reference
description: "Generated reference for the analysis-research Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# analysis-research pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/analysis-research`
- **Label (`pack_level`, display only):** `built-in`
- **Declared version:** `5.0.0`
- **Content checksum (sha256):** `a16c97482187b2a3f7c724944361a83d7b7b09a5f3d24b779e74eaa9a8b7b8f8`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

A runnable Mission Type for research by lines of inquiry. Each line is a Work Package that is investigated,
challenged by an opposed reviewer, and accepted or rejected. Two executable guards check that a finding cites a
source and that an opposed review is recorded. It builds on `foundation` and is not a member of `general-purpose`:
a project adopts it, and trusts its executable guards, on purpose.

**Depends on:** [`foundation`](foundation.md) `==5.0.0`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `tactics` | 2 |
| `procedures` | 2 |
| `anti_patterns` | 7 |
| `agent_profiles` | 2 |
| `assets` | 4 |
| `drg` | 1 |
| `guards` | 2 |
| `lifecycles` | 1 |
| `missions` | 5 |
| `templates` | 2 |
| **Total files** | **31** |

### Full listing

<details>
<summary><code>tactics</code> (2)</summary>

- `analysis/analysis-extract-before-interpret.tactic.yaml`
- `opposed-review.tactic.yaml`

</details>

<details>
<summary><code>procedures</code> (2)</summary>

- `domain-aware-decision-interview.procedure.yaml`
- `spike-timebox-policy.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (7)</summary>

- `batch-questioning.anti-pattern.yaml`
- `budgetless-spike.anti-pattern.yaml`
- `over-interviewing.anti-pattern.yaml`
- `premature-decision-records.anti-pattern.yaml`
- `rationalised-outcome.anti-pattern.yaml`
- `terminology-policing.anti-pattern.yaml`
- `unwritten-finding.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (2)</summary>

- `researcher-robbie.agent.yaml`
- `reviewer-renata.agent.yaml`

</details>

<details>
<summary><code>assets</code> (4)</summary>

- `evidence_cited_guard.py`
- `evidence_cited_guard.py.asset.yaml`
- `opposed_review_guard.py`
- `opposed_review_guard.py.asset.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>guards</code> (2)</summary>

- `evidence-cited.guard.yaml`
- `opposed-review-recorded.guard.yaml`

</details>

<details>
<summary><code>lifecycles</code> (1)</summary>

- `research-inquiry.lifecycle.yaml`

</details>

<details>
<summary><code>missions</code> (5)</summary>

- `research-inquiry/research-inquiry.mission-type.yaml`
- `research-inquiry/steps/challenge-findings.prompt.md`
- `research-inquiry/steps/frame-question.prompt.md`
- `research-inquiry/steps/investigate.prompt.md`
- `research-inquiry/steps/publish-findings.prompt.md`

</details>

<details>
<summary><code>templates</code> (2)</summary>

- `lightweight-prestudy-template.md`
- `risk-identification-assessment-template.md`

</details>
