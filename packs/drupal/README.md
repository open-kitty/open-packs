# Drupal pack (`drupal`)

The Drupal stack: the Drupal Dries profile, Drupal conventions, security and performance guidance, and review checks.

## Contents

- **Contents:** 2 styleguides, 1 agent profile, 1 toolguide.
- **Agent profiles:** `drupal-dries`.

## Who opts in

Drupal teams.

## Adopt

Register the pack and its dependencies (see `depends_on` in `pack.yaml`), then activate what you
need per project with `spec-kitty charter activate ...`. Reference its artifacts from another pack as
`drupal::<kind>:<id>`.

## Provenance

Every artifact in this pack was carved out of `packs/built-in/` by #73 (mission
`kitty-specs/foundation-writing-split-01M75HV3/`), with `git mv`, so `git log --follow <file>` shows
its full history. The ids and content are unchanged; only cross-pack references were qualified and
graph edges re-homed (see that mission's `research.md`, D4 and D11).

`packs/built-in/` (renamed `packs/general-purpose/` by #459) was itself seeded from spec-kitty core
(`packs/built-in` at commit `f166339300dfe207ea7635a285e498beb877f1a0`, 2026-10-19) and has been authored in
this repository since; see `packs/general-purpose.source.yaml`.
