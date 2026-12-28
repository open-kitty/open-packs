# Security Position: Spec Kitty Open Packs

**Last updated**: 2026-12-28
**Status**: Work in progress — this repository is an early, evolving product direction (see [README](README.md)).

## What this repository is

`spec-kitty-open-packs` distributes **charter content** — YAML artifacts (directives,
tactics, styleguides, paradigms, procedures, toolguides, agent profiles) plus, over time,
shared **pack-validation code** that pack authors can reuse. Charter content is data that
Spec Kitty resolves into agent context. Open Packs now also ships **executable guard
assets**: the `analysis-research` pack's two `guard/1` Python assets
(`evidence_cited_guard.py` and `opposed_review_guard.py`). They use no network and no
subprocess, are bounded in input, files read and time, and fail closed; each is declared
in the `executable` block of its asset sidecar. Warning at activation time that a pack
carries executable assets remains the consuming client's responsibility.

## Trust surface

Most charter artefacts are inert data. Two categories carry a real trust surface and are
treated with care here:

1. **Executable gate assets.** As the charter-controlled transition-gate work matures
   (see [`open-kitty/spec-kitty#2535`](https://github.com/open-kitty/spec-kitty/issues/2535)
   and the trust epic [`#2539`](https://github.com/open-kitty/spec-kitty/issues/2539)),
   packs may ship code that runs behind a trust envelope. Any such asset in this repository
   must declare its executable paths and requirements, and consumers are warned at
   activation time.
2. **Pack integrity.** Pack authors and operators need provenance and tamper-evidence
   before running third-party charter content. Content-hash integrity and a graduated trust signal
   (built-in / org-pack / third-party / verified) are tracked upstream and will be reflected
   in this repository's authoring and validation guidance as they land.

## Reporting

Report suspected security issues (a malicious pack, an integrity concern, or an
unconfined executable asset) privately, never in a public issue, discussion or pull
request. Follow the [Open Kitty security policy](https://github.com/open-kitty/.github/blob/main/SECURITY.md#reporting-a-vulnerability):
it gives the private route, what to include and what to expect. See the upstream
[Spec Kitty security position](https://github.com/open-kitty/spec-kitty/blob/main/SECURITY-POSITION.md)
for the broader core stance.

## Operator guidance

- Pin pack versions (git tag or commit SHA) in consumer `.kittify/config.yaml`.
- Review a pack's contents before activation; prefer packs whose IDs are namespaced and
  whose artifacts are inert data.
- Run any AI coding agent under your organization's approved sandbox / approval / network
  controls, independent of the charter content it loads.
