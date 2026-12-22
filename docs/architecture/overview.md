---
title: Architectural overview
description: "How a Charter Pack reaches a running Mission: pack source, the built-in pin, the three-layer Charter Offering, the Active Charter and the charter seams."
doc_status: draft
updated: '2026-12-22'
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
| Pack source (`packs/built-in/`, `packs/foundation/`, `packs/writing/`, the core bundles, `packs/<name>/`) | this repository | Authored charter artefacts, DRG fragments, presets, `pack.yaml`. |
| Pack schemas and validation | the charter (`spec-kitty-charter`) | The JSON Schemas in `contracts/packs/` at the commit pinned in `charter.lock.yaml`; CI validates every pack against them and round-trips the packs through the charter service. |
| Built-in pack pin | core CLI (`packs/built-in.source.yaml`) | Pins a commit and tree digest of this repository's `packs/built-in/`; core fetches it from there and ships it in every wheel. Since #73 `built-in` is a distribution pack, so its six members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`, `planning-analysis`) must be fetched at the same pin. |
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
  R-->>C: packs/built-in/ vendored at a pinned ref
  P->>P: register packs in .kittify/config.yaml
  P->>Ch: charter fetch (git ref + subdir)
  Ch->>Ch: merge built-in → org → project (Charter Offering)
  P->>Ch: charter activate (preset or artefact)
  Ch->>Ch: record activation (Active Charter)
  P->>Ch: charter context --action implement
  Ch-->>P: guidance for this step
```

## The three layers

The Charter Offering is built from three additive layers, later layers refining earlier ones:

1. **Built-in** — `pack_level: built-in`. The default distribution, shipped with the CLI: the `built-in` distribution pack (no artifacts, the presets) and its six members `foundation`, `writing`, `testing`, `refactoring`, `architecture` and `planning-analysis` (#73).
2. **Org** — `pack_level: org`. Any number of packs registered under `charter_packs.org.packs`;
   each may ship a governing preset whose must-have items **require** artefacts.
3. **Project** — `pack_level: project`. The project's own `.kittify/charter-packs/`.

Each layer contributes artefacts and a Doctrine Relationship Graph (DRG) fragment. The charter
merges the three graphs; edges such as `requires`, `suggests` and `specializes_from` connect
artefacts across layers. See [Organisations](../organisations/index.md) for how the org layer
is used.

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

## Where built-in content comes from

`packs/built-in/` and its members `packs/foundation/`, `packs/writing/`, `packs/testing/`, `packs/refactoring/`, `packs/architecture/` and `packs/planning-analysis/` are authored here. Core
keeps no copy (spec-kitty/spec-kitty#6451): it pins a commit and tree digest of this repository and
fetches the pack from it for tests and wheel builds. Since #73 `packs/built-in/` holds no doctrine
of its own, so core must fetch the members at the same pin before it moves its pin.
Content changes land here first; a core pin bump then picks them up (see
[`packs/built-in.source.yaml`](https://github.com/open-kitty/open-packs/blob/main/packs/built-in.source.yaml)).
The maintainer-only `internal` pack is also authored here, but it is an org pack and never
ships in the CLI wheel.
