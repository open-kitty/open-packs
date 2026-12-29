---
title: Architecture Decision Records
description: Index of architecture decision records for spec-kitty-open-packs, covering the content-from-code docsite direction and its integrity model.
doc_status: active
updated: '2026-12-29'
kind: Hub
related:
- architecture
- architecture/docsite-design
---
# Architecture Decision Records

Durable records of the material decisions behind this repository's architecture. Each ADR captures
context, the options considered, the chosen option, and its consequences.

## Conventions

- **Filename:** `YYYY-MM-DD-N-descriptive-title-with-dashes.md` (`N` = 1, 2, 3… per day).
- **Status:** `Proposed` → `Accepted` → (`Superseded` | `Deprecated`). Superseded files are kept
  for history; do not implement from them.
- **Changing a decision:** write a new record and mark the old one superseded, in whole or in part, or add a dated
  amendment that leaves the original text standing. Never silently rewrite what an accepted record decided.
- Use the [template](adr-template.md).

> **Placement note.** The Common Docs standard and core's live docsite place ADRs at top-level
> `docs/adr/`. This repository nests them under `docs/architecture/adr/` per the project brief,
> while still surfacing them as their own top-level navigation node. The trade-off is recorded in
> [ADR 2026-07-18-4](2026-07-18-4-docsite-information-architecture.md).

## Index

| Date | # | Title | Status |
| --- | --- | --- | --- |
| 2026-07-18 | 1 | [MkDocs Material as the docsite generator](2026-07-18-1-mkdocs-material-as-docsite-generator.md) | Superseded |
| 2026-07-18 | 2 | [Pack reference is generated from source, not hand-authored](2026-07-18-2-pack-reference-generated-from-source.md) | Proposed |
| 2026-07-18 | 3 | [Build-time checksum tagging as an interim integrity mechanism](2026-07-18-3-build-time-checksum-tagging.md) | Proposed |
| 2026-07-18 | 4 | [Docsite information architecture & ADR placement](2026-07-18-4-docsite-information-architecture.md) | Proposed |
| 2026-10-17 | 1 | [doc-kitty (Astro) as the docsite generator](2026-10-17-1-doc-kitty-astro-as-docsite-generator.md) | Accepted |
| 2026-10-20 | 1 | [Semver releases with a reproducible archive per pack](2026-10-20-1-semver-releases-with-per-pack-archives.md) | Accepted; amended 2026-12-22 (versioning, release candidates and cadence) |
| 2026-10-26 | 1 | [Author built-in ahead of core, with a pending-vendoring allowlist](2026-10-26-1-built-in-ahead-of-core-with-pending-vendoring-allowlist.md) | Accepted |
| 2026-11-01 | 1 | [main lands through a merge queue, and pr:pause-ci pauses a parked pull request](2026-11-01-1-merge-queue-readiness-and-pr-pause-ci.md) | Accepted; superseded in part (no merge queue, 2026-11-02) |
| 2026-11-04 | 1 | [Strict pack composition and the end of as-is CLI compatibility](2026-11-04-1-strict-pack-composition-and-the-end-of-cli-compatibility.md) | Accepted |
| 2026-11-11 | 1 | [Split built-in into foundation, writing and opt-in bundles](2026-11-11-1-split-built-in-into-foundation-writing-and-opt-in-bundles.md) | Accepted |
| 2026-11-11 | 2 | [Record a tree digest for every pack](2026-11-11-2-record-a-tree-digest-for-every-pack.md) | Accepted |
| 2026-11-16 | 1 | [The roadmap and plans live in the docs, epics stay in the tracker](2026-11-16-1-roadmap-and-plans-in-the-docs.md) | Accepted |
| 2026-11-18 | 1 | [A directive's enforcement level is a pack-supplied default](2026-11-18-1-directive-enforcement-is-a-pack-supplied-default.md) | Accepted |
| 2026-11-19 | 1 | [README.md is the pack document, and org-charter.yaml is retired (charter slice B)](2026-11-19-1-readme-is-the-pack-document-charter-slice-b.md) | Accepted |
| 2026-11-19 | 2 | [Step contracts fold into steps, steps are linked, delegations are scoped (charter slice F)](2026-11-19-2-step-contracts-fold-into-steps-charter-slice-f.md) | Accepted |
| 2026-11-19 | 3 | [The packs pin a charter release, and the charter owns the pack logic](2026-11-19-3-pin-charter-releases-and-charter-owns-pack-logic.md) | Accepted |
| 2026-12-28 | 1 | [spec-kitty-internal requires little and offers the rest](2026-12-28-1-spec-kitty-internal-requires-little-and-offers-the-rest.md) | Accepted |

The 2026-07-18 ADRs emerge from the docsite research and await HiC ratification; they document a
recommended direction, not yet-implemented policy. **ADR 2026-07-18-1 (MkDocs Material) is
Superseded** by [ADR 2026-10-17-1](2026-10-17-1-doc-kitty-astro-as-docsite-generator.md), which
adopts doc-kitty (Astro) as the shared product-line docs toolchain.

The 2026-11-19 ADRs record decisions taken earlier (2026-11-12 to 2026-11-18) that had lived only
in pull requests, issues and the changelog ([#295](https://github.com/open-kitty/open-packs/issues/295)).
Each gives its decision date in its **Date** field.
