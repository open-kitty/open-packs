---
title: Contributing to Spec Kitty Open Packs
description: How to propose, author and submit Charter Packs and docs here, where charter logic lives, and the required check on main.
doc_status: wip
updated: '2026-12-29'
kind: How-To
related:
- architecture/adr/2026-11-01-1-merge-queue-readiness-and-pr-pause-ci
- architecture/adr/2026-10-20-1-semver-releases-with-per-pack-archives
- guides/author-a-charter-pack
- guides/validate-a-pack
- guides/contribute-a-pack
---
# Contributing to Spec Kitty Open Packs

Thanks for your interest. This repository distributes **open, free Charter Packs** for
[Spec Kitty](https://github.com/open-kitty/spec-kitty). It is deliberately **early and
in-the-open** — a product-direction shift toward Charter-Packs-as-a-marketplace. Conventions
here will change; contributions that help shape them are welcome.

## What belongs here vs. in the charter or core

| You want to… | Contribute to |
| --- | --- |
| Propose or author a Charter Pack | **this repository** |
| Improve a usage or authoring guide | **this repository** |
| Change how charter artefacts are resolved, validated, or composed | [`open-kitty/spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter) |
| Change the pack schemas (`contracts/packs/`) | [`open-kitty/spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter) |
| Change how the CLI is assembled, installed or runs Missions | [`open-kitty/spec-kitty`](https://github.com/open-kitty/spec-kitty) |

If you are unsure, open an issue here first and we will help route it. Cross-referencing
between the repositories is expected.

### Contracts, not core releases

Packs align with the contracts in [`open-kitty/spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter)
(operator ruling, 2026-11-06). A pack change is gated on those contracts, which
`scripts/ci/validate-packs.sh` and the charter service job check, and not on a Spec Kitty core release. Core becomes
compatible by wiring in the charter service's generated client. Following the contracts, and
using them properly, is the consumer's decision. Neither this repository nor charter is
responsible for it. A pin bump in a consumer, core included, is that consumer's choice.

## Proposing a pack

Authors outside the maintainer team: [Contribute a pack](contribute-a-pack.md) walks the whole
path, from the proposal issue through `pack_id` minting, the gates and review. In short:

1. Check the [pack catalog proposal](../packs/catalog-proposal.md) and the
   [issue tracker](https://github.com/open-kitty/open-packs/issues) — the pack you
   have in mind may already be proposed or in progress.
2. Open an issue using the **Pack proposal** template. Describe the pack's purpose, the
   artifacts it would contain (ideally referencing existing artifacts of the packs here), any
   `depends_on` packs, and the intended consumer.
3. Once the scope is agreed, author the pack following
   [Author a Charter Pack](author-a-charter-pack.md).

## Authoring standards

- **Namespace your IDs.** Use an organisation/pack prefix so IDs don't collide with the artefacts of
  the packs yours builds on, or of a project's own packs. See the authoring guide for the recommended patterns.
- **One rule per file.** Resist dumping a whole policy page into a single artifact — split so
  each rule can be cited individually.
- **Validate before you push.** Run `scripts/ci/validate-packs.sh` (see
  [Validate a pack](validate-a-pack.md)); it checks every pack against the charter pack schemas and must exit `0`.
- **Keep retired names out.** `python3 scripts/ci/check_vocabulary.py` fails on a retired
  doctrine id, the renamed `spec-kitty merge` command (use `spec-kitty consolidate`) or the
  retired governing glossary surface in any pack. The rules are core's; this repository runs
  them on every pack before a change can reach a pin, while core checks only the trees it
  syncs after a pin bump.
- **Keep it inert where possible.** Prefer data-only artifacts. If a pack must ship an
  executable gate asset, read the [security position](../../SECURITY.md) first and declare
  the executable surface explicitly.

## Tests

Behavior that a future change could break unnoticed needs a test that fails when that behavior breaks. Add a test only
for that. A test that only restates a file's text or configuration is not needed: the pack checks, or a recorded
run, are the evidence there. DIRECTIVE_034 and DIRECTIVE_041 in the [`foundation`](../packs/foundation.md) pack give the
full rules.

## Documentation conventions

Record a material decision as an architecture decision record; the [index](../architecture/adr/index.md) has the
conventions.

Docs follow the Spec Kitty core convention: Markdown with YAML frontmatter
(`title`, `description`, `doc_status`, `updated`, `kind`, optional `related`; `kind` is `Hub` for a
section index, `ADR` for a decision record, else a Divio kind such as `How-To` or `Reference`), an ordered nav in `docs/_meta/sections.yaml`
(the nav source of truth, built by doc-kitty/Astro — see [ADR 2026-10-17-1](../architecture/adr/2026-10-17-1-doc-kitty-astro-as-docsite-generator.md)), and
a canonical changelog under `docs/changelog/` symlinked from the repository root.

Set `updated` to the day you last verified the page against reality, and move it whenever you change
the page's content. For a change that needs no re-verification, such as a typo fix, add one commit
trailer per page instead, and the freshness check skips that page for that commit:

```text
docs: fix a typo in the authoring guide

Docs-Freshness-Unchanged: docs/guides/author-a-charter-pack.md
```

The trailer waives moving the date, not the date itself: a page still needs a valid `updated:`. A
commit that moved the page counts as touching it, so after a move in the same pull request, an
opted-out edit is judged against the move's date.

### Reading the docs from an assistant

The published site is also readable through the generic doc-kitty MCP server, `@open-kitty/doc-kitty-mcp`
on GitHub Packages, so an assistant working in another repository can look up a pack or guide here. It needs the
same `read:packages` token as the site build. Point your MCP client at
`doc-kitty-mcp --site https://open-kitty.github.io/open-packs`, or at a local build with
`doc-kitty-mcp --dir site/dist`; the [MCP server quickstart](https://github.com/open-kitty/doc-kitty/blob/main/docs/guides/mcp-server-quickstart.md)
has the client configuration. In this repository's own checkout, the Markdown under `docs/` is the same content.

## Required checks

`main` requires one check before a pull request merges
([ADR 2026-11-01-1](../architecture/adr/2026-11-01-1-merge-queue-readiness-and-pr-pause-ci.md)).
There is no merge queue: in core it duplicated CI runs rather than avoiding reruns.

### What runs where

- **`Validate packs gate`** is the one required check. It comes from
  `.github/workflows/validate-packs.yml`, which runs on every pull request, on `main`, and before a
  release. It covers:
  - pack validation (the per-pack schema pre-check);
  - the charter service validation (every pack composed and registered through the charter service
    at the commit pinned in `charter.lock.yaml`, and every invalid fixture refused);
  - the recorded digest of every pack;
  - the vocabulary guard;
  - the generated-pack-page drift check;
  - the tooling tests;
  - the workflow lint: actionlint, with its shellcheck pass, over every file in `.github/workflows/`; any
    finding fails the check (#353). Before you push a workflow change, run the versions the gate pins:
    actionlint 1.7.12 with shellcheck 0.12.0 on your `PATH` (`actionlint -shellcheck "$(command -v shellcheck)"`
    from the repository root). Another shellcheck may report other findings.
- **`Charter track`** (`.github/workflows/charter-track.yml`, #253) follows the charter: daily, it
  checks the newest charter service release and, from `main`, opens one bump pull request when the
  packs pass against it, or one `charter:release-red` issue when they do not. Dispatched with
  `track: ref`, or by the `charter:head` label on a pull request, it checks the packs against
  unreleased charter (`main` by default) and only reports. Nightly, it checks charter `main` the
  same way and, from `main`, keeps one `charter:main-red` issue open while that fails and closes it
  once it passes (#311). It is not a required check; see
  [Validate a pack](validate-a-pack.md#following-charter-releases).
- **`Docs site`** builds the docsite. It runs only when docs, site or pack files change, so it
  cannot be required. On a pull request its `Docs freshness` job fails an authored page under
  `docs/` that the pull request changes when the page's `updated:` is older than the author date of
  its last commit (#297). Generated pages are left to the drift check, and `docs/changelog/` and pure
  renames are not judged. The same job lists, without
  failing, pages past their staleness threshold (guides 90 days and ADRs 365, from writing's
`docs-freshness-sla` styleguide; other pages 180, this repository's choice) and pages dated in the
future.

After editing a pack, run `python3 scripts/ci/pack_digest.py --update` and commit the changed
`packs/<name>.source.yaml`; the gate fails while the recorded digest is stale. Rebasing over another
pack change may need the same. The script needs pyyaml (`pip install pyyaml`, or
`uv run --with pyyaml python3 scripts/ci/pack_digest.py --update`).

Two pack changes that each re-seed `docs/packs/` can drift once combined. Each passes on its own, so
a clash shows on the push to `main`, where the drift check fails. Fix it with a follow-up pull
request.

### Pausing CI on a parked pull request

During a pile-up, a maintainer can label a parked pull request `pr:pause-ci`:

- Adding the label cancels its running check.
- While the label is on, validation is skipped and `Validate packs gate` fails, so a paused pull
  request never reads as green and cannot merge.
- Removing the label runs CI again.
- A change to any other label re-runs validation, without cancelling the pull request's own run.

### Operator setup (one time)

1. Create a label named exactly `pr:pause-ci`.
2. In **Settings → General → Pull Requests**, keep **Allow rebase merging** on. `main` is linear.
3. Create a ruleset (or branch protection rule) that covers `main`, if none exists, and under
   **Require status checks to pass** require exactly one check: `Validate packs gate`, with
   **GitHub Actions** as its source, so no other integration can post it.
4. Turn off **Require branches to be up to date before merging**. A pull request need not be
   rebased onto every new `main` before it merges; see the note above on a clash.

## Releases

A release is a `vX.Y.Z` [semver](https://semver.org/) tag on a commit on `main`, and it covers
the whole repository. Pushing the tag runs `.github/workflows/release.yml`, which re-runs pack
validation and then publishes one GitHub release with, for **every** pack under `packs/`, a
`<pack>-vX.Y.Z.tar.gz`, its `<pack>-vX.Y.Z.tar.gz.sha256` and its `<pack>-vX.Y.Z.source.yaml`, and one
`registration-index-vX.Y.Z.json`. The index lists, for each pack, the name it is registered under (its
`pack.yaml` `name`, which since `0.4.0` is also its directory and asset name, #492), its asset and digest, its
`pack_level` display label as `level` when it declares one (omitted otherwise; it decides nothing), its
dependencies resolved to pack names, and an order in which each pack follows the packs it depends on.
A party that registers the release, a person or a deployer, reads it instead of unpacking every archive.
It grants no standing to any pack.

To cut a release:

1. Rename `## [Unreleased]` in the changelog to `## [X.Y.Z] - YYYY-MM-DD`, add a fresh empty
   `## [Unreleased]` above it, and merge that to `main`. The release fails if the changelog has
   no section for the version; that section becomes the release notes. A section over GitHub's
   125,000-character limit for a release body is summarised instead: its lead paragraph, the number
   of entries under each heading and a link to the full section at the tag. On the first release,
   also remove the changelog's "no released version yet" banner in the same change.
2. Tag the merged commit and push the tag: `git tag vX.Y.Z <sha> && git push origin vX.Y.Z`.

The archives are reproducible: each one is built from the tagged commit's git tree (sorted
entries, fixed mtimes, no owner, fixed gzip header), so rebuilding a tag gives the same
sha256. Build them locally with `scripts/release/release_assets.py build vX.Y.Z --rev HEAD`, then
the index with `scripts/release/registration_index.py vX.Y.Z --rev HEAD --assets dist`.
A pack may hold only regular files; a symlink or submodule fails the release. Prerelease tags
(`vX.Y.Z-rc1`) are not released by `release.yml` (see [Release candidates](#release-candidates)). Assets are uploaded to a draft that is published only once
every archive is present, so a failed run never leaves a half-published release.

Once the release is published, the `packages` job pushes the same assets to ghcr.io as OCI artifacts
(#455): `ghcr.io/open-kitty/open-packs/<pack>:X.Y.Z`, with the archive and its `.source.yaml` as layers, and
`ghcr.io/open-kitty/open-packs/registration-index:X.Y.Z`. It holds only `contents: read` and `packages: write`,
so a failed push cannot change the release. It verifies each archive against its `.sha256` first, skips a version
already pushed with the same digest, and refuses one pushed with other bytes. To push an already-published
release, for example after a failed push or for a release cut before this job existed, run the workflow by hand:
`gh workflow run release.yml -f tag=vX.Y.Z`. That runs only the `packages` job and never re-tags or re-publishes.

**Tag policy: a release tag is never moved or deleted**, and a published release's assets are
never replaced. Consumers, Spec Kitty core among them, pin a tag together with its commit and
archive digest, so a moved tag breaks their verification. A bad release is superseded by a new
version.

The versioning and cadence rules below are recorded in
[ADR 2026-10-20-1](../architecture/adr/2026-10-20-1-semver-releases-with-per-pack-archives.md#amendment-2026-12-22-versioning-release-candidates-and-cadence)
(Operator, 2026-12-22).

### Release versions

A release version tells a consumer of the previous release whether it must act to take this one.
A change is **breaking** when it must: a pack is removed or renamed, a pack's major `pack_version`
rises, the packs move to a Charter release whose contracts change incompatibly, or a release asset or
the registration index changes shape.

While the version is `0.x`:

- **Minor** (`0.3.0` → `0.4.0`): a breaking change, or something added, such as a pack, an artifact
  or alignment with a new Charter release.
- **Patch** (`0.2.0` → `0.2.1`): fixes only, with nothing added and nothing breaking, such as a
  release tooling fix or a wording change.

From `1.0.0`, a breaking change bumps the major, an addition the minor and a fix the patch. When to
cut `1.0.0` is the Operator's decision.

For example, the release that adopts Charter S2 ([#459](https://github.com/open-kitty/open-packs/issues/459)) is `0.4.0`: the descriptor schema moves to
2.0 and the `built-in` aggregator is renamed `general-purpose`, and both are breaking.

### Pack versions

Each pack's `pack_version`, in its `pack.yaml`, versions that pack on its own, under DIRECTIVE_018
(doctrine versioning, in [foundation](../packs/foundation.md)):

- **Major**: a breaking change to the pack, such as an artifact removed or renamed, or a rule
  tightened so that conforming work stops conforming. It carries upgrade guidance.
- **Minor**: an artifact or id added, none removed or renamed.
- **Patch**: a wording change, with no id added, removed or renamed.

`general-purpose` and its seven members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
`analysis-research` and `planning-analysis`) move in lockstep: a bump to one is the same bump to all eight, and `general-purpose`
pins each member exactly (`==`; see [general-purpose](../packs/general-purpose.md)). Until `0.4.0` the aggregator
was named `built-in`. The changelog entry that changes a
pack records its new version.

Moving a descriptor to a new schema, such as `schema_version: "2.0"`, does not by itself make a change breaking for
the pack: DIRECTIVE_018 judges its artifacts. The format break is the release's to record, in its version and its
changelog.

A pack version and the release version are independent: neither sets the other. The archive name
carries the release version (`<pack>-vX.Y.Z.tar.gz`), and the `pack.yaml` inside carries the pack
version. A release is at least as breaking as its most breaking pack change: a major `pack_version`
bump makes the release breaking.

### Release candidates

A pre-release tag (`vX.Y.Z-rc1`) is not published as a release. If a consumer needs one to qualify a
release before it is cut, it is published as a GitHub pre-release. `release.yml` ignores such tags
today, so the first one needs a workflow change, made when that need arises. A pre-release tag is never
moved or deleted either.

### Cadence

A release is cut when the packs align with a new Charter release they pin in `charter.lock.yaml`, and
otherwise as needed, for example for a fix a consumer is waiting on. There is no fixed schedule.

## Code of Conduct

All participation is governed by the Open Kitty [Code of Conduct](https://github.com/open-kitty/.github/blob/main/CODE_OF_CONDUCT.md), which applies in every Open Kitty space and says how to report a concern privately.

## AI-assisted contributions

Contributions authored with AI coding agents are welcome — this is a Spec Kitty repository.
Please review generated content for correctness and disclose substantial AI assistance in
your PR description.
