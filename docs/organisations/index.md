---
title: Organisations
description: "How organisations govern many projects with Charter Packs: dependencies, explicit overrides, governing presets, and the standard provisionings that ship."
doc_status: draft
updated: '2026-12-25'
kind: Explanation
related:
- architecture/overview
- contracts
- guides/compose-packs
- packs
---
# Organisations

An organisation usually wants two things at once: **a common baseline** every project follows,
and **room for each project** to add what it needs. Charter Packs provide both through dependencies.

## How an organisation governs

Every pack is an ordinary pack (charter ADR-0095). An organisation governs with what a pack declares, never with
where the pack comes from or how it is labelled:

- **Its pack depends on the packs it builds on**, for example `general-purpose` or `foundation`, with `depends_on`.
  A project that activates the organisation's pack brings that closure with it.
- **It states replacements explicitly.** To put its own copy of an artefact or a preset in place of one it builds
  on, its `pack.yaml` declares an `overrides` entry: `{artifact, replaces, version}` or
  `{preset, replaces, version}`. A same-id copy without one is refused `pack_sibling_conflict`. A pack that builds
  on two packs which both hold an id settles the contest with `{artifact, member, version}`.
- **It makes artefacts mandatory with a governing preset**: items with `must_have: true` (below). The must-haves of
  every governing copy in the closure bind together, as their union.
- **It locks with `policy.yaml`**: another pack can replace one of its artefacts only while that artefact is `open`, the default; `extendable` and `locked` artefacts cannot be replaced. Presets have no mutability level.

A project can take **several** packs, for example your company pack and the open `quality-assurance` pack; each
composes with the others only through what it depends on. Where a project's own pack sits, and who registered it,
is the project's business, not a level: the `pack_level` label in a `pack.yaml` is display text and decides nothing.

```mermaid
flowchart TB
  GP["general-purpose"] --> M["its seven members<br/>foundation, testing, planning-analysis, …"]
  O["your-company pack"] --> GP
  Q["quality-assurance (opt-in)"] -->|"foundation, testing,<br/>planning-analysis"| M
  P["a project's own pack<br/>depends on your-company"] --> O
  P --> Q
  P -->|activate| AC["Active Charter"]
```

## What an organisation's pack can enforce

An organisation's pack turns artefacts **on for every project whose closure holds it** with a
**governing preset**: a preset whose items carry `must_have: true`:

```yaml
# presets/base.yaml in your organisation's pack
schema_version: "1.0"
id: base
description: The required floor of every Acme project.
activated_directives:
  - id: SEC_001
    must_have: true
activated_procedures:
  - id: release-checklist
    must_have: true
activated_skills:
  - id: land-pr
    must_have: true
```

- A governing preset's must-have items are the project's required floor; the charter refuses to
  deactivate one (`409 artifact_required`, naming the requiring pack).
- To stop projects changing an artefact as well, lock it with `policy.yaml` (levels `open`,
  `extendable`, `locked`).
- `org-charter.yaml`, its `required_<kind>` lists and `skill_namespace` are retired (charter #431; tracked here as #242). See the
  charter's [Enforce presets on an organization's projects](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/guides/enforce-org-presets.md) to convert one.

A pack can also stay **inert**: ship artefacts and presets but require nothing, so each
project opts in. The open packs here (`quality-assurance`, `event-driven`, `cave-kitty`) are inert by design.

## Standard provisionings

What ships for an organisation to start from:

| Provisioning | Where | What it gives |
| --- | --- | --- |
| `general-purpose` `default` preset | `packs/general-purpose/presets/default.yaml` | Every artefact of the general-purpose packs (`foundation`, `writing` and the five bundles) effective; activates the `software-dev`, `documentation`, `research` and `plan` Mission types. |
| `general-purpose` `minimal` preset | `packs/general-purpose/presets/minimal.yaml` | A small curated baseline of foundational directives and tactics for `software-dev`. |
| `event-driven` preset | `packs/event-driven/presets/` | The event-sourced design paradigm, its directives, tactics and naming styleguide. |
| Opt-in packs | `packs/quality-assurance`, `packs/event-driven`, `packs/cave-kitty`, and the opt-in bundles carved from the former `built-in` pack (`packs/pack-authoring`, `packs/python`, `packs/java`, …) | Domain slices you activate artefact by artefact. |
| Maintainer pack | `packs/spec-kitty-internal` | Spec Kitty's own in-house pack — a worked example of a governing preset, `presets/base.yaml` (not meant for consumers). |

Apply a preset with:

```bash
spec-kitty charter activate --preset minimal
spec-kitty charter pack list        # packs in the offering and the presets each ships
```

## A typical rollout

1. **Pick a baseline** — `minimal` for a light start, `default` for every general-purpose artefact.
2. **Author your organisation's pack** — company directives, procedures and skills, depending on the packs it
   builds on, with a governing preset naming what is mandatory and an `overrides` entry for each copy it replaces. See
   [Author a Charter Pack](../guides/author-a-charter-pack.md).
3. **Publish it** at a pinned ref ([Publish a pack](../guides/publish-a-pack.md)).
4. **Register it** in each project's `.kittify/config.yaml`, next to any open packs you adopt
   ([Use a Charter Pack](../guides/use-a-charter-pack.md)).
5. **Let projects specialise** in their own packs, which depend on yours.

## Planned

- **Compound packs in the CLI** — the charter service reads `depends_on` today, and the as-is CLI
  rejects it (core [#2467](https://github.com/open-kitty/spec-kitty/issues/2467)). See
  [Compose packs](../guides/compose-packs.md).
- **Pack trust and verified distribution** (core
  [#2539](https://github.com/open-kitty/spec-kitty/issues/2539)).
