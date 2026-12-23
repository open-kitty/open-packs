---
title: Charter artefacts
description: "The structure of every charter artefact kind a Charter Pack can carry: directory, file naming and key fields."
doc_status: draft
updated: '2026-12-23'
kind: Reference
related:
- contracts
- guides/author-a-charter-pack
- glossary
---
# Charter artefacts

A Charter Pack is a set of **charter artefacts**, one YAML file each, grouped in one directory
per kind. The kind vocabulary is owned by the charter (`ArtifactKind`); every pack, whatever its
tier, uses the same layout. Field lists below are taken from real files under `packs/`; start a new one from a real file and validate it as
[Validate a pack](../guides/validate-a-pack.md) describes.

## Kinds at a glance

| Kind | Directory | File name | What it governs |
| --- | --- | --- | --- |
| Directive | `directives/` | `<id>.directive.yaml` | A rule, with a default enforcement level; the adopting charter decides the level that applies. |
| Tactic | `tactics/` | `<id>.tactic.yaml` | A reusable how-to: steps and failure modes. |
| Styleguide | `styleguides/` | `<id>.styleguide.yaml` | Conventions for writing code, docs or prose. |
| Toolguide | `toolguides/` | `<id>.toolguide.yaml` | How to use one tool, with commands. |
| Paradigm | `paradigms/` | `<id>.paradigm.yaml` | A way of working that ties directives together. |
| Procedure | `procedures/` | `<id>.procedure.yaml` | A multi-step process with entry and exit conditions. |
| Agent profile | `agent_profiles/` | `<id>.agent.yaml` | A role an agent (or, with `performer: human`, a person) can adopt. |
| Mission type | `missions/<type>/` | `<type>.mission-type.yaml` | A Mission's steps in run order; each step carries its `substeps`. |
| Lifecycle | `lifecycles/` | `<id>.lifecycle.yaml` | Lanes and the transitions between them. |
| Guard | `guards/` | `<id>.guard.yaml` | A check that runs on a lifecycle transition. |
| Template | `templates/` | any (Markdown etc.) | Document skeletons used by Missions. |
| Asset | `assets/` | `<file>.asset.yaml` + the file | A file shipped with the pack (scripts, gate code). |
| Glossary | `glossaries/` | `<id>.glossary.yaml` | A glossary context: a bounded set of canonical terms. |
| Skill | `skills/` | `<id>.skill.yaml` + body | A parameterised entry point rendered for agent tools. |
| Anti-pattern | `anti_patterns/` | `<id>.anti-pattern.yaml` | A named practice that guidance rejects: its own file, declared by a graph node and rejected by `rejects` edges. |

Packs may also carry `missions/` and `presets/` (see [Contracts](../contracts/index.md)). A
mission type lives in `missions/<type>/<type>.mission-type.yaml`, which holds its steps in run
order. Each step's prompt and guidelines sit next to that file, in `steps/<step>.prompt.md` and
`steps/<step>.guidelines.md`. Content templates sit in `templates/`.

## Directive

```yaml
schema_version: "1.0"
id: DIRECTIVE_043
title: Close Defect Classes by Construction
intent: >
  A repeating defect class signals a missing structural constraint. …
enforcement: required
scope: >
  Applies when a defect class has been identified as recurring …
```

Key fields: `id`, `title`, `intent`, `enforcement` (the default [enforcement level](../glossary/index.md)), `scope`, `integrity_rules`,
`validation_criteria`. A directive reaches its procedures through edges in the pack's graph
documents, usually `requires`.

## Tactic

Key fields: `id`, `name`, `purpose`, `steps`, `failure_modes`.

## Styleguide

