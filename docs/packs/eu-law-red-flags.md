---
title: eu-law-red-flags pack reference
description: "Generated reference for the eu-law-red-flags Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# eu-law-red-flags pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/eu-law-red-flags`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `1.0.0`
- **Content checksum (sha256):** `8b5b576698750bae35326cb9a0b747b8c42913ab74a28f22812be7da21f2c416`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

A small, optional helper that prompts you to notice obvious mismatches with the GDPR, NIS2 and the EU AI Act while you
write a spec or a plan. It asks a few plain questions. If an answer looks like a problem, it adds a short note: what
stood out, which law it may touch, and that it is worth checking.

It is **not** a governance or compliance tool, and it is not legal advice. It does not check every legal duty, block
work or say that a project is compliant. **No flags does not mean no issues.** If something matters, ask someone who
knows the law.

**Depends on:** [`foundation`](foundation.md) `>=5.0,<6`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `directives` | 1 |
| `tactics` | 3 |
| `styleguides` | 1 |
| `drg` | 1 |
| `presets` | 1 |
| **Total files** | **10** |

### Full listing

<details>
<summary><code>directives</code> (1)</summary>

- `eu-law-red-flags-001.directive.yaml`

</details>

<details>
<summary><code>tactics</code> (3)</summary>

- `eu-law-red-flags-ai-act.tactic.yaml`
- `eu-law-red-flags-gdpr.tactic.yaml`
- `eu-law-red-flags-nis2.tactic.yaml`

</details>

<details>
<summary><code>styleguides</code> (1)</summary>

- `eu-law-red-flags-note.styleguide.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>

<details>
<summary><code>presets</code> (1)</summary>

- `eu-law-red-flags.yaml`

</details>
