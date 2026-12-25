# General-purpose Charter Pack

The **general-purpose** pack brings together the packs that serve any project, whatever its stack or domain:
`foundation`, `writing`, `testing`, `refactoring`, `architecture`, `analysis-research` and `planning-analysis`. It holds
no artifacts of its own: it depends on those seven members, each pinned exactly (`==`) and released in lockstep with it, keeps the
`default` and `minimal` presets and declares the fallback profile. The stacks (`python`, `javascript`, `drupal`,
`java`, `go`, `rust`), `pack-authoring` and the topical and process packs (`quality-assurance`, `event-driven`,
`spdd`, `cave-kitty`, `spec-kitty-internal`) are not members: a project adds them beside this pack when it wants
them.

A project that activates this pack brings its members with it. A pack that builds on it and keeps its own `default`
or `minimal` preset says so with a preset replacement, `{preset: default, replaces: 01ARWG13C000000000000000FG,
version: <the version it was written against>}`; a bare same-id preset is refused `pack_sibling_conflict`.

It has no `parent_pack`. Its `pack_level` label is display text and decides nothing.

## Authored and generated files

This README and its sibling `pack.yaml` are **authored**: their content is edited by hand.
`pack-doctor remediate` rewrites `pack.yaml` in the charter's canonical form when a pack is
restamped (#347), dropping comments and empty defaults but never changing what it says. The
generated `pack-manifest.yaml` next to it is machine-written only and must never be hand-edited.
