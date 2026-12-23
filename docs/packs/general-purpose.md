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
- **Pack level:** `built-in`
- **Declared version:** `5.14.0`
- **Content checksum (sha256):** `26c4c966cb0a795b4fea32870c0b7c8553071889f4601cc200b71eaae1e5b8dd`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

The **general-purpose** pack gathers the general-purpose packs of this repository and holds the default presets. It
is an ordinary pack: it holds no artifacts of its own and depends, through `depends_on`, on its six members,
`foundation`, `writing`, `testing`, `refactoring`, `architecture` and `planning-analysis`, each pinned exactly
(`==`) and released in lockstep with it. It keeps the `default` and `minimal` presets and declares the fallback
profile.

Its members are the packs that serve any project, whatever its stack or domain: the foundation basics, writing
doctrine, and the testing, refactoring, architecture and planning-analysis bundles. The stacks (`python`,
`javascript`, `drupal`, `java`, `go`, `rust`), `pack-authoring` and the topical and process packs
(`quality-assurance`, `event-driven`, `spdd`, `cave-kitty`, `spec-kitty-internal`) are not members: a project
adds them beside this pack when it wants them.

A project that activates this pack brings its members with it. A pack that builds on it and keeps its own `default`
or `minimal` preset says so with a preset replacement, `{preset: default, replaces: 01ARWG13C000000000000000FG,
version: <the version it was written against>}`; a bare same-id preset is refused `pack_sibling_conflict`.

It has no `parent_pack`. Its `pack_level` label is display text and decides nothing.

**Depends on:** [`foundation`](foundation.md) `==3.14.0`, [`writing`](writing.md) `==3.14.0`, [`testing`](testing.md) `==3.14.0`, [`refactoring`](refactoring.md) `==3.14.0`, [`architecture`](architecture.md) `==3.14.0`, [`planning-analysis`](planning-analysis.md) `==3.14.0`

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
