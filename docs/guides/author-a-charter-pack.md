---
title: Author a Charter Pack
description: Lay out a Spec Kitty 4.x Charter Pack, write schema-valid artifacts, namespace IDs, add a DRG fragment, and optionally ship presets, a governing preset and a policy.yaml.
doc_status: wip
updated: '2026-12-29'
kind: How-To
related:
- guides/validate-a-pack
- guides/publish-a-pack
- packs/catalog-proposal
---
# Author a Charter Pack

This guide walks a pack author from an empty directory to a validated pack. It adapts the
canonical upstream reference,
[How to create an org Charter Pack (core)](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/governance/create-an-org-doctrine-pack.md),
for the open-packs marketplace. Where that guide and the artifact schemas disagree, Charter decides: its pack
schemas, pack-doctor and the Charter service, as [Validate a pack](validate-a-pack.md) describes. You do **not** need a Spec Kitty project to author a pack.

## 1. Lay out the directory

One directory per artifact kind, directly under the pack root. The artifact directories are
optional: a pack holds a directory when it has content of that kind. A pack ships its graph relations as a
`drg/fragment.yaml` (see step 4), or, for the generated built-in bundles (`foundation`, `writing`), as root
`<kind>.graph.yaml` shards (ADR 2026-11-11-1); a pack of presets only, such as `general-purpose`, needs
neither. Spec Kitty 4.x reads only this layout: the 3.x nested `<pack>/doctrine/<kind>/<layer>/` layout is ignored.

**Subfolders.** Inside the directory of a directive, tactic, styleguide, paradigm, procedure, agent profile, skill
or asset you may group files into category subfolders, for example `tactics/security/<id>.tactic.yaml`. Charter
matches those kinds by their suffix at any depth, and an artifact's id comes from the file, not its folder, so a
subfolder changes nothing a consumer sees; it is there for the people who read the pack. Charter fixes the place
of the other kinds: guards, lifecycles, glossaries, anti-patterns, event registries and mission types stay at
`<kinds>/<id>.<kind>.yaml` (anywhere else is refused), presets at `presets/<id>.yaml`, and a toolguide's
`<id>.guide.md` directly in `toolguides/`. Prefer subfolders when a directory holds many different files, and keep a small
directory flat. There is no hard rule: a flat directory with more than 15 files is a warning light to consider
subdividing, and the gate prints a notice for one (`scripts/ci/check_flat_dirs.py`), never a failure. Avoid a
lone subfolder that only repeats the pack's name (`testing/tactics/testing/`), a folder for a single file, and
a mix of one or two flat files beside folders of the same kind. A category that shares the pack's name beside
other categories is fine (`refactoring/tactics/refactoring/` beside `code-patterns/`). Templates are the exception: a template's id is
derived from its path, so moving one renames it.

```
my-pack/
├── pack.yaml                   # required: the pack's descriptor, with its pack_id and name
├── README.md                   # recommended: the pack document, its description (see below)
├── directives/                 # *.directive.yaml — project rules
├── tactics/                    # *.tactic.yaml — domain tactics
├── styleguides/                # *.styleguide.yaml — style standards
├── toolguides/                 # *.toolguide.yaml — tool usage rules
├── paradigms/                  # *.paradigm.yaml — paradigm definitions
├── procedures/                 # *.procedure.yaml — operational procedures
├── agent_profiles/             # *.agent.yaml — agent personas
├── glossaries/                 # <id>.glossary.yaml — glossary contexts (terminology)
├── anti_patterns/              # *.anti-pattern.yaml — named anti-patterns (rejects targets)
├── assets/                     # *.asset.yaml sidecars plus the files they describe
├── templates/                  # template payloads (ids derived from their path)
├── skills/                     # *.skill.yaml — agent skills
├── missions/                   # <type>/<type>.mission-type.yaml plus steps/, templates/, enhancements/
├── lifecycles/                 # *.lifecycle.yaml — lifecycles (lanes and transitions)
├── guards/                     # *.guard.yaml — guards on a lifecycle's transitions
├── event_registries/           # *.event-registry.yaml — event registries
├── presets/                    # <name>.yaml — activation presets
├── routing_catalogs/           # *.routing-catalog.yaml — routing catalogs
├── drg/fragment.yaml           # additive DRG fragment (the DRG file an org pack authors)
├── <kind>.graph.yaml           # generated graph shards, at the root only (built-in bundles)
├── facets.yaml                 # optional: facets
├── policy.yaml                 # optional: mutability levels (open, extendable, locked)
└── pack-manifest.yaml          # tooling only: derived by the charter, never hand-written
```

