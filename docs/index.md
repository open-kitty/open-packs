---
title: Spec Kitty Open Packs
description: "Overview of the Brain Kitty home of open Charter Packs, and how packs reach the Spec Kitty CLI through the Charter Offering."
doc_status: draft
updated: '2026-12-23'
kind: Explanation
related:
- architecture/overview
- packs
- organisations
- contracts
- glossary
---
# Spec Kitty Open Packs

**Open, free Charter Packs for [Spec Kitty](https://github.com/open-kitty/spec-kitty).** A
Charter Pack is a distributable bundle of charter artefacts — directives, tactics,
styleguides, procedures, agent profiles, skills and more — that shapes how AI agents work on
a governed project. This repository is where those packs are authored, validated and
published.

> **🚧 Work in progress.** Pack boundaries, the manifest schema and the composition mechanics
> are still moving. Nothing here is versioned for production use yet.

## Where this repository sits

Spec Kitty is organised in three product lines:

| Line | What it is | Repositories |
| --- | --- | --- |
| **Build Kitty** | The free CLI that runs Missions, plus its Mission Status Read API. | [`spec-kitty`](https://github.com/open-kitty/spec-kitty) |
| **Brain Kitty** | Governance: the charter and the Charter Packs it serves. | **this repository**, [`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter) |
| **Team Kitty** | "Multiplayer Mode": UI and multiplayer surfaces that consume the open-core APIs. | — |

Open packs are the **content** half of Brain Kitty: governed, distributable behavioural
configuration. The **logic** — resolving packs, merging their graphs, activating artefacts —
belongs to the charter.

## How packs reach the CLI

```mermaid
flowchart LR
  subgraph OP["spec-kitty-open-packs"]
    GP["packs/general-purpose/<br/>and its seven members"]
    PK["packs/* (opt-in)"]
  end
  subgraph CH["Charter (Brain Kitty)"]
    OF["Charter Offering<br/>every pack held, composed by dependency"]
    AC["Active Charter<br/>what the project activated"]
  end
  CLI["Spec Kitty CLI<br/>(Build Kitty runtime)"]
  GP -- "release archives<br/>(registered or placed)" --> OF
  PK -- "release archives<br/>(registered or placed)" --> OF
  OF -- "charter activate" --> AC
  AC -- "charter context --action" --> CLI
```

1. Every pack is released as its own reproducible, checksummed archive. A consumer gives the packs it wants to the
   charter service, by registering or placing them; no pack has a special place. `packs/general-purpose/` gathers the
   general-purpose packs, `packs/foundation/`, `packs/writing/` and four bundles (#73; named `built-in` until #459),
   and holds the default presets; its members are taken at the same release.
2. **Opt-in** packs (every other `packs/*`) are added beside the packs they build on. Packs compose only through
   their dependencies; a pack replaces what it builds on only with an explicit `overrides` entry.
3. Together with the project's own packs, they form the project's **Charter Offering**:
   everything it *can* draw from.
4. The project activates a subset — by preset or artefact by artefact — and that becomes its
   **Active Charter**.
5. At each Mission step the CLI asks the charter for the guidance that applies
   (`spec-kitty charter context --action <action>`); the charter answers through its entry
   seams (`charter.offering.api` today, an OpenAPI-contracted service later).

Read the [architecture overview](architecture/overview.md) for the full picture.

## Start here

| I want to… | Go to |
| --- | --- |
| See which packs exist | [Packs](packs/index.md) |
| Adopt my first pack | [Getting started](guides/getting-started.md) |
| Govern many projects as an organisation | [Organisations](organisations/index.md) |
| Write my own pack | [Author a Charter Pack](guides/author-a-charter-pack.md) and [Charter artefacts](artefacts/index.md) |
| Check a file format or command | [Contracts](contracts/index.md) |
| Look up a term | [Glossary](glossary/index.md) |

## Division of responsibility

| Concern | Lives in |
| --- | --- |
| Charter artefacts, packs, presets, authoring and usage guides | this repository |
| Pack schemas and structure, validation, resolution, DRG merge, activation | the charter, [`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter) (canonical owner of the logic) |
| Assembling the CLI and running Missions | core, the Spec Kitty CLI ([`spec-kitty`](https://github.com/open-kitty/spec-kitty)) |

Issues here track **pack content**; issues in the charter track **charter behaviour**. Where the
work is going is on the [roadmap](plans/roadmap.md).
