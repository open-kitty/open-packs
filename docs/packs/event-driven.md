---
title: event-driven pack reference
description: "Generated reference for the event-driven Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# event-driven pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/event-driven`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `4.2.0`
- **Content checksum (sha256):** `c6a3121d6c12f420e2e319ec5ecac0977a35c8d473e25b45d0b22137893e4d8f`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

An open Spec Kitty Charter Pack for building systems where **events are the source of truth**
and state is a projection of them. It encodes the rules Spec Kitty's own core is moving to:
one canonical event writer behind an event-bridge port, a schema version on every event,
producers that emit the latest version and consumers that choose which versions they accept,
a pure domain core with side effects (git, filesystem, network) running in event consumers,
and producers and consumers that share nothing but published event contracts:

```
domain core --decides--> EventBridge port --> canonical writer --> ledger --> subscribers
  (pure)                                        (one per stream)   (truth)    projections, side effects
```

The pack names no framework, broker or storage. A JSONL file with one writer qualifies as a
ledger as much as an event store does.

**Depends on:** [`architecture`](architecture.md) `>=4.0,<5`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `directives` | 6 |
| `tactics` | 4 |
| `styleguides` | 1 |
| `paradigms` | 1 |
| `anti_patterns` | 3 |
| `assets` | 2 |
| `glossaries` | 1 |
| `drg` | 1 |
| `presets` | 1 |
| **Total files** | **23** |

### Full listing

<details>
<summary><code>directives</code> (6)</summary>

- `evd-001-events-carry-schema-version.directive.yaml`
- `evd-002-one-canonical-writer-per-stream.directive.yaml`
- `evd-003-events-are-immutable-past-tense-facts.directive.yaml`
- `evd-004-producers-emit-latest-consumers-declare-versions.directive.yaml`
- `evd-005-side-effects-live-in-consumers.directive.yaml`
- `evd-006-share-only-published-event-contracts.directive.yaml`

</details>

<details>
<summary><code>tactics</code> (4)</summary>

- `evd-event-bridge-port.tactic.yaml`
- `evd-event-versioning-and-upcasting.tactic.yaml`
- `evd-idempotent-consumer.tactic.yaml`
- `evd-projection-replay.tactic.yaml`

</details>

<details>
<summary><code>styleguides</code> (1)</summary>

- `evd-event-naming-and-payload.styleguide.yaml`

</details>

<details>
<summary><code>paradigms</code> (1)</summary>

- `evd-event-sourced-design.paradigm.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (3)</summary>

- `command-named-as-an-event.anti-pattern.yaml`
- `crud-event-with-a-field-bag.anti-pattern.yaml`
- `version-inferred-from-shape.anti-pattern.yaml`

</details>

<details>
<summary><code>assets</code> (2)</summary>

- `event_sourced_lane_board.md`
- `event_sourced_lane_board.md.asset.yaml`

</details>

<details>
<summary><code>glossaries</code> (1)</summary>

- `evd-glossary.glossary.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>presets</code> (1)</summary>

- `event-driven.yaml`

</details>
