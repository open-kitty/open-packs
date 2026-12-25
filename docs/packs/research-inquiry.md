---
title: research-inquiry pack reference
description: "Generated reference for the research-inquiry Charter Pack: artifact inventory, per-kind counts, and content checksum."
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

# research-inquiry pack reference

> **Generated page — do not edit by hand.** This file is produced by `scripts/docs/gen_pack_reference.py` from the pack source. Hand edits are overwritten on regeneration, and the CI drift gate fails on any difference.

## Provenance & integrity

- **Pack directory:** `packs/research-inquiry`
- **Label (`pack_level`, display only):** `org`
- **Declared version:** `0.1.0`
- **Content checksum (sha256):** `16104700e7141231c531170c5749584ca770da81f61c2050ae96776ad30bdb37`
- **Checksum recipe:** sha256 over the sorted `(relative-path + NUL + bytes + LF)` of every file in the pack directory. Re-hash a downloaded pack with the same recipe to verify integrity.

## Purpose

A runnable Mission Type for research by lines of inquiry. Each line is a Work Package that is investigated,
challenged by an opposed reviewer, and accepted or rejected. Two executable guards check that a finding cites a
source and that an opposed review is recorded. It builds on `foundation` and is not a member of `general-purpose`:
a project adopts it, and trusts its executable guards, on purpose.

**Depends on:** [`foundation`](foundation.md) `>=4.1,<5`

## Artifact inventory

| Kind | Count |
| --- | --- |
| `assets` | 4 |
| `guards` | 2 |
| `lifecycles` | 1 |
| `missions` | 5 |
| **Total files** | **18** |

### Full listing

<details>
<summary><code>assets</code> (4)</summary>

- `evidence_cited_guard.py`
- `evidence_cited_guard.py.asset.yaml`
- `opposed_review_guard.py`
- `opposed_review_guard.py.asset.yaml`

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
