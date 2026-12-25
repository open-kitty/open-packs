# Foundation pack (`foundation`)

The basis of every Spec Kitty project, and a member of the `general-purpose` pack: the fallback
profile (Generic Giannis), the implementer and analyst profiles, and the human-performed
`human-in-charge` profile (role `operator`); the
software-dev and plan mission types, with their steps' substeps, and templates; every
cross-cutting directive with the procedures, tactics and toolguides that make it actionable (git
workflow, execution lanes and adversarial-review squads included); and the spec-kitty-core
glossary.

## Contents

- **Agent profiles:** `generic-agent` (Generic Giannis, the fallback), `implementer-ivan`,
  `analyst-annie`, and `human-in-charge` (`performer: human`, role `operator`: a
  human serves every step or procedure that asks for the operator).
- **Mission types:** `software-dev`, `plan`. The `research` type moved to `planning-analysis`, and the generic
  `research-inquiry` type and the reviewer profile `reviewer-renata` are in `analysis-research`.
- **Doctrine:** every cross-cutting directive with its how-to procedures, tactics and toolguides.
- **Skill:** `administer-charter`, with the `charter-service` toolguide it points to: administering a Charter
  served by the `spec-kitty-charter` service. It is also published as a native skill under the repository's `skills/`.

## Adopt

Build on it from another pack with `depends_on` (`range: ">=5.0,<6"`) and reference its artifacts
as `foundation::<kind>:<id>`. Mission roles no installed profile fills (for example `researcher`
or `reviewer` without the `analysis-research` pack) go to a profile that lists the role as an alt-role (for
example `comms-cleo` or `synthesizer-sam` in `writing`, for `researcher`), else to Generic Giannis.

## Authored and generated files

This README and its sibling `pack.yaml` are authored; `pack-manifest.yaml` is generated and never
hand-edited.

## Provenance

Every artifact in this pack was carved out of `packs/built-in/` by #73 (mission
`kitty-specs/foundation-writing-split-01M75HV3/`), with `git mv`, so `git log --follow <file>` shows
its full history. The ids and content are unchanged; only cross-pack references were qualified and
graph edges re-homed (see that mission's `research.md`, D4 and D11).

`packs/built-in/` (renamed `packs/general-purpose/` by #459) was itself seeded from spec-kitty core
(`packs/built-in` at commit `f166339300dfe207ea7635a285e498beb877f1a0`, 2026-10-19) and has been authored in
this repository since; see `packs/general-purpose.source.yaml`.
