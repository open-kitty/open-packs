---
title: 'ADR: The packs pin a charter release, and the charter owns the pack logic'
description: The packs pin a charter release by default and charter main only on demand, superseding the 2026-11-16 lockstep; the charter owns the pack logic.
doc_status: active
updated: '2026-12-01'
kind: ADR
related:
- guides/validate-a-pack
- plans/roadmap
- architecture/vision
- architecture/adr/2026-11-04-1-strict-pack-composition-and-the-end-of-cli-compatibility
---
# The packs pin a charter release, and the charter owns the pack logic

**Status:** Accepted

**Date:** 2026-11-18 (pin policy); 2026-11-16 (ownership); recorded 2026-11-19

**Deciders:** Stijn Dejongh (operator)

**Technical Story:** epic [#287](https://github.com/spec-kitty/spec-kitty-open-packs/issues/287)
(the [2026-11-18 pin policy comment](https://github.com/spec-kitty/spec-kitty-open-packs/issues/287#issuecomment-6970620025));
[#253](https://github.com/spec-kitty/spec-kitty-open-packs/issues/253) and
[#311](https://github.com/spec-kitty/spec-kitty-open-packs/issues/311); PRs
[#298](https://github.com/spec-kitty/spec-kitty-open-packs/pull/298) (ownership),
[#306](https://github.com/spec-kitty/spec-kitty-open-packs/pull/306) (first release pin),
[#308](https://github.com/spec-kitty/spec-kitty-open-packs/pull/308) (release tracking) and
[#314](https://github.com/spec-kitty/spec-kitty-open-packs/pull/314) (nightly `main` check)

**Supersedes:** the operator's 2026-11-16 ruling that the packs move in lockstep with charter
`main`. That ruling was never recorded as an ADR; it is recorded here, as superseded. No ADR is
superseded.

---

## Context and Problem Statement

`charter.lock.yaml` names the one charter commit every pack check uses: the schema pass, the
charter service check and the charter's round trip (charter ADR-0070). Two questions shape how it
moves.

**Who owns what.** On 2026-11-16 the operator ruled that packs and their schema, structure and
validation are no longer a concern of the core repository. That ruling still stands.

**Which charter the pin follows.** The same day, the operator ruled that the packs track charter
`main` in lockstep. The pin moved to charter `main` `050d780` under that ruling (PR #293). On
2026-11-18 the operator replaced lockstep with a release pin, naming the charter's first service
pre-release, `service-v0.1.0-rc.1`, as the first pin.

## Decision Drivers

The rulings state the policy, not a rationale. The drivers below are the trade-offs between the
options, as the CHANGELOG and the `Charter track` workflow describe them.

* A pin must name the same code tomorrow, and a pull request gate should not go red because of an
  unreleased charter change.
* Pack authors should still hear early about what charter `main` is about to change.
* One repository owns each concern: logic, assembly and content are not split across owners.

## Considered Options

* Lockstep with charter `main` (the 2026-11-16 ruling).
* Pin a charter release by default, and check charter `main` on demand and nightly, without
  bumping the lock.
* Pin a commit and bump by hand, with no tracking.

## Decision Outcome

**Chosen option:** "Pin a charter release by default" (the operator's ruling). A release is a
versioned, digest-checked artifact. The pull request gate then moves only when a release does, while the
on-demand and nightly runs against `main` keep the early warning.

### Ownership (operator ruling, 2026-11-16)

| Repository | Owns |
| --- | --- |
| [`spec-kitty-charter`](https://github.com/spec-kitty/spec-kitty-charter) | The pack logic: schemas, structure, validation, resolution, the DRG, activation. |
| [`spec-kitty`](https://github.com/spec-kitty/spec-kitty) (core) | The deployable assembler. |
| Pack repositories, this one included | The content. |

This builds on the earlier operator ruling of 2026-11-06: packs align with the charter contracts,
and a core release is never a gate for pack work.

### Pin policy (operator ruling, 2026-11-18)

* **The pull request gate pins a charter service release or pre-release.** The lock carries
  `release_tag`, `jar_sha256` and `commit`, the commit that tag points at. The `Charter service
  validation` job downloads the release jar and refuses any other digest. The round trip runs from
  the charter source at the tagged commit.
* **Charter `main` HEAD is pinned only on demand**, as a commit with `release_tag` and
  `jar_sha256` empty.
* **The `Charter track` workflow follows the charter** (#253, PR #308; #311, PR #314):
  * daily, it checks the newest service release. From `main` of this repository, it opens one
    bump pull request when the packs pass, or one `charter:release-red` issue when they fail;
  * on demand (a `track: ref` dispatch, or the `charter:head` label on a pull request), it checks
    the packs against unreleased charter, `main` by default, and only reports;
  * nightly, it checks charter `main`, and keeps one `charter:main-red` issue open while that
    fails.
  * The `main` runs never bump the lock. `Charter track` is not a required check (the
    contributing guide, "What runs where").

The first release pin, `service-v0.1.0-rc.1` at commit
`ebce9083cc132c4cc7f7602f8b8681b933dac98a`, landed in PR #306.

### Consequences

#### Positive

* The required check moves only when a release does, and the lock names a digest-checked jar.
* Breaking charter changes still show up before they are released: on the nightly
  `charter:main-red` issue, or on a pull request labelled `charter:head`.

#### Negative

* The packs can trail charter `main`. A charter change the packs need waits for a charter release,
  or for an on-demand `main` pin.
* Two red signals (`charter:release-red` and `charter:main-red`) need watching.

#### Neutral

* Each charter contract change still gets one migration issue under epic #287, landed with the pin
  move that needs it.

### Confirmation

The lock carries a release pin (`service-v0.1.0-rc.1`). The decision is working when bump pull
requests arrive from the release track and land green, and when `charter:main-red` issues show
charter changes before they are released. Medium confidence until the first scheduled bump
lands.

## Pros and Cons of the Options

### Lockstep with charter `main`

**Pros:**

* The packs never trail the charter.

**Cons:**

* Every charter merge can turn the required check red, and the pin names no released artifact.

### Release pin, with `main` checked on demand and nightly

**Pros:**

* A stable, digest-checked gate, and still an early signal from `main`.

**Cons:**

* The packs can trail `main`, and there is more workflow to maintain.

### Commit pin, bumped by hand

**Pros:**

* No automation.

**Cons:**

* Nobody hears about a charter change until someone bumps the pin by hand.

## Amendment 2026-11-20: the round trip runs from the release's pack-check

The pin policy above says the round trip runs from the charter source at the tagged commit. That part
is amended (#252, #308). The original text above is kept as written; this section supersedes it for
the round trip.

**Decision.**
* The gate runs the charter's whole-pack check, pack-check, from the jar the pinned release ships.
  That check covers each pack, the closure and the round trip.
* The lock carries the jar's digest as `pack_check_sha256`, beside `jar_sha256`, and the job refuses
  any other digest.
* A charter `main` pin builds the jar from `commit`.
* A release that ships no pack-check (anything before `service-v0.1.0-rc.3`) cannot be pinned.

**Why.**
* A release pin no longer builds anything.
* The check that gates the packs is the same released artifact the charter ships to every pack author.

**Operator ruling R32.**
* pack-check must fail on malformed contents. Exit 2 is a failure of the gate, never an
  infrastructure skip (rc.3 crashes on a malformed `pack_version`: spec-kitty-charter#624).
* Where pack-check is weaker than this repository's own rules, those rules stay. The guide lists them:
  [What pack-check covers and what stays here](../../guides/validate-a-pack.md#what-pack-check-covers-and-what-stays-here).

## Amendment 2026-12-01: the charter's answer is the rule, also where it is weaker

Mission `pack-doctor-charter-main-01M8M3MJ` (PR #358) moves the gate to charter `main` at `acb4b140`, where pack-doctor
judges agent-profile references and specialization cycles. This amendment supersedes R32's second bullet ("Where
pack-check is weaker than this repository's own rules, those rules stay") for the cases below. R32's first bullet stands.

**Operator rulings (2026-11-29 and 2026-12-01).** For each case, pack-doctor's answer is the rule, and the Python copy
is retired.
* A bare agent-profile reference that no pack holds, and one qualified with the profile's own pack, are accepted
  (ruling `01M8M3NHYPEKR3B1NMKQ0C0SPE`). So is a bare reference held only by a pack outside the writer's
  `depends_on` closure (ruling `01M8SJ36Y18B648M35W63E3MEB`, which extends it).
* A `specializes_from` cycle is refused within one closure (`specialization_cycle`); a cycle across closures, which
  the pooled Python rule refused, is accepted (ruling `01M8M3NX792SNKX0EYTHMNTS36`).
* The schema pass's per-file copies of rules pack-doctor's `PACK` check judges retire once a real-jar test proves the
  refusal (ruling `01M8SJ3BTTP00SNQ9Y8FGBC6WB`).
* An HTML comment in a step prompt or a prompt fragment that contains `:start` or `:end` without ending in it is
  plain text to the charter, which accepts the pack; the Python rule that refused it is retired (ruling
  `01M8SNNQNV1398X8HQ7T98XS26`).

**Why.** The charter owns the pack logic (this ADR's ownership ruling). A stricter local copy makes a pack that the
charter accepts fail only here, and it has to be kept in step with the charter by hand.

**Confirmation.**
* Each retired rule has a real-jar test in `tests/ci/test_charter_pack_doctor.py` that pins the charter's answer.
* The reference and cycle acceptance tests cite spec-kitty/spec-kitty-charter#685, which asks whether REFERENCES
  should be stricter. The slot-word acceptance test cites its ruling. When the charter becomes stricter, those tests
  turn red, and the charter's new answer is the rule.
* The schema pass keeps its per-file schema validation, its read guard against symbolic links (rulings
  `01M8SNNT5FWVS6TWVA55TCZC1W` and `01M8SPC3274JKBSQ8Z3R0GWZ92`: the pass never reads through a link, and
  pack-doctor refuses one as `pack_entry_linked`), and the house rules the charter leaves to this repository. The
  guide lists them, with their rulings: [The house rules](../../guides/validate-a-pack.md#the-house-rules). R32's link now resolves to
  [What pack-doctor covers and what stays here](../../guides/validate-a-pack.md#what-pack-doctor-covers-and-what-stays-here).
