---
title: Use a Charter Pack
description: Configure a Spec Kitty 4.x consumer project to fetch an open Charter Pack, activate it, and confirm it participates in context resolution.
doc_status: wip
updated: '2026-12-26'
kind: How-To
related:
- guides/compose-packs
- guides
---
# Use a Charter Pack

This guide shows how a Spec Kitty **consumer project** pulls in an open Charter Pack instead
of inheriting every artefact of every pack at once. It assumes a consumer that can register Charter Packs
(for example, Spec Kitty 4.x) and an initialized project (`spec-kitty init`). Whether a pack is
valid is Charter's call, not the consumer's: see [Validate a pack](validate-a-pack.md).

> **Spec Kitty 3.x?** The `spec-kitty doctrine …` commands and the `doctrine.org` config key
> were removed in 4.x without aliases. Run `spec-kitty upgrade` once and follow the
> [Charter Pack cutover runbook](https://github.com/open-kitty/spec-kitty/blob/main/docs/migrations/charter-pack-cutover.md).

## 1. Point your config at the pack

Register each pack under `charter_packs.org.packs` in `.kittify/config.yaml`. Packs in this
repository live in subdirectories of one git repository, so name the pack's directory with
`subdir` and pin a ref:

```yaml
# .kittify/config.yaml
charter_packs:
  org:
    packs:
      - name: quality-assurance
        local_path: "${SPEC_KITTY_PACK_HOME}/quality-assurance"
        source_type: git
        url: "https://github.com/open-kitty/open-packs.git"
        ref: "<vX.Y.Z release tag or commit SHA>"   # never a branch
        subdir: packs/quality-assurance
```

`SPEC_KITTY_PACK_HOME` is any directory you choose for fetched packs (for example
`export SPEC_KITTY_PACK_HOME=~/.cache/spec-kitty-packs`); an unset variable fails the fetch.

| Field | Required | Purpose |
| --- | --- | --- |
| `name` | yes | Unique pack name (used by `--pack`, shown in `doctor charter-packs`). |
| `local_path` | yes | Where the snapshot lives. Supports `~` and `${VAR}` / `$VAR` indirection. |
| `source_type` | no | One of `git`, `https`, `artifactory`, `api`. Omit if the pack is already on disk. |
| `url` | if `source_type` set | Remote URL. |
| `ref` | no | Version pin (git tag or SHA recommended). |
| `subdir` | no | The pack's directory inside the fetched source, for multi-pack repositories. |

Only this named-list form is read. A single-pack `charter_packs.org.local_path` is ignored.

## 2. Fetch the pack

```bash
spec-kitty charter fetch                              # fetch all configured packs
spec-kitty charter fetch --pack quality-assurance                    # one pack
spec-kitty charter fetch --dry-run                    # preview without contacting any remote
```

## 3. Verify the install

```bash
spec-kitty doctor charter-packs
```

This lists each configured pack with its artifact counts, and
reports collisions between layers and dangling DRG endpoints. Add `--json` for scripting.

## 4. Activate what you want

A pack contributes artifacts to the charter offering; your project decides what is active.
If the pack ships activation presets, list and apply them:

```bash
spec-kitty charter pack list                                  # packs and their presets
spec-kitty charter activate --pack <pack> --preset <preset>
```

A preset writes ordinary `activated_<kind>` keys into `.kittify/config.yaml`; edit them
afterwards as you like. In the charter service, an org pack can also put artifacts in force for
every project whose closure holds it with a governing preset, whose `must_have: true` items cannot
be deactivated
([Enforce presets on an organization's projects](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/guides/enforce-org-presets.md)).
Spec Kitty core does not apply `must_have` yet.

## 5. Confirm it participates in resolution

```bash
spec-kitty charter context --action implement --json
spec-kitty charter context --include directive:<ID>
```

The CLI labels each resolved artifact with a `source` of `builtin`, `org` or `project`. That label is the CLI's
display of where it found the artifact; under the charter it decides nothing (charter ADR-0095). Artifacts your pack
contributes appear with `source: org`.

## Migrate reclassified built-in paradigms

Four artifacts changed kind or were folded into another artifact. Update `selected_paradigms`, graph URNs, and other typed references as follows:

| Old reference | New reference | Consumer action |
| --- | --- | --- |
| `paradigm:git-flow` | `procedure:git-flow` | Select `git-flow` as a procedure instead. |
| `paradigm:shared-branch-ci` | `paradigm:trunk-based` | Replace the retired id with `trunk-based`. |
| `paradigm:execution-lanes` | `toolguide:execution-lanes` | Select `execution-lanes` as a toolguide instead. |
| `paradigm:extract-then-publish-separation` | `procedure:meeting-minutes-pipeline` | Replace the retired id with the pipeline procedure. |

`semantic-compression` remains a paradigm. Core needs a coordinated open-packs pin bump together with updates to cached charters, generated snapshots, and tests that name the old URNs. Do not combine the new pack with a generated charter that still selects the old kinds.

## Why pin, and why opt in

- **Pin versions** so a moving `main` doesn't silently change behaviour for every consumer on
  every fetch. Each `vX.Y.Z` release also publishes every pack as a reproducible
  `<pack>-vX.Y.Z.tar.gz` with a `.sha256`. Once core can fetch release archives
  ([open-kitty/spec-kitty#6492](https://github.com/open-kitty/spec-kitty/issues/6492)), you
  will be able to pin and verify the archive digest instead of fetching the repository.
  Release tags are never moved.
- **Opt in deliberately.** The point of packs is to *avoid* loading charter artefacts you don't need.
  Add only the packs whose domain matches your project, and activate only what you use, so
  context stays lean.

## Next

- [Compose packs](compose-packs.md) — combine several packs, and see how collisions resolve.
