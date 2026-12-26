---
title: general-purpose pack reference
description: "Generated reference for the general-purpose Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# general-purpose pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/general-purpose`
- **Label (`pack_level`, display only):** `built-in`
- **Declared version:** `7.1.0`
- **Content checksum (sha256):** `0f48baf949b2d42fe6af25fa4436e6c5452b7490652220850820dbe45178f5e7`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

The **general-purpose** pack brings together the packs that serve any project, whatever its stack or domain:
`foundation`, `writing`, `testing`, `refactoring`, `architecture`, `analysis-research` and `planning-analysis`. It holds
no artifacts of its own: it depends on those seven members, each pinned exactly (`==`) and released in lockstep with it, keeps the
`default` and `minimal` presets and declares the fallback profile. The stacks (`python`, `javascript`, `drupal`,
`java`, `go`, `rust`), `pack-authoring` and the topical and process packs (`quality-assurance`, `event-driven`,
`spdd`, `cave-kitty`, `spec-kitty-internal`) are not members: a project adds them beside this pack when it wants
them.

A project that activates this pack brings its members with it. A pack that builds on it and keeps its own `default`
or `minimal` preset says so with a preset replacement, `{preset: default, replaces: 01ARWG13C000000000000000FG,
version: <the version it was written against>}`; a bare same-id preset is refused `pack_sibling_conflict`.

It has no `parent_pack`. Its `pack_level` label is display text and decides nothing.

**Depends on:** [`foundation`](foundation.md) `==5.1.0`, [`writing`](writing.md) `==5.1.0`, [`testing`](testing.md) `==5.1.0`, [`refactoring`](refactoring.md) `==5.1.0`, [`architecture`](architecture.md) `==5.1.0`, [`planning-analysis`](planning-analysis.md) `==5.1.0`, [`analysis-research`](analysis-research.md) `==5.1.0`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `presets` | 2 |
| **Total files** | **5** |

### Full listing

<details>
<summary><code>presets</code> (2)</summary>

- `default.yaml`
- `minimal.yaml`

</details>
