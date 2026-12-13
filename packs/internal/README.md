# `spec-kitty-internal` — org-tier Charter Pack (NOT shipped to consumers)

This is Spec Kitty's own **internal** Charter Pack: the doctrine that governs
*contributors, maintainers, and the core team* of the Spec Kitty project itself.
It is loaded as an **org-tier** pack (registered in `.kittify/config.yaml` under
`charter_packs.org.packs`), overlaying the public `packs/built-in/` product doctrine. It is never shipped to consumers:
maintainer-only doctrine must not be force-shipped on the wheel.

## Why this is a separate pack — and why it is NOT built-in

- The `built-in` tier (`packs/built-in/`) is the **public product doctrine** that
  ships to every consumer via the PyPI wheel. It is single-rooted and resolved by
  a kernel ancestor-walk (`kernel.sibling_paths.resolve_installed_sibling`), so it
  **cannot** host a second pack.
- Maintainer-only doctrine (how *we* land PRs, process the tracker, keep main
  honest, run our internal glossary) must **not** be force-shipped to consumers.
  It is therefore an **org pack**, and `pyproject.toml` narrows the wheel/sdist
  `packs` include to `packs/built-in/` specifically so this tree never ships.
  `tests/cross_cutting/packaging/test_packaging_safety.py` guards that boundary.

## Layout (org-tier shape — differs from `built-in`)

