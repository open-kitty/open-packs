---
title: pack-authoring pack reference
description: "Generated reference for the pack-authoring Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# pack-authoring pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/pack-authoring`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `1.6.0`
- **Content checksum (sha256):** `9160fc67a6e0ff5568ac1add319f5d0275a0325c0507e8015dd2336819521be1`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

Doctrine and pack authoring: the Doctrine Daphne profile, onboarding external agents into a pack, deployable skill authoring, the voice doctrine instructions are written in, and the migration-to-charter procedure.

**Depends on:** [`foundation`](foundation.md) `>=4.0,<5`, [`writing`](writing.md) `>=4.0,<5`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `styleguides` | 2 |
| `procedures` | 2 |
| `anti_patterns` | 14 |
| `agent_profiles` | 1 |
| `drg` | 1 |
| **Total files** | **23** |

### Full listing

<details>
<summary><code>styleguides</code> (2)</summary>

- `deployable-skill-authoring.styleguide.yaml`
- `doctrine-instruction-voice.styleguide.yaml`

</details>

<details>
<summary><code>procedures</code> (2)</summary>

- `migrate-project-guidance-to-spec-kitty-charter.procedure.yaml`
- `onboard-external-agent-to-pack.procedure.yaml`

</details>

<details>
<summary><code>anti_patterns</code> (14)</summary>

- `ambiguous-trigger-surface.anti-pattern.yaml`
- `authoring-lineage-as-an-inline-profile-field.anti-pattern.yaml`
- `citing-file-paths-instead-of-artifact-ids.anti-pattern.yaml`
- `context-dump-skill.anti-pattern.yaml`
- `creating-an-agent-profile-by-default.anti-pattern.yaml`
- `decomposing-before-understanding-the-agent.anti-pattern.yaml`
- `embedding-the-workflow-inside-the-agent-profile.anti-pattern.yaml`
- `host-specific-assumptions.anti-pattern.yaml`
- `ignoring-external-references.anti-pattern.yaml`
- `leaving-new-project-tier-artifacts-unactivated.anti-pattern.yaml`
- `lifting-the-whole-prompt-into-a-single-artifact.anti-pattern.yaml`
- `local-values-as-canonical-rules.anti-pattern.yaml`
- `skipping-the-existing-artifact-overlap-audit.anti-pattern.yaml`
- `unsourced-operating-rule.anti-pattern.yaml`

</details>

<details>
<summary><code>agent_profiles</code> (1)</summary>

- `doctrine-daphne.agent.yaml`

</details>

<details>
<summary><code>drg</code> (1)</summary>

- `fragment.yaml`

</details>
