---
title: Guides
description: Usage and authoring how-to guides for Spec Kitty open Charter Packs — consuming a pack, composing packs, and authoring, validating, and publishing your own.
doc_status: wip
updated: '2026-12-24'
kind: Hub
related:
- packs/catalog-proposal
- guides/getting-started
- guides/author-a-charter-pack
- guides/use-a-charter-pack
- guides/contribute-a-pack
---
# Guides

Task-oriented how-tos for working with Spec Kitty open Charter Packs. New here? Start with the
tutorial, then reach for the reference guides below by audience.

## Start here

- [Getting started: adopt your first pack](getting-started.md) — a <15-minute, no-prior-knowledge
  walkthrough that fetches a real pack, activates one rule through the charter, and confirms it
  is in force.

## Using packs

For teams who want to *consume* packs in their own Spec Kitty projects.

- [Use a Charter Pack](use-a-charter-pack.md) — register a pack under `charter_packs`, fetch
  it, activate a preset, and confirm it participates in context resolution.
- [Compose packs](compose-packs.md) — composition by dependency, explicit `overrides` entries,
  independent packs and compound `depends_on` packs, how a cross-pack
  reference, and how conflicts resolve.

## Administering a Charter service

- [Administer a Charter service](administer-a-charter-service.md) — for agents and people with no
  Charter configured yet, or only an endpoint and a token: the skill and toolguide that point into the
  charter service's own documentation.

## Authoring packs

For maintainers who want to *produce* and distribute packs.

- [Author a Charter Pack](author-a-charter-pack.md) — lay out the directory, write
  schema-valid artifacts, namespace IDs, add a DRG fragment, and ship presets.
- [Validate a pack](validate-a-pack.md) — run the canonical validator, read its output, and
  understand this repository's CI gate.
- [Publish a pack](publish-a-pack.md) — git, HTTPS bundle, or API distribution; versioning
  and trust considerations.
- [Contribute a pack](contribute-a-pack.md) — for authors outside the maintainer team:
  propose a pack or a change, mint its identity, pass the gates, and get it reviewed.

## Canonical upstream reference

The mechanics these guides drive live in Spec Kitty core. The most complete upstream
reference is
[How to create an org Charter Pack (core)](https://github.com/open-kitty/spec-kitty/blob/main/docs/guides/how-to/governance/create-an-org-doctrine-pack.md).
These guides adapt that material for the open-packs marketplace direction and will track it
as the pack ecosystem (`#2466`) evolves.