Every pack needs a `pack.yaml`: [the gate](validate-a-pack.md) and the charter service both refuse a
pack without one. Its fields are in [the contracts reference](../contracts/index.md). If your pack
references another pack's artifact, it declares `depends_on` and qualifies that reference as
`<pack>::<kind>:<id>`. [Compose packs](compose-packs.md) has the details.

Four pack-root files are easy to confuse, so keep their roles apart:

| File | Who writes it | What it holds |
| --- | --- | --- |
| `pack.yaml` | you (hand-authored) | The descriptor, at `schema_version: "2.0"` (required): identity and lineage (`pack_id`, `name`, `pack_version`, `parent_pack`, `depends_on`), the explicit `overrides` of what it builds on, the optional `pack_level` display label (decides nothing), plus optional `mutability_policy` and `fallback_profile`. Its charter schema is closed — it has no prose fields. |
| `policy.yaml` | you (hand-authored, optional) | Mutability levels (`open`, `extendable`, `locked`) per artifact kind or artifact; `pack.yaml` points to it with `mutability_policy`. A declared fallback profile must be `locked` here. |
| `README.md` | you (hand-authored) | The pack **document**, its description: an H1 title, a preamble of "what it is and why" prose, then optional H2 sections (provenance goes in a `## Provenance` section). The charter holds and serves it; the generated reference page renders the preamble under its Purpose heading. `pack.md` and `PROVENANCE.md` are retired and refused. |
| `pack-manifest.yaml` | tooling only | The constituent inventory and content hashes, derived from the pack. |

