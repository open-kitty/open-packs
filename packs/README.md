# Packs

This directory holds the materialized Charter Packs:

- the general-purpose packs, gathered by [`general-purpose/`](general-purpose/README.md):
  [`foundation/`](foundation/README.md), [`writing/`](writing/README.md) and the bundles [`testing/`](testing/README.md),
  [`refactoring/`](refactoring/README.md), [`architecture/`](architecture/README.md),
  [`analysis-research/`](analysis-research/README.md) and [`planning-analysis/`](planning-analysis/README.md);
- the opt-in bundles carved from the former `built-in` pack by #73: [`pack-authoring/`](pack-authoring/README.md), [`python/`](python/README.md),
  [`javascript/`](javascript/README.md), [`drupal/`](drupal/README.md) and [`java/`](java/README.md);
- the opt-in stack packs [`rust/`](rust/README.md) and [`go/`](go/README.md);
- the topical packs [`cave-kitty/`](cave-kitty/README.md), [`event-driven/`](event-driven/README.md),
  [`quality-assurance/`](quality-assurance/README.md), [`spdd/`](spdd/README.md) and
  [`eu-law-red-flags/`](eu-law-red-flags/README.md), and the maintainer pack
  [`spec-kitty-internal/`](spec-kitty-internal/README.md).

Each directory is named after the `name` its `pack.yaml` declares, so a release archive unpacks to the directory a
charter service serves the pack under (#492).

The rest of the [catalog proposal](../docs/packs/catalog-proposal.md) is still open.

Each pack is a directory using the canonical layout:

```
packs/<pack-name>/
├── directives/          # *.directive.yaml
├── tactics/             # *.tactic.yaml
├── styleguides/         # *.styleguide.yaml
├── toolguides/          # *.toolguide.yaml
├── paradigms/           # *.paradigm.yaml
├── procedures/          # *.procedure.yaml
├── agent_profiles/      # *.agent.yaml
├── assets/              # asset files + *.asset.yaml sidecars
├── glossaries/         # <id>.glossary.yaml glossary contexts
├── presets/             # <name>.yaml activation presets
├── drg/fragment.yaml    # additive DRG fragment
├── pack.yaml            # the descriptor: identity, dependencies and overrides (required)
├── README.md            # the pack document: its description, served by the charter
└── policy.yaml          # optional mutability levels (open, extendable, locked)
```

See [Author a Charter Pack](../docs/guides/author-a-charter-pack.md) to add one, and
[Validate a pack](../docs/guides/validate-a-pack.md) before you open a PR. CI validates every
directory here on each pull request (`scripts/ci/validate-packs.sh`).

Every pack is an ordinary pack: packs compose only through `depends_on` (and `parent_pack`), and a pack's
`pack_level` label is display text that decides nothing (charter ADR-0095). [`general-purpose/`](general-purpose/README.md)
holds no artifacts; it gathers [`foundation/`](foundation/), [`writing/`](writing/), [`testing/`](testing/),
[`refactoring/`](refactoring/), [`architecture/`](architecture/) and [`planning-analysis/`](planning-analysis/), pinned
exactly and released in lockstep, and holds the `default` and `minimal` presets. `foundation` and `writing` carry root
`*.graph.yaml` shards instead of `drg/fragment.yaml`; every other pack that has graph data keeps a
`drg/fragment.yaml`. Every pack in this directory carries the `pack-manifest.yaml` the charter derives
(#255), stamped by the pinned charter's `pack-doctor remediate` (#347; see
[Pack manifests](../docs/guides/validate-a-pack.md#pack-manifests)). Every pack's tree digest is recorded in
`packs/<name>.source.yaml` and checked by `scripts/ci/check-pack-digests.sh`; see
[`general-purpose.source.yaml`](general-purpose.source.yaml) for its provenance. The stacks and `pack-authoring`, carved
from the former `built-in` pack by #73, are opt-in: `pack-authoring`, `python`, `javascript`, `drupal` and `java`.
