# Research specimen: an executable guard over the source register

**Not proposed. Not shipped. Not a supported capability.** This folder keeps the asset-backed guard variant of the
research Mission Type as a research specimen and a future qualification scenario for pack-provided executable assets.
The Operator's disposition of 22 Dec 2026 retains it on those terms and chose the decision-based draft
(`../../draft/foundation/missions/research/`) for C2. Charter #157 (executable-asset trust) applies to any eventual use.

What it holds, in pack layout:

- `foundation/guards/research-sources-documented.guard.yaml`: a `guard/1` guard, `implemented_by` an asset, with a
  `config_schema` (`min_sources`, `count_statuses`, `register`) and `limits`;
- `foundation/assets/research_source_register_guard.py` and its sidecar: a standard-library Python script with an
  `executable` block (`runtime: python`), checking the columns and allowed values #472 lists, and counting rows;
- `foundation/missions/research/research.mission-type.yaml`: the draft with the guard on `gathering → assess-sources`,
  `min_sources: 3`.

The count is a proxy for research adequacy. The Operator ruled out making it mandatory, and that is why this variant
is a specimen and not the draft.

**Observed gap, no proposal.** The guard contract (Charter ADR-0054 decision 4) names its request keys only in prose,
and the list includes the repository root but no Mission workspace. A guard therefore cannot locate one Mission's
register. The script reads `repository_root`, as Crossroads' probe guards read the prose, and resolves a fixed
`register` path against it. Without the key it answers "could not evaluate" (exit 2), which blocks. This specimen
proposes no key, no workspace discovery and no trust mechanism.

It validates against Charter `origin/lifecycle` `2caef3fc` (JSON Schema and pack-doctor; see `../../validation.txt`),
and the script was run by hand on the shipped template register.
