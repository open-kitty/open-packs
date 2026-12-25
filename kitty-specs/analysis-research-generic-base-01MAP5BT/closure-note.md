# Closure note: analysis-research-generic-base-01MAP5BT (25 Dec 2026)

## State

- **Landed** in open-kitty/open-packs#507, rebase-merged onto `main` on the Operator's confirmation.
  - The landing runs from `b05313f` (parent `72408fc`, the pre-landing tip of `main`) to `c17bec1`.
  - `c17bec1` holds the Mission's records, squashed.
- **Both work packages are `approved` on `main`, and none is `done`.** WP01 is the generic pack and its content;
  WP02 is dependents, versions, docs and validation.

## Why the Mission is not accepted

`spec-kitty accept --mode pr --merge-commit <sha>` (Spec Kitty 4.0.0rc9) cannot record this landing truthfully:

- **It wants the commit that carries the Mission's `meta.json`.** That is `c17bec1`, the last commit of the landing.
- **It cannot place that commit.** `c17bec1` has a single parent. For a single-parent commit, `accept` cannot tell
  whether its parent is the pre-landing tip, so it asks for `--attest-first-landing-commit`. That attestation would
  claim `c17bec1` is the first commit of the landing, which is false.
- **The first commit is refused instead.** The landing's first commit, `b05313f`, carries no `meta.json`, so
  `accept` refuses it as "not the commit that landed mission ...".
- **Core already tracks the gap:** the error names spec-kitty #4277 (forge commit-list evidence).

The Lab dispatcher decided not to attest anything false (25 Dec 2026); the Operator has not ruled on it. The work packages therefore stay
`approved` until Core's `accept` can record a rebase-merged landing whose records come last.

## Also noted

`meta.json` `target_branch` names the Mission branch. This is a side effect of a `finalize-tasks` repair run with
`--target-branch` set to the planning branch. `merge_target_branch` is `main`, which is what the landing went to.
The field is left as recorded; no records-only PR is opened for now.
