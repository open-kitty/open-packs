<!-- spec-kitty:orientation -->
**Spec Kitty v4.0.0rc10** - project: spec-kitty-open-packs (healthy)

Two usage patterns:
- **Full mission** (spec -> plan -> tasks -> implement -> review -> merge):
  trigger: "spec out", "create a mission", "write a spec", "plan this"
  -> run `/spec-kitty.specify` (slash-command agents), `$spec-kitty-specify` (codex), `/skill:spec-kitty-specify` (pi) or `/spec-kitty-specify` (antigravity, devin, letta, vibe)
- **Lightweight dispatch** (ad-hoc fix, question, or advice - no mission created):
  trigger: "hey spec kitty", "use spec kitty to", "spec kitty <anything>"
  -> **ALWAYS run `spec-kitty dispatch "<request verbatim>"` - do NOT answer directly.**
  If you work under a named profile, record it:
  `spec-kitty dispatch "<request verbatim>" --profile <profile-id>`
  Reason: `spec-kitty dispatch` opens and records the Op (a stated profile is
  recorded unverified). Skipping it leaves the work untracked.
  After finishing the work, close the Op with the command printed in the capsule
  (`spec-kitty profile-invocation complete --invocation-id <id> --outcome <done|failed|abandoned>`).
<!-- /spec-kitty:orientation -->

## Entering work

On entering new work here, use this repository's foundation procedure
[`orient-on-entering-work`](packs/foundation/procedures/orient-on-entering-work.procedure.yaml)
in proportion to the risk of the work; it is available guidance, not a gate.

## Guidance

This file and [`.kittify/charter/charter.md`](./.kittify/charter/charter.md) come first. Where a Charter service is available, this repository's
activation there is `open-packs`: ask for the step you are doing (for example `software-dev`,
`implement`) and an agent profile that fits, then read the few items that bear on the task. Only an
item in state `active` binds. Consulting Charter needs no Mission and no Op. Without a
service, carry on with the repository's own rules.

`spec-kitty` itself is not connected to Charter here, and since 4.0.0rc10 it ships no Mission Type. To run a Mission,
first add one, as the [upgrade guide](https://open-kitty.github.io/spec-kitty/guides/how-to/installation/upgrade-to-4-0/) describes.

Before a decision that reaches other repositories, such as a contract they consume, read the intended
architecture in [open-kitty/wayfinder](https://github.com/open-kitty/wayfinder/blob/main/docs/README.md). Accepted ADRs there are
ratified, drafts are candidates, and research is evidence.

## Asking for a decision

When you put a decision to the Operator, frame it problem-first and in proportion to the decision, as the escalation step of the foundation tactic
[`autonomous-operation-protocol`](packs/foundation/tactics/autonomous-operation-protocol.tactic.yaml) describes.

## Alignment

This repository aligns to the charter (spec-kitty-charter), not to spec-kitty core. Core compatibility is **not** this repository's concern: do not block, defer or reshape pack work because core cannot yet load or render it. Core aligns through the charter service: since 4.0.0rc10 it reads Charter 0.3.x.
