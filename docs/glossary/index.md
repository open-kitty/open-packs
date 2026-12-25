---
title: Glossary
description: "Canonical Charter vocabulary used in these docs, aligned with the Spec Kitty core glossary."
doc_status: draft
updated: '2026-12-23'
kind: Glossary
related:
- architecture/overview
- artefacts
- organisations
---
# Glossary

These terms follow the canonical glossary in Spec Kitty core
([`docs/context/`](https://github.com/open-kitty/spec-kitty/tree/main/docs/context)). Where core
and the charter differ on a pack's shape (the pack document, presets, retired files), this
repository follows the charter, as its `AGENTS.md` says; otherwise core wins.

## Charter terms

- **Charter** — The governance of a project: its purpose, constraints and norms, and the body of charter artefacts that govern its Missions. It is the governing term — do not say "doctrine" for it.
- **Charter artefact** — One governed unit — a directive, tactic, styleguide, toolguide, paradigm, procedure, agent profile, mission type, template, asset, glossary, anti-pattern or skill. Also called a *doctrine artifact* in the domain model. See [Charter artefacts](../artefacts/index.md).
- **Charter Pack** — A distributable bundle of charter artefacts and their DRG edges, with optional activation presets. Identified by its `pack_id`; described by its `pack.yaml`. Every pack is an ordinary pack: packs compose only through their dependencies.
- **Pack document** — A pack's root `README.md`: its description, held and served by the charter. Its preamble is the Purpose on the pack's generated reference page; provenance goes in a `## Provenance` section. It replaces the retired `pack.md` and `PROVENANCE.md`.
- **Pack label** (`pack_level`) — Optional display text in `pack.yaml`, at most 64 characters on one line. It decides nothing: not composition, precedence, placement, registration, access or integrity (charter ADR-0095). The packs here keep their earlier values (`built-in`, `org`) as labels. It replaces the retired *pack tier*.
- **Compound pack** — A pack that depends on other packs (`depends_on`). `general-purpose` is one: it holds no artefacts and gathers `foundation`, `writing`, `testing`, `refactoring`, `architecture`, `analysis-research` and `planning-analysis`. Every other pack here depends on the packs it references (for example `foundation` or `testing`).
- **Dependency specificity** — The rule that decides which copy of an id is in force: the copy of the pack that builds on every other holder, over `depends_on` and `parent_pack`, and never a pack's origin or label. Wayfinder's term; see [composing packs](https://github.com/open-kitty/wayfinder/blob/main/docs/architecture/domain/knowledge-establishment-and-guidance.md#composing-packs).
- **Override entry** — An item of a pack's `overrides` list in `pack.yaml`. A *replacement* `{artifact, replaces, version}` or a *preset replacement* `{preset, replaces, version}` says that this pack's copy wholly replaces the copy of a pack it builds on, written against that pack's `version`; an artefact replacement needs the replaced copy to be `open` (the default), and a preset has no mutability level. A *settlement* `{artifact, member, version}` picks the copy in force among holders that do not build on one another; it counts only from a pack that builds on every contestant and holds no copy, and one from a pack that holds a copy is refused `pack_sibling_conflict`. Holders of one preset id that do not build on one another cannot be settled. A redefinition without an entry is refused `pack_sibling_conflict`.
- **Activation preset** — A named activation bundle a pack ships under `presets/<name>.yaml`. The `general-purpose` pack ships `default` and `minimal`.
- **Governing preset** — An activation preset with at least one `must_have: true` item. Its must-have items are the required floor of every project whose closure holds the pack. It replaces the retired org charter (`org-charter.yaml`); see [Enforce presets on an organization's projects](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/guides/enforce-org-presets.md).
- **Enforcement level** — How strictly an in-force directive binds, ranked `required` > `lenient-adherence` > `advisory`: under `required`, a deviation outside the directive's own `explicit_allowances` is a defect; a `lenient-adherence` directive must also list at least one such allowance; and `advisory` is guidance an agent weighs. A directive's `enforcement` field is the pack-supplied default; which level applies in a project is the adopting charter's decision ([spec-kitty#5207](https://github.com/open-kitty/spec-kitty/issues/5207)). Not the same as a governing preset's `must_have` items or `policy.yaml` levels, which decide which artefacts are in force. Defined once in `term:spec-kitty-core/enforcement-level`.
- **Charter Offering** — Everything offered to a project: every pack the charter service holds, placed or registered, and the project's own.
- **Active Charter** — What a project has activated from its offering: its `activated_<kind>` keys and mission-type activations. Served by `ActiveCharterService`.
- **Charter context** — The action-scoped guidance the charter renders for a Mission step (`spec-kitty charter context --action <action>`).
- **Doctrine Relationship Graph (DRG)** — The graph of artefacts and their relations (`requires`, `suggests`, `specializes_from`, `enhances`, `overrides`, …). Each pack contributes a fragment; the charter composes those of a closure.
- **Pack manifest** (`pack-manifest.yaml`) — The generated inventory of a pack's constituents and content hashes. Never hand-edited.
- **Pack skill** — An artefact of kind `skill`: a thin, parameterised entry point (for example a team command) rendered as a `SKILL.md` into each configured agent tool (the directory name is the consumer's rendering; core uses `<prefix>-<id>`).

## Product lines

- **Build Kitty** — The open-core delivery line: the free Spec Kitty CLI and its Mission Status Read API.
- **Brain Kitty** — The open-core governance line: the charter and the Charter Packs it serves — this repository and `spec-kitty-charter`.
- **Team Kitty** — The consumer line, "Multiplayer Mode": UI and multiplayer surfaces that consume the open-core APIs.

Brand names are never used as code identifiers.

## Retired terms

| Do not write | Write |
| --- | --- |
| doctrine (as the governing term), doctrine pack | charter, Charter Pack |
| `builtin` | `built-in` |
| feature (for a Mission) | Mission |
| pack tier, built-in level, org level (for a pack) | the pack's dependencies; `pack_level` is a display label |
| `built-in` (for this repository's aggregator) | `general-purpose` |