```
packs/internal/
├── pack.yaml                                        # the descriptor: identity, level and lineage
├── README.md                                        # this file: the pack document
├── drg/fragment.yaml                                # SINGLE DRG fragment (org tier), not sharded *.graph.yaml;
│                                                    #   declares every node and edge below
├── directives/
│   ├── operator-signal-contract.directive.yaml      # OPERATOR_SIGNAL_CONTRACT — a path that decides must also signal
│   ├── no-full-heavy-suites-in-mission.directive.yaml  # NO_FULL_HEAVY_SUITES_IN_MISSION — no full architectural/e2e/perf/test-full runs during mission work
│   ├── spec-kitty-red-main-policy.directive.yaml    # SPEC_KITTY_RED_MAIN_POLICY — refines built-in RED_MAIN_RELEASE_DISCIPLINE
│   └── spec-kitty-docs-conventions.directive.yaml   # SPEC_KITTY_DOCS_CONVENTIONS — refines built-in DIRECTIVE_042 / DIRECTIVE_047
├── skills/
│   ├── land-pr.skill.yaml                           # kitty-land-pr: thin entry point to landing-contributor-prs
│   ├── issue-triage.skill.yaml                      # kitty-issue-triage: thin entry point to issue-triage-pass
│   ├── mission-from-issue.skill.yaml                # kitty-mission-from-issue: thin entry point to issue-to-mission-delivery
│   ├── report-debrief.skill.yaml                    # kitty-report-debrief: thin entry point to executive-debrief-generation
│   ├── semi-auto.skill.yaml                         # kitty-semi-auto: dual-mode (local|cloud) entry point to semi-auto-delivery
│   └── *.skill.md                                   # their prompt bodies (goal, inputs, ordered pointers, stop conditions)
├── presets/
│   └── base.yaml                                    # governing preset: the org's required floor, as must-have items (ADR-0031)
├── glossaries/
│   └── spk-internal-glossary.glossary.yaml          # spk-internal-glossary — maintainer/engineering glossary context
├── procedures/
│   ├── landing-contributor-prs.procedure.yaml       # maintainer PR-landing runbook (behind kitty-land-pr)
│   ├── issue-triage-pass.procedure.yaml             # orchestrated batch triage of open issues (behind kitty-issue-triage)
│   ├── issue-to-mission-delivery.procedure.yaml     # issues to a green, ready-for-review PR (behind kitty-mission-from-issue)
│   ├── memory-curation-and-escalation.procedure.yaml  # agent-memory curation and escalation
│   ├── project-evolution-postmortem.procedure.yaml  # cycle postmortem: research squads + branded report
│   ├── test-suite-quality-assessment.procedure.yaml # static triage, domain review squads, closed-baseline follow-through
│   ├── executive-debrief-generation.procedure.yaml  # collect, synthesize, render and hand over a debrief (behind kitty-report-debrief)
│   ├── cloud-session-dispatch.procedure.yaml        # hand tracker issues to an autonomous cloud runner (behind spk-dispatch-cloud)
│   ├── semi-auto-delivery.procedure.yaml            # runner-side semi-auto standing orders: pause-and-escalate (behind kitty-semi-auto)
│   ├── spec-kitty-arch-gate-adjudication.procedure.yaml  # refines built-in post-merge-arch-gate-adjudication
│   ├── targeted-mission-test-run.procedure.yaml     # targeted local validation for mission work (NO_FULL_HEAVY_SUITES_IN_MISSION)
│   ├── operator-signal-emission.procedure.yaml      # emit each decision through an operator-visible sink (OPERATOR_SIGNAL_CONTRACT)
│   ├── spec-kitty-red-main-triage.procedure.yaml    # trace and classify reds on main (SPEC_KITTY_RED_MAIN_POLICY)
│   ├── spec-kitty-page-audience.procedure.yaml      # audience personas where the repository's charter puts them (refines declare-page-audience)
│   ├── spec-kitty-common-docs-layout.procedure.yaml # doc_status keys, related:, ADRs where the charter puts them (refines common-docs-page-authoring)
│   ├── mission-tracer-files.procedure.yaml          # per-mission tracer files (moved from built-in by #73)
│   └── mission-wrap-up-sequence.procedure.yaml      # end-of-mission wrap-up; owns the shared delivery rules (moved from built-in by #73)
├── styleguides/
│   ├── executive-debrief.styleguide.yaml            # house style for executive debriefs (refines report-writing)
│   ├── report-writing.styleguide.yaml               # audience-first, Spec Kitty voice (tells: writing ai-writing-tells)
│   ├── spec-kitty-docs-lint-config.styleguide.yaml  # spec-kitty core's docs structural-lint config (refines common-docs)
│   ├── spec-kitty-package-tiers.styleguide.yaml     # spec-kitty core's package-to-tier map (refines tiered-standards)
│   ├── spec-kitty-tracker-labels.styleguide.yaml    # spec-kitty core's label scheme (refines planning-and-tracking)
│   └── tiered-standards.styleguide.yaml             # per-tier quality standards (moved from built-in by #73)
├── tactics/
│   ├── branded-deliverable.tactic.yaml              # when and how to produce a branded document
│   ├── spec-kitty-ci-workflow-evidence-exemplar.tactic.yaml  # CI workflow worked example (refines acceptance-criteria-non-vacuity)
│   ├── spec-kitty-gate-non-vacuity-exemplar.tactic.yaml  # exemplar audit (refines architectural-gate-non-vacuity)
│   ├── spec-kitty-mock-boundary-exemplar.tactic.yaml  # release-step over-mock worked example (refines DIRECTIVE_054)
│   ├── spec-kitty-purpose-before-proxy.tactic.yaml  # how the core team applies DIRECTIVE_056 (refines it)
│   └── spec-kitty-ratchet-cost.tactic.yaml          # ratchets cost CI money on every run (refines frozen-baseline-shrink-only-ratchet)
├── toolguides/
│   ├── branded-document-generation.toolguide.yaml   # the branded-PDF pipeline manifest
│   ├── branded-document-generation.guide.md         # its how-to guide
│   ├── terminology-guard.toolguide.yaml             # the repository's vocabulary check (moved from built-in)
│   ├── terminology-guard.guide.md                   # its how-to guide
│   ├── test-quality-triage.toolguide.yaml           # how to run the test-quality scanner
│   └── test-quality-triage.guide.md                 # its how-to guide (flag codes, outputs, false positives)
└── assets/
    ├── spec-kitty-branded-pdf.py                    # the Markdown -> branded-PDF generator
    ├── spec-kitty-branded-pdf.py.asset.yaml         # its asset sidecar
    ├── test-quality-scan.py                         # Python/pytest and Java/JUnit static triage (runs no tests)
    ├── test-quality-scan.py.asset.yaml              # its asset sidecar
    ├── validate-pr-body.py                          # PR-body contract validator (five sections, advisory closes link, git-grep discovery check)
    ├── validate-pr-body.py.asset.yaml               # its asset sidecar
    ├── audiences/agentic-framework-core-team.md     # writing-audience persona (moved from built-in by #73)
    ├── audiences/agentic-framework-core-team.md.asset.yaml  # its asset sidecar
    └── debrief/                                     # executive-debrief tooling; the template loads logo.png and fonts/ by relative path
        ├── collect-debrief.py                       # deterministic GitHub facts as one JSON document (debrief-collector)
        ├── render-debrief.py                        # one-pager renderer with the reference guard (debrief-renderer)
        ├── debrief-template.html                    # one-pager HTML template (debrief-template)
        ├── logo.png                                 # Spec Kitty logo (debrief-logo)
        ├── fonts/FallingSky-{Regular,Bold,Extrabold}.otf  # display face (debrief-font-falling-sky-*)
        └── *.asset.yaml                             # one sidecar per file above
```

