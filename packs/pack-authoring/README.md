# Pack authoring pack (`pack-authoring`)

Doctrine and pack authoring: the Doctrine Daphne profile, onboarding external agents into a pack, deployable skill authoring, the voice doctrine instructions are written in, and the migration-to-charter procedure.

## Contents

- **Contents:** 3 templates, 2 procedures, 1 agent profile, 2 styleguides.
- **Agent profiles:** `doctrine-daphne`.

## Who opts in

Authors of Charter Packs and doctrine.

## Adopt

Register the pack and its dependencies (see `depends_on` in `pack.yaml`), then activate what you
need per project with `spec-kitty charter activate ...`. Reference its artifacts from another pack as
`pack-authoring::<kind>:<id>`.

## Provenance

Every artifact in this pack was carved out of `packs/built-in/` by #73 (mission
`kitty-specs/foundation-writing-split-01M75HV3/`), with `git mv`, so `git log --follow <file>` shows
its full history. The ids and content are unchanged; only cross-pack references were qualified and
graph edges re-homed (see that mission's `research.md`, D4 and D11).

`packs/built-in/` (renamed `packs/general-purpose/` by #459) was itself seeded from spec-kitty core
(`packs/built-in` at commit `f166339300dfe207ea7635a285e498beb877f1a0`, 2026-10-19) and has been authored in
this repository since; see `packs/general-purpose.source.yaml`.
