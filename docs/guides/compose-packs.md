---
title: Compose packs
description: How the charter composes Charter Packs by dependency, how a pack replaces an artefact or a preset it builds on with an explicit overrides entry, and how conflicts resolve.
doc_status: wip
updated: '2026-12-25'
kind: How-To
related:
- guides/use-a-charter-pack
- packs/catalog-proposal
---
# Compose packs

The charter composes Charter Packs by dependency: a pack brings in the packs it builds on, and replaces their
artefacts or presets only where it says so. Knowing that rule is the key to keeping a project's context lean while
still pulling in exactly the governance you want.

> **🚧 WIP.** The packs here follow the charter service's composition rules (charter ADR-0095, Charter S2), and the
> as-is CLI rejects `depends_on` ([ADR 2026-11-04-1](../architecture/adr/2026-11-04-1-strict-pack-composition-and-the-end-of-cli-compatibility.md)).
> The tag `pre-charter-cutover` marks the last commit that was semi-compatible with it.

## Packs compose by dependency

Every pack is an ordinary pack. The charter composes the **closure** of what a project activates: the packs it names
and every pack they build on, over `depends_on` and `parent_pack`. No pack outranks another for where it comes from,
who registered it or its `pack_level`, which is an optional display label that decides nothing. When two packs of a
closure hold the same id, one rule decides which copy is in force: the copy of the pack that **builds on every other
holder** wins, and only where it says so.

### Replacing something you build on

A pack that holds its own copy of an id (or of a preset) that a pack it builds on holds too must say so, with an
`overrides` entry in its `pack.yaml`. The entry names the replaced pack by `pack_id` and the version of that pack it
was written against:

```yaml
# pack.yaml of a pack that builds on foundation and general-purpose
schema_version: '2.0'
pack_id: 01MYORGPACK0000000000000AA
pack_version: 1.0.0
name: acme
depends_on:
- pack_id: 01M75HSYR9S9KPA372PHGT0EX3   # foundation
  range: '>=5.0,<6'
- pack_id: 01ARWG13C000000000000000FG   # general-purpose
  range: '>=6.0,<7'
overrides:
- artifact: tactic:acceptance-test-first          # acme's own tactics/…/acceptance-test-first.tactic.yaml
  replaces: 01M75HSYR9S9KPA372PHGT0EX3
  version: 4.0.0
- preset: default                                 # acme's own presets/default.yaml
  replaces: 01ARWG13C000000000000000FG
  version: 6.0.0
```

- An artefact replacement needs the replaced copy to be `open`, which is the default when the pack's `policy.yaml`
  names no level for it (charter ADR-0063). A copy held `extendable` or `locked` cannot be replaced: the replacement
  is refused `override_not_permitted`. In this repository only `foundation`'s `agent_profile:generic-agent` is locked.
  Presets have no mutability level, so a preset replacement has no such gate.