Asset sidecar `path` values are relative to this `assets/` folder (org-tier
anchor), so `spec-kitty charter pack asset path <id>` resolves them to a real file.
The debrief files sit in a `debrief/` subfolder so the template's relative links
to the logo and fonts keep working.

The `project-evolution-postmortem` procedure `suggests` the `report-writing`
styleguide and the `branded-deliverable` tactic; the tactic `requires` the
`branded-document-generation` toolguide, which `requires` the
`spec-kitty-branded-pdf` asset — one authoring chain, wired in `drg/fragment.yaml`.

The `test-suite-quality-assessment` procedure `requires` the
`test-quality-triage` toolguide, which `requires` the `test-quality-scan`
asset, and it `suggests` the built-in test doctrine it applies
(`test-desiderata-and-boundaries`, `testing-principles`, `DIRECTIVE_041`,
`development-assist-test-cleanup`, `adversarial-squad-deployment`). Kick off a
Python run by calling the asset through `spec-kitty charter pack asset path test-quality-scan`, or through the repository's own make target for it. The same asset supports JUnit 4 and 5
tests under `src/test/java`: run `uv run <resolved-asset-path> --paths
src/test/java` so uv installs its exact PEP 723 tree-sitter pins. Plain
`python` remains sufficient for Python-only scans and needs the two optional
Java parser packages only when Java files are scanned. The asset sidecar title
declares both supported languages because the pinned asset schema has no
structured supported-languages field and rejects additional properties.

The `semi-auto-delivery` procedure holds the runner-side **semi-auto standing
orders** — the pattern a dispatch brief or a local invocation used to hand-type
every time: orientation gate, research-and-grounding run before any spec,
Mission-vs-Ops by blast radius, the pause-and-escalate contract (the agent runs
autonomously but surfaces the operator's decisions — regression-vs-stale-test
verdicts, shared-seam / public-contract / architectural-boundary changes,
test-expectation edits, scope widening, charter Decision Moments, contract
versioning), brownfield discipline, the bounded test policy, the rebase cadence,
and the canonical closeout to a PR flipped to ready for review, which the operator merges. It is mode-agnostic:
the conduct is the same whether run locally or in a cloud session. It `requires`
`NO_FULL_HEAVY_SUITES_IN_MISSION` and `OPERATOR_SIGNAL_CONTRACT` (the bounded-test
and deciding-path-also-signals contracts it enforces) and `mission-wrap-up-sequence`
(its closeout), and `suggests` `test-first-bug-fixing`, `adversarial-squad-deployment`
and `clean-linear-commit-history`.

**One owner per delivery rule.** The delivery rules every PR-producing procedure here
shares are stated once, in `mission-wrap-up-sequence`: the tree check before a
force-push, the base ref, the changelog and generated-docs rules, the deferral bar, the
PR-body contract, the ready-for-review flip and commit attribution. The implementer
flips a green PR to ready for review; the operator merges. `issue-to-mission-delivery`,
`semi-auto-delivery`, `cloud-session-dispatch`, `landing-contributor-prs` and the skills
point at those steps. Delegate profile loading belongs to `adversarial-squad-deployment`,
and the cloud runner's integrity rules to `CLOUD_SESSION_ORCHESTRATION`. The dual-mode `semi-auto` skill is its thin
entry point: `local` runs the delivery in the invoking session, `cloud` dispatches
it through `cloud-session-dispatch` to a fresh runner. The dispatch procedure's
prompt-authoring step now tells the dispatcher to **bind** these standing orders
into the runner's prompt by reference (`--include procedure:semi-auto-delivery`),
so a prompt points the runner at them rather than re-typing the full pattern.

## Pack skills

The five skills in `skills/` are the team-shared maintainer commands. Each is a thin
entry point: it states the goal, the order of the steps and the stop conditions, and
leaves the rules to the procedure it requires. A `requires` edge in
`drg/fragment.yaml` points it at the procedure that holds the rules, and the rendered
`SKILL.md` tells the agent to load that procedure with
`spec-kitty charter context --include <urn>`. They are committed as `kitty-land-pr`,
`kitty-issue-triage`, `kitty-mission-from-issue`, `kitty-report-debrief` and
`kitty-semi-auto`: the `kitty-` prefix is core's rendering, and the charter model has no skill
namespace. In the charter service, the `base` preset's must-have items put all five in force for
every project whose closure holds this pack.