> **Do not hand-write `pack-manifest.yaml`.** The charter derives its lists from the pack: every
> artifact file and every preset, in path order. It refuses a manifest with any other lists
> (`manifest_membership`) and one whose hashes do not match the files (`manifest_stale`), but it accepts a
> pack with none. In this repository, the pinned charter's `pack-doctor remediate` writes it. The schema pass
> refuses a pack whose manifest is missing (a house rule), and the gate's pack-doctor run refuses one whose
> manifest differs. `remediate` also rewrites every file the charter models in canonical form, so comments in
> those files do not survive (see
> [Validate a pack](validate-a-pack.md#pack-manifests)).

## 2. Write artifacts — one rule per file

Each file conforms to the same YAML schema Spec Kitty uses everywhere. Every artifact carries
`schema_version: "1.0"` and a unique `id`; fill the required fields for its kind and save it in
the matching directory. Example directive:

```yaml
# directives/acme-001-secret-handling.directive.yaml
schema_version: "1.0"
id: ACME_001_SECRET_HANDLING
title: Never commit credentials to the repository
intent: |
  Secrets must be supplied via environment or secret manager. Pre-commit hooks
  must scan staged content for known credential shapes.
enforcement: required        # default level: required | lenient-adherence | advisory
```

The `enforcement` value is the directive's **default** [enforcement level](../glossary/index.md); which
level applies in a project is the adopting charter's decision
([spec-kitty#5207](https://github.com/open-kitty/spec-kitty/issues/5207)). A `lenient-adherence`
directive must list at least one `explicit_allowances` entry: the deviations it permits. Write the
rule in the directive's text, never how strictly it binds ("advisory in v1", "this is mandatory",
"binding"), in the directive or in a step, tactic or graph edge that cites it. The vocabulary guard
refuses the explicit phrasings ("advisory in v1", "this directive is binding"); a claim made with a
single bare word is left to review
(see [ADR 2026-11-18-1](../architecture/adr/2026-11-18-1-directive-enforcement-is-a-pack-supplied-default.md)).

Required fields per kind:

| Kind | `id` shape | Required fields |
| --- | --- | --- |
| directive | upper case, `^[A-Z][A-Z0-9_-]*$` | `schema_version`, `id`, `title`, `intent`, `enforcement` |
| tactic | lower-case kebab | `schema_version`, `id`, `name`, `steps` |
| procedure | lower-case kebab | `schema_version`, `id`, `title`, `description`, `entry_condition`, `exit_condition`, `steps` |
| styleguide | lower-case kebab | `schema_version`, `id`, `title`, `scope`, `principles` — a list of `{name, description}` items (ADR-0067) |
| toolguide | lower-case kebab | `schema_version`, `id`, `tool`, `title`, `guide_path` (`<id>.guide.md`), `summary` |
| paradigm | lower-case kebab | `schema_version`, `id`, `name`, `summary`, optional `principles` — the same `{name, description}` items a styleguide uses |
| agent profile | `profile-id` (not `id`) | `profile-id`, `name`, `role`, `purpose`, `specialization` |

A paradigm's `principles` are optional in the schema but expected here. Give each paradigm an
ordered list of `{name, description}` items (name 1-64 characters, unique ignoring case;
description 1-255 characters), placed directly after `summary`. Write them like Kent Beck's Test
Desiderata: typically four to seven short core ideas that explain why the practices the paradigm
brings in belong together. They are not rules or steps, and must not restate the paradigm's tactics
or directives.

```yaml
principles:
  - name: Small changes
    description: A small change is easier to review, verify and undo.
```

Resist dumping a whole policy page into one artifact — split so each rule can be cited
individually in lint advisories and review feedback.

### Language names

Language is an ordinary facet, `foundation::language`, declared in `packs/foundation/facets.yaml`
(charter I-1, A1). An artifact that is specific to some languages says so with an applicability
condition:

```yaml
applicability:
- facet: foundation::language   # bare `language` inside the foundation pack
  any_of:
  - java
  - kotlin
```

A condition says only when the artifact pertains. Adoption never reads it, and a project
states its languages as environment facts (`language: [java]`), not as an activation filter.

A project establishes the environment it works in as facts on its activation, and a request may
refine them. Establish every value the project works in: a request that states a value outside the
established set contradicts it, and every condition on that facet then reads as undetermined, not
applicable. For example, a project that establishes `medium: [human-facing-text, source-code]` and
then asks about a lockfile edit with `medium: machine-output` finds `DIRECTIVE_034` and the
supply-chain toolguides undetermined. Establish `machine-output` too if the project edits
configuration, lockfiles or other machine-readable files.

- Use a value the facet declares: the language's own lowercase name, one per language. To add
  a language, add the value to `facets.yaml` (or extend the facet from your own pack).
- Never use a runtime or platform family, such as `jvm`. Facet values are compared as plain
  ids, so a `jvm` value never matches a project that states `language: java`. List every
  language the artifact really covers instead, for example `[java, kotlin]` for Maven and
  Gradle mechanics.
- Language-neutral content carries no language condition.

`scripts/ci/check_vocabulary.py` refuses runtime-family names.

## 3. Namespace your IDs

Pack IDs are global across a closure: an id a pack you build on already holds is a redefinition. Prefix your
IDs to keep collisions visible:

| Artifact type | File pattern | Recommended ID prefix |
| --- | --- | --- |
| Directives | `*.directive.yaml` | `<ORG>_<SEQ>_<SLUG>` |
| Tactics | `*.tactic.yaml` | `<org>-tac-<seq>` |
| Styleguides | `*.styleguide.yaml` | `<org>-sty-<seq>` |
| Toolguides | `*.toolguide.yaml` | `<org>-tg-<seq>` |
| Paradigms | `*.paradigm.yaml` | `<org>-par-<seq>` |
| Procedures | `*.procedure.yaml` | `<org>-proc-<seq>` |
| Agent profiles | `*.agent.yaml` | `<org>-<role>` |

### Replacing something you build on

A pack may hold its own copy of an id, or of a preset, that a pack it builds on holds, but only by saying so. Declare an
`overrides` entry in `pack.yaml`, naming the replaced pack by `pack_id` and the version of it you wrote against
(charter ADR-0095):

```yaml
# pack.yaml (schema_version '2.0')
overrides:
  - artifact: directive:DIRECTIVE_001        # your directives/…directive.yaml with id DIRECTIVE_001
    replaces: 01M75HSYR9S9KPA372PHGT0EX3     # foundation
    version: 4.0.0
  - preset: default                          # your presets/default.yaml
    replaces: 01ARWG13C000000000000000FG     # general-purpose
    version: 6.0.0
```

- An artefact you replace must be `open` in its pack, which it is unless that pack's `policy.yaml` names another
  level for it (the default is `open`, charter ADR-0063): an `extendable` or `locked` copy cannot be replaced
  (`override_not_permitted`). A preset replacement has no mutability gate.
- Without the entry the pack is refused `pack_sibling_conflict` (a bare redefinition), at registration and by
  pack-doctor alike.
- A DRG `overrides` edge and `replaceable-builtins.yaml` are not how a replacement is declared; the entry in `pack.yaml`
  is. See [Compose packs](compose-packs.md#replacing-something-you-build-on).

Keep such replacements intentional and rare.

## 4. Add the DRG fragment

An org pack ships a `drg/fragment.yaml` even when it adds no relations: the pack schemas accept a
pack without one, but a consumer may refuse it (Spec Kitty's `doctor charter-packs`, for example, fails with "org pack missing:
…/drg/fragment.yaml not found"). An empty fragment is `nodes: []` and `edges: []`. Add the pack's
typed graph relations there:

```yaml
# drg/fragment.yaml
nodes: []   # nodes are inferred from artifact files
edges:
  - source: directive:ACME_001_SECRET_HANDLING
    target: tactic:acme-tac-001-scan-staged
    relation: requires
```

Endpoints are `<kind>:<id>`. The fragment is **additive only**. Any pack may also carry graph
shards (`<name>.graph.yaml`). Keep them at the pack root, the one place every charter reads them. The
charter no longer models a shard below the root (`drg/<kind>.graph.yaml`) or a `charter.yaml`: each
is warned as `file_not_held`, not held and not judged, and the whole-pack round trip still names it.

### Conditions on relationships

An edge, usually `requires` or `suggests`, can say in `when` in which circumstances it holds. Readers see that text next
to a word such as "when", so write only the circumstance: `fixing a bug`, not `when fixing a bug`.

A `requires` with a `when` is still followed when Charter works out what an item requires. If the item can be used
without the target even in that circumstance, write `suggests`.

## 5. Ship presets and policy (optional)

A **preset** is a named set of activations a consumer applies with
`spec-kitty charter activate --pack <pack> --preset <id>`. The file name is the preset id. This
repository validates presets in the charter's **sanitized shape** (charter ADR-0042): a
`schema_version` of `"1.0"`, an `id` equal to the file name, a `description`, and each activation
list holding `{id: ...}` items with the artifact's own `id` (not its file name):

```yaml
# presets/acme.yaml
schema_version: "1.0"
id: acme
description: Turn on the Acme rules.
activated_directives:
  - id: ACME_001_SECRET_HANDLING
# activated_<kind>: absent = unrestricted; a list is never empty.
# activated_mission_types: [{id: ...}] activates mission types.
```

A preset is self-contained, not incremental: it is the whole activation selection for the kinds
it names, not a delta on top of other presets. Which agent profiles it holds is an operator's
choice, so a preset need not fill every role its mission types name; list the profiles you want
in force and leave the rest out.

The old shape (`name:`, `activated_directives: [ACME_001_SECRET_HANDLING]`,
`mission_type_activations`) fails validation. Core up to 4.0.0rc8 reads only the old shape.

To put artifacts in force for every project whose closure holds an org pack, mark them
`must_have: true` in a preset. A preset with at least one must-have item is a **governing
preset**: its must-have items are the required floor of every project whose closure holds the
pack, and the charter refuses to deactivate one (`409 artifact_required`). To stop projects
changing an artifact as well, give it the level `locked` in `policy.yaml` and point `pack.yaml`'s
`mutability_policy` at that file:

```yaml
# presets/base.yaml
schema_version: "1.0"
id: base
description: The required floor of every Acme project.
activated_directives:
  - id: ACME_001_SECRET_HANDLING
    must_have: true
```

Keep a pack opt-in by shipping only convenience presets (no must-have items).
`org-charter.yaml` and the `active_charter` key of `pack.yaml` are retired: the charter refuses a
pack that ships the file (`retired`) and cannot read a descriptor that declares the key. The
charter's guide [Enforce presets on an organization's projects](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/guides/enforce-org-presets.md) shows how to convert one.

### Mission step inputs

A mission type's step lists what it needs under `expected_input_artifacts`. Reuse the
`artifact_key` of the step that produces the artifact, and mark the input `blocking: true` only
when that producer's `expected_output_artifacts` entry is `blocking`. An input whose producer is
not blocking stays non-blocking, so a step is not held up by an artifact that may legitimately be
absent.

### Step substeps

What a step does is written on the step itself, as `substeps` (charter ADR-0077; the separate
step-contract files are retired). Each substep has an `id`, a letter-first kebab slug of at most 64
characters unique within its step, and a `description`, with an optional `command`, `inputs`,
`guidance` and `delegates_to`. `delegates_to` names one guidance `kind` and its `candidates`, each
written `[<pack>::]<id>`: bare when your pack holds it, qualified with the pack's name when another
pack of the `depends_on` closure does.

The charter checks two links in the DRG fragment or graph documents. Every step is linked from its
mission type by a `mission_type:<type> -requires-> action:<type>/<step>` edge, and every delegation
candidate by a `scope` edge from that step's action. See charter ADR-0077 decisions 2 and 4; each relation
joins only the endpoint kinds decision 5 allows.

**A `scope` edge narrows; it does not add.** A directive, tactic or paradigm in force without any `scope` edge is listed
for all work, mission steps included; other kinds are listed only when something listed requires or suggests them. One
`scope` edge is enough to list the item only for the steps that name it. Ordinary work then shows it only if a profile or
a listed item brings it in (charter ADR-0088). Give an item `scope` edges only if its text is about those steps, or if a
step delegates to it. If it applies everywhere but not to every kind of work, leave the edges out and state an
`applicability` condition instead, where its schema has that field.

Before you remove a `scope` edge, check what selecting the mission type with a cascade puts in force: the edge may be
what brings the item along.

## 6. Reuse existing artifacts

Many open packs are **carved from the former `built-in` corpus** (now the general-purpose packs) rather than written
from scratch. When a pack's purpose maps to existing directives, tactics and the like, reference them in
the pack's tracking issue and, where the pack is a curated subset, keep IDs stable so
consumers recognize them. See the [pack catalog proposal](../packs/catalog-proposal.md) for
the source-artifact mapping per proposed pack.

## Next

- [Validate a pack](validate-a-pack.md)
- [Publish a pack](publish-a-pack.md)
