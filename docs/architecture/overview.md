---
title: Architectural overview
description: "How a Charter Pack reaches a running Mission: pack source, the release archives, composition by dependency, the Charter Offering, the Active Charter and the charter seams."
doc_status: draft
updated: '2026-12-25'
kind: Explanation
related:
- architecture
- contracts
- organisations
- glossary
---
# Architectural overview

This page follows a charter artefact from the file it is authored in to the guidance an agent
receives during a Mission.

Ownership (operator ruling, 2026-11-16): the charter repository
([`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter)) owns the pack schemas,
structure and validation; core is the deployable surface that assembles the charter and the packs
into the CLI; content is owned here. See the [vision](vision.md#division-of-responsibility).

## Components

| Component | Owner | Role |
| --- | --- | --- |
| Pack source (`packs/general-purpose/`, `packs/foundation/`, `packs/writing/`, the other members, `packs/<name>/`) | this repository | Authored charter artefacts, DRG fragments, presets, `pack.yaml`. |
| Pack schemas and validation | the charter (`spec-kitty-charter`) | The JSON Schemas in `contracts/packs/` at the commit pinned in `charter.lock.yaml`; CI validates every pack against them and round-trips the packs through the charter service. |
| Release archives | this repository's releases | One archive per pack and a registration index per release (`<pack>-vX.Y.Z.tar.gz`, also on ghcr.io); each archive unpacks to a directory named after the pack. A consumer registers or places the packs it wants; `general-purpose` gathers seven members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`, `analysis-research`, `planning-analysis`), taken at the same release. |
| Org pack cache | consumer machine | Packs fetched by `spec-kitty charter fetch` into `local_path`. |
| Project layer | consumer project (`.kittify/charter-packs/`) | Project-local artefacts, pack id `project`. |
| Charter Offering | the charter | The merged set a project can draw from. |
| Active Charter | the charter (`ActiveCharterService`) | What the project activated. |
| Charter context | the charter | Action-scoped guidance rendered for each Mission step. |
| Spec Kitty CLI | Build Kitty | Runs Missions; consumes charter context through the entry seams. |

## Flow

```mermaid
sequenceDiagram
  participant A as Pack author
  participant R as open-packs repo
  participant C as Core CLI release
  participant P as Consumer project
  participant Ch as Charter
  A->>R: author artefacts + drg/fragment.yaml
  R->>R: CI: Charter pack schemas, pack-doctor, Charter service
  R-->>C: release archives, one per pack
  P->>P: register packs in .kittify/config.yaml
  P->>Ch: charter fetch (git ref + subdir)
  Ch->>Ch: compose each closure by dependency (Charter Offering)
  P->>Ch: charter activate (preset or artefact)
  Ch->>Ch: record activation (Active Charter)
  P->>Ch: charter context --action implement
  Ch-->>P: guidance for this step
```

## How packs compose

The charter composes the **closure** of what a project activates: the packs it names and the packs they build on,
over `depends_on` and `parent_pack` (charter ADR-0095). One rule decides which copy of an id is in force: the copy of
the pack that builds on every other holder of the id. Around it:

- A pack that builds on another may **replace** that pack's copy of an artefact or a preset, but only explicitly, with
  an `overrides` entry in its `pack.yaml`: `{artifact, replaces, version}` or `{preset, replaces, version}`, naming the
  replaced pack's `pack_id` and the version it was written against. A bare redefinition of an id it builds on is
  refused (`pack_sibling_conflict`). An artefact replacement needs the replaced copy to be `open` (the default);
  a preset has no mutability level.
- Holders that do not build on one another are a **contest**, settled only by a common dependent that holds no copy,
  with `{artifact, member, version}`; a settlement from a pack that holds a copy is refused. Two such holders of one
  preset id cannot be settled.
- A governing preset's must-have items bind as the union of every governing copy in the closure.

Nothing is decided by where a pack comes from, who registered it, or its `pack_level`, which is an optional display
label. Each pack contributes artefacts and a Doctrine Relationship Graph (DRG) fragment; edges such as `requires`,
`suggests` and `specializes_from` connect artefacts across the packs of a closure.

[`general-purpose`](../packs/general-purpose.md) is an ordinary pack of this kind: it holds no artefacts, gathers the
general-purpose packs through `depends_on` and holds the default presets. See [Organisations](../organisations/index.md)
for how an organisation builds on it.

## Offering versus activation

The offering is everything **available**; the Active Charter is what is **in force**. In Spec
Kitty core, a kind with no activation key is unrestricted (every offered artefact of that kind is
effective), except skills, where only required skills are in force until the project activates
more. The charter service reads an absent list as nothing in force, skills included (charter
ADR-0053 decision 10; the difference from core is its divergence DIV-203).
A governing preset's must-have items are the required floor of every project whose closure holds
the pack; deactivating one is refused (see [Organisations](../organisations/index.md)).

## The charter entry seams

The CLI does not reach into charter internals. It calls two seams:

- `charter.offering.api` — read the offering: packs, artefacts, the merged graph.
- `charter.activation.api` — read and change what is active.

Today these are Python packages inside the core CLI. The charter is being extracted into
[`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter): first as an external
contract package, then as a service built against an OpenAPI 3.1 contract, with reads moving
behind the same seam before writes. Pack content and formats do not change with that move.
The charter service is not an event producer: Mission events come from the CLI and follow the
[`spec-kitty-events`](https://github.com/open-kitty/spec-kitty-events) contracts.

## Where the general-purpose packs come from

`packs/general-purpose/` and its members `packs/foundation/`, `packs/writing/`, `packs/testing/`, `packs/refactoring/`,
`packs/architecture/` and `packs/planning-analysis/` are authored here. Until #459 the aggregator was `packs/built-in/`,
seeded from Spec Kitty core (see
[`packs/general-purpose.source.yaml`](https://github.com/open-kitty/open-packs/blob/main/packs/general-purpose.source.yaml)).
Since #73 it holds no doctrine of its own, so a consumer takes the members at the same release. The maintainer-only
`spec-kitty-internal` pack is also authored here, and is not meant for consumers.