The must-have flows are repo-neutral. They name "the repository's" changelog mechanism, PR
template, docs scripts, make targets and vocabulary check, and resolve each from that
repository's own charter or contributor docs (CONTRIBUTING, the PR template). They hard-code no
repository, path or template. spec-kitty core carries its core-specific details (its repository,
changelog fragments, PR template and scripts) as a project-tier override in its own repository.
This pack ships no core-only preset.

> **Core gap (until core aligns with the charter).** Core took the `kitty` prefix from
> `skill_namespace` in `org-charter.yaml`, which the charter retired (#242, charter #431). Core
> can no longer render these skills, and it does not apply `must_have` items. `spec-kitty doctor
> skills` reports the committed `kitty-*` directories as orphaned, and `spec-kitty upgrade` would
> retire them. Do not run `spec-kitty upgrade` in a repository that relies on them until core
> aligns.

Where core can render them, the `SKILL.md` files are not on disk until `spec-kitty upgrade`
projects them into each configured tool's project skill root. Two known defects affect that:

- When `claude` is a configured tool and the clone has no `.claude/` directory, `upgrade`
  fails with an "Owner effect conflict" on that directory (#4275). Run `mkdir .claude`
  first. Projects that do not configure `claude` are not affected.
- `spec-kitty doctor skills` reports healthy while a pack skill in force is not projected,
  and `--fix` does not project it (#5801). Check for the `kitty-*` directories yourself
  after `upgrade`.

The command-skill ledger `.kittify/command-skills-manifest.json` is per-machine and no
longer tracked. Pulling the change that untracked it deletes your local copy, and
`doctor skills --fix` then refuses because it sees unmanaged files. Remove the generated
command-skill directories, `.agents/skills/spec-kitty-<command>` (named
`.agents/skills/spec-kitty.<command>` before 4.0.0, spec-kitty/spec-kitty#6475), and run `spec-kitty doctor skills --fix`
once. Only remove directories whose `<command>` is a Spec Kitty command; other
`spec-kitty-*` skills are shipped charter skills.

## Reference, don't duplicate

The built-in Charter Pack is repository-agnostic; the Spec Kitty specifics of a
built-in artifact live here in a node that **refines** it (the `spec-kitty-*`
nodes above, #5203), rather than re-authoring the built-in artifact. A
closed census (`tests/architectural/test_builtin_pack_provenance_ratchet.py`), which only loses entries,
fails when new repo-local paths or provenance tokens (issue numbers, WP/FR ids)
land in `packs/built-in/`. Only genuinely
repo-only residue (PR-landing specifics, the internal glossary, the
maintainer-only `OPERATOR_SIGNAL_CONTRACT` and `NO_FULL_HEAVY_SUITES_IN_MISSION`
directives) is authored here. `NO_FULL_HEAVY_SUITES_IN_MISSION` itself
`refines` the built-in `no-parallel-duplicate-test-runs` tactic and
`RED_MAIN_RELEASE_DISCIPLINE` directive rather than re-authoring their
test-run and red-main substance.

> First-step scaffold. See the initiative synthesis for the deferred decisions
> (built-in ownership inversion, open-packs as the permanent home, private-vs-public
> reconciliation with catalog pack #16 `spec-kitty-internal`).

## Provenance

This is the **canonical home** of the in-house (org-tier) **internal** Charter
Pack. It is registered for `spec-kitty-open-packs`' own governance via
`.kittify/config.yaml` → `charter_packs.org.packs`, and other repositories take
it from here at a pinned commit.

### Identity is minted and owned here

`pack.yaml` pins the canonical `pack_id`. `spec-kitty-open-packs` is the single
minting authority for the `spec-kitty-internal` identity. Downstream repositories
that need this pack take it as it is at a pinned commit of this repository: they
never edit it, re-mint its `pack_id` or diverge from it.

### How downstream repositories take the pack

- `spec-kitty-charter` holds no tracked copy (spec-kitty-charter#364). Its
  `packs/internal` and `packs/qa` are gitignored copies that `./gradlew syncPacks`
  syncs from this repository at the commit named by `openPacksRef` in
  `gradle.properties`; `packs/open-packs.lock.yaml` records their tree digests.
- `spec-kitty` core pins a commit of this repository the same way and takes the
  pack with `spec-kitty charter pack vendor --pack internal --ref <sha>`.

A change lands here first and reaches a downstream repository when that
repository bumps its pin. Nothing is copied back.

### Received from built-in (#73)

Four artifacts moved here from `packs/built-in/` with `git mv` when #73 split built-in, so their
history follows the files: the `mission-tracer-files` and `mission-wrap-up-sequence` procedures,
the `tiered-standards` styleguide and the `agentic-framework-core-team` writing-audience asset.
