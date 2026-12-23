# Architecture pack (`architecture`)

Domain-driven design and C4 architecture modelling: the DDD and C4 paradigms, bounded-context and aggregate tactics, architecture templates and anti-patterns, and the Architect Alphonso and Paula Patterns profiles.

## Contents

- **Contents:** 14 tactics, 6 anti patterns, 5 templates, 3 paradigms, 3 procedures, 2 agent profiles, 1 directive, 1 styleguide.
- **Agent profiles:** `architect-alphonso`, `paula-patterns`.

## Who uses it

Teams that model domains and document architecture explicitly.

## Adopt

Register or place the pack with its dependencies (see `depends_on` in `pack.yaml`), or take it with `general-purpose`, then activate what you
need per project with `spec-kitty charter activate ...`. Reference its artifacts from another pack as
`architecture::<kind>:<id>`.

## Provenance

Every artifact in this pack was carved out of `packs/built-in/` by #73 (mission
`kitty-specs/foundation-writing-split-01M75HV3/`), with `git mv`, so `git log --follow <file>` shows
its full history. The ids and content are unchanged; only cross-pack references were qualified and
graph edges re-homed (see that mission's `research.md`, D4 and D11).

`packs/built-in/` (renamed `packs/general-purpose/` by #459) was itself seeded from spec-kitty core
(`packs/built-in` at commit `f166339300dfe207ea7635a285e498beb877f1a0`, 2026-10-19) and has been authored in
this repository since; see `packs/general-purpose.source.yaml`.
