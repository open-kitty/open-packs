# Op 01MAKR2PQB817THMBJSF0MQNHB: evidence (Front Door III, slice S1)

Agent guidance for administering a Charter, discoverable before any Charter is configured. 24 December 2026.
Profile `doctrine-daphne`. Base `main` `43bfc2c`.

## Operator decision

Asked with AskUserQuestion, 24 December 2026: the skill takes the form of a pack skill and toolguide, **and also a
native `SKILL.md`** that can be copied by hand outside any pack. This reopens Front Door I's lapsed question 3, a
native asset that is not a pack component, for this skill. The native copy is generated from the pack skill, so
there is one source.

## Verification

| Check | Composition | Label | Result |
| --- | --- | --- | --- |
| pack-doctor `remediate` (`charter_pin.py apply`) | this branch, pin `service-v0.1.0-rc.7` | released Charter, pre-release Open Packs | exit 0 (first run caught a guide H1 that differed from the toolguide title; fixed) |
| `validate-packs.sh`, charter service check, `tests/{release,vocabulary,ci,docs,assets}` | this branch, rc.7 | released Charter, pre-release Open Packs | all pass, with `CHARTER_CONTRACT_DIR` set to the pinned commit's `contracts/packs` (see the environment note below) |
| pack-doctor `remediate` | #493 head `op/s4-adopt-charter-s2` plus this change, pin `service-v0.1.0-rc.10` | released Charter, pre-release Open Packs | exit 0 |
| Schemas `skill`, `toolguide` | both new files, rc.10 schemas | released Charter | valid |
| Live walk | released `service-v0.1.0-rc.10` jar (SHA256SUMS OK), Temurin 25, over archives built by `release_assets.py` from #493 head plus this change (built locally under the label v0.4.0, never published) | released Charter, **pre-release Open Packs** | see below |
| Linked Charter pages and anchors | `open-kitty.github.io/spec-kitty-charter` (documents `main`) | live site | 17 of 17 pages answer 200; every linked anchor exists |

Environment note: in this cloud session `raw.githubusercontent.com` answered 404 for
`spec-kitty-charter@40c66b7e/contracts/packs/file-kinds.yaml`, although the file exists at that commit. Without the
local contract, five `tests/ci` classes and the schema pass fail closed, on clean `main` too.

## The live walk, as an unfamiliar agent

A fresh general-purpose agent was given an endpoint, a scoped token (`offering:read offering:publish
activation:read activation:modify`, no `activation:compose`), the archives and a checkout of this branch. Its brief
did not mention the skill, the toolguide or Charter's documentation.

- **Discovery.** It read `README.md` first, then searched the checkout for `SKILL.md` and found
  `skills/administer-charter/SKILL.md`. Next it read `skills/README.md` and the bundled toolguide reference, then
  the service's own API root, `GET /info` and contract. It did not need Charter's documentation site.
- **Registering.** It registered all seven packs of the distribution in dependency order, each judged first with
  `dryRun=true`. The offering lists all seven as `registered`, and `refusedClosures` is empty. The coordinator
  re-read and confirmed this.
- **Refusal.** Creating the activation answered `403 scope_missing` (`activation:compose`). The agent stopped and
  named the decision a person must make. It did not look for another token, which is what the skill directs.
- **Token handling.** The token was never printed or written to a file.
- **Its stated guesses.** It did not know what to do when the lock's packs contract and the service's differ (the
  toolguide now says: dry run first, and the service decides). It saw no registration index in the trial archives,
  an artifact of the local build. The README still names the aggregator `built-in`, which #493 renames.

The coordinator then confirmed the rest first-hand with the same scoped token, after creating `trial` with the
deployer token:

- the `minimal` preset applies (`activation:modify` suffices): five directives, `software-dev` and
  `acceptance-test-first`;
- a stale `If-Match` answers `412`;
- a selection without `If-Match` answers `428`;
- `GET /packs/foundation/artifacts/skill` lists `administer-charter`, and the pack's toolguides include
  `charter-service`;
- `GET /actuator/health` without a token answers `401` on the plain jar, so the toolguide now scopes the tokenless
  health check to the container profile.

Confounders: the agent ran on the same model family as the coordinator, the sample is one, and the checkout held
the change under test.
