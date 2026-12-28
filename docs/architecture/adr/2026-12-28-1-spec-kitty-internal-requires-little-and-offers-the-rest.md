---
title: 'ADR: spec-kitty-internal requires little and offers the rest'
description: Where our own guidance lives, what qualifies for spec-kitty-internal, and why it requires two items and offers the others as presets by activity.
doc_status: active
updated: '2026-12-28'
kind: ADR
related:
- packs/spec-kitty-internal
- guides/author-a-charter-pack
- architecture/adr/2026-11-19-1-readme-is-the-pack-document-charter-slice-b
---
# spec-kitty-internal requires little and offers the rest

**Status:** Accepted

**Date:** 2026-12-28

**Deciders:** Stijn Dejongh (operator)

**Technical Story:** [#551](https://github.com/open-kitty/open-packs/issues/551); the options are compared in its
[decision paper](https://github.com/open-kitty/open-packs/issues/551#issuecomment-8165701310)

---

## Context and Problem Statement

Taking `spec-kitty-internal` put 18 items in force that a repository could not switch off: seven procedures, five
skills, three directives, two toolguides and a glossary. The first four repository activations showed that no repository
had chosen them all, and Events had chosen none. Meanwhile, rules that belong to one repository had no agreed place, and
did not reach a session through Charter.

## Considered Options

* **Where one repository's guidance lives:** in its own files; all in a pack of its own; or split by kind.
* **What qualifies for `spec-kitty-internal`:** what every repository needs; what more than one can use; or anything of
  ours.
* **What the pack requires:** all 18 items; two; or none.

## Decision Outcome

1. **One repository's guidance is split by kind.** Rules that govern its work go into a small pack in that repository.
   Orientation, build commands and links stay in its `AGENTS.md`. Charter tries this first
   ([spec-kitty-charter#702](https://github.com/open-kitty/spec-kitty-charter/issues/702)); others follow if it proves
   worth the upkeep.
2. **An item qualifies for `spec-kitty-internal`** when it applies unchanged to more than one of our repositories and is
   of no use to outsiders.
3. **The pack requires two directives:** `NO_FULL_HEAVY_SUITES_IN_MISSION`, which protects shared machines and CI cost,
   and `SPEC_KITTY_DOCS_CONVENTIONS`, which keeps page metadata the same where DIRECTIVE_042 or DIRECTIVE_047 applies
   (today Core and Open Packs). It offers the other 16 items, and five they
   rely on, as six presets, one per activity.

### Consequences

#### Positive

* A repository takes on only the procedures for work it does.
* A repository that wants an offered item to bind can require it in a pack of its own, without binding the others.

#### Negative

* An activation follows the registered version at once. It must select the items it wants before the new version is
  registered, or it loses those it did not select. The presets themselves can be applied only afterwards.
* A selected item can be switched off later; a required one could not.

#### Neutral

* What is required becomes clearer, but consultations hardly get shorter: of the 16, only `CLOUD_SESSION_ORCHESTRATION`
  was ever listed in one.
* [#528](https://github.com/open-kitty/open-packs/issues/528), which retires this repository's `charter.md`, need not
  wait for Charter's trial of the first decision.
* The glossary is offered because many of its entries describe Core's code. It can be required again once cleaned up.

### Confirmation

On Charter `0.1.0-rc.13`, with copies of the four activations: each loses only the offered items it had not selected
(Open Packs 9, Core 15, Events 16, Charter 6), and applying all six presets restores them and keeps every selection.
Selecting the offered items on v0.6.0 first, then moving to the new version, loses nothing.
Reconsider the split if repositories routinely apply every preset, or routinely miss one they need.