- Without the entry, the same pack is refused **`pack_sibling_conflict`**: at composition, at registration and by
  pack-doctor. The detail names the fix:

  ```text
  pack `acme` (01MYORGPACK0000000000000AA) redefines the preset `default` of pack `general-purpose`
  (01ARWG13C000000000000000FG), a pack it builds on, without a preset replacement entry; declare an overrides entry
  {preset: default, replaces: 01ARWG13C000000000000000FG, version: 6.0.0}
  ```

  This repository keeps a witness of each: the invalid fixtures `bare-redefinition` and `preset-redefinition`
  ([Validate a pack](validate-a-pack.md#the-charter-service-job)).
- Namespaced ids avoid the question. Keep replacements intentional and rare.

### Several independent packs

A project can take several packs that do not depend on one another, say a DDD pack, a Java pack and a testing pack.
Each contributes its artefacts additively. When two of them hold the same id, neither builds on the other: that is a
**contest**, refused `pack_sibling_conflict` until a pack that builds on both, and holds no copy, settles it:

```yaml
overrides:
- artifact: styleguide:naming
  member: 01M75PCTK534T6D38GECDYXYG0   # the contestant whose copy is in force (java)
  version: 3.1.0
```

A settlement from a pack that does not build on every contestant is ignored; of two counting settlers, the one that
builds on the other decides; unordered settlers that agree pass; and settlers that disagree, including one settler
whose entries name different members, are refused (charter ADR-0095 decision 3, DC-6, DC-13, DC-27).

Two presets with one id from packs that do not build on one another are refused; no entry settles them. The
must-have items of every governing preset copy in the closure bind together, as their union.

### Compound packs (`depends_on`)

A pack **depends on** the packs it builds on, and may then reference their artefacts. This is the head of
`packs/quality-assurance/pack.yaml`:

```yaml
schema_version: '2.0'
pack_id: 01M6MF4FV4AMQF4RC8CY6JNESX
name: quality-assurance
pack_level: org
pack_drg: drg/fragment.yaml
depends_on:
- pack_id: 01M75HSYR9S9KPA372PHGT0EX3   # foundation
  range: '>=5.0,<6'
- pack_id: 01M75PCTEKGDXQW59TGSFQQ9QT   # planning-analysis
  range: '>=5.0,<6'
- pack_id: 01M75PCTC6HS38NX8HJGT26VTP   # testing
  range: '>=5.0,<6'
```

`depends_on` names a pack by its `pack_id`, not its name, and takes a version range. The dependency must be held by
the service too: the service does not fetch it, and refuses a `depends_on` that no held pack answers
(`pack_dependency_unknown`).

Here, every pack depends on the packs it references, and on nothing else: `foundation`, `writing`, one of the
bundles `testing`, `refactoring`, `architecture`, `analysis-research` or `planning-analysis`, or one of the opt-in bundles: `pack-authoring`,
`python`, `javascript`, `drupal`, `java`, `go` and `rust` (#73). `general-purpose` holds no artefacts, so no pack here depends on it to
reach one; a consumer's pack depends on it to bring the general-purpose packs and their presets into its closure.

#### Referencing another pack's artifact

A reference to an artifact another pack holds names that pack. The name is the `name` in its
`pack.yaml`, which here is also its directory, so `packs/quality-assurance` answers to `quality-assurance`. References live on
graph edges, in the form `<pack>::<kind>:<id>`:

```yaml
# An edge in packs/quality-assurance/drg/fragment.yaml.
- source: procedure:qa-description-to-acceptance-ci
  target: testing::tactic:bdd-scenario-formulation
  relation: suggests
```

A reference to your own pack's artifact stays bare. The qualified pack must be in your pack's
`depends_on` closure and must hold the artifact. The charter service refuses anything else, and
[this repository's gate](validate-a-pack.md) says so first.

## Conflict resolution

The charter service decides, and pack-doctor reports the same codes before you register:

- a pack that redefines an id or a preset of a pack it builds on without an `overrides` entry, holders that do not
  build on one another and that no settlement settles, a replacement that names a pack it does not build on or an id
  that pack does not hold, and a settlement by a pack that holds the contested id are refused
  **`pack_sibling_conflict`**;
- a replacement or settlement that would displace a copy that is not `open` is refused **`override_not_permitted`**;
- a dependency no held pack answers is refused **`pack_dependency_unknown`**, and a cycle **`pack_dependency_cycle`**.

A pack's DRG fragment (`drg/fragment.yaml`) is **additive**: it adds nodes and edges, and replaces an artefact only
through an `overrides` entry in `pack.yaml`.

## Keeping context lean

Composition multiplies the charter artefacts in play. Two habits keep sessions from flooding:

1. **Add only the packs your project's domain needs.** Prefer a focused stack over "activate
   everything."
2. **Activate only what you use.** The active charter (`activated_<kind>` keys, presets via
   `spec-kitty charter activate --preset`) constrains which offered artifacts resolve, which is
   the mechanism that stops multi-pack projects from ballooning context.

## See also

- [Use a Charter Pack](use-a-charter-pack.md)
- [Pack catalog proposal](../packs/catalog-proposal.md) — proposed packs and the compound
  stacks built on them.
