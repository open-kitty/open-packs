<div align="center">
    <img src=".github/assets/readme-banner.png" alt="Open Packs: reusable knowledge, shared craftsmanship. Bespectacled cats unpack a case of books and tools in an archive of card drawers." width="100%"/>
    <h1>Spec Kitty Open Packs</h1>
    <p><strong>Open, free Charter Packs for Spec Kitty — the governed, distributable behavioural configuration of the Brain Kitty line.</strong></p>
</div>

[![License: MIT](https://img.shields.io/badge/license-MIT-yellow?style=flat-square)](LICENSE)
[![Status: WIP](https://img.shields.io/badge/status-work_in_progress-orange?style=flat-square)](#status)
[![Docs](https://img.shields.io/badge/docs-open--kitty.github.io-6B7A1F?style=flat-square)](https://open-kitty.github.io/open-packs/)

> [!WARNING]
> **Work in progress.** Pack boundaries, the manifest schema and the composition mechanics are
> still moving. Nothing here is versioned for production use yet.

## What this is

A **Charter Pack** is a distributable bundle of charter artefacts — directives, tactics,
styleguides, toolguides, paradigms, procedures, agent profiles, skills, glossaries and
presets — that shapes how AI agents work on a governed [Spec Kitty](https://github.com/open-kitty/spec-kitty)
project. This repository is where those packs are **authored, validated and published**.

Spec Kitty has three product lines:

| Line | What it is |
| --- | --- |
| **Build Kitty** | The free CLI that runs Missions, and its Mission Status Read API. |
| **Brain Kitty** | Governance: the charter ([`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter)) and the Charter Packs it serves — **this repository**. |
| **Team Kitty** | "Multiplayer Mode": UI and multiplayer surfaces that consume the open-core APIs. |

## How packs reach the CLI

```mermaid
flowchart LR
  BI["packs/built-in/<br/>(distribution: foundation, writing + 4 core bundles)"] -- vendored at release --> OF
  PK["packs/* (org)"] -- registered + fetched --> OF
  OF["Charter Offering<br/>built-in + org + project"] -- charter activate --> AC["Active Charter"]
  AC -- charter context --> CLI["Spec Kitty CLI"]
```

- **`packs/built-in/`** is the built-in *distribution pack* (#73): it holds no artifacts of its own
  and aggregates its six members, [`foundation`](packs/foundation/), [`writing`](packs/writing/),
  [`testing`](packs/testing/), [`refactoring`](packs/refactoring/), [`architecture`](packs/architecture/)
  and [`planning-analysis`](packs/planning-analysis/), which must be fetched at the same pinned, checksummed commit. Each `vX.Y.Z`
  release publishes every pack as a reproducible archive with a `.sha256`, so a consumer can
  pin a release instead of a commit.
- **Every other `packs/*`** (the stacks, `pack-authoring` and the topical and process packs) is an opt-in org-tier pack. A project registers them in `.kittify/config.yaml`
  and fetches them with `spec-kitty charter fetch`.
- Together with the project's own layer they form the project's **Charter Offering**; what the
  project activates from it is its **Active Charter**. At each Mission step the CLI asks the
  charter for the guidance that applies.

The **logic** — the pack schemas and structure, validation, resolution, the Doctrine
Relationship Graph (DRG) and activation — is owned by the charter repository,
[`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter). Core is the deployable
surface that assembles the charter and the packs into the CLI. This repository holds **content
and packaging**, pinned to a charter release (`service-v*`) by default.

## The packs

| Pack | Tier | What it is |
| --- | --- | --- |
| [`built-in`](packs/built-in/) | built-in | The default distribution: aggregates `foundation`, `writing`, `testing`, `refactoring`, `architecture` and `planning-analysis`, holds the presets. |
| [`foundation`](packs/foundation/) | built-in | The basis: base profiles (Generic Giannis, implementer, reviewer, analyst, and the human-performed operator profile human-in-charge), the software-dev, plan and research missions, every cross-cutting directive with its how-tos, including adversarial-review squads. |
| [`writing`](packs/writing/) | built-in | Documentation, communication and glossary doctrine, and the documentation mission. |
| [`testing`](packs/testing/) | built-in | Test design, BDD and mutation testing; the base for the stack packs. |
| [`refactoring`](packs/refactoring/) | built-in | The refactoring catalogue and semantic compression. |
| [`architecture`](packs/architecture/) | built-in | Domain-driven design and C4 modelling. |
| [`planning-analysis`](packs/planning-analysis/) | built-in | Planning, research, retrospectives and brownfield analysis. |
| [`pack-authoring`](packs/pack-authoring/) | org (opt-in) | Doctrine and Charter Pack authoring. |
| [`python`](packs/python/), [`javascript`](packs/javascript/), [`drupal`](packs/drupal/), [`java`](packs/java/) | org (opt-in) | The language stacks. |
| [`rust`](packs/rust/), [`go`](packs/go/) | org (opt-in) | The Rust and Go stacks, authored here (#191, #192). |
| [`spdd`](packs/spdd/) | org (opt-in) | Structured-Prompt-Driven Development (REASONS canvas). |
| [`qa`](packs/qa/) | org (opt-in) | QA and promise traceability. |
| [`event-driven`](packs/event-driven/) | org (opt-in) | Event-sourced design: versioned events, projections, idempotent consumers. |
| [`cave-kitty`](packs/cave-kitty/) | org (opt-in) | A terse, outcome-first communication voice. |
| [`internal`](packs/internal/) | org (maintainers) | Spec Kitty's own maintainer pack; never shipped in the CLI. |

Generated per-pack reference: [Packs](https://open-kitty.github.io/open-packs/packs/).

## Quick start

```yaml
# .kittify/config.yaml
charter_packs:
  org:
    packs:
      - name: qa
        local_path: "${SPEC_KITTY_PACK_HOME}/qa"
        source_type: git
        url: "https://github.com/open-kitty/open-packs.git"
        ref: "<commit SHA or tag>"   # never a branch
        subdir: packs/qa
```

```bash
spec-kitty charter fetch --pack qa
spec-kitty charter pack list
spec-kitty charter activate directive QA_001
```

Full walkthrough: [Getting started](https://open-kitty.github.io/open-packs/guides/getting-started/).

### Pull a pack as a package

Each release from `v0.3.0` on also publishes every pack as an OCI artifact on ghcr.io, with the same bytes as the
release asset (#455). The archive layer's digest is the sha256 in the release's `.sha256`:

```bash
oras pull ghcr.io/open-kitty/open-packs/qa:0.3.0 -o qa/     # qa-v0.3.0.tar.gz and qa-v0.3.0.source.yaml
oras pull ghcr.io/open-kitty/open-packs/registration-index:0.3.0
```

A pushed version is never overwritten. Pin by digest (`…/qa@sha256:<digest>`) as you would pin a tag and commit.

## For organisations

Packs are layered **built-in → org → project**. An org pack can make artefacts mandatory for
every project whose closure holds it with a governing preset (preset items marked `must_have: true`)
and lock them with `policy.yaml` ([Enforce presets on an organization's projects](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/guides/enforce-org-presets.md)); the built-in pack ships `default` and `minimal` presets as standard
provisionings. See [Organisations](https://open-kitty.github.io/open-packs/organisations/).

## Documentation

The docsite is built with [doc-kitty](https://github.com/open-kitty/doc-kitty) from [`docs/`](docs/):

- [Overview](https://open-kitty.github.io/open-packs/) and [architecture](https://open-kitty.github.io/open-packs/architecture/overview/)
- [Charter artefacts](https://open-kitty.github.io/open-packs/artefacts/) — the structure of each kind
- [Contracts](https://open-kitty.github.io/open-packs/contracts/) — pack files, registration, commands, charter seams
- [Guides](https://open-kitty.github.io/open-packs/guides/) — use, compose, author, validate, publish
- [Glossary](https://open-kitty.github.io/open-packs/glossary/)

## Status

| Aspect | State |
| --- | --- |
| Packs | `built-in` (distribution of `foundation`, `writing` and the `testing`, `refactoring`, `architecture` and `planning-analysis` core bundles), five opt-in bundles (`pack-authoring`, `python`, `javascript`, `drupal`, `java`) carved from it (#73), the `rust` and `go` stack packs, and `qa`, `event-driven`, `cave-kitty`, `spdd`, `internal` exist; the wider [catalog](docs/packs/catalog-proposal.md) is proposed. |
| Validation | CI validates every pack against the [spec-kitty-charter pack schemas](https://github.com/open-kitty/spec-kitty-charter/tree/main/contracts/packs), not against the core CLI. |
| Compound packs (`depends_on`) | Planned ([spec-kitty#2467](https://github.com/open-kitty/spec-kitty/issues/2467)). |
| Trust / verified distribution | Planned ([spec-kitty#2539](https://github.com/open-kitty/spec-kitty/issues/2539)). |

Issues here track **pack content**; issues in [core](https://github.com/open-kitty/spec-kitty/issues)
track **charter behaviour**.

## Contributing

Pack proposals, corrections and authoring feedback are welcome — see
[CONTRIBUTING](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). To propose or
change a pack, follow [Contribute a pack](docs/guides/contribute-a-pack.md). Packs can ship
executable assets, so read the [security position](SECURITY.md) before proposing one.

## License

[MIT](LICENSE). Charter content is free to use, adapt and redistribute.
