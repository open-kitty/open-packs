---
title: refactoring pack reference
description: "Generated reference for the refactoring Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# refactoring pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/refactoring`
- **Label (`pack_level`, display only):** `built-in`
- **Declared version:** `4.1.0`
- **Content checksum (sha256):** `76edbfff92df0099bfc8e70c9999bbbd8a7b9dac962d7906d42d46bb2c62bb0f`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

The refactoring catalogue (Fowler-style moves, strangler fig, state and strategy patterns), semantic compression, the code-smell anti-patterns and the Randy Reducer profile.

**Depends on:** [`foundation`](foundation.md) `==4.1.0`, [`testing`](testing.md) `==4.1.0`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `tactics` | 25 |
| `paradigms` | 1 |
| `procedures` | 1 |
| `anti_patterns` | 7 |
| `agent_profiles` | 1 |
| `drg` | 1 |
| **Total files** | **39** |

### Full listing

<details>
<summary><code>tactics</code> (25)</summary>

- `code-patterns/chain-of-responsibility-rule-pipeline.tactic.yaml`
- `refactoring/refactoring-change-function-declaration.tactic.yaml`
- `refactoring/refactoring-combine-functions-into-transform.tactic.yaml`
- `refactoring/refactoring-conditional-to-strategy.tactic.yaml`
- `refactoring/refactoring-consolidate-conditional-expression.tactic.yaml`
- `refactoring/refactoring-encapsulate-record.tactic.yaml`
- `refactoring/refactoring-encapsulate-variable.tactic.yaml`
- `refactoring/refactoring-extract-class-by-responsibility-split.tactic.yaml`
- `refactoring/refactoring-extract-first-order-concept.tactic.yaml`
- `refactoring/refactoring-guard-clauses-before-polymorphism.tactic.yaml`
- `refactoring/refactoring-inline-temp.tactic.yaml`
- `refactoring/refactoring-introduce-null-object.tactic.yaml`
- `refactoring/refactoring-move-field.tactic.yaml`
- `refactoring/refactoring-move-method.tactic.yaml`
- `refactoring/refactoring-replace-magic-number-with-symbolic-constant.tactic.yaml`
- `refactoring/refactoring-replace-temp-with-query.tactic.yaml`
- `refactoring/refactoring-retry-pattern.tactic.yaml`
- `refactoring/refactoring-state-pattern-for-behavior.tactic.yaml`
- `refactoring/refactoring-strangler-fig.tactic.yaml`
- `semantic-compression/semantic-compression-abstraction-extraction.tactic.yaml`
- `semantic-compression/semantic-compression-behavioral-boundary-mapping.tactic.yaml`
- `semantic-compression/semantic-compression-dead-weight-elimination.tactic.yaml`
- `semantic-compression/semantic-compression-equivalence-verification.tactic.yaml`
- `semantic-compression/semantic-compression-redundancy-discovery.tactic.yaml`
- `semantic-compression/semantic-compression-semantic-consolidation.tactic.yaml`

</details>

<details>
<summary><code>paradigms</code> (1)</summary>

- `semantic-compression.paradigm.yaml`

</details>

<details>
<summary><code>procedures</code> (1)</summary>

- `refactoring.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (7)</summary>

- `big-bang-rewrite.anti-pattern.yaml`
- `feature-envy.anti-pattern.yaml`
- `global-data.anti-pattern.yaml`
- `implicit-concept.anti-pattern.yaml`
- `misplaced-field.anti-pattern.yaml`
- `repeated-switches-on-state.anti-pattern.yaml`
- `unencapsulated-record.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (1)</summary>

- `randy-reducer.agent.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>
