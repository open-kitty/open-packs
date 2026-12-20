<!-- spec-kitty:orientation -->
**Spec Kitty v3.2.5** — project: unknown (healthy)

Two usage patterns:
- **Full mission** (spec → plan → tasks → implement → review → merge):
  trigger: "spec out", "create a mission", "write a spec", "plan this"
  → run `/spec-kitty.specify`
- **Lightweight dispatch** (ad-hoc fix, question, or advice — no mission created):
  trigger: "hey spec kitty", "use spec kitty to", "spec kitty <anything>"
  → **ALWAYS run `spec-kitty dispatch "<request verbatim>"` — do NOT answer directly.**
  If you know the right profile, pass it to skip routing:
  `spec-kitty dispatch "<request verbatim>" --profile <profile-id>`
  Reason: `spec-kitty dispatch` loads governance context, routes the request,
  and opens the Op. Skipping it produces ungoverned, untracked responses.
  After finishing the work, close the Op with the command printed in the capsule
  (`spec-kitty profile-invocation complete --invocation-id <id> --outcome <done|failed|abandoned>`).
<!-- /spec-kitty:orientation -->

## Entering work

On entering new work here, orient by Open Packs' procedure
[`orient-on-entering-work`](packs/foundation/procedures/orient-on-entering-work.procedure.yaml),
in proportion to the risk of the work. It is available guidance, not a gate,
and it hands work that already has a record to `rehydrate-an-undertaking`. The rules in this file still apply.

## Alignment

This repository aligns to the charter (spec-kitty-charter), not to spec-kitty core. Core compatibility is **not** this repository's concern: do not block, defer or reshape pack work because core cannot yet load or render it. Core will align on the charter service later.