Key fields: `id`, `title`, `scope`, `applicability` (for example a `foundation::language` condition), `principles` (a list of
`{name, description}` items; names are unique within the list ignoring case and
surrounding whitespace, ADR-0067), `patterns`, `tooling`, `quality_test`. A styleguide names the
anti-patterns it rejects with `rejects` edges, never in the file (see [Anti-pattern](#anti-pattern)).

## Toolguide

Key fields: `id`, `tool`, `title`, `guide_path` (the sibling `<id>.guide.md`), `summary`, `commands`, `last_updated`.

## Paradigm

Key fields: `id`, `name`, `summary`, `principles`.

`principles` is optional in the schema but expected in this repository: an ordered list of
`{name, description}` items (name 1-64 characters, unique ignoring case; description 1-255
characters; charter ADR-0067). Write them in the style of Kent Beck's Test Desiderata: a handful
(typically four to seven) of short core ideas that explain why the practices the paradigm brings in
belong together. They are not rules or steps and do not restate the paradigm's tactics or directives.

## Procedure

Key fields: `id`, `title`, `description`, `entry_condition`, `exit_condition`, `steps` (each with a
title, description and optional `role`). Older packs used `name`, `purpose` and
`actor` for `title`, `description` and `role`. Like a styleguide, a procedure rejects anti-patterns with
`rejects` edges.

## Agent profile

```yaml
profile-id: analyst-annie
name: Analyst Annie
description: Generalist functional analyst …
role: analyst
alt-roles: [requirements-engineer]
capabilities: [requirements-elicitation, specification-authoring, acceptance-criteria-definition, …]
purpose: >
  Translate informal requirements into structured, testable specifications …
```

Key fields: `profile-id`, `name`, `description`, `role`, `alt-roles`, `capabilities`, `purpose`,
`specialization`, `collaboration`. Omit `alt-roles` when empty. A pack declares its role-neutral
fallback profile with `fallback_profile` in `pack.yaml`. Lineage between profiles is a DRG edge
(`specializes_from`), not a profile field. The edges are acyclic (the charter refuses a cycle), and a
profile may have several parents. Set `performer: human` on a profile a person carries out; the role
`operator` is reserved for such a profile.

## Asset

Key fields: `id`, `mime`, `path`, `title`. Assets that carry executable code are part of the
pack's trust surface — read the [security position](https://github.com/open-kitty/open-packs/blob/main/SECURITY.md).

## Glossary

A glossary context (charter ADR-0049), one per file; the file stem is its `id`. Key fields: `schema_version`
(`"1.0"`), `id`, `name`, `description`, optional `tags` and `applies_to`, and `terms`. Each term has an `id`
(a letter-first kebab slug, by this repository's convention minted from its `name`), `name`, `definition`, `status` (`draft`, `active` or
`deprecated`), and optional `aliases`, `avoid` and `see_also`. A term's address is `term:<context-id>/<term-id>`;
a `see_also` entry is such an address, written `<pack>::term:<context-id>/<term-id>` when another pack of the
`depends_on` closure holds the term. In graphs the context is the node `glossary_context:<id>`, and a preset
activates it with `activated_glossaries`.

## Skill

Key fields: `id`, `title`, `description`, `triggers`, `form`, `body_path`, `parameters`,
`invocation`, `version`, `maintainers`. The charter model has no skill namespace: how a skill's
directory is named when it is rendered (for example core's `kitty-<id>/SKILL.md` for the
`spec-kitty-internal` pack) is the consumer's rendering.

## Anti-pattern

```yaml
# packs/foundation/anti_patterns/assert-on-internal-field-values.anti-pattern.yaml, in full
schema_version: '1.0'
id: assert-on-internal-field-values
title: Assert on internal field values
description: Tests that assert internal field values break during refactoring even when observable behavior is unchanged. Test outcomes, not mechanisms.
severity: severe
bad_example: |-
  cart.add(book);
  assertThat(ReflectionTestUtils.getField(cart, "lines")).isEqualTo(List.of(book));
  // fails when `lines` becomes a Map<Sku, Line>, although cart.total() and checkout are unchanged
```

A recognisable practice that guidance rejects, one file per anti-pattern, at
`anti_patterns/<id>.anti-pattern.yaml`; the file stem is its `id` (charter ADR-0052, as amended by ADR-0053).
Key fields: `id`, `title`, `description`, `severity` (`smell`, `severe` or `breaking`, always written: there is
no default), `bad_example`, and optional `good_example`. The file carries no relationship fields. A node
`anti_pattern:<id>` in the pack's graph documents declares it, and the guidance that rejects it, such as a
directive, a styleguide or a procedure, points at it with a `rejects` edge. Across packs, the edge's target is
qualified with the anti-pattern's pack (`foundation::anti_pattern:<id>`), which must be in the `depends_on`
closure. Activating the guidance never activates the anti-pattern.

## How artefacts connect

Each pack's DRG fragment declares its artefacts as nodes and their relations as edges
(`requires`, `suggests`, `specializes_from`, …). Activating an artefact can cascade along those
edges (`spec-kitty charter activate <kind> <id> --cascade all`).
