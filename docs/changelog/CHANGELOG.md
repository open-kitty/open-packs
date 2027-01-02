---
title: Changelog
description: Canonical changelog for the Spec Kitty Open Packs repository, following Keep a Changelog and Semantic Versioning.
doc_status: wip
updated: '2027-01-01'
kind: Changelog
---
# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to the Spec Kitty Open Packs repository are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### ✨ Added

- **New opt-in pack `eu-law-red-flags`** (#591). While you write a spec or a plan, it asks a few plain questions about
  personal data, AI and security incidents, and notes what may be worth checking against the GDPR, the EU AI Act or
  NIS2. It is a prompt, not a compliance tool: it blocks nothing, gives no verdict, and no flags does not mean no issues.
  **What to do:** nothing. To use it, activate its `eu-law-red-flags` preset.

### 🔄 Changed

- **The docs site has a wider reading column and larger prose.** Pages were narrow on a wide screen; the column is now
  48rem wide (was 36rem) and prose is 18px (was 16px). The site builds on `@open-kitty/doc-toolkit` 0.12.1 (was 0.12.0)
  with `@open-kitty/design` 0.3.0 (was 0.2.0). The packs are unchanged.
- **The repository's own Spec Kitty files follow 4.0.0** (were 4.0.0rc9), and `AGENTS.md` says where an agent finds
  its guidance: the Charter activation `open-packs`, asked for the step at hand. The packs are unchanged.
- **Guidance no longer leaves worktrees and clones behind.** Sessions that followed the packs made a checkout for
  each review or landing and left it when they ended, which filled disks. Three items change. The `foundation` tactic
  `pr-agent-worktree-isolation` asks for an isolation worktree only for an agent that checks out, rebases or edits a
  PR branch or runs its code; an agent that only reads the diff needs none. It also says who removes a kept worktree,
  and when. The `spec-kitty-internal` procedure `landing-contributor-prs` removes a pushed, clean landing worktree at
  hand-off instead of waiting for the merge. The `foundation` procedure `orient-on-entering-work` says that a
  checkout you make is yours to remove.
  **What to do:** nothing. To find what earlier sessions left, run `git worktree list` in each repository.
- **The docs site installs with pnpm instead of npm.** npm copied 700 MB of libraries into every checkout that built
  the site; pnpm links them from one store on the machine, so a second checkout costs almost nothing. The lockfile is
  now `site/pnpm-lock.yaml` and the pnpm version is the `packageManager` field of `site/package.json`. The packs are
  unchanged. **What to do:** to build the site, delete `site/node_modules`, then run `pnpm install --frozen-lockfile`
  and `pnpm run build` in `site/`.

### 🐛 Fixed

- **`software-dev` names the templates its task outputs start from.** The `tasks` and `tasks-packages` prompts tell
  the performer to follow `templates/tasks-template.md` and `templates/task-prompt-template.md`, but no expected output
  named them, so a Mission's recorded definition held neither. Now `template_path` names the first for `tasks.md` and
  the second for each `tasks/WP*.md` file, at both steps. The review note in `task-prompt-template.md` also loses its
  square brackets, which made it look like a placeholder in a finished file.
  **What to do:** nothing. A Mission created from this release records both templates beside the definition
  (`mission-type/templates/`); a Mission created earlier keeps the definition it recorded. Spec Kitty Core 4.0.0 still
  copies only the `spec.md` and `plan.md` templates into a Mission.
  **Versions:** three `template_path` keys added, no id changed: `foundation` and the other six members 5.2.2,
  `general-purpose` 7.2.2 with exact pins.

## [0.8.1] - 2026-12-31

Open Packs 0.8.1 fixes the `documentation` Mission Type, whose `generate` step could not complete. The packs still
align with Charter 0.3.0.

### 🔄 Changed

- **The docs site is easier to read on a phone and with a keyboard.** A wide table now scrolls in its own region, which a
  keyboard can focus and a screen reader announces; lines of prose are shorter; and the footer's links have headings.
  The site builds on `@open-kitty/doc-toolkit` 0.12.0 (was 0.10.0) with `@open-kitty/design` 0.2.0 (was 0.1.1). The packs
  are unchanged.

### 🐛 Fixed

- **A `documentation` Mission can complete `generate`** (#584). Since `0.4.0` the step declared its pages
  (`docs/**/*.md`) as a blocking output. Spec Kitty reads a declared output in the Mission directory, while the step
  writes the pages to the project's `docs/`, so `spec-kitty next` held at `generate` and `spec-kitty accept` refused.
  The output is still declared, but no longer blocks; no other check replaces it. The other blocking outputs of the
  type (`spec.md`, `gap-analysis.md`, `plan.md`, `audit-report.md`, `release.md`) are Mission-directory files and are
  unchanged. Whether a declared output may name a root outside the Mission directory is a contract question, tracked in
  open-kitty/spec-kitty#8817.
  **What to do:** take this release to create `documentation` Missions that complete. A Mission created earlier keeps
  the definition it recorded, so this release does not change it.
  **Versions:** one `blocking` flag removed, no id changed: `writing` and the other six members 5.2.1, `general-purpose`
  7.2.1 with exact pins.

## [0.8.0] - 2026-12-31

Open Packs 0.8.0 aligns with Charter 0.3.0, the version that Spec Kitty Core 4.0.0rc10 needs. It also adds a directive
that points Spec Kitty contributors to Wayfinder, and two Mission Types now state what an executor had to guess: what
`analyze` produces, and how a decided line of inquiry is incorporated.

The packs are proven against Charter `v0.3.0` (commit `583749b19814`) through its schema pass, pack-doctor and the
running service. No pack or artifact is removed or renamed.

**Before you upgrade, check:**

1. **Spec Kitty Core:** if you use Core with Charter, run Charter `v0.3.0` with Core `4.0.0rc10` or later. That Core reads
   only `0.3.x` services and refuses a `0.2` one.
2. **`research-inquiry`:** `accepted` and `rejected` are no longer terminal and no longer carry an outcome. If you read
   those outcomes, read the decision instead.
3. **`software-dev`:** the `analyze` step now declares `analysis-report.md` as a blocking output. Record the report before
   you complete the step.
4. **Versions and ranges:** `general-purpose` is 7.2.0. Its members (`foundation`, `writing`, `testing`, `refactoring`,
   `architecture`, `analysis-research` and `planning-analysis`) are 5.2.0, and `spec-kitty-internal` is 7.2.0. Every
   other pack is unchanged.

Each item has its details and "What to do" below. The entries cover everything since `0.7.0`.

### ✨ Added

- **`spec-kitty-internal` offers a directive, `ALIGN_WITH_WAYFINDER`.** Contributors could follow Charter's guidance
  without knowing that Wayfinder holds the ecosystem's intended architecture. The directive advises consulting it before
  a consequential architectural or cross-component decision, and says how to tell what is decided from what is proposed.
  It is advisory, does not concern routine work, and asks for no record or gate.
  **What to do:** select it in your activation to have every consultation list it; the pack does not require it.
  **Versions:** one directive added, no id changed, in `spec-kitty-internal` 7.2.0.
- **A `research-inquiry` Mission says how its work is incorporated.** Its lifecycle declared no landing, so an executor
  could not tell what to do with a decided line of inquiry. Now both decisions land: `accepted` and `rejected`
  lead to the new state `consolidated` by a transition with `executor_action: land`. A refuted line is a finding too, and
  the published findings cite its evidence, so no state is excluded from incorporation. `accepted` and `rejected` are no
  longer terminal, and their outcomes, `complete` and `complete-negative`, are gone.
  **What to do:** if you read whether a line's finding held, read the decision (`accepted` or `rejected`) in its recorded
  moves, not an outcome. No Spec Kitty Core release runs this Mission Type yet.
  **Versions:** one state and one transition added, none removed or renamed, in `analysis-research` 5.2.0; the other
  members of `general-purpose` move to 5.2.0 and `general-purpose` to 7.2.0 (lockstep).

### 🔄 Changed

- **The Charter pin moves to `v0.3.0`** (commit `583749b1`), so CI now checks every pack with the 0.3.0 pack-doctor and
  service. Every pack is accepted unchanged: Charter 0.3.0 changes no pack schema. The `charter-service` toolguide names
  its new MCP endpoint, through which an AI agent can ask a running service for guidance.
  **What to do:** nothing for your packs. If you run Charter with Spec Kitty Core, use Charter `v0.3.0` with Core
  `4.0.0rc10` or later: that Core reads only `0.3.x` services. **Versions:** wording only in `foundation` (5.2.0).
- **The `software-dev` Mission Type says that its `analyze` step produces `analysis-report.md`.** The step's prompt has
  always asked for that report, but the definition did not list it, so an executor could only require it by knowing the
  step's name. The step now declares it as a blocking output, like the other steps' files. Core `4.0.0rc10`
  no longer checks this step by its name, so it relies on this declaration to require the report.
  **What to do:** nothing if you follow the `analyze` prompt. Otherwise, record the report before you complete the
  step.
  **Versions:** one output id added in `foundation` 5.2.0; the other six member packs move with it, and
  `general-purpose` is 7.2.0.

## [0.7.0] - 2026-12-30

Open Packs 0.7.0 runs on Charter 0.2.0, and asks less of you by default. Profiles and packs used to require guidance
that a role or a repository may not need: test-first work in the language-specific implementer profiles, for example, or
the landing and debrief procedures in `spec-kitty-internal`. Most of that is now a suggestion with the situation it
suits, or a requirement that says when it applies. General guidance, such as "Purpose Before Proxy", is now listed for
all the work it applies to. The `work-package` lifecycle itself says that canceled work is not to be merged into the
target.

This is a **breaking release**: it needs a newer Charter. The packs are proven against Charter `v0.2.0` (commit
`7b5a61190d91`) through its schema pass, pack-doctor and the running service. Consumption through Spec Kitty Core is not
qualified.

**Before you upgrade, check:**

1. **Charter:** register on Charter `v0.2.0` or later. Older versions, up to `service-v0.1.0-rc.13`, refuse
   `foundation`, and with it every pack that depends on it. Upgrade Charter first, then the packs: Charter `v0.2.0` also
   accepts the 0.6.0 packs.
2. **Spec Kitty Core:** if you use Core, do not upgrade yet. When this release was cut, Core refused Charter `0.2.0` and
   could not read the new lifecycle field. Stay on the Open Packs version you run now, `0.6.0` or earlier, with
   Charter `service-v0.1.0-rc.13`, until a Core release says that it accepts Charter `0.2.0`.
3. **`spec-kitty-internal`:** the pack now requires 2 items instead of 18. Select the ones your repository needs
   **before** you register 7.1.0, or they stop being in force. If you use its landing, Mission wrap-up,
   issue, semi-auto or cloud-session guidance, also select the new procedure `pull-request-delivery` afterwards.
4. **Methods and targets that profiles brought in:** if you want `tdd-red-green-refactor`, `acceptance-test-first` or
   `bdd-scenario-formulation` to bind, select them; the implementer profiles now only suggest them. A selected method
   may no longer be listed just because you work as a profile. The same goes for `drill-down-documentation` and
   `reverse-speccing`: consult them by id. If you relied on the 80% coverage target, state it in your own repository.
5. **Versions and ranges:** `general-purpose` is 7.1.1. Its members (`foundation`, `writing`, `testing`, `refactoring`,
   `architecture`, `analysis-research` and `planning-analysis`) are 5.1.1. Ranges such as `>=5.0,<6` for the members, or
   `>=7.0,<8` for `spec-kitty-internal`, admit the new versions; check items 1 to 3 first. `spec-kitty-internal` is
   7.1.0, `drupal`, `java`, `javascript` and `python` are 3.2.1, `go` and `rust` are 2.2.2, `quality-assurance` is
   5.5.2, `event-driven` is 4.3.1 and `pack-authoring` is 1.7.1. Every other pack is unchanged.

Each item has its details and "What to do" below. The entries cover everything since `0.6.0`.

### 💥 Breaking

- **The Charter pin moves to `v0.2.0`** (commit `7b5a6119`), Charter's first release under one tag for every artefact.
  It replaces `service-v0.1.0-rc.13`, which 0.6.0 pinned. Every pack is accepted unchanged by its schema pass, its
  pack-doctor and its service. The `charter-service` toolguide names the new tag form and the container image. The pin
  tool put files of `drupal` and `spec-kitty-internal` in its standard order and quoting: their checksums change, their
  meaning does not.
  **What to do:** compose these packs on Charter `v0.2.0` or later. If you run Charter with Spec Kitty Core, stay on
  `service-v0.1.0-rc.13` and Open Packs `0.6.0` or earlier until a Core release accepts Charter
  `0.2.0`. **Versions:** wording only in `foundation` (5.1.1); order only in `drupal` (3.2.1) and `spec-kitty-internal`
  (7.1.0).
- **The `work-package` lifecycle says that canceled work is not to be incorporated.** Its `canceled` state declares
  `incorporation: excluded` (Charter ADR-0099), so an executor reads it from the lifecycle and no longer goes by the
  state's name.
  **What to do:** compose `foundation` with a Charter that holds ADR-0099 (`v0.2.0` or later); an older one, up to
  `service-v0.1.0-rc.13`, refuses the key.
  **Versions:** one key added to a state, no id changed, in `foundation` 5.1.1.
- **`spec-kitty-internal` requires 2 items instead of 18, and offers the rest by activity** (#551). Taking the pack used
  to put seven procedures, five skills, two toolguides, a glossary and a cloud directive in force, whether or not a
  repository does that work. Only `NO_FULL_HEAVY_SUITES_IN_MISSION` and `SPEC_KITTY_DOCS_CONVENTIONS` stay required. Six
  opt-in presets offer the others, with the six items they rely on: `spk-landing`, `spk-issues`, `spk-semi-auto`,
  `spk-reporting`, `spk-test-quality` and `spk-upkeep`.
  **What to do:** if your activation builds on this pack, select the items your repository needs before you register the
  new version; every offered item except `pull-request-delivery` is already in 7.0.0. Otherwise those you did not select
  stop being in force as soon as it is registered. The presets exist only from the new version on: applying one
  afterwards adds its items and keeps your selections. **Versions:** presets added, no id removed or renamed, in
  `spec-kitty-internal` 7.1.0.
- **Landing a pull request no longer brings in the Mission close-out** (#406). The delivery rules that every pull
  request shares now have their own procedure in `spec-kitty-internal`, `pull-request-delivery`: the tree check, the
  base ref, the changelog and docs rules, the deferral bar, the pull request text, the flip to ready for review and
  attribution. No rule changed. `mission-wrap-up-sequence` keeps its Mission steps and requires the new procedure;
  `landing-contributor-prs` requires only the new one. The wrap-up now suggests `mission-tracer-files` and
  `post-merge-arch-gate-adjudication` instead of requiring them.
  **What to do:** if you select `mission-wrap-up-sequence`, `landing-contributor-prs`, `issue-to-mission-delivery`,
  `semi-auto-delivery`, `cloud-session-dispatch`, or the skills `land-pr`, `semi-auto` or `mission-from-issue`, also
  select `pull-request-delivery`, or apply the preset for your activity again. If you had `mission-wrap-up-sequence` in
  force, the delivery rules are not in force until you do. **Versions:** one id added, none removed;
  `spec-kitty-internal` in 7.1.0.

### 🔄 Changed

- **The Charter pin and the daily release track read Charter's one-version tags.** From 0.2.0 on, Charter releases the
  service, pack-doctor and the packs contract under one `v<version>` tag. The tooling only knew the separate
  `service-v*` and `contract-packs-v*` tags, so it would have missed such a release. The older tags still work.
  **What to do:** nothing; no pack changes.
- **An empty `owned_files` declares that a work package owes no implementation.** `foundation`'s `implementation-ready`
  guard and `work-package` lifecycle now say that a work package whose task authors `owned_files: []` (a decision, a
  coordination or a verification work package) owes no implementation. The guard then needs no owned-file change, only
  complete subtasks, so it moves through review and approval to `done` without a force; an absent or unreadable list is
  not that declaration. The guard stays on every approving move, `approved → done` included. The `software-dev` task
  prompts and the work package template now say how to write it, and the review prompt asks the reviewer to confirm that
  it is true.
  **What to do:** on a work package that owes no implementation, author `owned_files: []` with `execution_mode:
  planning_artifact` and an empty `authoritative_surface`; Core refuses an empty list on a `code_change` one. This needs
  a Core whose `implementation-ready` passes it (open-kitty/spec-kitty#8630). **Versions:** wording, no id changed;
  `foundation` in 5.1.1.
- **Profiles suggest techniques that a role can do without** (#406). Twelve requirements in seven profiles become
  suggestions, each with the situation it is for: `test-scaffolding-as-design-smell` when a test needs heavy setup, for
  example. The profile texts that gave them as orders now say when they are useful.
  **What to do:** nothing, unless you selected `drill-down-documentation` or `reverse-speccing`. They stay in force, but
  are no longer listed just because you work as `architect-alphonso` or `reviewer-renata-software`; consult them by id.
  The profiles no longer report the twelve items as missing requirements. **Versions:** no id changed; the pack
  versions are listed above.
- **Profiles say when they need an item that they need only sometimes** (#406). 47 requirements of 20 agent profiles
  read as if they always applied. They now carry a condition: dependency safety, for example, when changing a
  dependency, a lockfile, or a registry or install-script setting. They stay requirements.
  **What to do:** nothing; what is in force and what is listed stays the same. **Versions:** no id changed; the versions
  of the 13 packs are listed above.
- **`publication-authority` no longer treats design pages as wrong documentation** (#567). "Code is the source of truth"
  now covers documentation of shipped behaviour only. A page about intended design, such as a decision record or a
  target architecture, says that it is one, and keeps what is intended apart from what is built. What any page says is
  built must still match the code, and a tutorial, how-to or reference page is never intended design.
  **What to do:** nothing. **Versions:** wording, no id changed; `writing` in 5.1.1.
- **Conditions on relationships no longer start with "when"** (#406). Charter now shows a relationship's `when` to
  readers, and a reader that adds its own "when" showed the word twice. 105 conditions in 17 packs lose the leading
  "when" or "Use when". Their meaning is unchanged, and the authoring guide now says how to write one.
  **What to do:** nothing. **Versions:** wording, no id changed: `event-driven` 4.3.1 and `pack-authoring` 1.7.1; the
  versions of the other packs are listed above.
- **Java work no longer assumes Maven, and black-box testing no longer requires test-first** (#406). `java-jenny` runs
  the checks the repository's own build defines, with Maven or Gradle, ends with its full check, and skips a style or
  static-analysis step the build does not have. `java-conventions` names both build tools, and suggests
  `maven-review-checks` only for Maven repositories. DIRECTIVE_036 now suggests DIRECTIVE_030 and DIRECTIVE_034 instead
  of requiring them: its rules hold whenever the test is written.
  **What to do:** nothing. The two directives are no longer reported as unmet requirements of DIRECTIVE_036.
  **Versions:** no id changed; `java` in 3.2.1, `foundation` in 5.1.1.
- **`opposed-review` now says how to review a change, not only a research finding** (#562). Each claim the change makes
  is a finding, taken one at a time. The sources are its code, tests and runs, and the standard is the need it serves
  and what the repository promises. The recorded format is needed only in the `research-inquiry` Mission, which works as
  before.
  **What to do:** nothing. **Versions:** wording, no id changed, `analysis-research` in 5.1.1.
- **Two needs from the first landing sessions are covered** (#556). `java-supply-chain` now says how to update Gradle's
  `verification-metadata.xml` safely: use the wrapper, write and build with an empty cache, and remove obsolete entries
  by hand. `delete-the-assertion-not-the-test` now also covers retiring a check or gate: confirm that nothing reads it,
  name what will no longer be detected, and leave a mandatory check to its owner.
  **What to do:** nothing. **Versions:** guidance and one `suggests` edge added, no id changed, `java` in 
  3.2.1, `foundation` in 5.1.1.
- **Implementer profiles no longer require one way of working** (#406, first slice). `python-pedro`, `java-jenny`,
  `go-gwen`, `rust-ruben`, `frontend-freddy`, `node-norris` and `drupal-dries` now suggest `tdd-red-green-refactor`, and
  where they had them `acceptance-test-first` and `bdd-scenario-formulation`, each with the situation it suits.
  `architect-alphonso` likewise suggests `development-bdd`. Three requirements stay but now state when they hold:
  `test-first-bug-fixing` when fixing a bug (also for `implementer-ivan`), DIRECTIVE_034 for `drupal-dries` when writing
  or reviewing tests, and DIRECTIVE_034 for DIRECTIVE_041 when retiring a change-detector test. The profile texts no
  longer call these methods the default, and `java-jenny`'s BDD check may be skipped where a repository has no BDD
  scenarios.
  **What to do:** nothing, unless your repository wants one of these methods to bind: then select it. A profile that
  suggests it no longer brings it into an ordinary consultation. `tdd-red-green-refactor` and `acceptance-test-first`
  are then listed in the implement step, or at `depth=1`. **Versions:** edges and wording, no id changed, and nothing
  that conformed stops conforming, so patch versions: `drupal` 3.2.1, `go` and `rust` 2.2.2, `java`, `javascript` and
  `python` 3.2.1, `foundation`, `testing` and `architecture` in 5.1.1.
- **Orienting checks the state it reads.** `orient-on-entering-work` now has a contributor note each checkout's
  revision and whether it is behind its remote, assess the revision it means rather than whatever a working tree
  shows, establish where contradicting code came from before explaining it, and read instructions loaded earlier in a
  session at the current revision.
  **What to do:** nothing. **Versions:** wording, no id changed; `foundation`, `writing`, `testing`, `refactoring`,
  `architecture`, `analysis-research` and `planning-analysis` 5.1.1, `general-purpose` 7.1.1 (lockstep).
- **Community routes follow the Open Kitty organisation's.** The outdated local Contributor Covenant is removed,
  so the adopted [Open Kitty Code of Conduct](https://github.com/open-kitty/.github/blob/main/CODE_OF_CONDUCT.md)
  and its private reporting routes apply here; the security position's Reporting section now points to the
  [organisation security policy](https://github.com/open-kitty/.github/blob/main/SECURITY.md) for the private route;
  and the issue chooser links to both. **What to do:** nothing. **Versions:** documentation only, no pack changed.
- **The branded PDF generator starts each part on a new page.** Every level-one heading after the first now opens
  a new page, so a debrief's parts no longer start mid-page; anything before the first part stays with it.
  **What to do:** nothing; the default layout changes, so pass `--no-part-breaks` to keep the old flowing one.
  **Versions:** a new option and a changed default layout, no id changed, `spec-kitty-internal` 7.1.0.

### 🐛 Fixed

- **Three more general items show up in ordinary work** (#554). `autonomous-operation-protocol`, DIRECTIVE_025 (Boy
  Scout Rule) and the paradigm `tests-as-scaffold-not-friction` were listed only for certain mission steps, although
  their texts apply more widely. If you have them in force, every consultation now lists them, as #550 did for five
  others. The authoring guide explains what a `scope` edge does.
  **What to do:** nothing; deselect an item if you do not want it listed. **Versions:** nine `scope` edges removed, no
  id changed, in `foundation`, `writing` and `planning-analysis` 5.1.1.
- **Testing guidance no longer reads as a call for more tests** (#406). `testing-principles` now asks for tests of edge
  cases, failure paths and boundary conditions whose failure would matter, not for coverage or test counts. Its general
  rules no longer name Python tools. The `python-pedro` and `node-norris` profiles no longer promise "comprehensive" or
  "full" coverage, and `python-pedro` works test-first where DIRECTIVE_034 does. `java-jenny` and `maven-review-checks`
  drop the "typically 80%" target, and `python-review-checks` no longer fails a change for a coverage drop: as in
  DIRECTIVE_030, a target counts only where your repository makes one mandatory. The Sonar and mutation-testing guidance
  asks for a test of the behavior, not of the uncovered line, and `premortem-risk-identification` has a different
  example.
  **What to do:** nothing; if you relied on 80%, state it in your own repository. **Versions:** wording, no id changed;
  three `suggests` edges added; `java`, `javascript` and `python` 3.2.1, `quality-assurance` 5.5.2, `foundation` and
  `testing` in 5.1.1.
- **General testing guidance and "Purpose Before Proxy" now show up in ordinary work** (#550). DIRECTIVE_056 applies to
  all engineering work, and DIRECTIVE_054 to automated tests at every level that use test doubles. `scope` edges
  nevertheless limited where Charter lists them: DIRECTIVE_056 to `research-inquiry`, and DIRECTIVE_054 with the tactics
  `test-boundaries-by-responsibility`, `testing-select-appropriate-level` and `function-over-form-testing` to
  `software-dev` implement or review. The six edges are gone. An activation that has these items in force now lists them
  for all work, documentation and planning steps included; nothing new comes into force. DIRECTIVE_054 and the three
  tactics now state that they apply to source code and machine output, so a consultation that states another medium
  marks them inapplicable. **What to do:** nothing; state the medium of the work to see which items apply to it. A
  consultation may also report requirements of these items that your activation has not adopted.
  **Versions:** no id changed, in `foundation` and `analysis-research` 5.1.1.

## [0.6.0] - 2026-12-28

Open Packs 0.6.0 makes a work package's approval mean something. Every approving move now requires the work
package's implementation and a review separated from it: the reviewer differs in role **and** in profile or tool, as
the executor records them. The built-in guards read their states from configuration instead of state names, and the
`work-package` lifecycle declares operator authority on every move that overrides the flow: cancel, every reset
(reopening an approved one included) and the new withdraw from review. The release also stops guidance from promising
checks no one runs.

This is a **breaking release**. The packs are proven against Charter service `0.1.0-rc.13` (commit `60e364e89074`,
packs contract `contract-packs-v0.1.0-rc.8`) through its schema pass, pack-doctor and the running service.
Consumption through Spec Kitty Core is not yet qualified.

**Before you upgrade, check:**

1. **Charter:** register on Charter service `0.1.0-rc.13` or later. It carries the built-in `review-independent`
   guard that `foundation`'s `work-package` lifecycle names (charter #897).
2. **Spec Kitty Core:** use a Core that runs the charter's built-in guards with their configuration
   (`review-independent`, `dependency-ready`'s `satisfied_by`, `review-approved`'s `review_states`), fires `unblock`
   out of `blocked`, and records the role and the profile or tool on the actor of every transition. When this
   release was cut, Core main (the `4.0.0rc10` line) did not yet; its integration is Core slice S1b-α. If your Core
   is not there yet, stay on 0.5.0.
3. **Work packages in flight:** one approved before you upgrade cannot complete; request changes and review it again,
   or reopen it. Where an activation names an `authoritySource`, grant `operator` to whoever cancels, resets or
   withdraws.
4. **Your own lifecycles:** give `foundation::guard:dependency-ready` a `satisfied_by` config, and
   `foundation::guard:review-approved` a `review_states` config on a move out of review.
5. **Debrief template:** `spec-kitty-internal` 7.0.0's one-pager takes the Open Kitty identity and drops its bundled
   Falling Sky font assets. Keep an `open-kitty-design` checkout beside this repository, or pass
   `render-debrief.py --design-repo <path>`.
6. **Versions and ranges:** the lockstep members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
   `analysis-research`, `planning-analysis`) are 5.1.0 and `general-purpose` is 7.1.0: breaking at a minor bump
   (Operator ruling, 26 Dec 2026), so ranges such as `>=5.0,<6` admit them; check items 1 to 4. `spec-kitty-internal`
   is 7.0.0, `go` and `rust` are 2.2.1 and `quality-assurance` is 5.5.1; every other pack is unchanged.

Each item has its details and "What to do" below. The entries cover everything since `0.5.0`.

### 💥 Breaking

- **`spec-kitty-internal` 7.0.0: the one-pager debrief template takes the Open Kitty identity.** The template and
  its renderer take their fonts (DINish, JetBrains Mono), the Open Kitty shield and the colour tokens from
  `open-kitty/open-kitty-design`, as the long-form generator already does (0.5.0). The bundled Falling Sky fonts
  are removed with their assets (`debrief-font-falling-sky-regular`, `-bold`, `-extrabold`): `spec-kitty-design` is
  not incorporated, pending rights clarification. The Spec Kitty logo asset (`debrief-logo`) stays in the pack, by
  the Operator's decision of 26 Dec 2026; the template now shows the Open Kitty shield. The default eyebrow is
  `OPEN KITTY · EXECUTIVE OVERVIEW`; the slot contract and the pill classes are unchanged.
  **What to do:** keep an `open-kitty-design` checkout beside this repository, or pass `render-debrief.py
  --design-repo <path>`; without one the renderer warns and the page uses fallback faces and shows no shield.

- **Every approving move of a work package requires its implementation, and the built-in guards read their states
  from config** (#531; packs contract `contract-packs-v0.1.0-rc.7`).
  - `foundation`'s `work-package` lifecycle guards every approving move (`in_review → approved`, the only approve
    edge since the next entry, and `approved → done`) with `implementation-ready` beside `review-approved`, so a work
    package that produced nothing cannot be approved.
  - `dependency-ready` and `review-approved` declare a `config_schema`, and the lifecycle's entries name the states:
    `satisfied_by: [approved, done]` and `satisfied_with_operator_reason: [canceled]` for `dependency-ready`, and
    `review_states: [in_review]` for `review-approved` on the approve edge. A `dependency-ready` config must name
    `satisfied_by`. The guards no longer depend on state names; Core's built-ins align on the charter service.
  - Reopening an approved work package (`approved → planned`, `reset`) now also requires `authority: operator`,
    beside its `review-ref`; `done` and `canceled` stay terminal, so no edge leaves them (Operator ruling of 26 Dec 2026).
  - Review independence is declared by the `review-independent` guard (the next entry).
  - **What to do:** a lifecycle in another pack that names `foundation::guard:dependency-ready` adds a `config` with
    `satisfied_by`, or executors refuse its claims; one that names `foundation::guard:review-approved` on a move out
    of review adds `review_states`, or the review result is not checked. Reopening an approved work package needs the
    operator authority where an activation names an `authoritySource`. Versions stay at 5.1.0: the Operator ruled
    no major bump while recording the change as breaking (26 Dec 2026).

- **Every approving move of a work package requires a review separated from its implementation** (#531; charter
  #897; packs contract `contract-packs-v0.1.0-rc.8`, pinned below).
  - `foundation`'s `work-package` lifecycle names the new guard `review-independent` (`builtin:review-independent`)
    on `in_review → approved` and `approved → done`. Its config states the Operator's rule: the roles differ **and**
    the profile or the tool differs, as the executor records them; a role difference alone never separates
    (`separation: [[role], [profile, tool]]`). Reviewers are the actors of `start_review` and `approve`, implementers
    those of `claim`, `start` and `next` (the event-less move to review), and `reset` restarts the history.
  - So the guard cannot be sidestepped, three edges change (Operator rulings of 27 Dec 2026):
    - a work package is approved only from `in_review`: the direct `in_progress → approved` edge is removed, so every
      approval follows a recorded move to review;
    - leaving `blocked` is taken on the new event `unblock`, not `start`, so a reviewer who unblocks is not recorded
      as an implementer;
    - every `reset` requires `authority: operator` (from `in_progress` and `in_review` too), because a reset
      restarts the history the guard reads.
  - The `reviewer-implementer-role-separation` tactic and the `software-dev` review prompt say so: the same agent
    continuing into the review loads a reviewer profile, never reviews under the implementer's, and discloses that
    the switch is a separation of record (DIRECTIVE_056).
  - **What to do:** an executor records the role and the profile or tool on the actor of every transition; a
    dimension it does not record never counts as differing, so the approval is refused. A work package approved
    before then cannot complete: request changes and review it again, or reopen it (operator). An executor fires
    `unblock` out of `blocked`, approves only from `in_review`, and needs the operator authority to reset where an
    activation names an `authoritySource`. Register on Charter `service-v0.1.0-rc.13` or later. Core's interim
    `REVIEW_NOT_INDEPENDENT` check can retire once it reads this guard. Versions stay at 5.1.0, recorded as breaking
    (the Operator's ruling of 26 Dec 2026 for this lifecycle's tightening).

### ✨ Added

- **An operator can withdraw a work package from review** (packs contract `contract-packs-v0.1.0-rc.7`).
  - `foundation`'s `work-package` lifecycle adds `for_review → in_progress` (`withdraw`), which declares
    `authority: operator` and cites the operator's reason (`review-ref`). It comes from S1b-α's request, as the
    Operator confirmed. The other overrides S1b-α asked for, reopening `done` and un-canceling, stay out: both
    states are terminal.
  - **What to do:** nothing; adding an edge leaves conforming lifecycles and moves conforming.

- **Canceling a work package declares the operator authority** (Charter ADR-0097 decision 6; packs contract
  `contract-packs-v0.1.0-rc.7`, pinned below).
  - `foundation`'s `work-package` lifecycle declares `authority: operator` on its `cancel` edge, from every
    non-terminal state to `canceled`; the only other edges that declare one are `withdraw` (above) and the reopen
    from `approved` (under 💥 Breaking). It names a kind, never a holder.
  - The `implement` and `review` guidelines cite it, and keep the instruction to cancel only on the Operator's word,
    recorded as the reason (Operator ruling of 26 Dec 2026).
  - **What to do:** packs need nothing. An activation that names an `authoritySource` must grant `operator` to
    whoever cancels, or cancels are refused; with none named, cancellation stays available and is recorded as
    asserted (charter ADR-0097 decision 5, Keystone D7).
- **Versions.** The declaration states what the guidance already required, so work that followed the guidance still
  conforms: a minor change (DIRECTIVE_018; Operator ruling of 26 Dec 2026). The lockstep members (`foundation`,
  `writing`, `testing`, `refactoring`, `architecture`, `analysis-research`, `planning-analysis`) are **5.1.0** and
  `general-purpose` is **7.1.0**. Other packs' ranges (`>=5.0,<6`, `>=7.0,<8`) already admit them.

### 🔄 Changed

- **Pack layout: subfolders for people, a warning light instead of a rule** (Operator guidance, 27 Dec 2026; squad
  audit Op 01MAV4HK). The audit found no contract violation, and every earlier layout remedy still holds; what diverged
  was never covered by one.
  - *Author a Charter Pack* now says what ships: a pack carries `drg/fragment.yaml`, or root `<kind>.graph.yaml`
    shards (`foundation`, `writing`; ADR 2026-11-11-1), or neither (presets only). Its tree lists `anti_patterns/`,
    `templates/`, `routing_catalogs/`, `facets.yaml` and `pack-manifest.yaml`. It states the subfolder guidance:
    group a busy kind directory into category subfolders, keep a small one flat, avoid a folder that repeats the
    pack's name, holds one file, or sits beside one or two stray flat files. A flat directory with more than 15 files
    is a warning light, not a rule.
  - The gate prints an advisory notice for such a directory (`scripts/ci/check_flat_dirs.py`), never a failure.
    Today it points at `foundation`'s directives, tactics and procedures, `refactoring/tactics/refactoring/` and
    `spec-kitty-internal`'s procedures.
  - One-off fixes, ids unchanged: `testing`'s ten tactics leave `tactics/testing/`; `analysis-research`'s
    `analysis-extract-before-interpret` leaves its one-file `tactics/analysis/` (a regression of 25 Dec);
    `writing`'s `kitty-glossary-writing` styleguide leaves `styleguides/writing/` with its stale README table;
    `foundation`'s `secure-design-checklist` and `secure-regex-catastrophic-backtracking` join
    `supply-chain-install-safety` in `tactics/security/`; a stale `.gitkeep` is removed.
  - Known exceptions the guidance advises against but this change leaves as they are: `architecture/tactics/architecture/`
    and `refactoring/tactics/refactoring/` (named after their pack), and the one-file `refactoring/tactics/code-patterns/`
    and `planning-analysis/tactics/analysis/`.
  - **What to do:** nothing; artifacts are found by id. A consumer that read one of these files by path updates it.
  - **Versions:** paths only, so `foundation`, `testing`, `writing` and `analysis-research` fold into the unreleased
    5.1.0 with no further bump.

- **The docs site moves to Doc Kitty 0.9.1 and the Open Kitty theme** (Operator instructions, 26 Dec 2026).
  `site/` pins `@open-kitty/doc-toolkit` 0.9.1 and adds `@open-kitty/design` 0.1.1; the site passes `openKittyTheme`
  in place of the toolkit's Spec Kitty theme. The Brain Kitty logo (`site/src/assets/brain-kitty.png`) is removed, as
  product-line logos are no longer used, and with it the olive colourway (`site/src/styles/brain-kitty.css`) that
  matched the logo's bow tie: the Open Kitty shield is the logo and favicon, and the pages use the Open Kitty colours
  and typefaces. The site takes no optional add-on: it sets no `openapi` and renders diagrams in the browser.
- **The docs site moves to Doc Kitty 0.10.0 and takes reader comments** (Operator commission, 27 Dec 2026). Each
  page that is not a draft ends in a comments block, loaded only when the reader asks, whose threads live in the
  org hub's Discussions; the frame fills the window. The toolkit's licence changes from MIT to EUPL-1.2+; it is a
  build tool, and its output exception covers the generated site.
- **Live references to the former `spec-kitty` GitHub organisation move to `open-kitty`** (Operator commission,
  26 Dec 2026). History is not rewritten: ADR bodies, earlier changelog entries, Mission and Op records and research
  keep what they said.
  - Commit-pinned provenance in twenty artifacts of `foundation`, `testing` and `architecture` now reads
    `open-kitty/spec-kitty@623057f97` (the same commit, in the transferred repository). `check_source_repo_citations.py`
    still accepts the former `spec-kitty/<repo>@<sha>` form. `general-purpose`'s `seeded_from.repository` names
    `github.com/open-kitty/spec-kitty`.
  - Issue references in the guides, `SECURITY.md`, the pack proposal template, CI comments, scripts and tests name
    `open-kitty/<repo>`; the charter release attestation command in *Validate a pack* names
    `open-kitty/spec-kitty-charter`, as `charter-track.yml` already did.
  - Skills no longer name the `@spec-kitty/core` GitHub team as maintainer (`administer-charter` in `foundation`, and
    five `spec-kitty-internal` skills); `maintainers` is optional and the field is dropped, not replaced.
  - `go` and `rust` keep their seed credit to Spec Kitty's `charter-cobol-migrations` repository, as plain text without
    the link. `quality-assurance` keeps its credit to MOES-Media and drops the links to the source and staging
    repositories, which are not public.
  - `spec-kitty-internal`: `SPEC_KITTY_BUILD_IDENTITY` takes DIRECTIVE_055's own build object as the reference shape
    instead of a product in a repository that is not public, and drops the rule and open question about the retired
    hosted service; the `team-kitty` glossary entry no longer points at a repository that is not public. The pack
    document and the `debrief-logo` asset's title and DRG node record that the Spec Kitty logo is used with
    permission of Spec Kitty, Inc.; the basis is held in restricted records.
  - `LICENSE` keeps `Copyright (c) 2026 Spec Kitty, Inc.` for historical attribution, with Open Kitty Community, the
    current holder, below it.
  - **Versions** (DIRECTIVE_018): the lockstep members' changes fold into the unreleased 5.1.0 (wording only).
    `go` and `rust` move to 2.2.1 and `quality-assurance` to 5.5.1 (patch: wording only). `spec-kitty-internal`'s
    changes (a directive rule is restated and one is dropped; work that followed it still conforms) fold into its
    unreleased 7.0.0.
  - **What to do:** nothing, unless you verify charter release attestations by hand: use the `open-kitty` command.
- **The pinned charter's pack contract is the versioned artifact Charter publishes** (#524, #523; Operator ruling of
  26 Dec 2026: "Consume the versioned contract artefact published by Charter and verify it against the corresponding
  published SHA256SUMS").
  - `scripts/ci/charter_contract.sh` downloads the `contract-packs-v*` release's `packs-contract.tar.gz` on a release
    pin. It is refused unless its SHA-256 is the lock's new `contract_sha256` and the release's published sums agree:
    - `packs-contract.tar.gz.sha256` must state the same digest;
    - every file must match `packs-contract.sha256`, with nothing missing or extra;
    - the archive may hold only files and directories under `packs-contract/`;
    - its `RELEASE.json` must name the pinned tag and commit.
  - The download is 72 KB and verified on every run, so nothing caches it.
  - `charter.lock.yaml` gains `contract_tag` and `contract_sha256`, set with `release_tag`: today
    `contract-packs-v0.1.0-rc.7` at the pinned commit. `charter_pin.py resolve-release` finds the contract release at
    the service release's commit, and the charter track carries both keys into the bump and its pull request body.
  - A main pin still fetches `contracts/packs` at `commit` by git. That fetch, and the jar scripts' main-pin fetch, go
    through one retried helper (`fetch_pinned_commit`), and `charter_pin.py`'s `git ls-remote` retries too (#523).
  - **What to do:** a hand-made pin sets the two new keys with `release_tag` (see *The charter pin* in
    [Validate a pack](../guides/validate-a-pack.md)).
  - No pack changes; no pack version moves.

- **The charter pin moves to `service-v0.1.0-rc.13`** (packs contract `contract-packs-v0.1.0-rc.8`, charter contract
  `contract-charter-v0.2.0-rc.13`, commit `60e364e8`; Operator ruling of 27 Dec 2026, #531).
  - The packs contract rc.8 adds the built-in guard `builtin:review-independent` (charter #897), with its config
    schema in the contract (`interfaces/builtin-review-independent.config.schema.json`); it refuses nothing an rc.7
    pack declared. A lifecycle transition that names no event is taken on `next`.
  - Every pack is accepted unchanged by rc.13's schema pass, its pack-doctor and its service.

- **The charter pin moves to `service-v0.1.0-rc.12`** (packs contract `contract-packs-v0.1.0-rc.7`, charter contract
  `contract-charter-v0.2.0-rc.12`, commit `96419b48`).
  - The packs contract rc.7 is additive: a lifecycle transition may declare the authority kind taking it requires
    (`authority`, a role token such as `operator`; charter ADR-0097, charter #893). The charter contract rc.12 is
    breaking for clients (`MissionLifecycleTransition.authority`, `ActivationConfig.authoritySource`), not for packs.
  - Every pack is accepted unchanged by rc.12's schema pass, its pack-doctor and its service; `foundation`'s
    `cancel` edge is the first to declare `authority` (above).

### 🐛 Fixed

- **software-dev's `analyze` step no longer presumes charter sections** (#164; related #469). Its remaining
  charter-shaped rules now take the governance obtained in step 2: the semantic model extracts the MUST/SHOULD
  statements of that governance, pass D (now "Governance Alignment") reports a section or quality gate only where that
  governance mandates it, never assuming a charter section exists, and the `K` category, its sort key and its report
  heading say "governance" (the `K` id stays).
  **What to do:** nothing. **Versions:** wording, in the unreleased `foundation` 5.1.0.

- **The `spec-kitty-gate-non-vacuity-exemplar` tactic maps the gate Core has now** (#486). It audits the rewritten
  protection-resolver gate at Core `c3d6e233` against foundation's current four elements and drops the retired
  `_baselines.yaml` companion, which `spec-kitty-ratchet-cost` no longer cites either.
  **What to do:** nothing. **Versions:** wording, in the unreleased `spec-kitty-internal` 7.0.0.

- **The research Mission Type no longer tells performers the runtime enforces a source minimum and publication
  approval** (#495; open-kitty/spec-kitty#8496). Core main has neither gate (spec-kitty #4221, #8454). The method keeps
  both as practice the performer checks and `accept` confirms; Spec Kitty 4.0.0rc9 and earlier still need the events
  (mission README). `scoping`, `methodology` and `synthesis` also drop the removed `artifact_exists(...)` guard.
  **What to do:** nothing. **Versions:** wording, no id changed, in the unreleased `planning-analysis` 5.1.0.

- **The `qa` plan step no longer relies on a file Charter does not serve** (#537). Its success criteria now state
  what a filled `plan.md` has, instead of citing `plan-field-declaration.yaml`, which Charter does not hold.
  **What to do:** nothing. **Versions:** wording, in the unreleased `quality-assurance` 5.5.1.

- **`software-dev` states one intent for `contracts/`** (#521; Operator ruling of 26 Dec 2026). `contracts/` is
  non-blocking `evidence.contracts`, produced only when a Mission defines interfaces; it is no longer also named as
  `path_conventions.deliverables`, which Core required to exist and so refused every Mission with no interfaces. The
  plan step no longer asks for a `meta.json` waiver: a Mission with no interfaces says so in `plan.md`.
  **What to do:** nothing; an existing `"contracts": "none"` still works. **Versions:** a loosened requirement, in the
  unreleased `foundation` 5.1.0.

- **The gate no longer fails when raw.githubusercontent.com does** (#519; the nightly symptom #497). Each check
  fetched the pinned Charter contract file by file from `raw.githubusercontent.com`, about 150 requests a run, with no
  retry, so a 503, a 429 or a dropped connection failed the gate on changes it had nothing to do with (9 runs from
  16 to 26 Dec 2026).
  - Every check reads the pinned contract through one resolver, `scripts/ci/charter_contract.sh`, once per job; later
    steps read it through `$CHARTER_CONTRACT_DIR`. How the resolver obtains and verifies it is the pinned-contract entry
    under 🔄 Changed. The directory carries a stamp naming the commit, and the schema pass refuses a directory stamped
    for another commit (exit 2).
  - The guard-1 interface test, which skipped in CI for want of the contract, now runs through
    `scripts/ci/run_unskipped_tests.py`, so a skip fails the gate. The classifier conformance cases come from the same
    directory instead of a fetch of their own.
  - The jar scripts' release-tag listing (`git ls-remote`) is retried the same way, and a listing that fails says so.
  - **What to do:** nothing in a pack. A local run without `--contract` resolves the contract itself and keeps it
    under `~/.cache/open-packs/charter-contract/`.
- **The required check lints the workflows** (#353). actionlint 1.7.12 with shellcheck 0.12.0, both pinned and
  digest-checked, runs over every file in `.github/workflows/`; any finding, at any severity, fails the check. The
  eight shellcheck findings in `release.yml` are fixed without changing what its steps do.
  - **What to do:** before pushing a workflow change, run actionlint 1.7.12 with shellcheck 0.12.0 on your `PATH`
    (another shellcheck may report other findings).
- **`actions/setup-python` runs on Node 24** (#501): every use is pinned to v6.3.0 (`ece7cb06`).

## [0.5.0] - 2026-12-25

Open Packs 0.5.0 makes research a first-class, general-purpose undertaking. The new `analysis-research` pack brings
the runnable `research-inquiry` Mission Type: you frame a question as lines of inquiry, investigate each one, put every
finding through an opposed review, and publish only what survives. Two deterministic guards enforce the method, the
first executable checks Open Packs ships. The software-specific reviewer and researcher become specializations that
apply when your project works on source code. Work packages now reach `done` only through `approved`, and taking that
move asks the executor to land the work.

This is a **breaking release**. The packs are proven against Charter service `0.1.0-rc.11` (commit `1f4775e9f60f`)
through its schema pass, pack-doctor and the running service. Consumption through Spec Kitty Core is not yet
qualified.

**Before you upgrade, check:**

1. **Charter:** register on Charter service `0.1.0-rc.11` or later. rc.10 refuses `foundation` 5.0.0, and with it
   every pack.
2. **Spec Kitty Core:** use a Core release that runs `software-dev`'s work-package lifecycle (slice S1) and implements
   the `land` action. Core up to `4.0.0rc10` refuses the definition. If your Core is not there yet, stay on 0.4.0.
3. **Software projects:** state `environment.facts` `medium: [source-code]` in your activation. Without it, the review
   step gets the generic reviewer, which carries no code-review content.
4. **New pack:** register `analysis-research` with the other `general-purpose` members, or after `foundation` and
   before `planning-analysis`.
5. **Versions and ranges:** the lockstep members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
   `analysis-research`, `planning-analysis`) are 5.0.0, `general-purpose` is 7.0.0, `spec-kitty-internal` is 6.0.0,
   and every other pack takes a minor bump. Widen your own packs' ranges to `>=5.0,<6` (or `>=7.0,<8` on
   `general-purpose`).
6. **Moved ids:** `reviewer-renata`, `researcher-robbie`, the `research` Mission Type and seven research-method
   artifacts changed packs. Their ids are kept, but qualified references must change.
7. **Work packages in flight:** move a work package in `in_review` to `approved` first. `in_review -> done` no longer
   exists.

Each item has its details and "What to do" below. The entries cover everything since `0.4.0`.

### 💥 Breaking

`analysis-research` is a new generic base under the software packs, and three things move into it or out of
foundation. The lockstep members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
`analysis-research`, `planning-analysis`) are **5.0.0**, and `general-purpose` is **7.0.0**, with `analysis-research`
as its seventh member. Every other pack takes a minor bump and widens its ranges to `>=5.0,<6`.

- **Required for software projects: `software-dev/review` now selects a reviewer with no code-review content.** The
  step selects role `reviewer`. Until Spec Kitty Core states `medium: source-code` on software-dev steps, that role
  answers the generic `reviewer-renata`, which carries no code-review content; role `researcher` likewise answers the
  generic `researcher-robbie`. The `USE_MUTATION_TESTING_TO_VALIDATE_TEST_QUALITY` edge moved to
  `reviewer-renata-software`. Core has been asked to state the medium.
  **What to do:** in a software project's activation, state `environment.facts` `medium: [source-code]`. The
  reviewer and researcher roles then answer `reviewer-renata-software` and `researcher-robbie-software`. Otherwise,
  state the medium in the step's context per request, or select those two profiles by id.
- **Spec Kitty Core up to `4.0.0rc10` refuses the `software-dev` definition** with
  `MISSION_DEFINITION_UNSUPPORTED_FIELD`, because it now names its `work_package_lifecycle` (#502).
  **What to do:** a Core that predates the Core release carrying slice S1 keeps an earlier Open Packs release; take
  this release together with that Core release.
- **`in_review -> done` is removed from `foundation`'s `work-package` lifecycle** (#510; Operator ruling of 25 Dec),
  and `software-dev`'s `review` step no longer declares it. A work package reaches `done` only from `approved`, so
  landing always follows the approved stop.
  - Spec Kitty Core's current status model still accepts an unforced `in_review -> done` and reads it as an
    approval.
  - **What to do:** projects, and Core's rebuild of work-package execution, route a reviewed work package through
    `approved` (`in_review -> approved`, then `approved -> done`). A work package already in `in_review` in a running
    Mission moves to `approved` first; one already `done` is unaffected. A definition of your own that declares
    `in_review -> done` on this lifecycle is refused: the lifecycle no longer has that edge.
- **`foundation` needs Charter `service-v0.1.0-rc.11` or later,** because its `work-package` lifecycle declares
  `on_transition` on `approved -> done` (#510). Charter `service-v0.1.0-rc.10` refuses the field, and every pack depends
  on `foundation`. A client that does not implement the executor action `land` refuses the definition too (charter
  ADR-0096 decision 4).
  **What to do:** register these packs on Charter `service-v0.1.0-rc.11` or later, with a Core release that implements
  `land`; otherwise keep an earlier Open Packs release.
- **A new pack, `analysis-research`, depends on `foundation`, and `planning-analysis` depends on it.**
  **What to do:** if you take `general-purpose`, register `analysis-research` with the other members. Otherwise,
  register it after `foundation` and before `planning-analysis`.
- **`reviewer-renata` moves from `foundation`, and `researcher-robbie` from `planning-analysis`, to
  `analysis-research`, in generic form with their ids kept.**
  - Their code-review and technology-evaluation content is now in `planning-analysis`'s specializations
    `reviewer-renata-software` and `researcher-robbie-software`, which apply only where the environment states
    `foundation::medium` `source-code`.
  - Until `medium: source-code` is stated, software work gets the generic profiles: see the first item.
  - **What to do:**
    - replace `foundation::agent_profile:reviewer-renata` and `planning-analysis::agent_profile:researcher-robbie` with
      `analysis-research::...` for the generic profile, or with the `-software` id in `planning-analysis` for the
      code one;
    - an activation or preset that lists `reviewer-renata` or `researcher-robbie` in its activated agent profiles
      keeps the id and now gets the generic profile: add `reviewer-renata-software` and
      `researcher-robbie-software` beside them wherever the code reviewer and researcher are wanted;
    - foundation alone no longer ships a reviewer.
- **Foundation's `research` Mission Type moves to `planning-analysis`,** with its id kept.
  - `general-purpose`'s `default` preset still activates it, now from `planning-analysis`.
  - A research Mission already in flight keeps its type id, `research`. Its steps, prompts and templates are
    unchanged, apart from re-qualified references, so it continues once `planning-analysis` 5.0.0 is in its
    closure. Inference: Core resolves the type by id, not by pack. No Core run has checked this.
  - **What to do:** re-qualify `foundation::mission_type:research`, `foundation::action:research/<step>` and
    `foundation::template:research/<file>` (the two research templates the graph names,
    `research-plan-template.md` and `research-spec-template.md`) as `planning-analysis::...`. A closure that took
    `research` from `foundation` alone must now include `planning-analysis`.
- **These ids move from `planning-analysis` to `analysis-research`,** with their ids kept:
  - procedures: `spike-timebox-policy` and `domain-aware-decision-interview`;
  - tactic: `analysis-extract-before-interpret`;
  - anti-patterns: `budgetless-spike`, `rationalised-outcome`, `unwritten-finding`, `batch-questioning`,
    `over-interviewing`, `terminology-policing` and `premature-decision-records`.

  The two template nodes `lightweight-prestudy-template` and `risk-identification-assessment-template`, which had no
  files, are now `lightweight-prestudy-template.md` and `risk-identification-assessment-template.md` in
  `analysis-research`.
  **What to do:** replace `planning-analysis::<kind>:<id>` with `analysis-research::<kind>:<id>` for these ids, and
  for the two templates also add the `.md` suffix to the id (`analysis-research::template:lightweight-prestudy-template.md`).
- **Ranges:** every pack depending on a `general-purpose` member moves to `>=5.0,<6`, and a pack depending on
  `general-purpose` itself to `>=7.0,<8`. **What to do:** widen your own packs' ranges the same way.
- **`quality-assurance` gains a direct `analysis-research` dependency** (`>=5.0,<6`). **What to do:** register
  `analysis-research` before `quality-assurance`.
- **`spec-kitty-internal` 6.0.0: the branded-PDF generator takes the Open Kitty identity.** The
  `spec-kitty-branded-pdf` asset is replaced by `open-kitty-branded-pdf`, which takes its fonts (DINish, JetBrains
  Mono, loaded locally), shield and colour tokens from `open-kitty/open-kitty-design` instead of `spec-kitty-design`.
  That repository is not incorporated, pending rights clarification (Wayfinder #155). The generator keeps the
  executive-debrief layout and adds a `wtf` cover (`--cover wtf`, `--stamp`, `--note`). The styleguide, procedure,
  skill, tactic, toolguide and anti-pattern that named the old asset now name the new one. The one-pager debrief
  template still carries the Spec Kitty logo and Falling Sky fonts; moving it is a follow-up.
  **What to do:** look the generator up as `open-kitty-branded-pdf` (`spec-kitty charter pack asset path
  open-kitty-branded-pdf`), and point `--design-repo` at an `open-kitty-design` checkout.
  Raw HTML in the Markdown source is no longer passed through: it renders as literal text, and the render reads
  only local files under the design repo and the output directory (no network, no file attachments).
  **What to do:** if a source relied on raw HTML, rewrite it in Markdown; put any figure beside the output PDF.

### ✨ Added

- **A new pack, `analysis-research`: research and analysis for any undertaking** (Mission
  `analysis-research-generic-base-01MAP5BT`; Operator rulings of 25 Dec). It depends on `foundation`, is the seventh
  member of `general-purpose`, and assumes nothing about software development.
  - **The runnable `research-inquiry` Mission Type.** It has four steps: frame the question, investigate, challenge
    the findings (role `reviewer`, with a back-edge to investigate) and publish them.
    - Each line of inquiry is a Work Package on the `research-inquiry` lifecycle: `proposed`, `investigating`,
      `challenged`, then `accepted` (outcome `complete`) or `rejected` (outcome `complete-negative`).
    - Every Mission frames at least one line of inquiry, as the specimen requires (Operator ruling of 25 Dec): the
      per-line inquiry files are a blocking output, and a question with no sub-questions is framed as a single line.
    - The steps declare their `work_package_moves` and `completes_when` (Charter ADR-0089). The source is Operation
      Crossroads' research-inquiry specimen (Wayfinder `3e3f779`).
  - **Two asset-backed `guard/1` guards,** the first executable assets Open Packs ships:
    - `evidence-cited` checks that a citation is present, not that the evidence is adequate;
    - `opposed-review-recorded` guards every move out of `challenged`: it checks that at least `min_opposed` opposed
      reviews of the line's current evidence (by its SHA-256) record the verdict the move needs, and conflicting
      verdicts on the current evidence block the move until resolved. This is stricter than the specimen, by
      Operator confirmation;
    - both read the published `guard/1` input (spec-kitty-charter #886, ADR-0054 decision 4 as amended on 25 Dec):
      `interface` and the three keys of `parameters` that the pack's guidance names, `parameters.repository_root`,
      `parameters.work_package_id` and `parameters.mission_directory`; `opposed-review-recorded` also reads
      `config`. Both refuse input that is not a `guard/1` input as could-not-evaluate (exit 2). Until the executor
      supplies the three keys, every guarded move is blocked: the guards fail closed.
  - **Authored and validated, not yet executed:** pack-doctor and the running service of Charter
    `service-v0.1.0-rc.10` and `service-v0.1.0-rc.11` accept it, and no Core release runs it yet. It is opt-in: `general-purpose`'s `default`
    preset does not activate it. The executor must pass the three `parameters` keys to its guards, or every guarded
    move is blocked. What the contract could not express when it was written is left out (#880, #882 and transition actions) or approximated:
    #881 by a `reinvestigate` edge from publish to investigate, and #883's work-unit completion clause by
    `publish-findings`' `completes_when`.
  - **Generic profiles:**
    - `researcher-robbie` investigates against sources and synthesises with cited evidence.
    - `reviewer-renata` reviews any work product. In an opposed review she takes the stance against one finding and
      records a verdict. She never reviews work she produced.
  - **The research method,** with software examples replaced:
    - `spike-timebox-policy`, `domain-aware-decision-interview`, `analysis-extract-before-interpret` and seven
      anti-patterns, moved from `planning-analysis`;
    - a new `opposed-review` tactic;
    - the `lightweight-prestudy-template.md` and `risk-identification-assessment-template.md` templates, now real
      files.
- **Code specializations of the researcher and reviewer** in `planning-analysis`:
  - `reviewer-renata-software` and `researcher-robbie-software` specialize the generic profiles (`specializes_from`).
  - They carry today's code-review and technology-evaluation content verbatim.
  - They apply only where the environment states `foundation::medium` `source-code`. Elsewhere the generic profiles
    answer.
- **`software-dev` names its work-package lifecycle** (#502; Core Mission `definition-driven-work-package-execution-01MAMCBB`,
  slice S0; Charter ADR-0089 decisions 1, 4 and 5). The mission type references the foundation `work-package` lifecycle
  with `work_package_lifecycle`, and declares what its steps do to Work Packages:
  - `implement` declares the moves into and through implementation: `planned -> claimed -> in_progress -> for_review`,
    and `blocked -> in_progress`, and completes once every Work Package has left implementation (`for_review`,
    `in_review`, `approved`, `done` or `canceled`);
  - `review` declares the review moves (`for_review -> in_review`, then `approved`, back to `in_progress`, or reset
    to `planned`), and completes when every Work Package is `approved`, `done` or `canceled`;
  - `accept` completes under the same condition.

  The Operator confirmed both conditions as intended (#505). Who may cancel is guidance, not lifecycle: the `implement`
  and `review` guidelines say to cancel a Work Package only on the Operator's instruction, recorded as the reason.

  A consumer that obtains the definition through Charter now receives the lifecycle with it; before this change,
  software-dev declared none, which under Charter's rule means it had no work-package lifecycle at all. The declaration
  is partial by design (charter ADR-0089, open question 2): it names the moves each step performs, and `tests/ci` checks
  that each is a lifecycle edge and that each step's command moves only to a lane it declares.
- **The work-package lifecycle invokes the executor's landing on `approved -> done`** (#502, #503, #510; Operator
  ruling E-1 of 24 December 2026, "a land step, calling an action in core", and the rulings of 25 Dec; charter
  ADR-0096, charter #885, in `service-v0.1.0-rc.11`).
  - `foundation`'s `work-package` lifecycle declares `on_transition: [{executor_action: land}]` on `approved -> done`.
    Taking that move invokes the executor's landing of the work package's changes.
  - It is an authored invocation of a capability the executor provides. It attaches no meaning to the states:
    `approved` and `done` mean what they meant before. Landing does not itself imply a lifecycle transition, a
    terminal state, approval or fulfilment. Charter validates and serves the action; it performs nothing. The
    executor remains responsible for safe incorporation and truthful recording of the operation's outcome: a failed
    operation must not falsely record successful completion (charter ADR-0096 decision 3, as clarified).
  - The `landed` event that #502 first put on `approved -> done` is withdrawn; the move's event stays `complete`.
- **Guidance for administering a Charter, findable before one is configured** (#498; Front Door III; disposition Q7:
  Charter owns its documentation, Open Packs points to it). `foundation` gains a `charter-service` toolguide, which maps
  each administration topic to Charter's own pages, and an `administer-charter` skill with the order of work and its
  stop rules (stop on `scope_missing`, never look for another token). A copy of the skill that an agent can place by
  hand lives in `skills/administer-charter/`, generated from the pack skill by `scripts/docs/render_native_skills.py`
  and checked for staleness by `tests/docs`. The site's `llms.txt`, the README, the foundation README and the new guide
  [Administer a Charter service](../guides/administer-a-charter-service.md) point to it. The Charter specifics it
  states are those of Charter `service-v0.1.0-rc.10`.
  **Versions:** two ids added to the released `foundation` 4.0.0, so the lockstep minor: `foundation`, `writing`,
  `testing`, `refactoring`, `architecture` and `planning-analysis` 4.1.0, `general-purpose` 6.1.0 with its exact pins.

### 🔄 Changed

- **The charter pin moves to `service-v0.1.0-rc.11`** (packs contract `contract-packs-v0.1.0-rc.6`, charter contract
  `contract-charter-v0.2.0-rc.11`, commit `1f4775e9`).
  - rc.11 carries lifecycle transition actions (charter #885, ADR-0096) and the published `guard/1` input
    (charter #886, ADR-0054 as amended on 2026-12-25).
  - Every pack is accepted unchanged by rc.11's schema pass, its pack-doctor and its service.
- **`review-intent-and-risk-first` (foundation) is generalised** to any work product. Its risk category
  Maintainability is renamed Durability; the categories are Correctness, Durability, Impact and Misuse.

## [0.4.0] - 2026-12-24

The release that adopts Charter S2. The packs are proven against charter service `0.1.0-rc.10` and packs contract
`0.1.0-rc.5` (commit `03579a6e8169`), through its schema pass, pack-doctor and the service itself. Packs compose only
by dependency, `pack_level` decides nothing, and three packs take new names (`general-purpose`, `quality-assurance`,
`spec-kitty-internal`). Consumption through Spec Kitty Core is not yet qualified. The entries below cover everything
since `0.3.0`.

### 💥 Breaking

The packs adopt Charter S2 (#459; charter ADR-0095, charter #858): packs compose only by dependency, and a pack's
`pack_level` is a display label that decides nothing. No Open Packs pack changes what it puts in force: every pack
composes, registers and passes pack-doctor at charter `service-v0.1.0-rc.10` with no `overrides` entry. The break falls on
**consumers' own packs** and on **the names of three packs**.
The charter service accepts these packs; consumption through Spec Kitty Core is not yet qualified (the journey is
pending).

- **Every pack descriptor is `schema_version: "2.0"`, and the charter pin is charter `service-v0.1.0-rc.10`** (#459). All 19
  packs and every fixture declare it; the charter refuses an older or unversioned descriptor `pack_unreadable`, naming
  the remedy. `charter.lock.yaml` moves from `service-v0.1.0-rc.7` to `service-v0.1.0-rc.10` (packs contract
  `contract-packs-v0.1.0-rc.5`), the first release that carries S2. No
  pack declared the retired `org-fragment` kind, which S2 renames `drg-fragment`.
  **What to do:** move your own packs to `schema_version: "2.0"` (charter's `scripts/migrate/s2_descriptor_2_0.py`
  does it mechanically) and register them again at a newer `pack_version`, dependencies first. Take these packs from a
  charter service that carries S2; an earlier service cannot read them.
- **A bare same-id redefinition needs an explicit override** (#459; ADR-0095 decisions 2, 3 and 5). A pack that builds
  on another and holds its own copy of one of that pack's ids, or of one of its presets, is refused
  `pack_sibling_conflict` at composition, at registration and by pack-doctor, unless its `pack.yaml` declares it:
  `{artifact, replaces, version}` for an artefact, `{preset, replaces, version}` for a preset, naming the replaced pack's
  `pack_id` and the version written against. Holders that do not build on one another are a contest, settled only by
  `{artifact, member, version}` from a pack that builds on every contestant and holds no copy. An artefact replacement
  needs the replaced copy to be `open`, the default (in these packs only `foundation`'s `agent_profile:generic-agent`
  is locked); presets have no mutability level. Before S2, a pack at a "later level" won such an id silently.
  **What to do:**
  - for each id or preset your pack shares with a pack it builds on (the `default` and `minimal` presets of
    `general-purpose` included), add the matching `overrides` entry, or rename your copy. The refusal's detail names
    the entry to write;
  - for an id your pack shares with a pack it does **not** build on (the common case of an "org" pack that redefined a
    "built-in" id without depending on it), the two are now a refused contest. Either make your pack depend on that
    pack and add a `{artifact, replaces, version}` entry, or let a pack that builds on both settle it with
    `{artifact, member, version}`;
  - two packs that do not build on one another and hold the same preset id cannot be settled (ADR-0095 decision 5):
    rename one of the presets.
- **`built-in` is renamed `general-purpose`** (#459). `packs/built-in/` becomes `packs/general-purpose/`, its `pack.yaml`
  `name` is `general-purpose`, and its archive, `.source.yaml` and ghcr.io package follow: `general-purpose-vX.Y.Z.tar.gz`,
  `ghcr.io/open-kitty/open-packs/general-purpose`. It keeps its `pack_id`, `01ARWG13C000000000000000FG`. It is an
  ordinary pack that gathers the general-purpose packs and holds the default presets; the `pack_level: built-in`
  labels of it and its six members stay, as display text. **What to do:** register or place it under
  `general-purpose`, and replace `built-in::` qualifiers with `general-purpose::`. A `depends_on` or `replaces` that
  names its `pack_id` is unchanged. The old `ghcr.io/…/built-in` package keeps its published versions. Where a charter service already
  holds a pack registered as `built-in`, registering `general-purpose` as a new pack beside it is refused
  `409 registration_conflict`, because its `pack_id` is taken (composition rules G4). Replace the existing registration
  in place (same `pack_id`), or remove `built-in` (and anything that depends on it, if the service blocks the removal)
  and then register `general-purpose`.
- **`qa` and `internal` take their declared names as directories** (#492). `packs/qa/` becomes
  `packs/quality-assurance/` and `packs/internal/` becomes `packs/spec-kitty-internal/`, with their sidecars. Their
  `pack.yaml` names are unchanged, so a registration was already under `quality-assurance` and `spec-kitty-internal`;
  now the archive (`quality-assurance-vX.Y.Z.tar.gz`, `spec-kitty-internal-vX.Y.Z.tar.gz`), the directory it unpacks
  to and the ghcr.io package carry the same name. Before, a placed archive served the pack under `qa` or `internal`.
  **What to do:** take the new archive and package names; a project that placed `qa/` or `internal/` places
  `quality-assurance/` or `spec-kitty-internal/` instead, and a `subdir: packs/qa` or `packs/internal` becomes the new
  path.
- **The pack reference pages move** (#459, #492). The generated pages follow the directories:
  `/packs/built-in/` is now `/packs/general-purpose/`, `/packs/qa/` is `/packs/quality-assurance/` and
  `/packs/internal/` is `/packs/spec-kitty-internal/`. **What to do:** update links and bookmarks to them.
- **Pack versions** (DIRECTIVE_018; [Pack versions](../guides/contributing.md#pack-versions)):
  - `general-purpose` `6.0.0` and its six members `foundation`, `writing`, `testing`, `refactoring`, `architecture` and
    `planning-analysis` `4.0.0`, in lockstep, with the aggregator's exact pins moved to `==4.0.0`. The major is the
    aggregator's rename: a `built-in::` reference and a registration under `built-in` stop resolving.
  - Every other pack, a minor: `cave-kitty` `2.6.0`, `drupal` `3.1.0`, `event-driven` `4.2.0`, `go` `2.1.0`, `java`
    `3.1.0`, `javascript` `3.1.0`, `pack-authoring` `1.6.0`, `python` `3.1.0`, `quality-assurance` `5.4.0`, `rust`
    `2.1.0`, `spdd` `3.3.0`, `spec-kitty-internal` `5.1.0`. Their artefacts are unchanged, except that `pack-authoring` rewords one profile and one procedure for S2;
    their descriptors declare
    `schema_version: "2.0"` and depend on the members at `>=4.0,<5`. That is more than a wording change and removes
    or renames nothing, so a minor. The archive, ghcr.io package and directory names of `quality-assurance` and
    `spec-kitty-internal` change while their declared names do not, so under the policy that is not a contract break.
  **What to do:** a pack of yours that depends on a member with an upper bound of `<4` widens it to `<5`.

### ✨ Added

- **Two invalid fixtures witness S2's refusals** (#459). `bare-redefinition` depends on `foundation` and holds
  `DIRECTIVE_001` with no replacement entry; `preset-redefinition` depends on `general-purpose` and holds a `default`
  preset with no preset replacement entry. Each must be refused `pack_sibling_conflict` at composition, at
  registration and by pack-doctor, judged beside the packs it depends on. **What to do:** nothing.

- **`llms.txt` opens with a short version stance** (#457; doc-kitty 0.9.0's `preamble`, open-kitty/doc-kitty#265). After the summary it says the
  site documents `main`, where releases and their ghcr.io artifacts are, that the packs follow the charter contracts
  in `charter.lock.yaml`, and links the changelog. The ghcr.io artifacts are dated from v0.3.0. The text is `site/src/llms-preamble.md`.

- **Releases also publish every pack to GitHub Packages, as OCI artifacts on ghcr.io** (#455). After a release is
  published, `release.yml`'s new `packages` job pushes each pack archive and its `.source.yaml` to
  `ghcr.io/open-kitty/open-packs/<pack>:X.Y.Z`, and the registration index to `…/registration-index:X.Y.Z`, with
  [oras](https://oras.land) pinned by version and SHA-256. It pushes the same bytes as the release: the archive
  layer's digest is the sha256 in the release's `.sha256`. The job holds only `contents: read` and `packages: write`,
  so a failed push cannot change the release. It is idempotent and never overwrites a version. A
  `workflow_dispatch` with a `tag` input pushes an already-published release without re-tagging, for backfilling
  `v0.3.0`. `scripts/release/publish_packages.py` does the push; the README shows the pull command.

- **The docs site advertises the doc-kitty MCP server** (#457; doc-kitty 0.9.0 publishes
  `@open-kitty/doc-kitty-mcp`, open-kitty/doc-kitty#408). `api/index.json` carries `_links.mcp` and `llms.txt` a line with the launch command for this site, and
  [Contributing](../guides/contributing.md#reading-the-docs-from-an-assistant) says how to point an MCP client at it.
  The server is not a dependency of this repository.

### 🔄 Changed

- **The tooling reads no `pack_level`** (#459; ADR-0095 decision 7).
  - The schema pass's house rule that refused an id re-declared by a pack of another level (ADR-0053 decision 6) is
    retired: the charter refuses a bare redefinition itself. Four house rules remain in the schema pass (two manifest
    rules, the bare edge end and the undeclared prompt slot), and six in all with the two pack-content scripts. Its
    pack-doctor tripwire is inverted and now asserts the refusal.
  - The charter service check places every pack for composition and registers every pack, dependencies first, onto
    an empty root, instead of choosing by label which packs to place; it judges each invalid fixture, and pack-doctor
    each invalid fixture, beside the dependency closure the fixture names. It checks the offering's `level` only as an
    echo of the label: equal to it, or absent when the pack declares none.
  - The registration index no longer requires `pack_level`: an entry's `level` echoes the label when the pack declares
    one and is omitted otherwise. Every pack here still declares one, so this release's index has the same shape.
  - `scripts/ci/built_in_digest.py` keeps its name, for kitty-stack's `open-packs digest`, and now digests
    `packs/general-purpose/`.
  **What to do:** a reader of the registration index treats `level` as optional display text.
- **The docs describe composition by dependency** (#459). The architecture overview, contracts, glossary,
  organisations, Compose packs, Author a Charter Pack, the packs hub and Validate a pack drop the tiers, the layer order,
  field-merge and `replaceable-builtins.yaml`, and show the three `overrides` forms with the refusal a consumer sees
  without one. **What to do:** nothing.
- **Decisions are put to a human problem-first** (#490; the Operator's guidance of 22 Dec). The escalation step of
  the foundation `autonomous-operation-protocol` tactic now asks the agent to explain the problem, its significance,
  the evidence and the consequences of each option before any implementation detail, to name the judgement or
  authority it needs, and to match the depth to the decision. It is guidance, not a template: no gate, workflow or
  artefact kind is added. The decision-boundary step adds that, outside the listed escalation classes, a choice the
  agent's scope gives it the information and authority to make is made and reported, not escalated. Open Packs' AGENTS.md points to it.
- **The research Mission no longer says the run engine records the `publication_approved` gate event** (Operation
  Ancestral Debt; open-kitty/spec-kitty#4221, #8454). The runtime guard checks for the event but never creates it:
  no Core revision did. The `output` step and the `gate-publication-approved` substep now say that the performer, or
  its harness, records it once the operator has approved publication.

- **A gate names the guarantee it protects; foundation no longer asks for count floors** (Operator ruling of 22 Dec;
  Operation Ancestral Debt). These now follow DIRECTIVE_056 (purpose before proxy): a gate names its guarantee and who
  relies on it, it is shown red-first to fail on a violation, and a stale allowlist entry never fails a gate.
  - DIRECTIVE_043 drops "the gate must have a concrete floor".
  - The `architectural-gate-non-vacuity` tactic drops its concrete-floor and routed-count-floor steps; the only
    instance of the latter was a Core gate deleted in September. Their failure modes go with them.
  - The `defect-class-construction-gate` procedure follows the same rule.
- **Step guidance no longer reads the inert `.kittify/charter/` tree or fixes charter severity, and the docs stop
  naming Core's `charter pack validate` as the validity check** (#164, #426 in part, #282 item 2, #236).
  - software-dev's `analyze` step takes governance from the sources available to it (guidance rendered into the step,
    direct consultation of the Charter, native guidance) instead of loading `.kittify/charter/charter.md`. How severe a
    governance conflict is now belongs to that governance; where it assigns none, the step's own severity heuristic
    rates it. The ratchet in `tests/ci/test_step_prompt_content.py` no longer exempts `analyze.prompt.md`.
  - The internal `issue-to-mission-delivery` procedure obtains governance the same way, naming `charter context` as an
    example only, and foundation's `doctrine-version-change` procedure states the outcome (validate against the
    governing Charter, refresh, activate, check) without naming retired `spec-kitty charter` subcommands.
  - The pack-authoring guides, the artefacts index and the architecture pages point at
    [Validate a pack](../guides/validate-a-pack.md): validity is Charter's (its pack schemas, pack-doctor and the
    Charter service; ADR 2026-11-19-3). The sweep of the remaining retired-command text waits for the Core release that
    removes those commands (#426, B2).
  - The software-dev and research tasks templates name the work package in the mark-status example, as an example.
- **The release versioning and cadence policy is written down** (#458; Operator, 2026-12-22). [Contributing:
  Releases](../guides/contributing.md#releases) now says what bumps a release's major, minor and patch: in `0.x`, a
  breaking change or an addition bumps the minor and a fix alone the patch, so the release adopting Charter S2 (#459)
  is `0.4.0`. It also says how each pack's `pack_version` relates (versioned on its own under DIRECTIVE_018,
  `built-in` and its members in lockstep), that a release candidate is published only as a GitHub pre-release when a
  consumer needs one to qualify (`release.yml` is unchanged and still ignores such tags), and that a release is cut on
  each new Charter release the packs pin, and otherwise as needed. ADR 2026-10-20-1 carries the decision as an
  amendment.
  **What to do:** nothing.
- **software-dev's tasks, tasks-finalize and analyze steps describe requirement coverage by the kinds the Mission Type
  declares** (#473, outcome wording). A gated kind must be mapped to a work package, a reported kind is counted but
  never fails, and an untracked kind is citable only; for software-dev that is FR gated, SC reported, NFR and C
  untracked (`requirement_kinds`, since v0.3.0). `parsed_spec_ids` is no longer described as a fixed
  `functional`/`non_functional`/`constraint`/`success_criteria` grouping. Naming Core's new key layout waits for the
  Core release that carries open-kitty/spec-kitty#8446.
- **Mission Type definitions declare two treatments Core used to infer from type names** (#467, #468).
  - The documentation type's `generate` step marks its generated pages (`docs/**/*.md`) as a blocking output, so the
    definition, not the type's name, says that the step is not done without them.
  - `cave-dev` and `qa` declare `requires_substantive_spec`, as software-dev and research do: each declares a gated
    requirement kind (FR), so its spec needs a populated requirement of that kind. `plan` and `documentation` declare
    no gated kind and do not set it.

- **The docs site builds on doc-kitty 0.9.0** (#457; `@open-kitty/doc-toolkit`, from 0.8.2). 0.9.0 raises its `astro` peer
  floor to 7.4.13 (open-kitty/doc-kitty#506, to keep Vite out of a dev-server advisory), so `site/package.json` now asks for
  `astro` `^7.4.13`; the lockfile already held 7.5.1, and only the toolkit's own entry changes. The built pages are
  byte-identical to 0.8.2's; only the agent API's `buildId` differs. The build no longer prints the toolkit's
  `bibliography` and `tools` collection warnings or one of its two `Entry docs → 404` warnings (open-kitty/doc-kitty#479).
  Frontmatter validation, the source link check and the built-link report give the same results as before.
  **What to do:** run `npm ci` in `site/` again.

- **Each docs page links to its file on GitHub** (#457; doc-kitty 0.9.0's source-link fix for a `docs/` tree outside
  the site folder, open-kitty/doc-kitty#266). `site/astro.config.mjs` sets `repository` (with `siteDir: 'site'`) and Starlight's `editLink`, so an
  authored page shows a source link and an "Edit page" link to `docs/…` on `main`. The generated pack pages under
  `docs/packs/` keep the source link only: `scripts/docs/gen_pack_reference.py` now writes `editUrl: false`, because
  a hand edit there fails the drift gate, and the 19 pages are regenerated.

### 🐛 Fixed

- **The PowerShell toolguide names a Mission Type when it creates a Mission** (#496; follows open-kitty/spec-kitty#8502). Core no
  longer chooses a Mission Type: `spec-kitty agent mission create` without `--mission-type` refuses with
  `MISSION_TYPE_NOT_CHOSEN`. `packs/foundation/toolguides/powershell-syntax.guide.md` showed that command and its
  PowerShell example without the option. The command list now passes `--mission-type <type>`, and the example a
  concrete `--mission-type software-dev`, because `<` is a reserved operator in PowerShell.

## [0.3.0] - 2026-12-21

The release aligned with Charter rc.7. The packs are proven against charter service `0.1.0-rc.7` and packs contract
`0.1.0-rc.4` (commit `40c66b7e1f1e`), through its schema pass, pack-doctor and the service itself. The mission types
declare their requirement kinds (charter ADR-0092). Core reads the declaration once it adopts it; until then, Core
keeps its own kinds. The entries below cover everything since `0.2.1`.

### ✨ Added

- **Mission types declare their requirement kinds** (#443; charter ADR-0092, packs contract `0.1.0-rc.4`, served
  from charter service `0.1.0-rc.7`). Each kind has a prefix, a glossary term and a coverage: `gated` means every ID
  maps to planned work, `reported` means its coverage is reported but never blocks, and `untracked` means the ID is
  citable only. Absent means none.

  | Mission Type (pack) | Declares |
  |---|---|
  | `software-dev` (foundation) | FR gated, NFR untracked, C untracked, SC reported |
  | `research` (foundation) | DR, AR and QR, all gated |
  | `plan` (foundation) | nothing |
  | `cave-dev` (cave-kitty) | the same as `software-dev`. Its specify and analyze steps name FR, NFR, C and SC, and it runs software-dev's tasks |
  | `qa` (qa) | FR gated. Its templates cite FR only, and its tasks step requires `map-requirements` to report no orphan |
  | `documentation` (writing) | FR and SC, both untracked. Its spec template declares them, but it has no tasks step, so there is no planned work to gate or report coverage against |

  The `spec-kitty-core` glossary gains six defining terms: `functional-requirement`, `non-functional-requirement`,
  `constraint`, `data-collection-requirement`, `analysis-requirement` and `quality-requirement`. Packs other than
  foundation cite them as `foundation::term:…`. `requirement-id` becomes generic: it now says what an ID is for, and
  defers its kinds to the Mission Type and its form to the packs contract. Core keeps its own interim kinds until it
  adopts the declaration; the declaration does not change Core's behaviour before then.

- **The Kitty Variation documentation convention, in the `writing` pack** (#368; folded into `writing` by operator
  ruling, 2026-12-19). Staged and inert until an opt-in route exists. Copied from doc-kitty v0.8.4
  (`open-kitty/doc-kitty@ff28f40` `doctrine/kitty-variation/`, open-kitty/doc-kitty#505):
  the `kitty-variation` styleguide and glossary, four procedures (`kitty-variation-find`, `-scaffold`, `-write`,
  `-convert`), four anti-patterns and a structural-lint policy, `kitty_variation_structural_lint.config.yaml`, which
  `docs_structural_lint.py` loads with `--styleguide`. Every file is unchanged except one line of that policy (below).
  The styleguide refines `common-docs`, and three procedures refine
  their `common-docs-*` tactics, with each edge's reason naming where the Kitty Variation replaces the base rule
  (`README.md` indexes, `presentations/`, a frontmatter-free `log.md`). No action or mission type reaches these
  artefacts: base Common Docs adopters are unaffected, and an opt-in route for convention variants is
  open-kitty/spec-kitty-charter#809. `editing-generated-output` is `hand-patching-a-generated-page-to-look-current`
  narrowed to a Kitty page; the contract has no edge between anti-patterns, so its description carries that.
  The structural lint gains an optional `section_index_basename` (default `index.md`), and the Kitty policy names
  `README.md`: the one line that differs from doc-kitty's generated policy until open-kitty/doc-kitty#507 generates it.
  `one_index_per_dir` keeps the named page and reports a competing one; once a Kitty project curates a section,
  `index_completeness` reads that section's `README.md` (the shipped Kitty policy curates none). Policies without the
  key behave as before.
  The lockstep packs move to **3.14.0** and `built-in` to **5.14.0** (a minor bump: ids added), with `built-in`'s exact
  pins. This is also the minor foundation restamp #425 left to the next batch. `internal` moves to **5.0.1** (patch:
  wording changes since 5.0.0).

- **Three foundation procedures for entering, resuming and commissioning work** (#425; Operation Front Door,
  open-kitty/wayfinder#72; placement in `foundation` by operator ruling, 2026-12-20). `orient-on-entering-work` helps
  a contributor, inside or outside a repository, establish its undertaking, instruments, location, authoritative
  material, guidance by artefact kind and decision boundaries, each as present, absent, unavailable or undetermined,
  before choosing how to proceed: a refused repository is worked under its own practice, an unresolvable Charter
  leaves obligations undetermined, and unreachable architectural intent is reported as not consulted.
  `rehydrate-an-undertaking` resumes recorded work from the records the undertaking keeps.
  `commission-by-reference` commissions the undertaking, not the operating manual; material a tool resolves verbatim
  from its source, such as an injected profile, is not retyping. They are recovered from the SDD agent-augmented
  development framework and Wayfinder's Front Door research; no directive, and none asks for a record of being
  followed. The internal `cloud-session-dispatch` and `semi-auto-delivery` procedures now point to them. The
  foundation restamp these additions owe is a **minor** one (three ids added), left to the next batch restamp.
  `AGENTS.md` and `GEMINI.md` now point a contributor entering work in this repository to `orient-on-entering-work`,
  as available guidance and not a gate (#437).
- **The pack validation now refuses a consumer pack that cites a Spec Kitty source file, and a relative link that leaves its pack** (#413).
  A pack is installed into projects that have neither the Spec Kitty source tree nor the rest of this repository, so a
  path such as `src/specify_cli/...` or a link such as `../../docs/guides/compose-packs.md` sends the reader to a file
  that is not there. `scripts/ci/validate-packs.sh` now runs `check_source_repo_citations.py` and
  `check_relative_links.py`. `packs/internal` may cite the source repository, a path pinned to a commit
  (`spec-kitty/spec-kitty@<sha> <path>`) counts as provenance, and mission templates are skipped because their links
  resolve where they are rendered. The 4 citations and 7 links already on `main` sit in a closed grandfathered list,
  each with the reason it is there and what ends it; the list takes no new entry, so a new offender is fixed, not
  listed.

### 🔄 Changed

- **The packs are pinned to charter release `service-v0.1.0-rc.7`** (rc.7 alignment; Operator dispatch, 2026-12-21).
  `charter.lock.yaml` moves from `service-v0.1.0-rc.6` to `service-v0.1.0-rc.7`, commit
  `40c66b7e1f1e4668276b15462c84c90f44e14f52`, which `contract-packs-v0.1.0-rc.4` and `contract-charter-v0.2.0-rc.7` also
  name, with the digests its service and pack-doctor `.sha256` assets state. Every pack passes rc.7's schema pass,
  pack-doctor and service unchanged: no pack uses `excluding` on an agent profile (retired, charter #823) or an
  `expands_to` skill expansion (charter #807), and the service check registers only org and project packs, so the read-only built-in level (charter #818) refuses nothing. No mission type
  declares `requirement_kinds` yet (#443). `charter_pin.py apply` restamps the `writing` pack's Kitty Variation files
  (#368) in canonical form, which rc.6's remediate does identically: they had landed unrestamped, so they no longer
  carry doc-kitty's `Generated by` header and differ from their doc-kitty source in layout only.

- **Two Operator practices are written into the internal procedures** (#428; Operator, 2026-12-19, relayed;
  Wayfinder Operation Living Blueprint, direction 3). `mission-wrap-up-sequence` keeps functional changes and
  bookkeeping commits apart and squashes the bookkeeping commits together, without reordering commits: where they
  interleave, it builds the functional slices with the bookkeeping paths at base and ends on one bookkeeping commit.
  When an agent runs a landing through a maintainer's account, `landing-contributor-prs` has the claim comment and
  every later comment keep three things apart: who authorised the landing and where, which agent executes it (by
  role or session), and that GitHub records the agent's comments and any merge under that account.

- **The packs are back on a charter release pin, `service-v0.1.0-rc.6`, off the charter `main` pin** (#429; pin
  policy, operator ruling 2026-11-18). `charter.lock.yaml` moves from charter `main` `68ec4a5f` (#394) to
  `service-v0.1.0-rc.6`, commit `956ec7184b01d8a7f8870b68bd0c58df82a4d906` (also `contract-charter-v0.2.0-rc.6`),
  and the digests its service and pack-doctor `.sha256` assets state. The release descends from both earlier main
  pins, so its pack-doctor keeps the relations check (#358) and charter I-1 (#394). The pin is what pack validation
  consumes: the schema pass reads the pack contract at the commit, and the gate runs the release's pack-doctor and
  charter service over every pack. `charter_pin.py apply` re-derived every pack manifest, digest and pack page at the
  new pin and changed none of them. With a `release_tag` in the lock, the charter track proposes newer releases
  again. *Validate a pack* and the roadmap now describe the release pin.

- **The landing procedure's remediation summary describes the review actually performed** (Architect's ruling,
  2026-12-13, which named the landing procedure). `landing-contributor-prs` no longer asks for "the verdicts of the
  independent review" bare: the summary describes the review performed and any limitation that materially affects
  confidence, as DIRECTIVE_046 requires. No step, obligation or gate changed.

- **The internal pack no longer uses the retired agent fleet's labels.** Claiming an issue is now a
  comment plus an assignment; `status:claimed`, `taken-by-human` and `ready-for-squad` are gone from
  the mission-from-issue skill, the issue-to-mission-delivery and issue-triage-pass procedures, the
  issue-triage skill and the workflow-state anti-pattern. The landing procedure drops its step for
  fleet-prepared PRs, and the tracker-labels styleguide lists the fleet's labels as deleted without
  promising to recreate them.
- **Pack prose no longer names PyPI as where Spec Kitty's own packages come from** (Clean Sweep §2: Open Kitty
  distributes its internal packages through its own release channels, not PyPI). Python Pedro's
  `dependency-hygiene` rationale (and the matching DRG edge reason) now says to restrict resolution to the approved
  index (PyPI, or an organization's approved index/proxy), the wording `python-supply-chain` already uses, instead
  of "restrict resolution to PyPI", which barred a project from resolving its organization's own packages from that
  organization's index. In the internal pack, the `contract-test-marker` glossary term no longer calls
  `spec-kitty-events` and `spec-kitty-tracker` "PyPI packages", and the README says built-in ships in the CLI wheel
  rather than "the PyPI wheel". The `python` and `internal` digests are restamped.

### 🐛 Fixed

- **The pack reference pages read git-tracked files only** (#440). `scripts/docs/gen_pack_reference.py` walked the
  file system, so a local `__pycache__` `.pyc` reached the generated `writing` page and failed the drift gate (found
  while landing #439). The generator now lists a pack's files through `pack_digest.py`'s `tracked_files`
  (`git ls-files`), like the digest: untracked and ignored files never count, a new file counts once it is added, a
  tracked file deleted on disk is left out, and a directory under `packs/` with no tracked file gets no page.
  Committed pages are unchanged.
- **`software-dev` declares `contracts/` as an artifact, so strict accept no longer refuses a Mission without contracts**
  (#436). The Mission Type names `contracts/` in `path_conventions.deliverables` but had no artifact for it, so Core
  read it as a repository-root path. It now lists `evidence.contracts` (`artifact_class: evidence`, `path_pattern:
  contracts/`) in `expected_output_artifacts`. The entry has no `blocking` key: the packs contract accepts only
  `blocking: true` and reads an absent key as not blocking, which is the issue's intended `blocking: false`.
- **The software-dev step prompts no longer make four claims the 4.0.0rc9 CLI contradicts** (#444, reported by
  kentonium3). Each claim is removed, not replaced by a new description of the CLI, so the prompts state the outcome
  and leave the mechanics to the executor:
  - Tasks and tasks-finalize no longer say that the step "creates no worktrees". Finalization can move the Mission
    into a coordination worktree. The prompt now tells the agent only to create no worktree and to `cd` nowhere itself.
  - Finalization is no longer said to commit the task artifacts "once". `map-requirements` commits the WP files
    first. Step 7 of tasks is now "Validate, then finalize".
  - A `planning_artifact` WP is one whose every `owned_files` entry is under `kitty-specs/`. A WP that owns only
    `docs/` paths is no longer described as planning, because the CLI normalises it to `code_change`. This covers
    tasks, tasks-outline, tasks-packages and the WP template.
  - Specify no longer promises that `--start-branch` switches branches before any Mission artifact is written, and
    the `branch-strategy-gate` and `start-branch` glossary terms drop the same promise.
- **The Charter service validation job fails when a real-jar proof is skipped** (#362). `RealPackDoctor` skips
  unless `PACK_DOCTOR_JAR` names a jar, so a renamed variable would have turned every real-jar proof into a pass.
  The job now runs the class through `scripts/ci/run_unskipped_tests.py`. That runner fails when any test is
  skipped, when no test runs, or on an expected failure, and it names each skip and its reason. The plain
  "Pack validator tests" job still runs `tests/ci` without a jar, as designed. A missing pack-doctor or service jar
  already failed the job: each is obtained under `set -e` and refused unless it is an existing `.jar`.

- **The foundation mission step prompts no longer contradict each other or the executor, and they state outcomes
  first** (#146, #158, #161, #176, #220, #222, #226, #230, #359, #360; the Operator's F2 ruling on #164).
  - The software-dev tasks prompts now give one flat `tasks/WP*.md` layout and one order: roles are assigned before
    finalization, and a later change to the finalized metadata is followed by another finalization. `wps.yaml` is authoritative when present.
    The WP structure and frontmatter defer to `task-prompt-template.md` (#230).
  - WPs linked by a dependency path may share `owned_files`, as the validator and `analyze` already said; the
    `ownership-map-leeway` tactic says the same (#360).
  - Specify, plan and tasks validate instructions by reading code and running existing tests, never by prototyping
    the change (#176).
  - A committed proof may not depend on a gitignored input (#146).
  - Implement, review and the WP template check an in-scope contract's closed-set values verbatim (#158).
  - Review and accept ask whether the diff adds or changes `.github/workflows/` and want a recorded green run in
    `workflow-evidence.md` (#222).
  - DIRECTIVE_037, implement, review and the adversarial-squad procedure ask whether a change made the prose next to
    it false (#226).
  - The software-dev spec template gains optional Clarifications, Out of Scope, Provenance and Sizing sections (#220).
  - The research prompts cite `DIRECTIVE_NNN` ids (#161).
  - Nine research and documentation step descriptions commit to the mission's branch, not `main` (#359).
  - Every edited step file states the outcome it needs, with Spec Kitty commands as examples, and names governance
    by source (guidance rendered into the step, the project's Charter, native guidance) instead of reading the
    retired `.kittify/charter/charter.md`. `tests/ci/test_step_prompt_content.py` guards the contradictions.

- **Install and repository references point at GitHub and the `open-kitty` organisation.** The
  `cloud-session-dispatch` fallback install, `uv tool install --prerelease allow spec-kitty-cli`, resolved from PyPI,
  where Spec Kitty is no longer published after 4.0.0rc8, so it quietly installed an old release. It now follows Core's
  verified RC9 route (open-kitty/spec-kitty#8341, merged as f3b75e1e): pip, or pipx with `--backend pip`, pinned to
  `spec-kitty-cli==4.0.0rc9` with the release index as an extra index. This is an RC9 accommodation: RC9's
  `spec-kitty-events` 11.5.x and `spec-kitty-tracker` 0.5.x come from PyPI. The route never uses
  `--index-strategy unsafe-best-match`, and `cloud-session-orchestration` calls it the RC9 install fallback.
  Docsite links move from `spec-kitty.github.io/spec-kitty-open-packs` to `open-kitty.github.io/open-packs`; repository, issue and `url:` links in the README, `SECURITY.md`, the live docs and
  the pack READMEs move from `github.com/spec-kitty/...` to `github.com/open-kitty/...` (`spec-kitty-open-packs` is now
  `open-packs`); and the internal tracker and red-main guidance names `open-kitty/spec-kitty`. ADRs, research notes,
  this changelog's history, mission records, commit-pinned provenance (`spec-kitty/<repo>@<sha>`) and
  `built-in.source.yaml`'s `seeded_from` keep the names they were written with.

- **Pack content no longer points at the retired planning and verdict arrangement.** The `github-tracker`
  toolguide (foundation) drops its "exe.dev proxy caveat": that proxy host is retired. The internal debrief
  collector's usage examples drop `spec-kitty/spec-kitty-planning`, and this repository's installed
  `kitty-report-debrief` skill copies now match the pack's own neutral `repos` default (the pack source was
  already neutral). There is no replacement planning repository. The `foundation` and `internal` digests are
  restamped.
- **The charter checks fetch the charter from `open-kitty/spec-kitty-charter`.** `charter_pin.py`,
  `validate_pack_schemas.py`, `charter_service_jar.sh` and `charter_pack_doctor_jar.sh` named the former
  `spec-kitty/spec-kitty-charter`, so every required charter check reached its tags, release jars and schemas
  only through GitHub's rename redirect, which some proxies answer with 404. The issue and pull request
  templates and the README now send charter issues to the `open-kitty` repository too.

## [0.2.1] - 2026-12-16

The first published release. `v0.2.0` was tagged on 2026-12-16, but its release run stopped at the
publish step: GitHub refused the release because its notes, the whole `0.2.0` changelog section, were
over the 125,000-character limit, so nothing was published. The tag stays as it is, because a release tag
is never moved. The packs in `0.2.1` are the same as in `v0.2.0`; only the release tooling and the charter
service check changed, as listed below. For everything the packs gained since the repository began, read
the `0.2.0` section.

### 🐛 Fixed

- **The charter service check works against charter 0.2.0-rc.4** (#410). The service now reads its token from
  `CHARTER_TOKEN`, and `GET /offering` names a pack whose closure does not compose in `refusedClosures` instead of
  refusing the whole answer. The check refused to start the service, and its non-vacuity check took the
  `unknown-dependency` fixture for composed, so the charter-track bump to rc.4 could not go green.
  `scripts/ci/charter_service_check.py` sets both token names until the pin reaches rc.4 and reads a composition
  refusal from either shape. A refused closure among the real packs now fails the check.
- **A release whose changelog section is too long for GitHub still publishes** (#411). The v0.2.0 release
  run built and verified every archive, then GitHub refused the release with "body is too long (maximum is
  125000 characters)": the first release's section held every entry since the repository began, about
  192,000 characters. Nothing was published. `scripts/release/release_assets.py notes` now passes a section
  under the limit through unchanged and summarises a longer one: its lead paragraph, the entries per
  heading and a link to the full section at the tag.

## [0.2.0] - 2026-12-16

> **Tagged, never published.** The `v0.2.0` tag (4042b7c) stays as history, because a release tag is never moved.
> Its release run stopped at the publish step: GitHub refused the release because its notes, this whole section,
> were over the 125,000-character limit for a release body. No GitHub Release exists for `v0.2.0`, not even a
> draft, and none of its assets were published. `0.2.1`, above, supersedes it with the same packs
> (#411, #414, #419).

The first published release: one archive per pack, with its `.sha256`, its `.source.yaml` and a
registration index. The `v0.1.0` tag (2026-10-17) was cut before the release workflow existed and
has no published release. It stays as it is, because a release tag is never moved, so this release
is `0.2.0`, and the entries below cover everything since the repository began.

### 💥 Breaking

- **Language is a facet: `applies_to_languages` becomes an applicability condition** (charter I-1, A1).
  - The foundation pack's `facets.yaml` declares `language` (cardinality many): cobol, css, go, html,
    java, javascript, kotlin, php, python, rust, twig and typescript.
  - 27 artefacts in the drupal, go, internal, java, javascript, python and rust packs move from
    `applies_to_languages: [...]` to `applicability: [{facet: foundation::language, any_of: [...]}]`.
    The 27 are 7 agent profiles, 9 styleguides and 11 toolguides.
  - The 20 styleguides and toolguides also state the medium they pertain to (`foundation::medium`), as approved
    by the Architect's ruling on #394 ("approve the medium refinement, retaining appropriate coverage of machine
    output for supply-chain guidance"):
    - `[source-code, machine-output]` for the 13 whose own text names manifest, configuration, dependency or
      supply-chain checks: the three drupal guides, `go-review-checks`, `java-conventions`,
      `maven-review-checks`, `typescript-conventions`, `python-review-checks`, `rust-conventions`,
      `rust-review-checks` and the three supply-chain toolguides;
    - `[source-code]` for the other 7.

    A drafting read that states `medium: human-facing-text` therefore finds them inapplicable, even
    where the undertaking establishes those languages.
  - The charter drops `applies_to_languages` with no alias.
  - A language now only says when an artefact pertains, and adoption no longer filters by it. A project
    states its languages as environment facts.
  - The #202 vocabulary guard now reads language facet values and conditions on a language facet,
    including the inline `- {id: jvm}` form.
  - Sixteen agent profiles drop `specialization-context.languages` and `.frameworks`. Each list now closes
    the profile's `specialization.secondary-awareness` as a sentence.
    - They describe what a profile knows, not when it pertains. So only the seven stack specialists carry a
      language condition, and no `framework` facet is declared (charter I-1 §3.1).
    - The generalists apply everywhere. In particular, the base implementer stays applicable to COBOL work.
    - markdown and yaml, which are media rather than languages, stay in the prose too.
  - **Upgrade:** a pack that sets `applies_to_languages` writes the same list as a `foundation::language`
    condition, and depends on foundation.
  - **Versions** (DIRECTIVE_018):
    - minor, because foundation adds `facets.yaml`: the lockstep set (`foundation`, `writing`, `testing`,
      `refactoring`, `architecture`, `planning-analysis`) moves 3.12.4 → 3.13.0, and `built-in` 5.12.4 → 5.13.0
      with its exact pins;
    - major, because `applies_to_languages` is removed: `drupal` 2.4.0 → 3.0.0, `go` 1.3.0 → 2.0.0, `java`
      2.5.0 → 3.0.0, `javascript` 2.4.0 → 3.0.0, `python` 2.5.1 → 3.0.0, `rust` 1.3.0 → 2.0.0 and `internal`
      4.7.2 → 5.0.0, each now requiring `foundation >=3.13`, the first version that declares the facets their
      conditions name;
    - patch: `pack-authoring` 1.5.1 → 1.5.2 (a profile's language list moved to prose).
  - `charter.lock.yaml` moves to charter `main` at `68ec4a5f05c8c435e322b7c044f43ebf58505df7`. That commit
    carries I-1 (#741: facets, applicability, considerations, allowances and language as a facet; #748:
    conditional overrides). It is a main pin, so it has no release jar or pack-doctor checksum.

- **The gate runs the charter's pack-doctor, and the packs follow charter `main` at `acb4b140`** (#345,
  #349, #343; charter ADR-0083). `charter.lock.yaml` moves from the `service-v0.1.0-rc.3` release to
  `acb4b140b0a69172556ad168fe66f54be82297d5`, charter `main`, pinned on demand by operator ruling
  (2026-11-25; this commit by decision `01M8M3N7MQJD7118YGNTF0W5M2`): no `service-v*` release carries
  pack-doctor yet. The charter renamed its whole-pack checker from pack-check to pack-doctor, with no alias,
  and this repository follows, one name per tool.
  The `Charter service validation` job runs `pack-doctor validate --round-trip --full` over every pack
  and valid fixture (`scripts/ci/charter_pack_doctor.py`, with the jar from
  `scripts/ci/charter_pack_doctor_jar.sh`), reads its `PackDoctorReport` and uploads it as the
  `charter-pack-doctor-report` artifact. The lock key `pack_check_sha256` is now `pack_doctor_sha256`, and an
  invalid fixture's `expected-code` names its code in a `pack-doctor:` line. **Upgrade:** rename the lock key
  and the `expected-code` line, and read the charter's `docs/guides/check-packs.md` for the CLI, the report
  and the exit codes.
  - **Agent profiles name each directive by its id** (#356; charter #673). The 101 short directive codes in
    24 agent profiles of 11 packs (`010`, `foundation::003`) are now the directive's id (`DIRECTIVE_010`,
    `foundation::DIRECTIVE_003`), with every qualifier kept, and the 11 packs are restamped. Charter `main`
    refuses a short code (`artifact_schema_error` at `#/directive-references/<n>/code`), so until now every
    pack holding one was unreadable there, and the charter service's offering failed. The pinned charter
    refuses a short code too, so the rewrite is required at the pin. No artifact id changes, so this adds no
    version bump: the bumps below already cover all 11 packs. **What to do:** a tool that reads `directive-references`
    must take the code as the directive's id (`[<pack>::]DIRECTIVE_NNN`), not as a number to expand.
  - **The gate follows charter `main` at `acb4b140`** (#358; charter #661, #673, #685; Refs #348, #356).
    - **Five checks.** pack-doctor adds `RELATIONS`, the relation rules a registration runs on each root's
      closure, such as a cycle among its agent profiles' `specializes_from` edges (`specialization_cycle`).
      `scripts/ci/charter_pack_doctor.py` requires all five checks (`PACK`, `CLOSURE`, `REFERENCES`,
      `RELATIONS`, `ROUND_TRIP`). It names each report fault on its own: a check the charter does not define,
      checks out of the charter's order, a check that did not run, and a `skipped` entry other than
      `CLOSURE`, `REFERENCES` and `RELATIONS`, skipped twice or also run.
    - **The classifier follows charter #661.** `validate_pack_schemas.py` applies the contract's rules as
      written and in lower case, and gives the charter's verdict on every classifier conformance case at the
      pin. No verdict changes on the 1,021 files of this repository's packs and valid fixtures.
    - **Retired Python rules.** `--cross-pack` no longer judges agent-profile references or `specializes_from`
      cycles. pack-doctor refuses three of the profile-reference cases at `REFERENCES` and a cycle within one
      closure at `RELATIONS`. Two stricter profile rules (a bare reference no pack holds, a reference
      qualified with the profile's own pack) retire by operator ruling `01M8M3NHYPEKR3B1NMKQ0C0SPE`, and the
      pooled cycle rule by operator ruling `01M8M3NX792SNKX0EYTHMNTS36`. pack-doctor accepts those cases
      (spec-kitty/spec-kitty-charter#685), so a cycle between packs that are never in one closure now passes.
      A bare profile reference held only by a pack outside the writer's `depends_on` closure is accepted too:
      operator ruling `01M8SJ36Y18B648M35W63E3MEB` extends `01M8M3NHYPEKR3B1NMKQ0C0SPE` to it (#685).
      pack-doctor refuses a bare reference only when it is held only by another pack of the closure.
    - **Retired per-file copies.** By operator ruling `01M8SJ3BTTP00SNQ9Y8FGBC6WB`, the schema pass no
      longer repeats the per-file rules pack-doctor judges at `PACK`. Each copy was deleted after a real-jar
      test of the refusal: a preset `id` that is not its file stem (`artifact_schema_error`), a pack with a
      `README.md` or a manifest and no `pack.yaml` (`pack_unreadable`), an asset sidecar naming no payload
      the pack holds (`asset`), a step enhancement's `id`, repeated slot or missing companion
      (`artifact_schema_error`, `prompt_fragment_invalid`), a malformed or filled prompt slot
      (`prompt_slot_malformed`, `prompt_slot_not_empty`) and a slot marker in a prompt fragment
      (`prompt_fragment_invalid`). The slot-word comment rule, which refused an HTML comment naming `:start`
      or `:end` without ending in it, retires by operator ruling `01M8SNNQNV1398X8HQ7T98XS26`: the charter
      reads such a comment as text and accepts the pack. The schema pass keeps its refusal of a symbolic
      link as its read guard, not as a house rule (decision `01M8SNNT5FWVS6TWVA55TCZC1W`, amended by
      `01M8SPC3274JKBSQ8Z3R0GWZ92`); pack-doctor refuses a link as `pack_entry_linked`.
    - **The house rules that remain.** `--cross-pack` judges three: an id declared at another level
      (ADR-0053 decision 6), a bare DRG endpoint that resolves to no node (DIV-007) and an undeclared
      prompt-fragment slot (C38). The schema pass judges two per pack: a missing manifest and a graph node no
      file declares (`unlisted_nodes`).
    - **What to do:** a consumer that reads pack-doctor's report accepts `RELATIONS` in `checks` and in
      `skipped`.
  - **Anti-patterns are files** (#350; charter ADR-0052, ADR-0053). The 273 inline `anti_patterns` entries
    of styleguides and procedures and the 15 file-less `anti_pattern` nodes are curated, merged by meaning,
    into 265 files `anti_patterns/<id>.anti-pattern.yaml`, each with a `severity` and a `bad_example`. The
    guidance that held an entry rejects the anti-pattern with a `rejects` edge, pack-qualified across
    packs. **Upgrade:** a styleguide or procedure carrying `anti_patterns` is refused; move each entry to
    its own file and add the `rejects` edge.
  - **Versions** (DIRECTIVE_018, minor). No artifact id is removed or renamed: the 15 file-less nodes keep
    their ids, the inline entries were fields, and the anti-pattern files are additions, so every pack takes a
    minor bump. The lockstep set (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
    `planning-analysis`) moves 3.7.0 → 3.8.0 and `built-in` 5.7.0 → 5.8.0, with its exact pins on the members
    (`==3.8.0`); `internal` 4.5.0 → 4.6.0, `python` 2.3.0 → 2.4.0, `java` 2.3.0 → 2.4.0, `javascript`
    2.2.0 → 2.3.0, `go` 1.1.1 → 1.2.0, `rust` 1.1.1 → 1.2.0, `drupal` 2.2.0 → 2.3.0, `qa` 5.2.0 → 5.3.0,
    `event-driven` 4.0.1 → 4.1.0, `cave-kitty` 2.4.0 → 2.5.0, `pack-authoring` 1.4.0 → 1.5.0 and `spdd`
    3.1.1 → 3.2.0. A `rejects` edge now points at an anti-pattern file that exists only from the new
    version, so each dependent raises its floor on that pack, within the same major: `go`, `java`,
    `javascript` and `rust` require `foundation` `>=3.8,<4`, `python` requires `testing` `>=3.8,<4`, and
    `internal` requires `planning-analysis`, `testing` and `writing` `>=3.8,<4`. **What to do:** nothing
    in your packs; a consumer that pins `foundation` or `testing` at 3.7 must move to 3.8 to take these
    packs.
  - **Manifests are stamped by `pack-doctor remediate`** (#347). `scripts/ci/charter_pin.py apply`
    restamps every pack with the pinned charter's `remediate`, which also rewrites every modelled file in
    canonical form: comments, the `pack.yaml` headers among them, are gone (operator ruling
    `01M8A5ZNJTETCBFCC4H5G0VHQ6`). pack-doctor judges the manifests (`manifest_membership`,
    `manifest_stale`).
  - **The Python rules the charter judges are retired; the house rules are kept** (#346, #348).
    `validate_pack_schemas.py` no longer judges the preset items, a step enhancement's target, or a
    manifest's hashes and file membership, and derives no manifest. It keeps two house rules on the
    manifest: it refuses a pack or valid fixture without a `pack-manifest.yaml`, naming
    `pack-doctor remediate <pack>`, since pack-doctor treats the manifest as optional (decision
    `01M8HRXNHS6BR5NMN4JDW7FC7X`), and it names a graph node no file declares that a manifest leaves out.
    `--cross-pack` keeps only what the charter does not judge by ruling, each rule beside its ruling
    (`docs/guides/validate-a-pack.md`, "The house rules"). **Upgrade:** a pack without a manifest is
    refused; run `pack-doctor remediate <pack>` to write one.
  - **A stray file passes as a notice** (#331, R34). At `acb4b140` pack-doctor's round trip leaves out a file
    the charter does not hold (spec-kitty-charter#631), so an unmodelled stray file (`notes.txt`, a log) is a
    `file_not_held` notice like a Markdown note, and no longer fails. This closes the gap the release-bump
    entry below describes. Release provenance and the bump's checks now name the pack-doctor jar, and the bump
    accepts every pack file that `remediate` rewrites (YAML and Markdown only), not only the manifests. The
    #262 tests of the Python manifest derivation, in the entry below, retire with that derivation:
    `remediate` derives the manifests, and pack-doctor judges them.
  - **Deferred.** The release pin waits on the first `service-v*` release that carries pack-doctor; the
    release track does not replace a `main` pin, so that move is made by hand (#345, #350). #343 stays
    open: the nightly charter `main` track closes it on its first green run after this change lands.

- **The packs follow charter `main` at `33f3ad4`** (epic #287; #316, #309, #313). `charter.lock.yaml`
  moves from the `service-v0.1.0-rc.1` release to `33f3ad46e9e33e895d4cd3a077d928d91b4f025f`, charter
  `main` HEAD on 2026-11-20, pinned on demand because no service release carries charter #602, #554 and
  #600 yet. The round trip, the service registration and the schema gate are green at this pin.
  - **Tensions use charter's `tension` spelling** (#316; charter #602, ADR-0045). The six
    `in_tension_with` edges in the foundation pack are now `relation: tension`, each with the
    pack-owned, lexicographically smaller side as `source`. **Upgrade:** rename
    `in_tension_with` to `tension` in your graph shards and fragments.
  - **A file no rule models is a `file_not_held` warning, not a violation** (#309; charter #554,
    ruling Q1). `validate_pack_schemas.py` and `charter_service_check.py` warn it as the charter
    does: it is not held and not judged further. This includes a shard below the pack root
    (`drg/<kind>.graph.yaml`) and a `charter.yaml`. The charter's whole-pack round trip still names
    such files, so the packs here stay free of them.
  - **Foundation ships the default routing catalog** (#313; charter #600, ADR-0080).
    `foundation/routing_catalogs/default.routing-catalog.yaml` carries the model-to-task routing
    catalog in the charter's shape, and the built-in `default` preset selects it with a bare
    `activated_routing_catalogs: - id: default`. The schema mirror knows the `routing-catalog`
    kind.
- **The packs follow charter `main` at `050d780`** (epic #287). `charter.lock.yaml` moves from
  `eacbc3c` to `050d780876c6e9bd4265c7ec3335abe1b95cda61`, charter `main` HEAD on 2026-11-16. It
  holds glossary contexts (#106), slice F's kind taxonomy (#537, ADR-0077), the round trip in
  `pack-validation` (#555), slice G's profile selection (#538, ADR-0078) and identifiers on the
  shared slug grammar (#552). The pin refuses the old content, so the migrations below land
  with it in one pull request.
  - **Glossary packs become glossary contexts** (#283; charter ADR-0049, ADR-0076). Each
    `glossary_packs/<id>.glossary-pack.yaml` is now `glossaries/<id>.glossary.yaml`, with
    `schema_version: "1.0"`, a `name`, and terms carrying a minted `id`, `name` (was `surface`)
    and `avoid` (was `synonyms_to_avoid`); `confidence`, `introduced_in_mission` and `provenance`
    are gone. The four ids are kept (`spec-kitty-core`, `qa-glossary`, `evd-glossary`,
    `spk-internal-glossary`), and a term's address is `term:<context-id>/<term-id>`. The graph
    node is `glossary_context:<id>`, a fragment lists `glossaries`, and a preset activates them
    with `activated_glossaries`. `see_also` entries that named no term are dropped (three), and
    so is the `step contract` term. **Upgrade:** rename `activated_glossary_packs` to
    `activated_glossaries` in your presets, and address terms as `term:<context>/<term-id>`.
  - **Step contracts are folded into their steps' `substeps`** (#285 items 1 and 5; charter
    ADR-0077). The 28 `*.step-contract.yaml` files and the two `mission_step_contract.graph.yaml`
    fragments are gone; 149 substeps sit on 28 steps of the software-dev, plan, research,
    documentation and qa mission types. 115 substep ids now use `-` instead of `_`
    (`quality_gate` is `quality-gate`), and writing's 34 delegation candidates are written
    `foundation::<id>`. **Upgrade:** a pack that overrode or enhanced a step contract writes its
    change against the step's substeps.
  - **`human-in-charge` is human-performed, with the role `operator`** (#139; charter ADR-0078
    decision 4). `sentinel: true` becomes `performer: human`, and `role: human-in-charge` becomes
    `role: operator`; the five collaboration entries that named the role say `operator`. The
    profile id is unchanged. **Upgrade:** a profile or step that names the role
    `human-in-charge` names `operator`.
  - **Versions** (DIRECTIVE_018: a removed or renamed artifact raises the major). Major:
    `foundation` 2.0.0, `writing` 2.0.0, `built-in` 4.0.0, `qa` 4.0.0, `event-driven` 4.0.0,
    `internal` 4.0.0. Minor: `architecture`, `planning-analysis`, `refactoring` and `testing`
    2.1.0 (role references only); `cave-kitty` 2.2.0, `drupal` 2.1.0, `go` 1.1.0, `java` 2.2.0,
    `javascript` 2.1.0, `pack-authoring` 1.2.0, `python` 2.1.0, `rust` 1.1.0 and `spdd` 3.1.0
    (their `foundation`/`writing` range moves to `>=2.0,<3`). The built-in members stay pinned
    exactly and in lockstep (`==2.0.0`, `==2.1.0`; charter ADR-0048 decision 17). This carries
    the `foundation`/`writing` bump #285's slice A deferred.

- **Every pack registers against the charter's slice B: one `README.md` per pack, and no
  `org-charter.yaml`** (#241, #242; charter #451, #431, PR #501). `charter.lock.yaml` now pins
  charter `17ce3f9` (a commit pin; the charter has no release yet), which refuses `pack.md`,
  `PROVENANCE.md` and `org-charter.yaml` by name (`retired`) and cannot read a `pack.yaml` that
  declares `active_charter`.
  - Each pack's root `README.md` is its only document, held and served by the charter.
    `pack.md` is merged into it, and `PROVENANCE.md` is folded in as a `## Provenance` section;
    both files are gone from all 19 packs. The Level, `pack_id` and Depends-on bullets that
    restated `pack.yaml` are dropped. The generated pack pages take their Purpose from
    the README preamble, so the preamble holds only the description (contents and adoption
    move under H2 sections).
  - `org-charter.yaml` and `active_charter` are gone from the 12 packs that had them and from the
    valid example fixture. `internal`'s required lists (18 ids) are now `must_have: true` items
    of its governing `presets/base.yaml`, and its `skill_namespace` is dropped (the `kitty-`
    skill names are core's rendering). Org enforcement is a governing preset plus `policy.yaml`
    levels; the guides, contracts and Organisations pages say so and point at the charter's
    "Enforce presets on an organization's projects" guide.
  - Spec Kitty core still reads `org-charter.yaml`: until core aligns with the charter, a project
    that runs `internal` through core no longer sees its required lists or skill namespace, and core
    applies no `must_have`. Core then reports the committed `kitty-*` skill directories as orphaned,
    and `spec-kitty upgrade` would retire them: do not run it in a repository that relies on them
    until core aligns.
  - A new invalid fixture, `tests/fixtures/invalid/retired-pack-document`, proves the service
    refuses a pack that still ships `pack.md` or `PROVENANCE.md`.
  - `charter_service_check.py` uploads the README and no longer leaves out the retired files;
    `validate_pack_schemas.py` keys its descriptor pre-check on `README.md` and no longer allows
    `PROVENANCE.md`; `check_vocabulary.py` reads the qa provenance phrase from the README.
  - The core-seeded glossary's "Charter Pack" entry now says an org pack enforces activations
    through a governing preset.

- **`built-in` split into `foundation`, `writing` and nine opt-in bundles** (#73, epic #190;
  charter ADR-0048 decisions 12-14, ADR-0053 decisions 3 and 9; [ADR 2026-11-11-1](../architecture/adr/2026-11-11-1-split-built-in-into-foundation-writing-and-opt-in-bundles.md)).
  `built-in` 2.0.0 is now a distribution pack that holds no artifacts of its own. It depends on its
  members `foundation` and `writing` (exact `==1.0.0` pins) and keeps the `default` and `minimal`
  presets.
  - `foundation` holds:
    - the profiles: Generic Giannis (`generic-agent`, display name only), `implementer-ivan`,
      `reviewer-renata`, `analyst-annie` and `human-in-charge`;
    - the `software-dev`, `plan` and `research` missions;
    - every cross-cutting directive, with its procedures, tactics and toolguides, including the
      adversarial-review squad practice;
    - the fallback lock.
  - `writing` holds the documentation mission and the comms, docs and glossary doctrine.
  - Everything else ships as opt-in org packs: `testing`, `refactoring`, `architecture`,
    `planning-analysis`, `pack-authoring`, `python`, `javascript`, `drupal` and `java`.

  Artifact ids are unchanged. It breaks for:
  - a deployer who places `packs/built-in` alone. Composition is refused with
    `pack_dependency_unknown`; place `foundation` and `writing` beside it.
  - every `built-in::<urn>` reference. It no longer resolves (`pack_reference_artifact_missing`),
    because built-in holds nothing.
  - every `depends_on` range on built-in below 2.0.
  - anyone relying on specialist doctrine: the architect, planner, researcher, retrospective,
    debugger and stack profiles, DDD, C4, refactoring and BDD extras. It is opt-in now.
    - Activating such an id, or naming it in a preset, needs its bundle registered.
    - Projects on the `default` preset keep every mission running, but some steps change silently.
      Documentation `design` (role `architect`) and every `retrospect` step (role `facilitator`)
      fall back to Generic Giannis. Research steps (role `researcher`) go to a `writing` profile
      that lists it as an alt-role (`comms-cleo` or `synthesizer-sam`). Register `architecture`
      and `planning-analysis` to restore the specialists.
  - consumers of this repository's org packs. `internal`, `qa`, `event-driven`, `spdd` and
    `cave-kitty` are all bumped to 2.0.0 and depend directly on the packs they reference instead
    of on `built-in`, so their whole closure must be placed with them.
    - For example, `qa` needs `foundation`, `testing` and `planning-analysis`, and through those
      `architecture`, `refactoring` and `writing`. Placing `qa` alone is refused with
      `pack_dependency_unknown`.
    - `qa` also received the `sonar` toolguide, and `internal` four maintainer artifacts.
  - guidance that is gone even with every pack registered:
    - three profile-body references outside their pack's closure: `analyst-annie` →
      DIRECTIVE_047, `diagram-daisy` → USE_C4_MODEL_TECHNIQUES, and `implementer-ivan`'s operating
      procedure test-first-bug-fixing. Their graph edges survive, the body text does not.
    - five graph edges the charter service refuses across packs: `generic-agent` →
      USE_MUTATION_TESTING (the fallback is locked), and four edges from `planning-analysis` to
      file-less templates and anti-patterns in `architecture` and `writing`.
  - a third-party pack that overrides or enhances an id that moved into a bundle. It must now
    depend on that bundle, or it no longer reaches the artifact.

  spec-kitty core is out of scope here (AGENTS.md). If it bumps its pin as it is today, it breaks:
  - it fetches `packs/built-in/` alone, so it must fetch the members at the same pin;
  - it also hard-codes `researcher-robbie` and `architect-alphonso` as step defaults, which are
    now opt-in, and its fallback never chooses `generic-agent`, so software-dev `plan` and `tasks`
    would find no profile;
  - its pinned `packs/internal` now needs a larger closure.

  To stay on the old layout, pin the commit before this change or tag `v0.1.0`.

  **Migrate:**
  1. Place or fetch `foundation` and `writing` with `built-in`, at the same commit.
  2. Rewrite each `built-in::<urn>` to the pack that now holds it. The pack pages list each pack's
     artifacts, and `kitty-specs/foundation-writing-split-01M75HV3/membership.json` maps every one.
     Its keys are pack names, which differ from directory names for `quality-assurance` (`qa/`)
     and `spec-kitty-internal` (`internal/`).
  3. Replace a `depends_on` on built-in with the packs you actually reference. Each entry names the
     pack's `pack_id` (the ULID in its `pack.yaml`, also listed in `membership.json` `pack_ids`),
     with a range of `>=1.0,<2`.
  4. Place the closure of every pack you register: follow each `pack.yaml` `depends_on`.
  5. Register `architecture`, `planning-analysis`, `testing` and the stacks if you relied on their
     profiles or doctrine. The relocated graph edges come back with them; the three dropped
     profile-body references do not.

- **`built-in` now aggregates the core bundles** (#73; amendment of 2026-11-11 to
  [ADR 2026-11-11-1](../architecture/adr/2026-11-11-1-split-built-in-into-foundation-writing-and-opt-in-bundles.md)).
  Operator decision: built-in is the aggregate of the general-purpose open-packs.
  - `testing`, `refactoring`, `architecture` and `planning-analysis` move from `pack_level: org`
    to `pack_level: built-in` and are now members of `built-in`. Their ids and artifacts are
    unchanged.
  - Versions: those four go 1.0.0 → 2.0.0; `built-in` goes 2.0.0 → 3.0.0 and pins all six members
    exactly (`foundation` and `writing` `==1.0.0`, the four `==2.0.0`).
  - Org packs that depend on the four (`python`, `javascript`, `drupal`, `java`, `qa`, `internal`,
    `event-driven`, `spdd`) now require `>=2.0,<3` of them, and each takes its next major
    version because its `depends_on` changed: `python`, `javascript`, `drupal` and `java` go
    1.0.0 → 2.0.0; `qa`, `internal`, `event-driven` and `spdd` go 2.0.0 → 3.0.0.
  - The four bundles now declare `schema_version: "1.0"`, carry a generated `pack-manifest.yaml`,
    and no longer ship an `org-charter.yaml` (nor its `active_charter` pointer); like `foundation`
    and `writing`, they are not registered.
  - Everything else stays opt-in at org level: `pack-authoring`, `python`, `javascript`, `drupal`,
    `java`, `internal`, `qa`, `event-driven`, `spdd` and `cave-kitty`.

  **Migrate:**
  1. If you registered any of the four at org level, drop that opt-in: built-in-level packs are
     read-only and are not registered.
  2. Place `testing`, `refactoring`, `architecture` and `planning-analysis` beside `built-in`,
     `foundation` and `writing`, at the same commit.
  3. Change any `depends_on` range on the four from `>=1.0,<2` to `>=2.0,<3`, and any on built-in
     to `>=3.0,<4`.
  4. The `default` preset again reaches the architect, planner, researcher and retrospective
     profiles; the fallbacks listed in the entry above no longer apply once the four are placed.
  5. This supersedes step 5 of the migration in the entry above: do not register `architecture`,
     `planning-analysis` or `testing` at org level; place them with `built-in` as in step 2. Only
     the stacks (and `pack-authoring`) are still registered.

- **Packs migrated to charter ADR-0067/0068/0069** (charter #474; #69, #70). Every agent
  profile now declares one primary `role` plus optional `alt-roles` in place of `roles:`
  (`randy-reducer` is primarily a `refactorer`). Styleguide `principles` are named
  `{name, description}` items; descriptions over 255 characters were condensed and their full
  text kept as a same-named entry in `patterns`. The built-in pack declares
  `fallback_profile: generic-agent`, now role-neutral (`role: generic`) and locked by a new
  `policy.yaml`. The stale `.github/agents/*.agent.md` bootstrap copies are removed.
  `charter.lock.yaml` moves to #474's merge commit `fb24052`.

- **SPDD/REASONS moved from `built-in` to the opt-in `spdd` pack** (#73, charter
  ADR-0066). The paradigm, directive, two canvas tactics and canvas-writing
  styleguide moved with five new step enhancements. The `software-dev` specify,
  plan, tasks, implement and review prompts now declare only an empty
  `spdd:reasons-block` slot; their former guidance lives in Markdown fragment
  companions in `packs/spdd`. Existing consumers must configure `spdd` and
  activate its `spdd` preset to restore the doctrine and prompt guidance. The
  renderer must support ADR-0066 fragments; older core versions render the base
  prompts without the SPDD blocks.

- **Four built-in paradigms have been reclassified or retired** (#65). Consumers that select these paradigms must migrate their selections and graph URNs:
  - `paradigm:git-flow` is now `procedure:git-flow`.
  - `paradigm:shared-branch-ci` is retired; use `paradigm:trunk-based`, which now includes its shared-branch CI and staging guidance.
  - `paradigm:execution-lanes` is now `toolguide:execution-lanes`.
  - `paradigm:extract-then-publish-separation` is retired; use `procedure:meeting-minutes-pipeline`, which carries the separation as an invariant.
  `semantic-compression` remains a paradigm. Core needs a coordinated open-packs pin bump with updates to cached charters, generated snapshots, and tests that reference the old ids. See [Use a Charter Pack](../guides/use-a-charter-pack.md#migrate-reclassified-built-in-paradigms).

- **The packs follow strict composition, and the as-is CLI is no longer supported** (#118,
  [ADR 2026-11-04-1](../architecture/adr/2026-11-04-1-strict-pack-composition-and-the-end-of-cli-compatibility.md)).
  Every pack now has a `pack.yaml`, the org packs declare `depends_on` on `built-in` at `>=1.0,<2`,
  and their references to `built-in` are qualified. The CLI rejects `depends_on`, so a project that
  registers `internal` or `qa` loses its whole org DRG layer, and only `charter status`'s
  `org_layer.errors`, `charter org validate` and `doctor charter-packs` say so.
  What a consumer must now do:
  - On the as-is CLI, pin the tag `pre-charter-cutover`, the last semi-compatible commit.
  - On the charter service, configure `built-in` with any pack that depends on it. `quality-assurance`
    is the name and qualifier of the pack in `packs/qa`.
  - In your own pack, qualify references to another pack's artifact: `<pack>::<kind>:<id>` on a graph
    edge and `<pack>::<id>` in a typed reference's `id`. A pack with no `pack.yaml` is refused.
  - If you read the six `built-in` asset sidecars, their `path` is now relative to `assets/` (#75).

- **Packs no longer target the old core** (charter service swap-over). Pack validation now
  follows `contracts/packs` on `spec-kitty-charter` `main`, rather than a pre-merge branch,
  and the built-in record drops its `requires_core` version range. Compatibility with core
  4.0.0rc8 and earlier is not supported.

- **Procedures and toolguide guides in `built-in`, `internal` and `qa` now use the charter's
  sanitized shapes** (#91, spec-kitty/spec-kitty-charter#194). Procedures changed `name` to
  `title`, `purpose` to `description` and `actor` to `role`; toolguide guides were renamed to
  `<id>.guide.md` with fixed sections. Core up to 4.0.0rc8 still requires the old fields and
  rejects the 39 migrated procedures as `schema_invalid`. A consumer on a released core who pins
  a commit after this one loses those procedures. CI no longer depends on core, so it stays green
  (see Changed).

### ✨ Added

- **A release carries a registration index** (`registration-index-vX.Y.Z.json`, built by
  `scripts/release/registration_index.py`). For each pack it gives the name to register it under, its asset and
  digest, its level, its dependencies resolved to pack names, and an order in which each pack follows the packs it
  depends on. A party that registers a release reads it instead of unpacking every archive. The release job builds it
  twice and checks the two are identical, like the archives.

- **Applicable environments: facets, conditions, considerations and allowances on real artefacts**
  (charter I-1, rulings D5–D10).
  - **Facets.** The foundation pack declares its first facets in `facets.yaml`:
    - `activity`, cardinality one: analysis, design, design-review, implementation, review, exploration,
      drafting or revision;
    - `medium`, cardinality many: human-facing-text, source-code or machine-output.
  - **Conditions.** A condition marks an actual boundary, never a typical application. Three directives state
    the medium they pertain to:
    - `DIRECTIVE_034` pertains to executable behaviour and its configuration and glue (source-code,
      machine-output);
    - `DIRECTIVE_041` pertains to test code and its configuration (source-code, machine-output);
    - writing's `DIRECTIVE_047` pertains to human-facing text, whether it is being drafted, revised or reviewed.

    A condition says only that the guidance pertains. An inapplicable directive is not exempt, and adoption is unchanged.
    The three tactics carry no condition: the activities they are typically applied in are qualifications in their
    considerations. `DIRECTIVE_034` adds that, in review, it is the standard a change is checked against, not an
    obligation on the reviewer to work test-first.
  - **Considerations.** Five artefacts carry them: the three tactics, `DIRECTIVE_034` and `DIRECTIVE_047`. They hold the
    author's enabling and resisting forces, benefits, disadvantages, mitigations, rationale, qualifications,
    alternatives and contraindications, recovered from the upstream quickstart and Pragmatic Penguin
    Patterns sources.
  - **Allowances.** No artefact declares `explicit_allowances: {none_declared}`: the source of `DIRECTIVE_050`
    excludes one carve-out but does not declare that there are no allowances, so its allowances stay
    unspecified (D10).

- **Purpose before proxy** (#365). The foundation pack adds `DIRECTIVE_056` (Purpose Before Proxy,
  `required`): engineering practices serve outcomes, and observable adherence is not a substitute for
  them. Verify behaviour and contracts rather than indicators, use test-first where it helps, report
  the actual sequence and evidence, add no enforcement merely because an expectation exists, prefer one
  authoritative home for a rule, and state a review's actual independence. Mandatory checks, integrity
  protections and release requirements stay in force. The internal pack adds the tactic
  `spec-kitty-purpose-before-proxy`, the core team's how-we-apply note, which `refines` the directive
  without restating it. Where earlier doctrine contradicted the directive, the directive wins (operator
  ruling, 2026-12-08) and the text is amended:
  - `DIRECTIVE_034` and `DIRECTIVE_041` no longer mandate red-first: behaviour with a lasting regression
    risk ships with a test shown to detect its failure, test-first where it gives useful feedback, and the
    actual development sequence is reported, never manufactured; the justified-exception route stays.
    `reviewer-renata`, the `test-first-cycle` procedure, the software-dev implement and review prompts,
    and the internal pack's red-first wording outside bug-fix reproduction follow.
  - `DIRECTIVE_030`, the `quality-gate-verification` tactic and the internal `tiered-standards` and
    `spec-kitty-package-tiers` styleguides drop coverage targets as acceptance criteria; a coverage gate a
    repository makes mandatory, by a check or in its charter or policy, is still met.
  - `DIRECTIVE_046` and the `reviewer-implementer-role-separation` tactic require a review's actual
    independence to be stated, never "independent" unqualified. Every review obligation stays.
  - `DIRECTIVE_029` narrows to unattended automation without a provisioned signing key, and its
    validation criteria judge the outcome rather than a statement in guidance; an environment that signs
    commits signs them. Its procedure and toolguide follow.
  - **Versions** (DIRECTIVE_018, minor). No id is removed or renamed. The lockstep set (`foundation`,
    `writing`, `testing`, `refactoring`, `architecture`, `planning-analysis`) moves 3.9.0 → 3.10.0 and
    `built-in` 5.9.0 → 5.10.0 with its exact pins; `internal` 4.6.0 → 4.7.0 and requires `foundation`
    `>=3.10,<4`, which holds `DIRECTIVE_056`. **What to do:** nothing in your packs; agents or automation
    that cited the red-first or coverage-target wording should follow the amended text.

- **Persona and user-journey templates restored to the packs** (#364; #363). Three authoring templates
  that had stayed behind in core's offering, or in the earlier framework, now ship in packs. They
  are recovered from the originals, not rewritten:
  - `writing` adds `templates/stakeholder-persona-template.md` (recovered from core, for a
    stakeholder of a design decision) and `templates/audience-persona-template.md` (the scaffold
    the finished writing personas were built from, with its elicitation and usage notes).
  - `architecture` adds `templates/user-journey-template.md` (recovered from core). By operator
    ruling, it gains two sections no source had: alternative paths and failure conditions, and
    boundary identifiers (`BND-n`). Both are marked as new in the template.
  - Each template lists its provenance and adaptations. The core-specific examples (CLI / SaaS,
    EventBridge, the "design mission") are neutralised (#274).
  - The step prose follows: `writing-audience-catalog` step 3 points a new persona at the audience
    template, and `stakeholder-alignment`'s last step points a decisive stakeholder at the
    stakeholder template.
  - Graph: `writing-audience-catalog` suggests the audience template; `stakeholder-alignment`
    suggests the stakeholder template; `analyst-annie` suggests the journey template.
    `documentation/discover` now scopes `DIRECTIVE_047` and `writing-audience-catalog`;
    `declare-page-audience` suggests the catalog.
  - The audiences README no longer claims that an org pack's personas are picked up from their
    directory: an org pack wires each one with an edge from the catalog.
  - The writing templates move out of the nested `templates/writing/` folder, so their ids change:
    `writing/meeting-minutes.md` → `meeting-minutes.md`, and `writing/meeting-discussion-notes.md`
    → `meeting-discussion-notes.md`. DIRECTIVE_018 treats a renamed artifact as major; the
    operator ruled this one minor on 2026-12-05, because nothing in these packs or the charter
    consumes the ids and the charter does not serve templates yet. **Upgrade:** a reference to a
    meeting template by its old id or path names the new one.
  - Versions: the members (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
    `planning-analysis`) move 3.8.0 → 3.9.0 and `built-in` 5.8.0 → 5.9.0, with its exact pins.

- **Products report their build identity in one shape** (#217; spec-kitty/spec-kitty#2771). The
  foundation pack adds `DIRECTIVE_055` (Build Identity Contract). Every product a team ships
  exposes a `build` object with `version`, `commit_sha` and `build_date` on a structured surface,
  plus a copyable human line such as `acme-cli version 1.4.0 build a1b2c3d`. Each form factor has
  its surfaces: `--version` and `--version --json` for a command-line tool, a build identity
  endpoint for a service, importable attributes for a library. A build reports honest sentinels by
  install kind (`0.0.0-dev`, `unknown`) instead of a real-looking value, a release never ships a
  sentinel `commit_sha`, peers gate compatibility on `version`, never on `commit_sha`, and a
  collector reads every product into one envelope with nested `components`. The new tactic
  `build-identity-stamp-verify-guard` wires it per form factor: stamp the build with a live-git
  fallback, verify on a real tag or deploy, and only then add the fail-loud guard. `implementer-ivan`
  suggests the directive when a change touches a product's version or build output. The internal
  pack adds `SPEC_KITTY_BUILD_IDENTITY`, which binds the contract to Spec Kitty's own products:
  spec-kitty-analyzer's build object is the reference shape, the CLI's target state is to serve
  the object under `build` in `spec-kitty --version --json` (tracked in spec-kitty/spec-kitty#2771),
  and the SaaS `Build` sync aggregate, the sync event envelope's `build_id` and the CLI's
  per-project `build_id` stay apart from build identity. The change is additive (DIRECTIVE_018).
  **Versions:** `foundation`, `writing`, `testing`, `refactoring`, `architecture` and
  `planning-analysis` 3.6.0 → 3.7.0 with the exact pins following, `built-in` 5.6.0 → 5.7.0 and
  `internal` 4.4.0 → 4.5.0. The `foundation` range in `internal` tightened from `>=3.2,<4` to
  `>=3.7,<4`, because its fragment now refines `DIRECTIVE_055`, which exists only from foundation
  3.7.0.
  **What to do:** nothing in your packs. A consumer that pins `internal` 4.5.0 needs `foundation`
  3.7.0 or later.
- **Durable artifacts cite changes and code in forms that survive a rebase** (#219, #150). The
  writing pack's `research-citation-discipline` styleguide gains two principles, each stated once:
  cite a change by PR or issue number, ADR id, release tag or a description of the change, never a
  bare commit SHA (rebases and squashes rewrite SHAs; a SHA is allowed only when necessary and
  marked ephemeral); and cite code by `path::qualname` or a quoted anchor rather than a line range,
  with the command that produced any count. The specify and plan step prompts of the software-dev,
  plan and qa missions and the `adr-drafting-workflow` tactic carry a one-line reminder, and the
  software-dev and plan missions' specify and plan actions now load the styleguide. Durable-fix
  investigations (DIRECTIVE_052 and the `durable-fix-investigation` procedure) now ask for the
  defect site by content anchor instead of `file:line` (#339).
- **Squads check claims first-hand before a ruling** (#150, #176). The `adversarial-squad-deployment`
  procedure has a new step: reproduce a blocker against the current head before calling it
  resolved, and check that a named acceptance test exists and runs before a ruling relies on it.
  Delegates validate by reading code and running existing tests; they do not prototype the change,
  and they cite findings by a quoted anchor or `path::qualname`, not a line number.
  The gate example no longer names a core exception class. In `internal`, an overturned operator
  ruling is posted on the governing issue with the measurement that overturned it.
- **One shared list of AI-writing tells** (#238). The new writing styleguide `ai-writing-tells`
  holds the em-dash, "not just X but Y", intensifier, buzzword, rule-of-three, puffery and
  figure-labelling rules with neutral examples. The documentation mission, its generate and
  validate actions and `comms-cleo` reach it. The internal `report-writing` styleguide now points
  to it instead of keeping its own copy.
- **The work-package lifecycle names the checks core runs on each move** (#291; epic #287, charter
  ADR-0054). Before, only `in_progress -> for_review` named a guard (`spec-kitty-pre-review`).
  Foundation now ships four more built-in guards and declares them where core's status model
  already checks them:
  - `dependency-ready` on the claim (`planned -> claimed`) and the start from `claimed`. A dependency
    counts once it is approved or done, or canceled with a reason an operator recorded; dependencies
    that cannot be read refuse the move;
  - `implementation-ready` beside the pre-review checks on `in_progress -> for_review`;
  - `review-approved` on every move to `approved` and to `done`;
  - `review-ref` on `in_review -> in_progress`, `approved -> in_progress` and the reset from
    `approved`. On `in_review -> in_progress` core's lane check requires the reference on the review
    result, and the recorded move takes it as its review reference when the caller gave none. A
    forced move to `in_progress` must cite one.

  The `start` and `reset` transitions are split into one entry per source lane, so a guard sits
  only on the moves core checks; `blocked -> in_progress`, `in_progress -> planned` and
  `in_review -> planned` stay unguarded. `transition-context-complete` is not declared. No
  built-in guard checks the structured review result core requires on every move out of
  `in_review` on its own, so the moves out of `in_review` other than approve and complete name no
  review-result check. Versioned additively: the foundation lockstep
  3.5.0 and built-in 5.5.0. DIRECTIVE_018 asks for a major bump when a rule tightens so that
  conforming work stops conforming; the operator ruled this change minor on 2026-11-21, because
  the guards state checks core already runs on these moves. **Upgrade:** a client that honours the
  lifecycle now refuses a claim, or a start from `claimed`, with unmet or unreadable dependencies; a
  move to review without complete subtasks and implementation evidence; a move to `approved` or
  `done` without reviewer approval; and a move from `in_review` or `approved` to `in_progress`, or
  from `approved` to `planned`, without a review reference.

- **`/spec-kitty.analyze` reviews the whole planning corpus and product coherence** (#213, #214,
  #247; epic #244). Before, the software-dev `analyze` step read only the spec, the plan, the tasks
  and the WP prompts. Now it also does the following.
  - It reads every artifact the `check-prerequisites` inventory lists (the feature directory itself
    excluded), the `meta.json` creation intent, `occurrence_map.yaml` and the recorded decisions,
    headings first. Pass H (`X` findings, tactic `planning-corpus-consistency`) reports decisions in
    `research.md`, `plan.md` and the recorded decisions that no task implements, gaps between the
    data model, the contracts and the quickstart, and work no artifact grounds. These findings keep
    their normal severity.
  - Pass J (`M` findings, tactic `product-coherence-review`) judges intent drift, the MVP slice, the
    vertical slice, overbuild, lost scenarios, sequencing and grouping. Its findings are capped at
    MEDIUM, so they never block the verdict. The step ends in one `Recommendation:` line (`revise
    spec`, `revise plan`, `revise tasks` or `proceed`); a fixed owner rule picks the artifact to revise.
  - **Findings stay deterministic and single-owner.** Scenario rows that are only context
    (accepted, rejected) no longer become findings; the `Inferred:` label sits in the carrier
    summary and the table cell. Table rows sort by step then id number, and an overflow past 50 rows
    keeps every HIGH and CRITICAL row. A task mapped to nothing stays pass E's `C` finding. A missing
    inventory is reported, never read as "no planning artifacts".
  - **The recommendation follows a fixed owner rule.** Coverage, validation and WP findings go to
    tasks, other findings to the artifact they cite, and every planning artifact other than the spec
    and `meta.json` goes to plan. A ready mission says `proceed` unless a MEDIUM `M` finding exists.
    The report carries exactly one `Recommendation:` line.
  - **The MVP is read, not forced.** `/spec-kitty.tasks` records it in tasks.md's MVP Scope note;
    the split tasks flow generates tasks.md, so a missing note is a LOW finding that cannot force a
    revise. Setup work packages the MVP slice needs are not scaffolding. Editing a planning
    artifact the staleness check does not track still means re-running analyze.

  cave-kitty's `cave-dev` analyze step names the same checks. The analyze step still changes nothing
  but `analysis-report.md`, and the only `finalize-tasks` form it names is `--validate-only`.
  The change is additive (DIRECTIVE_018).
  **Versions:** `foundation`, `writing`, `testing`, `refactoring`, `architecture` and
  `planning-analysis` 3.2.0 → 3.3.0 with the exact pins following, `built-in` 5.2.0 → 5.3.0 and
  `cave-kitty` 2.3.0 → 2.4.0. The `foundation` range in `cave-kitty` tightened from `>=2.0,<4` to
  `>=3.3,<4`, because its fragment now scopes tactics that exist only from foundation 3.3.0.
  **What to do:** nothing in your packs. A consumer that pins `cave-kitty` 2.4.0 needs `foundation`
  3.3.0 or later.
- **Tests as scaffold, with named smells and reference examples** (#216). A new `foundation`
  paradigm, `tests-as-scaffold-not-friction`, holds the why behind `DIRECTIVE_041` (tests protect
  change; false confidence and false friction; the desiderata; a double as a second copy of a
  contract). `DIRECTIVE_041` keeps every rule; it and `DIRECTIVE_054` refine the paradigm.
  Two anti-pattern nodes, "mock owned logic to pin a call contract" and "assert on mock
  interactions", are rejected by the paradigm, 054, the unfake procedure and three `foundation` testing tactics, so
  review can name them. Four reference assets ship: a functional-slicing worked example and a full
  unfake worked example in `foundation`, and the desiderata checklist and the Quad-A skeleton and
  checklist in `testing`. The desiderata live in one place now; Quad-A's skeleton and checklist live in
  the asset and its phases in `quadruple-a-test-format`. The styleguides, including the python, java and typescript conventions, point to the assets.
  `test-boundaries-by-responsibility` gains the slicing heuristics, and `doctrine-daphne` records the
  asset and anti-pattern layout.
- **Test-first works in tracer bullets, and refactoring is green mode** (#154). `tdd-red-green-refactor`
  agrees the test surface first, then one behavior, one failing test and the least code per cycle;
  it names horizontal slicing and tautological expected values. Refactoring is no longer a step of
  the loop: whenever the tests covering the surface are green, `disciplined-refactoring-cycle` applies
  (green mode), and the test-first and bug-fixing surfaces point to it. Bug fixing now commits the fix
  before that tidy-up, which gets a commit of its own. Adapted from mattpocock/skills v1.3.2.
- **Vertical skeleton first, for missions that cross owners** (#147). A new `planning-analysis`
  tactic, `vertical-skeleton-first`, has the plan name the cross-owner spine and land its first
  composed path before second-wave work, with a bounded rule for changes to a consumed transition.
  It loads at the software-dev plan and tasks steps; the plan and tasks guidance ask for the spine,
  and the tasks-outline example is sliced vertically. The directive that would require this order is
  deferred.
- **Honest test measurement on shared machines** (#152). A new `testing` tactic,
  `shared-machine-test-measurement`, caps heavy suites per machine, reports a killed or timed-out run
  or one whose exit status was lost as no measurement (which satisfies no gate), and attributes a red
  by re-running it on the mission's base commit and, where it builds on earlier work packages, on its
  own start commit.
  It loads at the software-dev implement and review steps.
- **Five new glossary terms**: tracer bullet, horizontal slicing, spine, green mode and no
  measurement.
- **Less core residue in two consumer files** (part of #273 and #274). `DIRECTIVE_034` loses its
  provenance comment, and `testing-principles` its core PR, commit and symbol references.
- **Versions**: the lockstep set (`foundation`, `writing`, `testing`, `refactoring`, `architecture`,
  `planning-analysis`) moves to 3.6.0 and `built-in` to 5.6.0; `python` and `java` to 2.3.0,
  `javascript` to 2.2.0, `pack-authoring` to 1.4.0 and `internal` to 4.4.0.
  **What to do:** nothing in your packs. `python`, `java`, `javascript` and `internal` now require
  `testing` 3.6 or later (`>=3.6,<4`), because they point to its new Quad-A asset and measurement
  tactic.
- **Tests may mock only at the responsibility boundary** (#216). A new `foundation` `DIRECTIVE_054`
  holds the allow-list of seams a test may substitute; collaborators the code owns run for real. The
  new `unfake-an-over-mocked-test` procedure turns an over-mocked test into one that does. Both load
  at the implement and review actions and for the implementer, reviewer, generic and qa test-designer
  profiles. Before, the seam lists in the testing tactics and styleguides differed; now they agree
  with the directive.
- **A red that proves the right thing** (#151). `red-first-bug-reproduction` records the failure text,
  inverts a test that pins the defect, and splits a reproduction from its fix with a strict expected
  failure. Before, a red could pass for the wrong reason. `acceptance-test-first` now has each new acceptance test run on the base with its failure text recorded, so an anchor that is red for a missing symbol or an unstaged version bump is caught.
- **Review now fails doubles of owned logic and new change-detector tests** (#216, #209). The
  software-dev review step fails a test double on code the system under test owns, and fails a new
  test that only restates configuration; a touched existing one may be retired once its evidence is
  recorded. It also checks that the cited run or gate exists and exercises the changed configuration. Configuration that encodes security or permission policy is
  exempt from the change-detector check; it takes red-first or a repository-wide policy check.
- **The spec template and the specify prompt carry the evidence labels** (#209). Requirement rows gain
  the `[evidenced-by-run]` delivery label and the `n-a` no-op mark, defined in the
  `acceptance-criteria-non-vacuity` tactic.
- **Two new glossary terms** (#216, #209): "responsibility boundary" and "change-detector test".
- **`internal` carries two worked examples**: a CI workflow for the evidence rule above, and the core
  release-step incident for the mock-boundary rule, which no longer ships in `foundation`. Its `foundation`
  range narrows to `>=3.2,<4`, since its content cites the 3.2 rules.
- **Packs that use the new rules need `foundation` 3.2** (#216, #209, #151). `DIRECTIVE_054` and the narrowed `DIRECTIVE_036` rule say so
  themselves: they bind the tests a change adds or modifies. An existing test that does not conform is
  fixed when a change touches it, or recorded as a follow-up, so existing tests stay conforming and the
  change is additive (DIRECTIVE_018). The bumps are minor and lockstep:
  `foundation`, `writing`, `testing`, `refactoring`, `architecture` and `planning-analysis`
  3.1.0 → 3.2.0, `built-in` 5.1.0 → 5.2.0, `qa` 5.0.0 → 5.1.0 (its `foundation` range narrows to
  `>=3.2,<4`, since it cites `DIRECTIVE_054`), and `internal` 4.1.0 → 4.2.0 (its `foundation` range
  narrows to `>=3.2,<4`). `python` and `drupal` take a minor bump, 2.1.1 → 2.2.0: their `foundation`
  range also narrows to `>=3.2,<4`, since `python-pedro` cites `DIRECTIVE_054` and `drupal-dries`
  cites the carve-out. Narrowing the lower bound within the same major (`qa`, `internal`, `python`,
  `drupal`) is a minor, not a major: the 3.1 combination is superseded, not broken, because the new
  content only adds rules. A `depends_on` that moved to a new major, as in the earlier major-version
  entries, breaks the old combination and is a major. **What to do:** a consumer that pins `foundation` 3.1 must move to 3.2 to take `qa` 5.1, `internal` 4.2, `python` 2.2 or `drupal` 2.2.

- **`/spec-kitty.analyze` checks implementation readiness** (#246, #237, #247; epic #244). The
  software-dev `analyze` step now does three more things before it gives a verdict:
  - It runs `spec-kitty agent mission finalize-tasks --validate-only` and reports what it finds.
    A refusal (unmapped or unknown requirements, `tasks.md` and WP files that don't pair, dependency
    cycles, overlapping ownership between parallel WPs, invalid WP metadata) is CRITICAL. Stale
    finalization is HIGH. The step never runs a writing `finalize-tasks`.
  - It reviews every `tasks/WP*.md` prompt against the WP prompt template the Mission resolves, and
    reports per WP what blocks implementation and what would only improve it.
  - It judges the requirements: testable, solution-free, unambiguous, consistent and complete. It
    reads behavioural requirements against the EARS patterns, audits the scenarios of each user story,
    and writes clarification questions with concrete answer choices. Findings reached by judgement
    are labelled `Inferred:`.

  The report has a fixed section order and fixed finding-id prefixes, so a rerun on unchanged
  artifacts gives the same ids. Two new `foundation` tactics hold the checklists:
  `requirement-quality-ears`, which the specify step also cites when requirements are written, and
  `wp-prompt-readiness-review`. cave-kitty's `cave-dev` analyze step names the same checks. The
  change is additive (DIRECTIVE_018), so the bumps are minor and lockstep, and the exact pins follow:
  `foundation`, `writing`, `testing`, `refactoring`, `architecture` and `planning-analysis`
  3.0.0 → 3.1.0, `built-in` 5.0.0 → 5.1.0, and `cave-kitty` 2.2.2 → 2.3.0.
  **What to do:** nothing in your packs. An agent running analyze needs spec-kitty CLI >= 3.1.0a5,
  where `--validate-only` writes nothing. On an older CLI, or with no CLI, analyze does not run the
  check: it records a HIGH finding, and the verdict is blocked.
- **Three ADRs record decisions that lived only in pull requests and issues** (#295, epic #287).
  ADR 2026-11-19-1 records charter slice B (#241, #242, PR #248): `README.md` is the pack
  document, and `pack.md`, `PROVENANCE.md`, `org-charter.yaml` and `active_charter` are retired.
  ADR 2026-11-19-2 records charter slice F (#285, PRs #289 and #293; charter ADR-0077): step
  contracts fold into steps, steps are linked from mission types, and delegations are scoped.
  ADR 2026-11-19-3 records the pin policy (operator ruling, 2026-11-18): `charter.lock.yaml` pins a
  charter release by default and charter `main` only on demand, superseding the 2026-11-16
  lockstep with `main`. It also records the 2026-11-16 ownership ruling: the charter owns the pack
  logic, core assembles, and pack repositories own the content. No earlier ADR is superseded.
  ADR 2026-11-11-1's existing slice F amendment now points to ADR 2026-11-19-2.
  The vision and the roadmap's Charter pin theme, last changed on 2026-11-18 without their
  `updated:` moving, were verified against the pin policy: the pin moves with charter releases, the
  scheduled job bumps on a release, and both link ADR 2026-11-19-3.
- **A contributor path for outside pack authors** (#296). The new guide
  `docs/guides/contribute-a-pack.md` covers the proposal issue, `pack_id` and `name` identity,
  the local checks and gates, review and landing, and warns that the pack contract still changes
  often. `README.md`, the contributing guide and the guides index link it. The Pack proposal issue
  template asks for the `name` qualifier and the canonical home, and the pull request template
  gains a "New pack" checklist.

- **The packs are checked against charter `main` every night** (#311). `charter-track.yml` gains a
  nightly main track: at 02:23 UTC, apart from the release track's 05:41, it runs the on-demand
  track's checks, the round trip included, against charter `main` built from source. It reports only:
  it never bumps the lock and is not a required check. From `main`, a red run opens or rewrites one
  `charter:main-red` issue naming the charter commit and the failing jobs' errors, and a green run
  closes it; the release track's `charter:release-red` issue is untouched. A dispatch with
  `track: main` runs it on demand. This restores charter ADR-0070's "nightly, non-blocking
  open-packs run against charter `main`", which charter's retired `open-packs-drift.yml` used to run.

- **The bump pull request is opened with `PR_CREATION_TOKEN`** (#314, operator ruling). The
  organization does not let GitHub Actions create pull requests, so the release track's bump job no
  longer depends on that setting. The job's own token, with `contents: write` on that job only, pushes
  the bump branch and its signed commit. The repository secret `PR_CREATION_TOKEN`, a fine-grained PAT
  with Actions and Pull requests read and write and no Contents access, opens the pull request and
  closes a superseded one. Opened that way, the bump pull request runs its own required check, so the
  `validate-packs.yml` dispatch that stood in for it is gone, and so is the optional
  `CHARTER_BUMP_TOKEN`. Without the secret, the bump job fails before it pushes anything, naming it.

- **The charter pin follows charter releases on its own** (#253, epic #287). A daily
  `charter-track.yml` lists the charter's releases and checks the newest `service-v*` release or
  pre-release that is newer than `charter.lock.yaml`. It runs the required check's own jobs with that
  release's jar, checked against its `.sha256` asset, and with `commit` set to the tag's commit. From
  `main` only, a green run opens one bump pull request with the re-derived manifests, digests and pack
  pages; a red run opens one `charter:release-red` issue that names the failing jobs' errors. On
  demand (a dispatch with `track: ref` and `charter_ref`, default `main`, or the `charter:head` label
  on a pull request), the same checks, the round trip included, run against charter source and only
  report. `validate-packs.yml` takes the charter target as `workflow_call` inputs, and
  `scripts/ci/charter_pin.py` resolves and applies one. While a bump pull request is open, the track
  does not check its release again, and it closes a red issue once the lock passes that release. This
  replaces charter's `open-packs-drift.yml`, which spec-kitty/spec-kitty-charter#604 is to retire once this lands.

- **The glossary contexts carry core's docs/context terminology, and "Op" is defined** (#221, #234;
  epic #288). Core's `docs/context/` pages (at core `01e577d`) defined about 290 terms that no
  shipped glossary held. Each of the 297 source terms now has a recorded verdict and reason in
  `kitty-specs/glossary-docs-context-terms-01M7PN2S/research/ledger.yaml`.
  - **foundation** (`spec-kitty-core`, 139 → 295 terms) gains 156 consumer-facing terms: the
    charter, activation and DRG-relation vocabulary, Mission topology, branches, lanes and gates,
    the dossier, decisions and events, the four mission types, and the foundational technology
    terms (API, CLI, UI, Markdown, YAML, JSON, SHA256) that the writing pack's glossary styleguide
    requires. Definitions cite no core source path, test, ADR or issue; where core describes a
    surface the charter retired (the org charter, `required_<kind>`, `activated_glossary_packs`,
    step contracts, `mission-runtime.yaml`), the definition follows the charter.
  - **`op`** (#234) is the dispatched, governed ad-hoc unit of work of DIRECTIVE_053: alias
    `profile invocation`, see also `mission`.
  - **internal** (`spk-internal-glossary`, 12 → 91 terms) gains 79 house terms: core's code
    symbols, architectural test gates and pytest markers (ids ending `-test-marker`), tracker
    labels, product lines, retired hosted vocabulary and the tool-vs-agent naming record.

- **A roadmap in the docs: a new Plans section** (ADR 2026-11-16-1). `docs/plans/roadmap.md` is
  one living page with a section per theme (charter lockstep, pack content quality, doctrine from
  core, catalog shape and publication, docsite and trust). Each section gives the goal it serves,
  quoted from the vision or charter, its horizon (Now, Next or Later), its exit criteria and an
  `Epics:` line; every open epic is named on exactly one. Progress stays in the tracker
  (`DIRECTIVE_044`); rendering it on the docsite is planned in doc-kitty#350.
- **The validator refuses a `specializes_from` cycle among agent profiles** (#286; charter
  ADR-0078 decision 2). `--cross-pack` names each cycle in order (`a -> b -> a`) across all
  packs; the charter refuses one only within the closure it registers. A profile may have
  several parents. Open-packs has no cycle.
- **`implementer-ivan` routes CI work** (#301; companion to core spec-kitty#7697, PR
  spec-kitty#7707). The profile's `domain-keywords` add `ci`, `ci matrix`, `ci pipeline`,
  `github actions`, `github workflow` and `continuous integration`, so core's dispatch router
  sends CI and workflow requests to it. No other profile declares these keywords, and none of
  their tokens is a router stop-word. The change is additive (DIRECTIVE_018), so the bumps are
  minor and lockstep, and the exact pins follow: `foundation` 2.0.0 → 2.1.0, `writing`
  2.0.0 → 2.1.0, `testing`, `refactoring`, `architecture` and `planning-analysis` 2.1.0 → 2.2.0,
  and `built-in` 4.0.0 → 4.1.0.

- **Every mission step is linked from its mission type, every delegation candidate is scoped,
  and foundation has a work-package lifecycle with the pre-review guard** (#285 items 2 to 4;
  charter slice F, ADR-0077). These are additive and valid at the current pin. They prepare the
  pin move, which refuses an unlinked step (`mission_step_unlinked`) and an unscoped candidate
  (`substep_delegation_unscoped`).
  - 26 `mission_type:<t> -requires-> action:<t>/<s>` edges, so each of the six mission types
    links every step and on-demand step: cave-dev 8, qa 7, software-dev 8, research 2,
    documentation 1 (plan was already complete). 23 of their targets get a new `action` node:
    cave-dev 8, qa 7, software-dev 7, research 1.
  - 79 `scope` edges from a step's action to each step-contract delegation candidate that had
    none (80 uses: foundation 47, qa 18, writing 14; writing's targets are `foundation::`).
    `scope` puts the candidate in force for that step's context. The delegation already named
    it, so this is intended.
  - foundation: guard `spec-kitty-pre-review` (`builtin:spec-kitty-pre-review`,
    `on_indeterminate: pass`) and lifecycle `work-package` with core's nine lanes. The guard runs
    on `in_progress -> for_review` (charter ADR-0054 decision 12). The software-dev `review` step
    contract keeps its `gates[]` entry until the fold (#285 item 1) retires the contract.
  - `qa` moves to 3.1.0 and `cave-kitty` to 2.1.0 (additive, DIRECTIVE_018). `foundation` and
    `writing` stay at 1.0.0 for now: six packs pin them exactly, released in lockstep, so their
    bump is left to the operator's call on #285.

- **`pack-authoring` styleguide `doctrine-instruction-voice`** (#275): canonical glossary terms in
  instructions, no unauthorized high-risk operation in an example, and roles instead of one
  project's local values. `pack-authoring` moves to 1.1.0.

- **Every pack has a recorded tree digest** (#194, epic #190; see also #23 and #19;
  [ADR 2026-11-11-2](../architecture/adr/2026-11-11-2-record-a-tree-digest-for-every-pack.md)).
  Each `packs/<name>/` now has a sidecar `packs/<name>.source.yaml`, and the required gate checks
  all of them with `scripts/ci/check-pack-digests.sh` (formerly `check-built-in.sh`), failing on a
  stale, missing or orphan sidecar. `python3 scripts/ci/pack_digest.py --update` restamps them.
  `scripts/ci/built_in_digest.py` stays as a compatibility entry point, and
  `packs/built-in.source.yaml` keeps its path and keys.
  - Release archives now ship each pack's sidecar as `<pack>-vX.Y.Z.source.yaml`.
  - Manifest node guard (residual of #182): `scripts/ci/validate_pack_schemas.py` fails a
    `pack-manifest.yaml` that omits any graph node its pack declares, except actions,
    anti-patterns, templates, mission types and step contracts. An unknown node kind fails closed.
  - For consumers: nothing changes for core. The `.source.yaml` release assets are informational
    and are not core pins. A release now has 3 assets per pack, so check any tooling that counts or
    globs assets. Tags cut before #194 cannot be rebuilt by the current `release_assets.py`; their
    published `.sha256` stays authoritative.
  - For contributors: every pack edit needs `python3 scripts/ci/pack_digest.py --update` in the
    same commit, and the script needs pyyaml. The `check-built-in.sh` wrapper was removed; `built_in_digest.py --check` remains.
    Only git-tracked files are hashed, so `git add` a new file before restamping.
- **`rust` Charter Pack** (`packs/rust/`, #191, epic #190). This is an opt-in org pack with Spec Kitty-authored MIT
  doctrine for any Rust codebase:
  - the `rust-conventions` styleguide: validated newtypes, parsing at the boundary, `thiserror` in
    libraries and `anyhow` at binary edges, money as a decimal or a currency-carrying minor-units
    type and never a float, exhaustive matches, and documented `unsafe`;
  - the `rust-review-checks` toolguide: `cargo fmt`, `clippy -D warnings`, tests, `cargo doc` and
    `cargo deny` / `cargo audit`, cheapest first;
  - the `rust-ruben` implementer profile, which requires the conventions;
  - a `rust` preset.

  It depends on `foundation` and `testing`, and `built-in` does not aggregate it (#73).
  `PROVENANCE.md` records the seed idioms it was re-authored from and how their contradictions
  were resolved.

- **`go` Charter Pack** (`packs/go/`, #192, epic #190). This is an opt-in org pack with Spec Kitty-authored MIT
  doctrine for any Go codebase:
  - the `go-conventions` styleguide: typed constants with a validated parse, errors wrapped with
    `%w` and matched with `errors.Is`/`errors.As`, `context.Context` first, explicit dependencies
    instead of package globals, money never `float64`, `defer` for cleanup, and owned goroutines;
  - the `go-review-checks` toolguide: `gofmt`, `go vet`, staticcheck or golangci-lint,
    `go test -race`, fuzzing and `govulncheck`, cheapest first;
  - the `go-gwen` implementer profile, which requires the conventions;
  - a `go` preset.

  It depends on `foundation` and `testing`, and `built-in` does not aggregate it (#73).
  `PROVENANCE.md` records the seed idioms it was re-authored from and how their contradictions
  were resolved.

- **Manifest-completeness guard** (#182). In a pack that ships a `pack-manifest.yaml`, the pack gate
  now fails when a file-backed doctrine artifact is not a constituent, and names the file. The kinds
  checked are profiles, directives, tactics, procedures, paradigms, styleguides, toolguides, assets,
  glossary packs, skills, guards and lifecycles. The `git-flow` procedure and the
  `execution-lanes` toolguide had shipped unlisted; they are listed now, in `foundation`.
  `scripts/ci/charter_service_check.py` now stages every built-in-level pack and registers org
  packs dependencies first (#73). The nine opt-in bundles carry no manifest, so the guard
  does not cover them, as before for org packs.

- **Every paradigm now states its principles** (#66, charter ADR-0067). All eleven paradigms carry an
  ordered `principles` list of `{name, description}` items in the style of Kent Beck's Test Desiderata,
  explaining why the practices each paradigm brings in belong together. `brownfield-onboarding` is
  ratified: its draft marker is gone and the open question on escalating "document and transfer first,
  then refactor" to a directive is kept. The authoring guide and artefact index now say paradigms should
  state principles.
- **Every pack is validated through the charter service in CI** (charter ADR-0070, #188). A new
  `Charter service validation` job in `validate-packs.yml`, required by `Validate packs gate`, builds
  the charter service at the commit pinned in the new `charter.lock.yaml` (or downloads its release
  jar, checked against `jar_sha256`, once the charter publishes one) and drives it with
  `scripts/ci/charter_service_check.py`: `GET /offering` must compose every pack, every org and
  project pack must register whole, and every pack under `tests/fixtures/invalid/` must be refused
  with the code its new `expected-code` file names. `charter.lock.yaml` is now the one charter pin;
  `validate_pack_schemas.py` reads its schema commit from it and fails closed unless it is a full
  commit. Two fixtures carry `expected-code`: `legacy-shapes` (now with a `pack.yaml`, so it is
  refused for its files, not for a missing descriptor) and the new `unknown-dependency`. The pin is
  charter `main` at `f4acac9`: the packs validate there unchanged, and at the previous schema pin
  (`55c7d82`) the service refuses the registration of `spdd`, whose step enhancements it did not yet model.

- **Every pack now authors a `pack.md` — the charter's pack description — and the generated
  reference pages render it** (#21). The charter contract maps `*/pack.md` to the
  `pack-document` schema and calls it "A pack's description" (charter #260, ADR-0042 decision 8);
  the closed `pack.yaml` descriptor schema declares identity and lineage only, so `pack.md` is
  the description carrier. `scripts/docs/gen_pack_reference.py` now publishes each pack's
  `pack.md` preamble under the page's Purpose heading instead of the "no such field" note
  (a pack without a `pack.md` still falls back to it). `cave-kitty`, `event-driven`, `internal`,
  `qa` and `spdd` gain an authored `pack.md`; `built-in`'s moves its authored/generated note
  under an H2 so its preamble is purely descriptive (its tree digest is re-recorded). The
  authoring guide now documents the `pack.yaml` / `pack.md` / `pack-manifest.yaml` split.

- **Every `plan` mission action now scopes the tactics named by its prompt** (#143, #141). The specify, research, plan and review effective action contexts no longer resolve empty; each receives doctrine through direct `scope` edges in `packs/built-in/action.graph.yaml`, rather than relying on mission-type scope or template edges that are absent from the charter's effective graph. The same orphan adjudication connects deployable-skill authoring to external-agent onboarding and gives the lexical profile a `vocabulary` edge to the Spec Kitty glossary.

- **Agent-profile references to another pack are qualified and guarded** (#119, charter
  ADR-0053 decision 7). The 24 references in `packs/qa/agent_profiles/*` that resolve only in
  `built-in` — 13 `tactic-references`, 6 `styleguide-references`, 1 `toolguide-references` and
  4 `operating-procedures` — are now written `built-in::<id>`; references inside one pack stay
  bare. `validate_pack_schemas.py --cross-pack` now refuses an agent-profile reference that is
  bare but held only by another pack or by no pack, qualified with the profile's own pack
  (references inside one pack stay bare), with a pack outside the referrer's `depends_on`
  closure, or with an id the named pack does not hold — edge ends and profile selection
  fields judged alike, `directive-references` codes included (a directive's code is its id or,
  as built-in cites its own, the number after `DIRECTIVE_` in it).

- **The internal test-quality scanner supports Java/JUnit suites** (#115). One
  asset now discovers and ranks Python/pytest and Java/JUnit 4 or 5 tests,
  including Java weak-oracle and test-smell mappings, git window scans and
  package-based ledgers. Java parsing uses exact, lazily imported tree-sitter
  pins declared in PEP 723 metadata; Python-only scans remain standard-library
  only. The sidecar title, toolguide, assessment procedure and generated pack
  reference state the supported languages.
- **The Java test-quality scanner rejects non-ArchUnit checks, empty AssertJ chains and redundant exception null checks as value assertions** (#172).

- **Cloud-session orchestration rules are binding** (#76). The internal
  `CLOUD_SESSION_ORCHESTRATION` directive makes sibling read-only boundaries,
  orchestrator-mediated writes, blocked-session replacement and just-in-time shared
  numbering required charter content for cloud dispatch and semi-auto delivery.

- **Cloud dispatch now bounds multi-runner fleets** (#106, #76). The internal
  `cloud-session-dispatch` procedure and cloud mode of the `semi-auto` skill set WIP limits,
  staggering and collision rules, environment probes and pin checks, settled dispatch conventions,
  batched decisions, and an orchestrator status record. Runners check tooling before the single
  documented install fallback, keep sibling clones read-only, route `<repo>#TBD-<slug>` drafts back
  through the orchestrator, replace blocked sessions, and reproduce a missing squad as parallel
  profile-loaded lens subagents.

- **Built-in `typescript-conventions` styleguide** (#131). Conventions for TypeScript code: a strict
  type-check gate, naming, named exports, `unknown` over `any`, no unchecked assertions,
  discriminated unions, promise ownership and RxJS stream discipline, with patterns,
  anti-patterns and tooling. Paraphrased from, and checked against, the Google TypeScript Style
  Guide, ts.dev, the TypeScript docs, typescript-eslint, Codewalkers' tooling page and the RxJS
  guide; rules with no source are marked as house rules. Shaped after the penguin-pragmatic-patterns
  primers.

- **Built-in `css-conventions` styleguide** (#131). Conventions for CSS, with the emphasis on media
  types and media queries: intrinsic layout first, mobile-first `min-width` queries, content-driven
  breakpoints in `em`, only the `all`, `screen` and `print` media types, print styles, user-preference
  and input-capability media features, plus naming, specificity and formatting rules. Paraphrased
  from, and checked against, the Google HTML/CSS Style Guide and MDN (media queries, @media,
  printing, user-preference features, container queries, @layer and !important); rules with no
  source are marked as house rules.

- **Built-in `html-conventions` styleguide** (#131). Conventions for HTML: the document skeleton
  and viewport, elements used for their purpose, landmarks, validity, separation of structure,
  presentation and behaviour, alt text, labelled controls, native semantics before ARIA, and
  formatting. Paraphrased from, and checked against, the Google HTML/CSS Style Guide, MDN, W3C
  ARIA in HTML and Using ARIA, the WAI tutorials and the ARIA Authoring Practices; keeping
  optional tags is a stated deviation from Google. It suggests `css-conventions` as its companion.

- **`frontend-freddy` and `node-norris` require their new conventions styleguides** (#131).
  `frontend-freddy` now `requires` `typescript-conventions`, `html-conventions` and
  `css-conventions`; `node-norris` `requires` `typescript-conventions`. The language-profile test
  maps the three languages and exempts only `javascript`, which the #131 ruling left open.

- **`pr:pause-ci` pauses a parked pull request, and `Validate packs gate` is the one required check**
  (#106, ADR 2026-11-01-1). There is no merge queue: in core it duplicated CI runs rather than
  avoiding reruns.
  - `validate-packs.yml`, behind the one required check `Validate packs gate`, also runs the
    generated-pack-page drift check, so two pack changes that drift once combined fail on the push
    to `main`.
  - `main` runs and release runs never cancel each other.
  - On a pull request labelled `pr:pause-ci`, validation is skipped and the gate fails. Adding the
    label cancels the running check, and removing it runs CI again. The gate reads the labels as
    they are now, so a run that started before the label was added cannot pass a paused pull
    request. `release.yml` grants the workflow it calls `pull-requests: read` for that read.
  - `tests/ci/test_workflows.py` checks these properties against the parsed workflows, and that
    every action is pinned to a full commit SHA.
  - The required-check setup is in the contributing guide.

- **Cross-pack checks run over all packs together in `validate-packs.sh`** (follow-up to #102).
  The retired `doctor charter-packs` also judged packs against one another; the schema
  validator only judged each pack alone. `validate_pack_schemas.py --cross-pack` now fails on a
  preset that names an id no pack declares (for example `DIRECTIVE_999`), on a DRG fragment edge
  endpoint that resolves to no node of any pack, and on one `(kind, id)` declared by two packs.
  Core flags a higher layer shadowing a lower one; here each pack is its own layer, so any shared
  id is a collision and there is no sanction list. The check fails closed when no pack declares a
  node. All packs pass; the only violation found was the `example-pack` fixture, whose fragment
  declared no nodes for the directive and tactic its preset and edge name, which now has them.

- **Cross-pack checks run over all packs together in `validate-packs.sh`** (follow-up to #102).
  The retired `doctor charter-packs` also judged packs against one another; the schema
  validator only judged each pack alone. `validate_pack_schemas.py --cross-pack` now fails on a
  preset that names an id no pack declares (for example `DIRECTIVE_999`), on a DRG fragment edge
  endpoint that resolves to no node of any pack, and on one `(kind, id)` declared by two packs.
  Core flags a higher layer shadowing a lower one; here each pack is its own layer, so any shared
  id is a collision and there is no sanction list. The check fails closed when no pack declares a
  node. All packs pass; the only violation found was the `example-pack` fixture, whose fragment
  declared no nodes for the directive and tactic its preset and edge name, which now has them.

- **A `qa` preset activates the qa mission type and its five agent profiles** (#97). A mission
  type names roles, not profiles (charter ADR-0032), so `packs/qa/presets/qa.yaml` is how a
  project puts the QA profiles in force. It is the first preset in the charter's sanitized
  preset shape (ADR-0042: `schema_version`, `id`, item objects). On core up to 4.0.0rc8, which
  reads only the old shape, `spec-kitty charter pack list` and
  `spec-kitty charter activate --pack qa` fail with `PRESET_INVALID` for any project that
  registers the qa pack. Those projects need a core that reads the sanitized shape, or must not
  register qa.
- **Mission steps declare their preconditions** (#99). Where a step needs an earlier step's
  artifact, it lists it under `expected_input_artifacts`, reusing the producer's key: for
  example `plan` needs `spec.md` and `tasks` needs `spec.md` and `plan.md`. An input blocks only
  when its producer marks the output blocking, so qa `review`'s `defect-log.md` does not.
- **Retrospect and research accept prompts, and a software-dev `retrospect` step** (#98). The
  documentation, research and software-dev `retrospect` on-demand steps get a prompt that drives
  `spec-kitty retrospect create`, and research `accept` gets its prompt. The software-dev step
  carries the guidance of the retired `actions/retrospect/index.yaml`.
- **The built-in glossary defines the activation ledger and the current active
  charter** (spec-kitty/spec-kitty#6562). `.kittify/charter/activation.yaml`
  became the single activation authority in core #6496, but the glossary still
  described the old `config.yaml` / `charter.yaml` home and had no term for the
  ledger. Both entries now name the ledger, the `deactivated_<kind>` exclusions
  and the legacy-location caveat for a project not yet on 4.0.0rc8, and the new
  term keeps the Migration Ledger distinction.

- **A vocabulary guard keeps retired names out of every pack** (spec-kitty/spec-kitty#6553).
  Core checks pack content for retired doctrine ids, the renamed `merge` command and the retired
  governing glossary surface, but only over the synced built-in and internal trees and only
  after a pin bump, and this repository had no such check. `scripts/ci/check_vocabulary.py`
  now runs the same rules over every pack in `validate-packs.yml`, with `::error` annotations
  per file and line, and fails when a provenance exemption no longer matches its file. Prose
  where the old command name runs on ("merges", "merged") is not flagged, the same as in core
  (#62). All packs are clean today.

- **Semver releases with a reproducible archive per pack** (#53). Until now this repository
  could only be pinned by a raw commit, with no release notes and a fragile sparse checkout to
  fetch one pack. Pushing a `vX.Y.Z` tag now re-validates the packs and publishes a GitHub
  release with a reproducible `<pack>-vX.Y.Z.tar.gz` and `.sha256` for every pack: `built-in`,
  `internal`, `qa`, `event-driven` and `cave-kitty`. The notes come from the matching changelog
  section, and a release without one fails. The release stays a draft until every archive has
  uploaded. Release tags are never moved or deleted; prereleases are not released.

- **Docsite and README overhaul for the Brain Kitty line.** The README and the docsite now
  describe open packs as the content half of **Brain Kitty**, and show how a pack reaches the
  Spec Kitty CLI: vendored or registered, merged into the **Charter Offering**, activated into
  the **Active Charter**, and served through the charter's entry seams. The landing page is that
  overview. New sections: **Charter artefacts** (the structure of every artefact kind),
  **Organisations** (built-in → org → project tiers, `required_<kind>`, skill namespaces and the
  standard provisionings that ship), **Contracts** (pack, org-charter, preset, manifest and DRG
  files, consumer registration, commands, charter seams), an **architectural overview** and a
  **Glossary**. The nav is reordered with the changelog last, and the site wears an olive Brain
  Kitty colourway over the Spec Kitty theme. Live docs use canonical Charter terminology
  ("doctrine pack" is now "Charter Pack"; the guides moved to `use-a-charter-pack` and
  `author-a-charter-pack`), and links to the retired `Priivacy-ai` organisation now point at
  `spec-kitty`. The site builds on doc-kitty **0.3.0**; the stale `docs/toc.yml` is removed.
- **Published documentation site for the open packs** (#40). `spec-kitty-open-packs` now has a
  browsable, Brain Kitty-branded docs site built with **doc-kitty/Astro** (the same stack as the
  charter site), so anyone adopting a pack has a real home for the material instead of reading
  raw files. It surfaces the existing guides, adds a **packs hub**, and ships
  **generated-from-source per-pack reference** pages — inventory, per-kind counts, validation
  status, and a content checksum derived straight from each pack, kept honest by a CI
  drift gate so the pages can never silently diverge from the packs. A getting-started tutorial
  walks a newcomer through adopting a pack with the `spec-kitty` CLI and a charter. This
  supersedes the earlier MkDocs direction (new ADR
  `2026-10-17-1-doc-kitty-astro-as-docsite-generator`, superseding ADR-1). The site publishes to
  GitHub Pages from `main` once a repo admin turns Pages on (Settings → Pages → Source: GitHub
  Actions).
- **`cave-kitty` Charter Pack** (`packs/cave-kitty/`, #35). A "caveman" communication voice as
  opt-in doctrine: an agent answers outcome-first with filler cut, while every payload (code,
  paths, numbers), every negation, and the user's own words stay exact, and it restores full
  sentences at a cliff edge (destructive or irreversible actions, a confused reader). Ships a
  styleguide (`cave-sty-001-communication`), a directive (`CAVE_001`) that governs the agent's
  output prose only, and a `cave-dev` mission type that re-voices the eight-step `software-dev`
  lifecycle without touching its engineering rigour. Activate the voice on `--type software-dev`
  for a clean token-impact comparison, or run `--type cave-dev` for the re-voiced lifecycle —
  note `--type cave-dev` does not inherit software-dev's `next`-loop WP iteration or guards (a
  CLI-level coupling), so the voice-activation path is the instrument for a token A/B.
- **Stable `Validate packs gate` CI check** (#34). The pack-validation workflow now ends in a
  fixed-name gate job, so branch protection on `main` can require one status check that does not
  rename itself when the pinned `spec-kitty` commit is bumped (the old matrix-leg name carried the
  pin). Require `Validate packs gate` as the protected check.
- **`event-driven` Charter Pack** (`packs/event-driven/`). Event-sourced design as opt-in
  doctrine: an `evd-event-sourced-design` paradigm, six directives (`EVD_001`–`EVD_006`: schema
  version on every event, one canonical writer per stream, immutable past-tense facts,
  producers emit the latest version while consumers declare what they accept, side effects in
  consumers, shared contracts only), four tactics (versioning and upcasting, ports-and-adapters
  event bridge, projection replay, idempotent consumers), an event naming and payload
  styleguide, a glossary, an `event-driven` activation preset, and a worked example after
  Martin Fowler's *Event Sourcing* article set on a Spec Kitty lane board. Links to built-in
  `domain-event-capture`, `event-storming-discovery` and related doctrine rather than restating it.
- **Seeded `built-in/`** (#31). The Spec Kitty consumer built-in pack, byte-identical to core
  `packs/built-in/` at `82fee752`, so core can vendor it from a pinned commit here
  (spec-kitty/spec-kitty#3504). It sits outside `packs/` because CI registers every `packs/*`
  directory as an org pack. `built-in.source.yaml` records the source commit, the tree digest
  and the supported core range, and `scripts/ci/check-built-in.sh` validates the pack and checks
  the digest. Core is still where built-in content is edited until the authoring flip.
- **`qa` Charter Pack** (`packs/qa/`). A `qa` mission type that redefines the seven canonical
  steps in QA terms, eight QA directives (`QA_001`–`QA_008`), test-design tactics, procedures, five
  QA agent profiles, an ISTQB-grounded glossary, and three evidence tools (`qa-result-ingest`,
  `qa-traceability-lint`, `qa-promise-trace-lint`), plus a promise-page → scenario → acceptance CI
  loop. Ported from `spec-kitty/spec-kitty-qa-pack` at `e9ed31c` via `spec-kitty/private-packs`
  PR #1; the ingester now reads the template-mandated body-fenced test cases
  (spec-kitty-qa-pack#5). See `packs/qa/PROVENANCE.md`.
- **Pack validation CI** (#27). `.github/workflows/validate-packs.yml` runs
  `scripts/ci/validate-packs.sh` on every pull request against a pinned spec-kitty commit: it
  validates each pack under `packs/`, loads all packs together in a scratch project with
  `doctor charter-packs`, and requires the fixtures under `tests/fixtures/invalid/` to fail, so the
  gate cannot pass vacuously. It also fails when two packs declare the same id (which
  `doctor charter-packs` only reports), runs every spec-kitty call under a throwaway `HOME`, and
  pins its actions by commit SHA.
- **Repository bootstrap.** Initialized `spec-kitty-open-packs` with `spec-kitty init`
  (Claude Code, Codex, Gemini, Copilot surfaces), MIT license, Code of Conduct, security
  position, and the documentation convention mirrored from Spec Kitty core (`toc.yml` nav skeleton,
  frontmatter, root `CHANGELOG.md` / `CONTRIBUTING.md` symlinks, `.github` artifacts).
- **Documentation scaffold.** Added `docs/guides/` with usage guides (use a pack, compose
  packs) and authoring guides (author, validate, publish a pack).
- **Pack catalog proposal.** Added `docs/packs/catalog-proposal.md` — 16 base packs (incl. a
  `spec-kitty-internal` dogfooding pack) + 4 compound stacks, carved from the current built-in
  doctrine corpus and cross-referenced to the core pack-ecosystem epics
  ([#2466](https://github.com/spec-kitty/spec-kitty/issues/2466),
  [#2467](https://github.com/spec-kitty/spec-kitty/issues/2467)).
- **Tracker seed.** Filed one tracking issue per base pack (open-packs #1–#16) plus a single
  compound-pack epic (#17), with `pack` / `doctrine` / `epic` / `compound-pack` labels.
- **Docsite research & architecture.** Investigated a content-from-code, checksum-tagged docsite
  via a three-lens research squad (feasibility & generator, blockers & core dependencies,
  information architecture) and recorded the outcome under Common Docs structure:
  `docs/research/` (three findings docs), `docs/architecture/` (vision, docsite design), and
  `docs/architecture/adr/` (ADR-1 docsite generator, ADR-2 generated-from-source pack reference,
  ADR-3 build-time checksum tagging, ADR-4 information architecture). Extended `docs/toc.yml`
  with Architecture + Research sections. Decision: **MkDocs Material** — single Python toolchain,
  purpose-built content-from-code plugins, largest OSS ecosystem — with DocFX (consistency-with-core)
  recorded as considered-but-deferred and Hugo rejected; one hand-authored `pack.yaml` is the
  content-from-code prerequisite; generate an interim sha256 content hash pending core verified
  distribution. (ADR-1 revised from an initial DocFX draft following maintainer review.)
- **Docsite tracker tickets.** Opened epic #19 (content-from-code docsite) with scoping children
  #20–#25, cross-referencing core epics
  ([#2314](https://github.com/spec-kitty/spec-kitty/issues/2314) pipeline,
  [#2467](https://github.com/spec-kitty/spec-kitty/issues/2467) manifest,
  [#2471](https://github.com/spec-kitty/spec-kitty/issues/2471) validator,
  [#2539](https://github.com/spec-kitty/spec-kitty/issues/2539) trust). Candidate new **core**
  tickets are drafted for HiC approval only and were **not** filed.
- **A docs freshness gate** (#297; the project charter's "docs freshness" gate). The `Docs site`
  workflow gains a `Docs freshness` job on pull requests. `scripts/docs/check_docs_freshness.py`
  fails an authored page under `docs/` that the pull request adds or changes when its `updated:` is
  missing, older than the author date of the last commit to it, or more than a day later. The
  author date survives a rebase, and paths are read NUL-separated, so non-ASCII names are judged.
  Per the operator's ruling on #297, a pure rename (similarity 100%) and `docs/changelog/` are not
  judged, and a commit trailer `Docs-Freshness-Unchanged: <path>` opts that page out for that
  commit, visibly in history, so a typo fix need not move a date nobody re-verified. Only changed pages are judged, so there is no baseline. Pages carrying `generated:`
  frontmatter are left to the drift gate. An advisory step lists pages past the staleness tiers of
  writing's `docs-freshness-sla` styleguide (guides 90 days, ADRs 365) and this repository's
  choice for other pages (180), and pages dated in the future, skipping `durable`, `superseded` and
  `deprecated` pages. `tests/docs` covers the checker, so it runs under
  the required gate.

### 🔄 Changed

- **The docs site builds on doc-kitty 0.8.2, published as `@open-kitty/doc-toolkit`.** doc-kitty moved to
  the `open-kitty` organization, and GitHub Packages ties an npm scope to its owner, so the toolkit is now
  `@open-kitty/doc-toolkit`. `site/package.json`, `site/.npmrc`, the site's imports and the docs-site workflow
  follow the new name, and `site/package-lock.json` is regenerated. 0.8.2 is 0.8.1 renamed, and 0.8.1 adds
  paged hub listings to 0.8.0. **What to do:** run `npm ci` in `site/` again.

- **The licence names Open Kitty Community as copyright holder.** Spec Kitty, Inc. is shutting down and the
  Open Kitty community takes the project over (operator decision, 2026-12-15). `LICENSE` read
  `Spec Kitty, Inc.`; the MIT grant is unchanged, and contributors keep the copyright in their own contributions.
- **The `frozen-baseline-shrink-only-ratchet` tactic is retitled "Frozen-Baseline Growth Cap" and no longer sets a shrinkage quota.** The identifier is unchanged, so existing references keep resolving. **Before:** every debt category "MUST shrink" by a minimum per major release, with an exit date verified at each release cut. **After:** the tactic separates an adjustable budget (raised with a reason when a list legitimately grows) from a deliberate monotonic restriction, and asks a debt list for an owner and an ending condition; no quota, no release-time check. The internal `spec-kitty-ratchet-cost` tactic is aligned.
- **`DIRECTIVE_043`, `defect-class-construction-gate`, `architectural-gate-non-vacuity` and the `implementer-ivan` profile no longer call every allowlist "shrink-only".** Identifiers are unchanged. **Before:** one phrase, "shrink-only allowlist", covered a list that the same sentence allowed to grow with a justification and a tracker ticket, and the directive checked that "allowlists only shrink or stay across releases". **After:** two lists are named apart. A gate's grandfathered list of existing violations is closed when the gate lands and only loses entries, because that is what keeps the gate non-vacuous; a new violation is fixed, not listed. A list of sanctioned sites, or a count budget, changes by a reviewed edit with a reason, and that is ordinary. The tracker-ticket requirement on growth goes with the growth it governed. **Stricter for one list:** a grandfathered list could grow with a justification comment and a tracker ticket; adding a new violation to it is now non-compliant with `DIRECTIVE_043` (`required`), so a consumer whose grandfathered list grew that way fixes each new violation instead of listing it. No quota, no deadline, no new check. The internal `spec-kitty-gate-non-vacuity-exemplar` tactic follows the renamed third element.
- **The remaining "shrink-only" wording in `packs/testing` and `packs/internal` uses the same distinction.** In testing: the `testing-principles` styleguide's principle and pattern "Shrink-only count ratchets are sanctioned" is renamed "Count ratchets are sanctioned when growth is deliberate" (it always allowed an approved new entry), and `test-desiderata-and-boundaries` and `development-assist-test-cleanup` call a frozen list of legacy hits a closed baseline or census that only loses entries. In internal: `test-suite-quality-assessment` is retitled "(static triage, domain squads, closed-baseline follow-through)", and `semi-auto-delivery` and the README follow. Identifiers are unchanged.
- **Role separation is a means of assurance chosen in proportion, not a mandated different session**
  (the Architect's proportionate-review definition, 2026-12-13).
  - **Separation in proportion:** the `reviewer-implementer-role-separation` tactic keeps production, assessment
    and acceptance apart in proportion to the work's consequence. A different agent, session or human reviewer
    is one means among several, preferred for consequential work, and not required merely to satisfy an
    independence label.
  - **Renamed step:** "Do not review your own implementation" becomes "Do not accept your own implementation
    unexamined". An agent continuing into review switches to the reviewer role and derives its verdict from
    the evidence: rerunning, reproducing, challenging.
  - **Kept:** never forge or self-certify an `approved` artifact, and switch the role before handoff.

  No relation or enforcement changed.
- **The TDD and ATDD tactics state the medium they pertain to** (Open Book C, from E8's practical-use run).
  - `tdd-red-green-refactor` pertains to source code. Its red-green cycle drives production code; quickstart
    017 scopes it to executable code; and configuration and glue take `DIRECTIVE_034`'s evidence rule instead.
  - `acceptance-test-first` pertains to source code and machine output, as `DIRECTIVE_034` does. Its own step
    covers configuration and glue work through `[evidenced-by-run]`.

  Both are a boundary of the practice, not a typical application (the #394 principle): neither can be applied
  to prose. Until now they were served unconditioned on prose undertakings. No step, relation or force changed.

- **Recovered source guidance, recorded without changing force** (Open Book workstream B).
  - `DIRECTIVE_047` adds two mitigations stated by its upstream directive, quickstart 022: split a document
    whose reader groups diverge too far, and signpost the sections of a multi-persona document.
  - The `python-supply-chain` toolguide states, as considerations, the hazard its own guide names:
    dependency confusion through `--extra-index-url` or several indexes, and its mitigation.
  - `DIRECTIVE_039` restores "environmental forces" in its suitability paragraph. A landing pass had dropped
    it without a ruling, and the decision on #371-a was to keep the term.
  - The authoring guide tells adopters to establish every value a project works in. A request outside the
    established set reads as undetermined, not applicable.

  No obligation, enforcement, condition or relation changed.
- **Six anti-pattern remedy quotes keep the context their procedure step gives them** (Open Book workstream B).
  An audit of all 51 quoted remedies found every quote verbatim. In six, the quote omitted a sentence that the
  quoted text depends on, or that carries the rule:
  - `no-domain-expert-validation` now keeps "Do not proceed to aggregate design with an unvalidated event set";
  - `multiple-active-state-labels` now quotes the one-category, one-state rule itself;
  - `arming-auto-merge-before-the-fix-is-complete` now says that merging is the operator's decision and that
    the default is not to arm;
  - `reviewing-the-wrong-tree` now names the review target's ref before the "also";
  - `setting-priority-p0-silently` drops a dangling "First,";
  - `batch-questioning` now quotes the whole one-branch-at-a-time step.

  Each quote is still verbatim from its step. No procedure, edge, severity or obligation changed.

- **Review independence is described by the review performed, not by who ran it** (Architect's ruling,
  2026-12-13). Independence is a characteristic of an assessment and its relationship to the work, not of the reviewer.
  - `DIRECTIVE_046`, `DIRECTIVE_056` and the `reviewer-implementer-role-separation` tactic no longer equate
    independence with a different model, profile or session. A PR or review report describes the review actually
    performed (what it derived from evidence, reproduced or challenged) and discloses limitations that materially
    affect confidence; no different model, profile or session is required merely to satisfy the label.
  - The tactic's step "State the review's actual independence" becomes "State the review actually performed", and
    adds that a separately reproduced behavioural result is useful corroboration even when the same model family
    ran both.
  - `mission-wrap-up-sequence` and the anti-pattern that quotes it follow.
  - The foundation glossary adds `review independence`.

  No obligation, enforcement level, gate or relation changed.

- **The docs site builds on doc-kitty 0.8.0** (#395; doc-kitty v0.8.0). `site/` moves from
  `@spec-kitty/doc-toolkit` 0.3.0 to 0.8.0, with its peers Astro 7, Starlight 0.42 and
  `@astrojs/markdown-remark` 7, and Node 22.22 or later; `site/package-lock.json` is regenerated. The site
  builds the same 66 pages at the same addresses. The frontmatter gate requires `kind` on every page since
  0.5.0, so the 45 authored pages that had none now carry one: `Hub` on the section indexes (which now also
  list their child pages as cards), `ADR`, `Changelog`, `Glossary`, `Tutorial`, `How-To`, `Explanation`,
  `Planning` or `Reference` on the rest. The home page is an `Explanation`, so it keeps its own section
  table without a partial card list. No page's content changed, and [Contributing](../guides/contributing.md)
  now lists `kind`. **What to do:** run `npm ci` in `site/` again, on Node 22.22 or later, and give every new
  docs page a `kind`.
- **Seven tactics imported from Penguin Pragmatic Patterns name their source** (open-packs content review 2026-12,
  §6.2 and §6.3 item 5). Core's import ledgers (`spec-kitty/spec-kitty@623057f97`,
  `src/doctrine/_reference/penguin-pragmatic-patterns/`) record where these came from, but that record stayed in
  core. Each tactic's `notes` now carries one provenance line naming:
  - the article and the ledger;
  - the adaptation intent the ledger records, in quotation marks;
  - the public repository path, saying plainly that the imported revision is not established;
  - the published URL, where one resolves.

  The seven are `ammerse-impact-analysis`, `avoid-gold-plating`, `connascence-analysis`, `eisenhower-prioritisation`,
  `easy-to-change`, `premortem-risk-identification` and `safe-to-fail-experiment`. No rule changed.
- **1 writing anti-pattern quotes its remedy from the procedure that names it** (open-packs content
  review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
- **5 testing anti-patterns quote their remedy from the procedure that names them** (open-packs content
  review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
- **One version restamp for the batch #383, #384, #386 and #396.** Those four landed as wording changes without
  their own version bumps; this entry carries the versions for all of them.
  - **Versions** (DIRECTIVE_018, patch; no id added, removed or renamed). The lockstep set (`foundation`, `writing`,
    `testing`, `refactoring`, `architecture`, `planning-analysis`) moves 3.12.3 → 3.12.4 and `built-in`
    5.12.3 → 5.12.4 with its exact pins; `internal` 4.7.1 → 4.7.2 (#396).
    **What to do:** nothing.
- **One version restamp for the batch #376, #387, #388, #375, #380, #381 and #373.** Those seven landed as wording
  changes without their own version bumps; this entry carries the versions for all of them.
  - **Versions** (DIRECTIVE_018, patch; no id added, removed or renamed). The lockstep set (`foundation`, `writing`,
    `testing`, `refactoring`, `architecture`, `planning-analysis`) moves 3.12.2 → 3.12.3 and `built-in`
    5.12.2 → 5.12.3 with its exact pins; `python` 2.5.0 → 2.5.1 and `pack-authoring` 1.5.0 → 1.5.1 (#373).
    **What to do:** nothing.
- **Four agent profiles and one tactic name the missing-command remedy they mirror, instead of "Rule 3"** (#373;
  open-packs content review 2026-12, §2.4). `implementer-ivan`, `python-pedro`, `architect-alphonso`,
  `doctrine-daphne` and the `canonical-source-unification` tactic pointed to "Rule 3's missing-command remedy". That
  rule was numbered in DIRECTIVE_044's former inline procedures, which have since moved to procedure
  `canonical-source-discipline` (step "Treat a missing command as a gap"), so the reference no longer resolved. Each
  one now names DIRECTIVE_044 and that step. No rule changed.
- **12 foundation anti-patterns quote their remedy from the procedure that names them** (#381; open-packs
  content review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
- **8 planning-analysis anti-patterns quote their remedy from the procedure that names them** (#380; open-packs content
  review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
- **Seven refactoring anti-patterns name the tactic that remedies them** (#375; open-packs content review 2026-12, §6.2 C
  and §6.3 item 1). The remedy was recorded only in each anti-pattern's `rejects` edge `reason` in
  `packs/refactoring/drg/fragment.yaml`. That reason's first clause, for example "Move Method rejects the Feature
  Envy smell", is now appended verbatim to each `description`, with the tactic id. The seven are
  `big-bang-rewrite`, `feature-envy`, `global-data`, `implicit-concept`, `misplaced-field`,
  `repeated-switches-on-state` and `unencapsulated-record`. No severity, edge or obligation changed.
- **Quadruple-A states its relation to its Pragmatic Penguin Patterns source and restores clean-up;
  DIRECTIVE_047 states importance instead of force** (#388; Operation Enlightened Kitty E3; findings R-E3-2 and R-E3-4, settled within remit).
  - `testing` styleguide `quadruple-a-test-format`: a principle names the Quadruple-A in Pragmatic
    Penguin Patterns (Arrange, Act, Assert, After) and how this styleguide differs (the assumption check is a
    phase), and a pattern restores the clean-up guidance its After phase carried.
    The four phases this styleguide names are unchanged.
  - `writing` directive DIRECTIVE_047: the integrity rule "incomplete, not merely stylistically weak" claimed
    more force than the directive's `advisory` default (ADR 2026-11-18-1: prose never restates force); it now
    states what naming the audience prevents, in the directive's own words. The enforcement default is unchanged.
- **The `zombies-tdd` tactic credits its source** (#387; open-packs content review 2026-12, §6.3 item 5). Core's import ledger
  (`spec-kitty/spec-kitty@623057f97`, `src/doctrine/_reference/example-zombies/candidates/zombies-tdd.import.yaml`)
  records the tactic as adopted from James Grenning's article "TDD Guided by ZOMBIES" (the ledger titles it "ZOMBIES
  TDD"). The tactic did not say so. Its `notes` now
  names the article, its URL, the ledger and the adaptation intent the ledger records. No rule changed.
- **`mock-owned-logic-to-pin-a-call-contract` names its remedy** (#376; open-packs content review 2026-12, §6.2 C). The
  remedy was only in the `rejects` edge `reason` from procedure `unfake-an-over-mocked-test`
  (`packs/foundation/procedure.graph.yaml`). It is now appended to the anti-pattern's `description` in the edge's
  words, with "The procedure" replaced by the procedure's id. No severity, edge or obligation changed.
- **Artefacts imported from the upstream quickstart name their source again** (#374; open-packs content review
  2026-12, §6.2 and §6.3 item 5). The record of where this doctrine came from stayed in core's import ledgers
  (`spec-kitty/spec-kitty@623057f97`, `src/doctrine/_reference/quickstart-agent-augmented-development/`), so this
  repository had none. Twelve artefacts now carry one provenance line naming the upstream file in
  `sddevelopment-be/quickstart_agent-augmented-development` (at `141d273`), the ledger, and the adaptation intent
  the ledger records, in quotation marks:
  - in `intent`: DIRECTIVE_031 and DIRECTIVE_032;
  - in `notes`: nine tactics and procedure `test-first-bug-fixing`.

  The `python-pedro` profile, the `python-conventions` styleguide and the `python-review-checks` toolguide have no
  non-normative field to carry such a line, so they are left as they are. No rule changed.
  Versions (DIRECTIVE_018, patch: wording only): the lockstep set moves 3.12.1 → 3.12.2 and `built-in`
  5.12.1 → 5.12.2 with its exact pins.
- **Test-first reads as a default, not an absolute** (#367; follow-up to #365). `DIRECTIVE_034`'s intent now
  opens with what its rules already said (applying `DIRECTIVE_056`): test-first is the default practice where
  it gives useful feedback, design discovery or defect reproduction, and the commit or PR reports the
  development sequence as it actually happened. Its rules do not change. The agent profiles that still
  restated test-first as absolute follow: the `DIRECTIVE_034` rationales of `java-jenny`, `python-pedro`,
  `drupal-dries`, `frontend-freddy` and `node-norris`; the "tests before production code" lines in the
  self-descriptions of `go-gwen`, `rust-ruben`, `python-pedro`, `node-norris` and `frontend-freddy`; the
  ATDD/TDD lines of `java-jenny` and `drupal-dries`; the purpose lines of `go-gwen` and `rust-ruben`; and the
  "with tests first" use cases of `python-pedro`, `java-jenny`, `node-norris` and `frontend-freddy`.
  `DIRECTIVE_046`'s intent likewise opens by requiring the PR to state each review's actual
  independence (who ran it and what it was independent of); its rules are unchanged.
  - **Versions** (DIRECTIVE_018, minor; no id removed or renamed). The lockstep set moves 3.10.4 → 3.11.0
    and `built-in` 5.10.4 → 5.11.0 with its exact pins; `drupal` 2.3.0 → 2.4.0, `go` 1.2.0 → 1.3.0,
    `java` 2.4.0 → 2.5.0, `javascript` 2.3.0 → 2.4.0, `python` 2.4.0 → 2.5.0, `rust` 1.2.0 → 1.3.0.
    **What to do:** nothing.

- **Mission step prompts ask the Charter for guidance instead of naming one consumer's command** (#392;
  see charter #719). 29 step prompts and guidelines and one template in the
  `foundation`, `qa`, `writing` and `cave-kitty` missions told the agent to run `spec-kitty charter context`. They
  now say what to load ("Load the step's governance for this action from your Charter", "fetch it from your Charter")
  and keep the Spec Kitty command as the example ("with Spec Kitty: `…`"), so an organisation consuming Charter
  without Spec Kitty reads how to load guidance in terms it can follow; workflow commands only Spec Kitty provides
  (such as `--mission <handle>` or `retrospect create`) are unchanged. The fetch-command lists of the implement and review prompts say
  they are shown in Spec Kitty's form. The `internal` pack (Spec Kitty's own) and pack READMEs keep the command;
  the mission types' `command:` fields (plan, research, software-dev, qa, documentation) are workflow definitions and
  are left unchanged. No guidance, obligation or step changed.
  - **Versions** (DIRECTIVE_018, patch; no id added, removed or renamed). The lockstep set moves 3.12.0 → 3.12.1
    and `built-in` 5.12.0 → 5.12.1 with its exact pins. **What to do:** nothing.

- **Small changes no longer have to pass a 5-of-7 permission gate before adding structure** (#390).
  avoid-gold-plating's evidence checklist is a prompt for judgement again, scoped to architectural changes. The seven questions come from the
  quickstart doctrine's Locality of Change directive, which read "Use this checklist before proposing architectural
  changes … If 5+ boxes cannot be checked, pause and reassess the problem framing". On the way to this pack the
  checklist had become a permission gate ("Proceed with the added complexity only if 5+ of these 7 apply", "Apply
  this gate to small additions too") that easy-to-change and boring-code-review cited as "the single owned threshold".
  The tactic step now takes back the upstream register, scope and rationale ("Don't add complexity to solve problems
  that don't exist"); recording follows DIRECTIVE_003 for material decisions. easy-to-change, boring-code-review
  and the deepening-opportunity-assessment relation point to it as a reflection, and they stop calling it the
  "evidence-gate checklist", a name too close to the foundation glossary's *Evidence gate* (the commands that turn a
  Mission's status into a durable verdict). Question (6) asks whether the pattern is left to emerge, so that every
  question reads with "yes" as the good answer, as the upstream "Emergence Respected" label intends.
  - **Versions** (DIRECTIVE_018, patch; no id added, removed or renamed). The lockstep set moves 3.11.1 → 3.11.2
    and `built-in` 5.11.1 → 5.11.2 with its exact pins. **What to do:** nothing.

- **Agents no longer stop for a confirmation exchange that DIRECTIVE_032 never needed** (#391). Before, Conceptual
  Alignment told an agent to confirm every key term with the requester and gave no case where it could go ahead.
  Now three `explicit_allowances` say when it may: a key term with its established glossary meaning, or a complete
  and unambiguous task, needs no confirmation exchange (the agent still states its reading of the most
  domain-specific term); details left to the agent's judgement and minor stylistic terms are decided and the
  reading recorded; and when the requester waives the question or cannot answer in time, the agent states its assumption and its
  consequence, proceeds, and asks for confirmation at the first opportunity. An ambiguity that changes scope, data
  or an external contract still waits or is referred. The first two allowances follow the upstream quickstart
  doctrine, where 038 "Ensure Conceptual Alignment" sits beside 023 "Clarification Before Execution": 023 grades
  MUST and MAY ask, and lists "Should NOT Request Clarification When:" with "Minor stylistic preferences are
  unspecified (follow project conventions)", "Implementation details are left to agent's judgment" and "Prompt is
  complete and unambiguous". The third adapts 023's "Proposed Assumptions (if you must proceed)" and its waived-
  clarification steps; it goes further than 023, which tells an agent whose requester does not respond to wait and
  escalate, so it is limited to ambiguities that are not consequential. Integrity rules 1 and 3 and the second
  validation criterion now defer to the allowances; the `required` default is unchanged.
  - **Versions** (DIRECTIVE_018, patch; no id added, removed or renamed). The lockstep set moves 3.11.0 → 3.11.1
    and `built-in` 5.11.0 → 5.11.1 with its exact pins. **What to do:** nothing.

- **Six architecture anti-patterns name their remedy in the artifact** (#372; open-packs content review 2026-12, §6.2 C
  and §6.3 item 1). The remedies were written down only outside the anti-pattern files: three in the `rejects`
  edge `reason` from `paradigm:c4-incremental-detail-modeling`, and three in the steps of procedure
  `event-storming-discovery`. A reader of the files alone never saw them. Each `description` now ends with the
  remedy as its source states it, quoted rather than reworded:
  - `big-upfront-design`, `code-is-the-documentation` and `single-diagram-architecture` (from the edge reasons);
  - `scope-creep`, `no-domain-expert-validation` and `premature-structure` (from the procedure).

  No severity, edge or obligation changed.
- **DIRECTIVE_039 and DIRECTIVE_055 say what they suit, apart from what they oblige** (#371; open-packs content review
  2026-12, §2.1 and §3.1). Each `intent` gains a suitability paragraph:
  - 039 is a persona and value bundle for teams whose agents over-produce code;
  - 055 is a product-family contract for teams with collectors and peer compatibility checks.

  Each paragraph also says which teams the directive does not suit.

  Both paragraphs separate that suitability from activation, which is the adopter's choice, and from scope and
  enforcement, which bind wherever the directive is active. Neither directive's scope, rules, validation
  criteria or enforcement changed.
- **18 internal anti-patterns quote their remedy from the procedure that names them** (#385; open-packs content
  review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
  `internal` moves 4.7.0 → 4.7.1 (patch: wording only).
- **One qa anti-pattern quotes its remedy from the procedure that names it** (#382; open-packs content
  review 2026-12, §6.2 C and §6.3 item 1). When the anti-patterns moved into their own files, the remedy stayed in
  the owning procedure's steps, so the anti-pattern file alone did not say what to do instead. Each `description`
  now ends with that remedy, quoted verbatim and attributed to its procedure and step. Anti-patterns whose
  procedure gives no specific remedy, or where a quote would repeat the description or read wrongly on its own,
  are listed in the pull request and left as they are. No severity, edge or obligation changed.
  `quality-assurance` moves 5.3.0 → 5.3.1 (patch: wording only).
- **Test-first guidance now says when a test is the wrong evidence, and reaches the places it is needed**
  (#389). Before, an agent could read DIRECTIVE_034 as asking for a new test on every refactor or documentation edit,
  which produces change-detector tests. DIRECTIVE_034's scope excluded behavior-preserving refactors and documentation only by naming "refactoring that changes
  observable output"; the upstream quickstart TDD directive implied it (TDD covers "all executable code", and "Tests
  must remain green throughout refactoring"). The scope now says it outright: a refactor's evidence is
  the green suite, a documentation change's is its own checks and review, and a test asserting a structure was
  removed or a document contains its own text is a change detector. When unsure whether a change preserves behavior, 034's second integrity rule still applies.
  - New relations: DIRECTIVE_034 and DISCIPLINED_REFACTORING `require` DIRECTIVE_056, so the
    counterweight travels with them; DISCIPLINED_REFACTORING, DIRECTIVE_037 and DIRECTIVE_042 `suggest` the
    non-vacuity tactic.
  - New `testing` anti-patterns: `asserting-a-refactors-structural-change` and `self-confirming-documentation-test`,
    rejected by `testing-principles`.
  - No enforcement level, allowance or validation criterion changed.
  - **Versions** (DIRECTIVE_018, minor; two ids added, none removed or renamed). The lockstep set moves 3.11.2 → 3.12.0 and
    `built-in` 5.11.2 → 5.12.0 with its exact pins. **What to do:** nothing.

- **The release bump keeps its tokens away from the release it reads, and checks where the jars came from**
  (#310; epic #287).
  - **Token scope.** The charter track now re-derives the packs in a job of its own, `derive`, which has no
    write token and no secret, and exposes no token to the pin tooling. The `bump` job holds the tokens and
    runs no repository code. It accepts only the files a bump writes, refuses any other path before it
    pushes, requires the lock to pin exactly the release, commit and digests that were checked, and builds
    the commit request itself.
  - **Release provenance.** Before a bump, both jars of the release (the service jar and pack-check) are
    downloaded again:
    - a jar that is not the file the pin names stops the bump;
    - each jar's build attestation is verified against the charter's release workflow and the tag. A missing
      or failing attestation, or a jar that cannot be downloaded again, only warns (operator ruling): the bump
      pull request is opened anyway and says, per jar, whether it was verified.
  - **The accepted stray-file gap** (#331, operator ruling 2026-11-21). An unmodelled stray file (`notes.txt`, a
    log) still fails through pack-check's round trip. This repository does not override that verdict, and
    tests now pin it against the pinned pack-check. The charter fix, spec-kitty-charter#631, is merged on
    charter `main` but in no release yet: only Markdown notes may stay in a pack until a release carries it and
    the pin moves to it.
  - **The manifest mirror's edge cases are pinned** (#262). The derived manifest leaves out what a link
    reaches, as the charter's walk does: measured on Python 3.11 to 3.13, it never followed links, and a test
    now holds it there. A test also checks that a manifest listing an entry twice that the pack does not hold
    is worded as the charter words it, and a derive that writes nothing fails its test.
  - **The self-binding vocabulary check is more precise** (#304). Ordinary prose such as "mandatory reading",
    "required by the charter", "the advisory context menu" or "makes rules binding at startup" is no longer
    flagged, including when a line wraps after the level word. Claims of a directive's level are caught in more
    forms: an adverb before the level, a version spelled out, a plural subject, a hyphenated "-only", and
    "non-blocking". Markdown emphasis and list items are taken into account, and the message is shorter.

- **A stray Markdown note in a pack warns, it no longer fails** (operator ruling R34, #331). Authors may keep Markdown notes
  in a pack, and the charter service ignores them (`file_not_held`, charter #549 ruling 4).
  - **Schema pass.** An ignored file other than a `README.md` note (a `notes.md`, an orphan skill body) is now
    warned as `file_not_held` instead of failing as `not_held`. `README.md` notes are still carried silently.
  - **Service check.** Every file a registration leaves out is a notice. Only a file the mirror takes for held
    content still fails, because that means the mirror has drifted from the pin.
  - **Misspelled companions are annotated** (operator ruling R38). The schema pass is a linter here, never a gate:
    - An artifact whose `*_path` names a missing file is annotated *Missing companion*, which also catches a stem
      typo that still matches a rule.
    - A stray file that looks like a misnamed companion is annotated with the companion it was probably meant to be.
      Two signals: a near-named file beside a missing `*_path` target, and a suffix close to a companion suffix
      (for example `implement.promt.md` or `x.gudie.md`). A suffix of five letters or fewer allows one inserted,
      dropped or swapped letter, so ordinary words such as `still.md` are not flagged.
    - A reference that cannot be resolved (an overlong name, a NUL byte) is skipped, never a crash.
    - pack-check still fails such a pack, because the named companion is missing.
  - **Still red: an unmodelled stray file** (`notes.txt`, a log). The pinned pack-check's round trip refuses it as
    `round_trip_red`, and #331 records the decision this needs.
  - **Unchanged.** `requiredNotHeld` and the required floor stay until spec-kitty-charter#629 (#330). The
    stale-manifest-hash check stays as the fast pre-check, although pack-check catches the case
    (spec-kitty-charter#630).

- **Common Docs teaches doc-kitty frontmatter** (#240, #274). The `common-docs` styleguide,
  DIRECTIVE_042, the `common-docs-write` and `common-docs-scaffold` tactics, the
  `common-docs-page-authoring` and `declare-page-audience` procedures, the documentation mission's
  Divio templates and the internal docs procedures now recommend `related:` as page slugs (or `ref` and `note`),
  links outside the docs tree under `external_references:`, and `audience:` as a list of `profile`
  and `guidance_text` entries. Repo-relative `.md` paths are named only as the legacy form. ADR era
  folders are optional, and the examples no longer use Spec Kitty's own pages, ADR eras or counts.
- **Versions** (DIRECTIVE_018, minor): the foundation lockstep set 3.4.0, built-in 5.4.0, internal
  4.3.0 (its writing range is now `>=3.4,<4`), qa 5.2.0.
- **Every pack is gated on the charter's pack-check, from the pinned release** (#252, #308; epic #287).
  The lock moves from a bare charter commit (`33f3ad4`, the commit of `service-v0.1.0-rc.2`) to the release
  pin `service-v0.1.0-rc.3`, commit `cb9b154`. It is the first release that ships `pack-check-<version>.jar`.
  `charter.lock.yaml` gains `pack_check_sha256`, set with `release_tag` and `jar_sha256`. The manifests,
  digests and pack pages re-derive byte-identical at rc.3.
  - **What runs.** `Charter service validation` downloads the release's pack-check jar and refuses any digest
    but the pinned one (`charter_pack_check_jar.sh`; on a main pin it builds the jar from `commit`). It then
    runs `--round-trip` over every pack and valid fixture (`charter_pack_check.py`). The report is the
    `charter-pack-check-report` artifact.
  - **What fails it.** Any exit but 0 fails the gate, and that includes **exit 2**. Both jar scripts, the
    service jar's and pack-check's, check that the release tag points at the lock's `commit`, and a failed,
    partial or mismatched download leaves no jar behind. rc.3 crashes with exit 2,
    and no report, on a malformed `pack_version` (spec-kitty-charter#624). That is a failure of the gate, never
    an infrastructure skip. Also failing: a warning other than `file_not_held` (or one the gate cannot read),
    a report with a key the gate does not read, a check that was skipped, a pack left out of the verdict, and a directory under `packs/` without a `pack.yaml`.
  - **Non-vacuity.** Every invalid fixture must be refused as a new `pack-check:` line in its `expected-code`
    says. New fixture `malformed-pack-version`: the schema pass accepts it, the service refuses it
    (`pack_version_invalid`), and pack-check is expected to crash (`pack-check: failed`, which matches only
    that crash: exit 2, no report, an internal error naming `pack_version`). Once #624 lands,
    that line stops matching; change only that line to name the real code.
  - **Retired:** the charter's `driftTest`, built from the pinned source with Gradle (`charter_drift_test.sh`).
    pack-check runs the same production round trip under the same rule, and the gate keeps driftTest's
    strictness on load warnings. A release pin no longer builds anything, so Gradle is set up only for a main pin.
  - **Kept, because pack-check rc.3 is weaker here.** Each case was measured with `--round-trip`, as the gate
    runs it, and pack-check exits 0 on all three:
    - The schema pass's stray-file rule (#249): an ignored file other than a `README.md` note. pack-check only
      warns `file_not_held`. (Since relaxed: under R34 the schema pass warns too; see the entry above.)
    - `requiredNotHeld` and the required floor: a preset `must_have` item no pack of the closure holds.
    - The preset id check: an id no pack declares.

    Its port of `PackFileKind.classify` stays too: the manifest derivation and the stray-file rule use it. The
    stale-manifest-hash check stays as the fast pre-check, although pack-check refuses that case
    (`round_trip_red`).
  - **The release track carries both digests.** `charter-track.yml` resolves and bumps `pack_check_sha256` too.
    A release without a pack-check asset cannot resolve. The bump pull request tells its reviewer to
    confirm both digests against the release page, because they come from the release's own assets.

- **Red-first where it earns lasting value** (#209). `DIRECTIVE_034` now requires red-first for product
  logic, gate and classifier scripts, invariants, and security or permission policy. For configuration
  and glue work, a recorded real run or an existing gate is the evidence, labelled
  `[evidenced-by-run]`, and delivery asks the long-term-value question. The evidence must exist and
  run the changed configuration itself (the new or edited job, step or setting executes in it, visible
  in the run's log); a run of other jobs on the same change does not count. Red-first work with no failing-first test does not conform, whatever evidence
  it names, and a doubtful change counts as carrying lasting regression risk. A justified skip still
  exists: skipping red-first for behavior with that risk needs an explicit justification in the
  commit or PR, and the carve-out for configuration and glue work is not a skip. Security or permission configuration
  that takes a policy check instead of a test needs a recorded red: the check must fail on a
  configuration that violates the policy. Review flags new tests that only restate configuration as
  waste and checks that the cited evidence exists.
  `DIRECTIVE_041` lets a change detector retire once its evidence is recorded. Before, the doctrine
  asked for a failing test ahead of every production change.
- **`DIRECTIVE_036` defers to `DIRECTIVE_054` for where substitutes sit** (#216). Before, the two
  directives could read as giving different answers on which seams a test may substitute. `DIRECTIVE_054` also judges a seam by what sits behind it, not by the transport: a test cannot stub an HTTP call to a sibling service of its own bounded context.
- **Missions here use `packs/` as their workspace** (found by the mission for #246).
  `.kittify/config.yaml` maps `project.path_conventions.workspace` to `packs/`. Software-dev
  missions change pack content and there is no `src/`, so without the remap `spec-kitty agent
  mission accept` refused every one of them with "expects workspace path: src/ (not found)". The
  remap is project-wide: it applies to every mission type that declares `workspace`. Research
  missions now look for `packs/` instead of `research/` (accept then checks
  `<deliverables>/packs/`, so a research mission here will likely need its own fix); documentation
  missions check `packs/` instead of `docs/` for their workspace, while their `documentation: docs/`
  key still checks `docs/`; plan missions check `packs/` instead of `docs/`, which is harmless. This
  is an operator trade-off until the CLI offers per-mission-type overrides (spec-kitty/spec-kitty#7748).
  Repository tooling only; no pack changes.
- **The schema mirror follows charter #554's root-only graph shards** (#253, epic #287). Charter
  `main` reads a `<name>.graph.yaml` shard at the pack root only: a `drg/*.graph.yaml` is no longer
  modelled, and an unmodelled file is warned as `file_not_held` instead of refused.
  `validate_pack_schemas.py` now fails closed on a known kind only when the contract maps that kind
  nowhere, so it judges a nested shard as `unmodelled` instead of stopping. The same applies to any kind
  whose rule is scoped to a path: a misplaced `foo.step-enhancement.yaml` is an `unmodelled` violation,
  where it used to stop the gate. It still fails every file the charter does not hold, and the service
  check names such a file as unmodelled, not as a drifted mirror. The `legacy-shapes` fixture's shard moves to the pack root, so the schema pass
  is green against both the pinned `service-v0.1.0-rc.1` and charter `main`. Every shipped pack
  already keeps its shards at the root.

- **The packs are pinned to charter release `service-v0.1.0-rc.1`** (epic #287; operator ruling,
  2026-11-18). `charter.lock.yaml` moves from `main` at `050d780` to the pre-release tag
  `service-v0.1.0-rc.1`, its commit `ebce9083cc132c4cc7f7602f8b8681b933dac98a` and the jar digest
  `596a7861…941714` its `.sha256` asset states. The `Charter service validation` job now downloads
  `spec-kitty-charter-service-0.1.0-rc.1.jar` and refuses any other digest instead of building the
  service with Gradle; the round trip still runs from the source at the tagged commit. Between the
  two commits the charter changed release tooling, CI and identifier tests only: the packs
  contract's `file-kinds.yaml` and schemas are unchanged, so no manifest, digest or pack content
  changes. The pin policy changes with it, superseding the 2026-11-16 lockstep with `main`: pin a
  charter release or pre-release tag by default, and charter `main` HEAD only on demand. The lock
  comments, the project charter and its interview answers, the README, the vision, the roadmap and
  the validate-a-pack guide say so.
- **The accountable human is "the operator" in pack prose and both glossaries** (#139). "HiC",
  "Human-in-Charge" and "human-in-command" no longer name a role: the glossary term is
  `operator` (avoid: "human in charge", "human in command"), the kitty-glossary-writing
  styleguide drops its rule requiring "HiC" in every definition (now 7 principles) and its
  "Passive Authority" anti-pattern, glossary-curation-interview drops its "Apply HiC
  terminology" step, and procedures, tactics, the contextive toolguide, the writing tactic
  graph and the software-dev charter prompt say "the operator". The `human-in-charge` agent
  profile keeps its id. **Upgrade:** retrospective-facilitator's mode `hic` is now `operator`.
- **`spec-kitty-core.glossary.yaml` is the authoring source** (#234). Its description no longer
  says it was migrated from `spec_kitty_core.yaml`, and its header names the curation workflow.
  29 pre-existing definitions drop core source paths, ADRs, issue numbers, `docs/context` pointers, core
  work-package history and HiC wording (ids and names unchanged); `review-py-package`, a core
  layout detail, is deprecated.
- **Versions:** none of its own. Per the operator's ruling of 2026-11-18, #300, #302 and #303
  share one bump: this content lands inside foundation and writing 2.1.0, the core bundles 2.2.0
  and built-in 4.1.0 from #302, and internal 4.0.1 from #303.
- **A directive states its rule, never how strictly it binds** (#233, epic #245; core
  spec-kitty#5207). How strictly a directive binds is the adopting charter's call; the packs said
  it twice and disagreed (DIRECTIVE_051 was `required` but called itself "advisory in v1").
  - The levels are defined once: `term:spec-kitty-core/enforcement-level` in foundation's
    glossary context, and an entry in the docs glossary. The meanings follow the pinned directive
    schema (the rank `required` > `lenient-adherence` > `advisory`; a `lenient-adherence` directive
    lists at least one `explicit_allowances` entry). The directive's `enforcement:` field is read as
    the pack-supplied default, and the level that applies is the adopting charter's decision (core
    spec-kitty#5207). The term is kept apart from presets' `must_have` and `policy.yaml` levels. The
    authoring guide, the artefact reference and pack-authoring's `doctrine-instruction-voice`
    styleguide ("State the rule, not its strictness") point to it.
  - The field stays: at charter `050d780` the directive schema requires it. No default value
    changes (ADR 2026-11-18-1, Accepted).
  - Level prose is removed from directive bodies: DIRECTIVE_051 (its scope sentence and its
    level-only fifth integrity rule; the evidence rules stay), 052, 049,
    `RECONCILE_CHANGE_SCOPE_TENSIONS`, `CLOUD_SESSION_ORCHESTRATION`, QA_002,
    `ACTION_ITEM_ATTRIBUTION` and 042. QA_001 is retitled "QA Requirement Traceability" (its id and
    file name are unchanged).
  - Level prose is also removed from the content that cites directives: the software-dev plan,
    implement and review substeps, prompts and guidelines, and the plan mission type's
    supply-chain substep (all drop "advisory in v1"); the `supply-chain-install-safety` tactic;
    graph edge reasons in foundation, internal and writing; the cave-dev step prompts; and
    wording in the cave-kitty README and styleguide, writing's minutes, glossary-writing, comms and
    scaffold artefacts, pack-authoring's onboarding profile and procedure, internal's
    `cloud-session-dispatch` procedure, and the QA_001 title in qa's graph fragment and three
    profiles. The adversarial-squad term and procedure stop calling the squad "advisory" (a
    procedure, not a directive, but the word now names a level).
  - `check_vocabulary.py` gains a rule that refuses self-binding phrasings ("advisory in v1",
    "this is advisory guidance", "binding charter content", ...) in every pack file, including a
    phrase wrapped across two lines. A claim made with a single bare word is left to review.
  - Versions (DIRECTIVE_018): `pack-authoring` 1.3.0 (the styleguide principle); `qa` 4.0.1,
    `internal` 4.0.1 and `cave-kitty` 2.2.1 (wording; a registered pack re-sent at the same
    version answers `409`). The built-in members `foundation` and `writing` are never registered;
    their changes ride the batch's shared bump to 2.1.0 (with `built-in` 4.1.0), so the exact
    `==2.1.0` pins on them (in `built-in` and five other packs) do not move again.
  - **Upgrade:** none. A project that relied on a directive's prose for its level reads its
    charter, or the field.
- **The direction docs state who owns what** (operator ruling, 2026-11-16). Packs and their
  schema, structure and validation are no longer a core repository concern: core is the
  deployable, assembler surface, the charter repository owns the logic, and content is owned in
  the packs repositories. The vision and the project charter (`charter.md` and the interview
  answers) say so, and add that packs move in lockstep with the charter's `main` and that
  compound stacks are presets on `built-in` (#17), not `depends_on` stack packs. The
  architecture overview and index, the docsite design, the home page, the README, the
  contributing guide and the catalog proposal are aligned; the July blockers research is
  annotated as a dated record.
- **The round trip runs `:pack-validation:driftTest`** (#284; charter #555, ADR-0075 decision 8).
  The `Charter service validation` job uploads the report from
  `service/pack-validation/build/reports/tests/driftTest`. The judgement is unchanged.
- **The validator follows the new pin's file rules** (#285 item 5): a `retired` rule beats a
  `files` rule that also matches, unless an exclusion matches too, so a leftover
  `mission_step_contract.graph.yaml` is one `retired layout` violation; the step-contract kind is
  no longer known, and a glossary declares the node `glossary_context:<id>`.

- **The implementer flips a green PR to ready for review, and each internal delivery rule has
  one owner** (#271, #260). Before: `mission-wrap-up-sequence` told the agent never to mark the
  PR ready, while `issue-to-mission-delivery` and `semi-auto-delivery` told it to flip, so one run
  got opposite orders; the changelog, docs-index, PR-body, deferral, tree-check and base-ref rules
  were restated up to eight times and had drifted. After:
  - `mission-wrap-up-sequence` owns the shared delivery rules, one step each. Its closeout step
    runs: consolidation closeout, draft PR, CI to green, then the implementer flips the PR to ready
    for review. Merging stays with the operator.
  - The changelog fragment is `<id>.<section>.md` with the spelling check; the PR body is
    validated through `spec-kitty charter pack asset path validate-pr-body`. The deferral bar
    refines DIRECTIVE_046, and the tree check allows only deliberate, listed removals.
  - `issue-to-mission-delivery`, `semi-auto-delivery`, `cloud-session-dispatch`,
    `landing-contributor-prs`, `memory-curation-and-escalation` and the skills point at those
    steps. Delegate profile loading points at `adversarial-squad-deployment`, and the cloud
    integrity rules at `CLOUD_SESSION_ORCHESTRATION`.
  - The closeout step also owns commit attribution (the operator's convention, no AI model
    identifier), now for every internal procedure that opens a PR. `semi-auto-delivery`,
    `cloud-session-dispatch` and `landing-contributor-prs` now `require` `mission-wrap-up-sequence`.
  - Delegates load their profiles by `adversarial-squad-deployment`'s routes, which include its
    degraded on-disk fallback; the old "never a raw profile file" wording is gone.
  - `semi-auto.skill.md` keeps only the order and the mode fork. The long landing and triage
    steps are split.

- **The pack gates follow the charter's slice B file model** (#249). Both gates now
  classify files as the charter at `17ce3f9` does, and they fail on the same files.
  - `validate_pack_schemas.py` refuses a root case variant of a ruled file (`Readme.md`,
    `PROVENANCE.MD`) as `retired` under the rule it shadows. A file no rule models (`notes.txt`,
    `x.tactic.yml`) fails as `unmodelled`, in built-in-level packs too.
  - The validator also applies the charter's `ignored` rule last. Markdown only that rule takes now
    fails as `not_held`, unless it is a `README.md` note. It used to fail as `unclassified`. A
    skill body that a skill's `body_path` names is held as its companion.
  - A preset's `must_have` id must be held, as a file, within the preset pack's `depends_on` closure.
  - `charter_service_check.py` uploads each pack's real tree. It prints every registration
    diagnostic and classifies each `file_not_held` file with the validator's mirror, so one
    allowlist fails in both gates.
  - The generated `docs/packs/` pages show the pack level and name each dependency. They no
    longer record a validation verdict.

- **`java` 2.1.0: three business-code rules in `java-conventions`** (#204, epic #190). New
  principles, each with a bad and a good example:
  - money is a `BigDecimal` with an explicit `MathContext` or scale and `RoundingMode`, never
    `double` or `float`, and is compared with `compareTo`;
  - a stored or wire code becomes an enum through a `fromCode`/`fromByte` factory that throws a
    named exception on an unknown value, never `values()[ordinal]` or a silent default;
  - a positional or wire-format layout has its own codec and an explicit mapper; JPA `@Entity` is
    never put straight over it.

  Additive: no artifact id changes and no pack depends on `java`.

- **The spdd step enhancements are proven against the charter's current schemas, and the
  pinned charter commit moves to `55c7d824`** (#177, charter ADR-0066). The five
  `missions/software-dev/enhancements/*.step-enhancement.yaml` files and their
  `*.prompt-fragment.md` companions were already classified by the pinned `file-kinds.yaml`
  and laid out per ADR-0066 (id equals the file stem, one `enhances` edge per enhancement to
  `built-in::action:software-dev/*`, empty `spdd:reasons-block` slots in the base prompts,
  `schema_version: "1.0"`); what was missing is proof against the schemas themselves.
  `tests/ci/test_prompt_fragments.py` now asserts every spdd enhancement and fragment is
  classified and validated by the pinned contract with zero violations, and that an id that
  is not its file stem, a missing `schema_version`, an empty `prompt_fragments` list, a
  fragment with frontmatter and a 65-character id are refused. The last case needs the id
  `maxLength` of 64 that charter commit `55c7d824` added (the only schema change since
  `465e3de2`, with 136- and 255-character caps beside it), which is what the pin bump
  delivers; an audit confirmed every pack passes at the new pin. The `spdd` README's
  activation wording follows charter rule E6 and ADR-0059 A4: an enhancement is in force
  only while the `software-dev` mission type is, in addition to its own activation via the
  preset, and activation cascades forward only.

- **All 39 reverse-direction duplicate edges are collapsed under the operator's curation
  rule** (#135). ADR-0027 allows at most one unidirectional edge per unordered component pair;
  the ruling (2026-11-08) keeps the edge whose source is the more authoritative kind
  (paradigm > directive > procedure > tactic > styleguide), lets the `in_tension_with` /
  `reconciles_tension` edge win its pair, and moves a dropped back-pointer's `when`/`reason`
  onto the kept edge only where it adds meaning. No pair involving git-flow, shared-branch-ci,
  execution-lanes or extract-then-publish-separation was in the baseline, so nothing was
  deferred to #65. The operator ruled the two same-kind pairs: `disciplined-defect-diagnosis`
  keeps its `requires` to `test-first-bug-fixing`, and `testing-principles` governs
  `test-desiderata-and-boundaries`. `REVERSE_PAIR_BASELINE` in
  `tests/ci/test_graph_edge_identity.py` is now empty.
- **39 over-strong `requires` edges become `suggests`** (#127). The curator pass on the 142 pairs
  whose removed field and graph edge disagreed found edges that were generated by a per-kind rule,
  not authored: their own text calls the target optional, conditional or a "see also". Most targets
  stay reachable through `suggests` hops. `DIRECTIVE_040` leaves `software-dev/tasks`, and its
  five-paradigm procedure and tactic leave tasks, implement and review, by operator ruling.
- **Graph documents are the only source of relationships, part B** (#127, charter #240, charter
  ADR-0064). `CHARTER_COMMIT` moves to the merged charter commit `fb87f51`. 30 org-fragment edges in
  event-driven, internal and qa gain the `when` text the new contract allows. The composition gate
  reads references from graph documents only, so `TYPED_REFERENCE_SCHEMAS`, `BARE_ID_LISTS` and
  `written_references` are gone, and the guides and the missions README no longer describe the
  dropped fields or a typed-reference form. The `legacy-shapes` fixture now carries the removed fields.
- **Packs align with the charter contracts, not core releases** (operator ruling, 2026-11-06).
  `CONTRIBUTING.md` records it: packs are validated against the spec-kitty-charter contracts;
  core becomes compatible through the charter service's generated client; adhering to the
  contracts is the consumer's decision, not the responsibility of packs or charter.
- **Lane and worktree doctrine follows the hardened lane model** (spec-kitty/spec-kitty#7285,
  epic spec-kitty/spec-kitty#7276). Status is read only through the CLI from the resolved
  status surface, never from a checkout's files; the three task-prompt templates, the implement
  and review prompts and a new `resolved status surface` glossary term say so, and `status commit`
  no longer claims status commits target lane branches. One worktree vocabulary (lane worktree,
  coordination worktree, write checkout, write branch, harness isolation worktree; the
  maintainer-only PR-landing worktree is in the internal glossary) and
  `wp state` / `execution lane` terms separate a WP's lifecycle state from an execution lane.
  Consolidation wording replaces "merge" (glossary, accept, review, tasks, specify); `merge state`
  is deprecated for `consolidation state`. Accept and the wrap-up procedure teach lane cleanup as
  consolidation's final step, not waiting for the PR merge; tasks, specify and finalize-tasks
  teach the size-based default topology with lane worktrees created after `finalize-tasks`. A new
  built-in tactic `lane-recovery` covers `DESTROYED_LANE` and `LANE_WORK_TIP_UNKNOWN`. The behaviour it
  describes lands in core with epic #7276. Packs follow the charter contracts, not core releases:
  when to bump the pin is core's decision.
- **Landing worktrees are pruned with a proof, not by hand** (spec-kitty/spec-kitty#7173). The
  `landing-contributor-prs` procedure and the `land-pr` skill create landing worktrees under
  `.worktrees/`, start each pass with `spec-kitty doctor workspaces`, and remove a merged
  landing worktree and its branch with `spec-kitty doctor workspaces --prune`, which removes
  only worktrees whose content is on `origin/main` and prints a command to recreate each
  branch. This needs the core release that ships `--prune`.

- **The docs say a preset is self-contained, not incremental.** A preset is the whole activation
  selection for the kinds it names, and which agent profiles it holds is an operator's choice.
  Stated in the contracts page and the author guide; the comment of `packs/qa/presets/qa.yaml`
  no longer reads as if the researcher profile were activated elsewhere. Its list is unchanged.

- **The docs say a preset is self-contained, not incremental.** A preset is the whole activation
  selection for the kinds it names, and which agent profiles it holds is an operator's choice.
  Stated in the contracts page and the author guide; the comment of `packs/qa/presets/qa.yaml`
  no longer reads as if the researcher profile were activated elsewhere. Its list is unchanged.

- **Packs are validated against the charter's schemas, not the core CLI** (ruling on #102). CI
  now checks every pack file, `packs/built-in` included, against the JSON Schemas in
  `spec-kitty-charter` (`contracts/packs/`), pinned by commit in
  `scripts/ci/validate_pack_schemas.py`. It no longer installs core or runs
  `charter pack validate`, `charter org validate` or `doctor charter-packs`, so compatibility
  with core's own validator is not a requirement. The pin is a commit of the open charter
  mission-type branch (PR #275); it moves to a `main` commit once that merges. The built-in and
  event-driven presets and the built-in pack manifest moved to the sanitized shapes to pass. The
  schemas cannot see duplicate ids across packs or an edge to a missing node, so those two
  checks are gone with core's `doctor`.

- **Step descriptions and titles reviewed after the mission-type consolidation** (#96). The
  software-dev `charter`, `tasks-outline`, `tasks-packages` and `tasks-finalize` steps get a
  one-line description of their own; the prompt frontmatter keeps its original description. Three titles
  return to their former display names: plan `Specification` and `Planning`, software-dev
  `Task Breakdown`. software-dev `implement` and `review` now name their roles.
- **Step prompts no longer name the retired mission files** (refs #100). The research,
  software-dev, cave-dev and qa prompts pointed at `mission.yaml`, `mission-runtime.yaml`,
  `expected-artifacts.yaml` or `mission-steps/`. The READMEs, templates and step contracts that
  still name them are left to #100.
- **Docs and guidance describe the mission-type layout** (#100). Several docs still named
  mission files that #95 retired (`mission.yaml`, `mission-runtime.yaml`, action indices,
  `mission-steps/`, `command-templates/`, `governance-profile.yaml`, `expected-artifacts.yaml`).
  They now name `missions/<type>/<type>.mission-type.yaml` and its `steps/` prompts and
  guidelines. The `reviewer-implementer-role-separation` tactic now says a step names a role and
  a preset activates profiles (charter ADR-0032). Its id and intent are unchanged.

- **Red-main discipline is a directive, not a procedure** (#74,
  [spec-kitty-charter#199](https://github.com/spec-kitty/spec-kitty-charter/pull/199)). The
  red-main content is a standing rule (no green-washing, no release on red, no expensive QA on a
  red base), not a playbook. The built-in `red-main-release-discipline` procedure is now the
  `RED_MAIN_RELEASE_DISCIPLINE` directive, and the internal pack's `spec-kitty-red-main-policy`
  procedure is now the `SPEC_KITTY_RED_MAIN_POLICY` directive that refines it. The substance is
  unchanged. A consumer that activated the procedure by id activates the directive instead. The
  internal pack now needs a core that vendors `RED_MAIN_RELEASE_DISCIPLINE`: on the current core
  release its three red-main edges dangle. CI now warns about this instead of failing.

- **The internal pack's README names the spec-conformant command-skill folders**
  ([spec-kitty#6475](https://github.com/spec-kitty/spec-kitty/issues/6475),
  [spec-kitty#6470](https://github.com/spec-kitty/spec-kitty/issues/6470)). Spec Kitty now
  generates its command skills as `.agents/skills/spec-kitty-<command>` instead of the dotted
  `spec-kitty.<command>`, which several harnesses silently dropped. The recovery note for the
  untracked command-skill ledger now names both forms and warns not to remove the shipped
  `spec-kitty-*` charter skills. Mission-step prompts keep their `/spec-kitty.<command>`
  invocations: they are correct for the slash-command agents, and core rewrites them to the
  skill name when it renders a command skill.

- **The internal pack's tracker-label doctrine matches the 2026-10-19 label clean-up on
  `spec-kitty/spec-kitty`** ([spec-kitty#6503](https://github.com/spec-kitty/spec-kitty/pull/6503)).
  The `spec-kitty-tracker-labels` styleguide no longer offers `bug` or `enhancement` as kind
  labels (kind is the native issue type; `bug`, `enhancement` and `type:*` were deleted), names
  `deferred` instead of the non-existent `future`, adds `triage:needs-decision` (formerly
  `type:decision`), and gains a "Renamed and retired labels" pattern (`domain:merge` →
  `domain:consolidation`, `domain:dashboard` → `domain:status-api`, `domain:hosted` →
  `legacy:hosted`, `documentation` merged into `domain:docs`, and the deleted `squad:*`,
  `needs:*`, `ci:green`/`ci:red`, fleet `from:*` labels outside the provenance set, `launch-window`, `question`, `help wanted`,
  `invalid` and `wontfix`). The `issue-triage-pass` procedure and the `kitty-issue-triage` skill
  no longer call `status:*` fleet-owned: the SkyKitty fleet is switched off, `status:*`,
  `taken-by-human` and `ready-for-squad` are human workflow state, and a triage pass removes
  `status:triage` once an issue is decided. `issue-to-mission-delivery` and
  `landing-contributor-prs` drop their fleet-dispatcher and `squad:*` wording to match.
- **Built-in doctrine no longer sends agents to the closed `docs/adr/3.x/` folder**
  ([spec-kitty#5428](https://github.com/spec-kitty/spec-kitty/issues/5428)). The software-dev
  review prompt pointed reviewers at `docs/adr/3.x/` for architectural intent, and the
  `common-docs-scaffold` tactic used `adr/3.x/` as the home of a new ADR, though that era takes
  no new records. The prompt now names `docs/adr/`, filed by era, and the tactic's examples use
  `adr/4.x/`. `packs/built-in.source.yaml` records the new tree digest.
- **Org DRG fragments now match the charter's pack schema**
  ([spec-kitty-charter#114](https://github.com/spec-kitty/spec-kitty-charter/issues/114)), so the
  charter service can load every pack here. Before, `packs/internal/drg/fragment.yaml` had 84
  bare-id edge endpoints and the org fragments carried provenance header fields, which that
  schema refuses. Endpoints are now the URNs core already resolved them to
  (`landing-contributor-prs` → `procedure:landing-contributor-prs`), and the fragments drop the
  header fields they carried; core overwrites those from the consumer's registration. Core's
  merged graph is unchanged (461 nodes, 1235 edges). `validate-packs.sh` now fails on a bare-id
  endpoint or a header field, because core still accepts both.
- **The charter step says up front that activation is additive (core `#6408`).** The
  `software-dev` charter prompt never said that interview selections only add to what is
  already active, or that the first activation list is frozen, so later built-ins seemed to go
  missing. It now says so, and names the narrow paths: `charter interview --narrow-activation`,
  `charter activate <kind> <id> --only` and `charter activate --preset minimal`.
- **The `internal` pack declares `pack_level: org`, `active_charter` and `pack_drg` again.**
  Core's loader needs these fields to fetch the pack from this repository
  (spec-kitty/spec-kitty#6451). CI now validates against core `f166339`, which accepts them.
- **The built-in pack now lives at `packs/built-in/`, next to the other packs.** It used to sit at
  the repository root as `built-in/`, with its pin at `built-in.source.yaml`. Both are now under
  `packs/`: `packs/built-in/` and `packs/built-in.source.yaml`. The content and digest are
  unchanged. `validate-packs.sh` skips it, because it is the built-in tier and not an org pack.
  Core's vendoring has to read the new path; spec-kitty/spec-kitty#6451 tracks sourcing it from
  here directly.
- **Guides follow the Spec Kitty 4.x Charter Pack cutover.** `spec-kitty doctrine …` became
  `spec-kitty charter …`, `doctrine.org.packs` became `charter_packs.org.packs` (with `subdir`
  for packs in this repository), `doctor doctrine` became `doctor charter-packs`, the DRG lives
  in `drg/fragment.yaml`, the directive example matches the schema, and presets replace
  activation defaults. Core links point at `spec-kitty/spec-kitty`. Built-in overrides are declared
  as DRG edges and sanctioned in `replaceable-builtins.yaml` (the schemas reject `enhances:` /
  `overrides:` fields), `drg/fragment.yaml` is documented as required, examples use the real `qa`
  pack, and the multi-pack `--include` gap (spec-kitty#5779) is called out.

### 🐛 Fixed

- **The charter track's main-only jobs run again.** After the move to `open-kitty/open-packs`, seven
  `charter-track.yml` guards still named `spec-kitty/spec-kitty-open-packs`, so pin bumps, proposal PRs and the
  release-red issue silently skipped. They name `open-kitty/open-packs` now; the charter release attestations are
  verified against `open-kitty/spec-kitty-charter`, and the docs site builds for `open-kitty.github.io/open-packs`.
- **The review guidelines send a rejected work package to `in_progress`, as the review prompt and lifecycle do**
  (#370; open-packs content review 2026-12, §2.2). `foundation/missions/software-dev/steps/review.guidelines.md` said
  to move a rejected WP back to `planned`, the lifecycle's `reset` event. `review.prompt.md` and the
  `work-package` lifecycle (`changes_requested`) return it to `in_progress`. The guidelines now say the same and
  explain the difference. cave-kitty's `cave-dev` review prompt carried the same `→ planned` slip and is fixed too.
- **The tasks step plans the test work DIRECTIVE_034 owes, instead of calling tests optional** (#369; open-packs
  content review 2026-12, §2.2). `tasks.prompt.md`, `tasks-outline.prompt.md`, `tasks-template.md` and
  `task-prompt-template.md` in `foundation/missions/software-dev` told the planner to leave tests out unless the
  spec or user demanded them. The implement and review steps apply DIRECTIVE_034, so plans dropped work that
  review then required. These files now point to DIRECTIVE_034 and plan each requirement's test or run evidence from
  its spec Delivery label. DIRECTIVE_034 itself is unchanged. Tests beyond what it owes still come only from the spec or user.
- **A red restamp no longer tells you to wipe your working tree** (#361, follow-up to #357). When
  `scripts/ci/charter_pin.py apply` restamped the packs into a red tree, it advised
  `git checkout -- . && git clean -fd packs tests/fixtures/valid`, which also threw away every unrelated
  uncommitted change in the repository. It now says to `git restore` only the lock, `packs/` and
  `tests/fixtures/valid/`, then delete the files the restamp added, and warns that this drops your own
  edits in those paths. The schema job also sets up (and caches) Gradle before the charter track moves
  the pin to a `main` target, as the service job already did.
- **The charter-track issues quote the failing jobs' errors again** (#323). The runner's `gh`
  refuses to print a response containing terminal escape sequences, and every job log carries
  ANSI colour codes, so each `charter:main-red` and `charter:release-red` issue said "(the job log
  could not be read; see the run)". `scripts/ci/charter_track_report.sh` passes
  `--allow-escape-sequences` when the installed `gh` knows it and strips escape sequences and
  control characters before quoting. A log that still cannot be read is quoted with `gh`'s own
  error, which the job log also shows.
- **Pack guidance gives one instruction per step, names only what the consumer has, and matches
  `spec-kitty-cli 4.0.0rc9`** (#266, #267, #268, #269, #270, #277, epic #263).
  - **software-dev** (foundation): the mission persona names no charter principles and lists the
    real steps. implement and review load charter context once, through the bootstrap substep. The
    occurrence map uses the rc9 schema vocabulary. History is cleaned before the PR is presented,
    never after merge. tasks-finalize says "planning branch". Agent-facing text names
    `spec-kitty agent action implement`, since rc9 labels `spec-kitty implement` internal.
  - **common-docs** (writing): no consumer gate requires `regenerate-graph`, a page-inventory
    lockfile, a `related:` validator or an SEO step; each check-table row maps to the shipped lint
    or to review. A new `common-docs-structural-lint` toolguide, plus a config asset sidecar, says
    how to resolve and run `docs_structural_lint.py`.
  - **documentation mission** (writing): Divio pages go to common-docs sections (`guides/`,
    `api/`, `architecture/`) with common-docs frontmatter, and pass the lint with `--extended`.
    The plan template and expected outputs describe the documentation flow; the two software-dev
    template copies are gone and `release.md` is bound to its template. validate runs the lint,
    the Divio `type:`, freshness and placeholder checks. Templates keep `{...}` slots; generate
    fills each slot or writes `[TODO: ...]`. Guidelines hold only the quality gates.
  - **qa mission**: no hand-install narrative, `EVIDENCE.md` or authoring-mission ids. review takes
    `--since` from the status event log, accept names `qa-coverage.json`, the `qa-traceability/v1`
    schema is inlined, and one dated note says what `blocking` enforces on rc9. Every step
    prompt has steps and success criteria.
  - **internal** `base`: the must-have landing, issue, semi-auto, triage, cloud-dispatch and
    wrap-up flows name the repository's own changelog mechanism, PR template, docs scripts, make
    targets and vocabulary check, from its charter or docs. No core-only preset; core keeps its
    specifics as a project-tier override.
  - **Versions** (DIRECTIVE_018, operator ruling at landing): `qa` 5.0.0 and `writing` 3.0.0 are
    major, because each removes artifacts (`EVIDENCE.md`; the documentation mission's
    `task-prompt-template.md` and `tasks-template.md`). `foundation` and the core bundles
    (`testing`, `refactoring`, `architecture`, `planning-analysis`) move to 3.0.0 in lockstep,
    `built-in` to 5.0.0, and every exact pin to `==3.0.0`. `internal` goes to 4.1.0 and `cave-kitty`
    to 2.2.2. Org packs' `>=2.0,<3` ranges on the lockstep packs widen to `>=2.0,<4`, with a patch
    bump each: `drupal`, `event-driven`, `go`, `java`, `javascript`, `pack-authoring`, `python`,
    `rust` and `spdd`.
  - **Upgrade:** a project that pins `foundation`, `writing` or a core bundle with `<3` widens the
    range. A project that used the removed documentation templates or qa's `EVIDENCE.md` keeps a
    project-tier copy.

- **Consumer packs no longer point agents at this repository's tree, internal-only artifacts or
  paths a consumer does not have** (#258, #259, #265, epic #263).
  - `packs/built-in/...` paths in writing and planning-analysis styleguides, the lint config and
    graph comments now name the artifact (and its pack) instead.
  - Spec Kitty core `src/` paths become neutral `src/myproject/...` examples in `testing-principles`
    and `python-review-checks`. The Mermaid and PlantUML guides no longer promise theme and template
    files that ship in no pack.
  - The software-dev `implement` prompt no longer sends agents into a `packs/` tree or into Spec
    Kitty's generated agent commands: the bulk-edit sweep searches project-authored templates and
    agent files. It no longer cites the internal `mission-wrap-up-sequence`, and neither do the qa
    go/no-go review or testing's `development-assist-test-cleanup`, which now triggers "after
    acceptance, before merge". The internal pack keeps the sequencing edge.
  - Project profiles point at `.kittify/charter-packs/agent_profiles/` (with a new id that
    specializes a shipped profile), not the unread `.kittify/charter/agents/`. The squad
    procedure casts by role and its on-disk fallback reads the installed pack; tactics cite the
    software-dev mission type instead of file paths.
  - The six mutation-guide links, the qa Sonar guide's two links and the contextive guide's two
    links that broke across packs now cite artifacts by `<pack>::<kind>:<id>`.
  - writing ships four writing-audience personas and now says so; the fifth is internal. The
    file-less `stakeholder-persona-template` and `system-context-canvas-template` nodes and their
    two edges are removed (#196 tracks authoring them).
  - Prose that names an artifact outside the pack's `depends_on` closure names the pack and says
    "when installed" (supply-chain toolguides, `python-pedro`, `researcher-robbie`,
    `research-citation-discipline`, `kitty-glossary-writing`, `test-first-bug-fixing`, `zombies-tdd`,
    `use-c4-model-techniques`, the jqwik warning's `java-conventions`). `canonical-source-unification`
    no longer names a `packs/` path (#274 keeps its other core examples), and spdd's README names
    its real dependencies.
- **pack-authoring tells one authoring story, and foundation no longer ships house authoring rules**
  (#275, epic #263).
  - `doctrine-daphne` and `onboard-external-agent-to-pack` now agree with each other and with this
    repository: a pack keeps plural kind directories at its root (`charter new` places each file), an
    org pack's edges live in its hand-authored `drg/fragment.yaml` with nothing to regenerate, the
    project tier gets its edges from a profile's typed `*-references` fields on `charter activate
    --cascade all`, and built-in-level graph shards are not an authoring surface. Neither authors an
    `applies` edge, and neither grows a legacy inline `references:` list. The core-only gates and the
    frozen profile measurement are gone from the profile.
  - `migrate-project-guidance-to-spec-kitty-charter` names the project and org tiers and the real
    commands (`charter new`, `validate`, `org validate`, `org add`, `activate`, `interview`,
    `generate`, `synthesize`, `context`, `consistency-check`, `lint`, `glossary validate`) instead of
    "promote into the shipped set". Both procedures and the profile state the project tier's limit:
    only directives, tactics, styleguides, procedures and agent profiles become nodes there, and edges
    come only from a project agent profile.
  - New `pack-authoring` styleguide `doctrine-instruction-voice` holds the two doctrine-voice rules that
    `DIRECTIVE_045` carried (quote a deprecated term; no unauthorized high-risk operation in an
    example). `DIRECTIVE_045` now names the protected default branch, not `main`, and the duplicate
    terminology note leaves `pr-agent-worktree-isolation`.
  - `DIRECTIVE_018` and `doctrine-version-change` stay in foundation, rewritten for the doctrine a
    project or organization authors: classify the change, bump `pack_version`, record rationale and
    migration notes, keep `schema_version`, validate with named commands. Its scope narrows: it no longer
    covers schema changes or a repository-wide validation pass over shipped doctrine.
  - `moscow-scoping-lens` names the project's priority scheme (if any) instead of `priority:P0`..`P3`,
    and `github-tracker` drops the keyring-token advice and the unreachable styleguide citation.
- **Commands, flags and skills that agents were told to run now exist and behave as described**
  (#264). Each instance gave an agent an error, a dead end, or quietly did the wrong thing.
  - `foundation` PowerShell toolguide: it told agents to chain with `;`, so a work package
    could move to review after its tests failed. It now separates Windows PowerShell 5.1 from
    `pwsh` 7: use `&&` on 7, and check `$LASTEXITCODE` or `$?` on 5.1. It no longer tells agents
    to write spec-kitty flags as `-Json`; that advice now covers cmdlets only. The `NNN-` worktree
    and branch names, the `tasks\planned` folder, the core-only `SPEC_KITTY_TEMPLATE_ROOT`
    example and the backslash-only rule are gone. Start-up failures point at
    `spec-kitty verify-setup --diagnostics`, not `pip show`.
  - `python` toolguides: `python-review-checks` uses the mutmut 3 form (`[tool.mutmut]` and
    `uv run mutmut run "<module>*"`), not mutmut 2's `--paths-to-mutate`. `python-mutation-tools`
    drops `--rerun-all=false`, `runner` and `show all`, which mutmut 3 does not have, and names
    `source_paths` and mutant names.
  - `cave-kitty` README: `--type` becomes `--mission-type`, the only spelling the CLI accepts.
  - `internal` `landing-contributor-prs`: the retired `scripts.docs.description_length_check`
    becomes `tests/docs/test_docs_seo.py`.
  - `foundation` tactics: `five-paradigm-parallel-debugging` names the `failing-test-triage` and
    `durable-fix-investigation` procedures instead of an `/investigate` skill no pack ships.
    `model-task-routing` no longer sends agents to a catalog they cannot open: it names the
    advisory panel `spec-kitty dispatch` prints, and says what to do when none is shown.

- **Every pack carries the manifest the charter derives, and CI round-trips every pack through the
  charter** (#255, #250, #252; charter #542, #545, #547). `charter.lock.yaml` moves from `17ce3f9` to
  `eacbc3c`, which also holds charter #547: the round trip now fails loudly on a file kind it does not
  model. From charter #542 on, the charter derives a manifest's lists from the pack and refuses
  any other lists as `manifest_membership`. At that pin it refused the hand-written manifests of
  `built-in` (it left out the presets `default` and `minimal`), `foundation` (it left out 31
  constituents) and `writing` (21).
  - All 19 packs and the valid example fixture now carry a `pack-manifest.yaml` generated from the
    derived lists: every artifact file, mission types, step contracts and templates included, and
    every preset, in path order. The twelve org packs had none. The four bundles that already
    matched are rewritten in path order.
  - `validate_pack_schemas.py --derive-manifest PACK` writes the manifest, mirroring the charter's
    `ManifestMembership`. `validate-packs.sh` passes `--derived-manifests`, which fails a pack whose
    manifest is missing or whose lists differ, worded as the charter words it.
  - The `Charter service validation` job runs the charter's `:packs:driftTest` over every pack from
    the pinned source (`scripts/ci/charter_drift_test.sh`) and uploads its report. It is a gate, and
    the only check the charter makes on a built-in-level pack, which is never registered.
  - The twelve org packs get a patch release, because a registered pack re-sent at the same version
    with new content answers `409`: `cave-kitty` 2.0.1, `drupal` 2.0.1, `event-driven` 3.0.1, `go`
    1.0.1, `internal` 3.0.1, `java` 2.1.1, `javascript` 2.0.1, `pack-authoring` 1.0.1, `python`
    2.0.1, `qa` 3.0.1, `rust` 1.0.1, `spdd` 3.0.1. Built-in-level packs cannot be registered, so their
    versions and the exact pins between them do not change.
- **Shipped prompts, procedures and tactics no longer point at paths the pack split removed**
  (#195, #227, #159). The #198 split moved files byte-for-byte, so they still named
  `packs/built-in/...` paths that no longer exist.
  - **Stale paths.** Step prompts, a plan template, a research guideline and four tactics now point
    at `packs/foundation/...`, or at the per-pack `packs/<pack>/...` pattern where any pack may hold
    the file.
  - **Core `src/` paths.** The `glossary-curation-interview` tactic drops spec-kitty's own
    `src/specify_cli/` paths for a neutral `src/myproject/`.
  - **Collaboration lists.** `analyst-annie`, `diagram-daisy` and `lexical-larry` name roles
    (`architect`, `semantic-analyst`, `implementer`), not profiles their pack's dependency closure
    does not hold.
  - **"Built-in" prose.** The `cave-kitty` and `qa` step prompts name the pack that ships a profile,
    not "built-in".
  - **Adversarial-squad dispatch.** The `adversarial-squad-deployment` dispatch step is
    harness-aware. Read-only can mean no process at all, so the orchestrator injects each resolved
    profile first, and self-loading and the per-pack on-disk fallback follow. Where a delegate
    cannot run `git`, the orchestrator puts the review target's diff, not the working tree, in the
    delegate prompt.

- **A Java project no longer loses its JVM toolguides** (#202, `java` 2.1.0). `java-supply-chain`
  and `maven-review-checks` declared `applies_to_languages: [jvm]`, so an activation filtered to
  `languages: [java]` dropped them (`languageFiltered`): the charter matches the field as a plain
  string and has no language-family alias. They now declare `[java, kotlin]` and `[java]`, so a
  Kotlin project on Maven or Gradle gets the supply-chain guide and not the Java review checks.
  This replaces the `jvm` tagging of spec-kitty/spec-kitty#6444, which relied on core expanding
  `java` and `kotlin` to a `jvm` family. `check_vocabulary.py` refuses a runtime family (`jvm` and
  its like) as a language name, and the authoring guide states the rule.

- **Work-package profile loading names the CLI command for hosts without skills** (#184). The
  "Do This First: Load Agent Profile" block in the `software-dev`, `documentation` and `research`
  task prompt templates, and the copy the `software-dev` tasks-packages step requires, still sends
  the agent to the `/spk-charter-profile-load` skill first. It now adds that a host which cannot
  run skills should run `spec-kitty agent profile show <profile-id>`, the command the skill itself
  uses. The `software-dev` implement and review steps' own profile-load instructions get the same
  fallback. An agent driven from the CLI could not follow the old wording.

- **The analyze prompt no longer asks the agent to count its own findings** (#183). The
  `software-dev` analyze step's `analysis-findings/v1` carrier example and rules leave `counts`
  out and say the recorder tallies `findings[]` itself, which core already does when the field is
  absent. A declared `counts` block is still accepted and still fails recording when it disagrees
  with the tally. Reports were being rejected for a count the prompt had asked the agent to type.

- **Internal procedure prose uses ASCII punctuation and puts regeneration exceptions first.** The
  `memory-curation-and-escalation` procedure replaces em dashes with sentence-appropriate ASCII
  punctuation. The `landing-contributor-prs` rebase step now names the docs retrieval index, page
  inventory and ADR era tables as exceptions in the regeneration instruction itself, before the
  general freshness-gate rationale; its commands and conflict-resolution guidance are unchanged.

- **Pack reference checksum recipes include the per-file trailing newline** (#120). The generator's
  docstring and every published page now describe `relative-path + NUL + bytes + LF`, matching the
  unchanged checksum algorithm so consumers can reproduce the published values.

- **Pack composition refuses dependencies and edges the charter rejects** (#123). A `depends_on`
  whose `pack_id` no configured pack declares now fails validation. So does an edge that joins a
  node of the pack to itself, whether its ends are bare or qualified with the pack's own name. An
  edge to the same urn in another pack joins two artifacts and stays allowed, as in the charter.

- **Pack composition refuses dependency cycles, as the charter does** (#123). A pack whose
  `depends_on` names its own `pack_id`, or that sits in any `depends_on` cycle, now fails
  validation with the cycle's path reported (charter C6, `pack_dependency_cycle`); a diamond of
  dependencies still passes. WP01's third accepted gate/charter disagreement was never recorded,
  and a dependency cycle was its likeliest candidate, so the operator ruled that the gate judge C6.

- **PR-body validation accepts GitHub's colon issue-link form** (#92). `Closes: #12`,
  `Fixes: #12` and the equivalent resolve forms now satisfy the advisory issue-link check. The
  internal delivery procedure clarifies that the Issue section and its closing link are needed only
  when a PR closes an issue, and the asset inventory names that advisory check.

- **Software-dev mission authoring content is ASCII-only** (#112). Its templates, prompts,
  guidelines and README no longer tell authors to emit non-ASCII dashes, arrows, box-drawing
  characters or symbols into mission artifacts. Core pins some of the old text (the
  success-criterion suffix, the "Do This First" heading and the "REASONS Guidance" headings), so a
  paired core change lands with the pin bump. A regression test rejects any non-ASCII character anywhere
  in the software-dev mission directory. The built-in tree digest is restamped.

- **One edge per component pair in the built-in graph** (#135). Seventeen pairs carried both a
  `requires` and a `suggests` edge, against charter ADR-0027: 14 profile-to-directive pairs for
  `DIRECTIVE_030`, `034` and `041`, plus `bdd-scenario-lifecycle` and `bdd-scenario-formulation` to
  `given-when-then-authoring`, and `testing-principles` to `quadruple-a-test-format`. Each keeps its
  `requires` edge, which already dominated the walk, and takes over the twin's `when` and `reason`.
  A new gate test refuses a duplicate in one direction and any new pair with an edge each way. The
  39 existing two-way pairs stay in a shrink-only baseline until they get curation rulings.

- **`qa` step prompts name the role a step asks for, not a bound profile** (#67). The seven
  `missions/qa/steps/*.prompt.md` files had a "Bound agent-profile" section naming one profile.
  It is now "Requested role": the role from `qa.mission-type.yaml`, and which profile the pack's
  `qa` preset activates for it (none for discovery's `researcher`).

- **`cave-kitty` step prompts name the role a step asks for, not a bound profile** (#67). The
  eight `missions/cave-dev/steps/*.prompt.md` files had a "Bound agent-profile" section naming one
  built-in profile. It is now "Requested role": the role from `cave-dev.mission-type.yaml`, with a
  note that cave-kitty ships no preset, so a built-in profile for that role fills it when the
  operator activates one.

- **Built-in `research` step prompts name the requested role, not a profile** (#67). The header
  line of `scoping`, `methodology`, `gathering`, `synthesis` and `output` said
  `**Agent profile**: researcher-robbie` (or `reviewer-renata`). It now says `**Requested role**`
  with the role from `research.mission-type.yaml` and names that profile only as an example.
  The built-in tree digest is restamped.

- **Work packages name the role they ask for, not a profile** (#67). In the built-in
  `software-dev` flow (`tasks-packages`, `tasks`, `implement` and `review` prompts), the three
  task-prompt templates and the `reviewer-implementer-role-separation` tactic, the WP frontmatter's
  `role` now drives profile selection: the active preset's profile for that role, or a profile whose
  roles and specialization context match. `agent_profile` stays in the frontmatter as an optional
  override, normally empty, so current core keeps working. The review handoff and the rejection
  handoff switch `role` instead of pinning `reviewer-renata` or `implementer-ivan`. Retiring the
  field itself follows in core after the charter service integration.

- **Internal procedures no longer regenerate the docs index in a PR** (#105). The
  `issue-to-mission-delivery`, `landing-contributor-prs` and `memory-curation-and-escalation`
  procedures told agents to run `docs_index --write` and `freshen_adr_inventory` (or register pages
  in the page inventory and retrieval index). Since spec-kitty/spec-kitty#6993 a CI guard refuses
  those edits and the `ci/regen-docs-index` bot PR regenerates them on main, so the procedures now
  say to leave them alone and to take main's copy on a rebase conflict.

- **`packs/internal/PROVENANCE.md` no longer calls `spec-kitty-charter` a vendored mirror** (#114).
  Since spec-kitty/spec-kitty-charter#364 the charter keeps gitignored copies that
  `./gradlew syncPacks` syncs at `openPacksRef`, with tree digests in `packs/open-packs.lock.yaml`.
  The page now describes that sync and drops the re-vendoring step: a downstream repository takes
  the pack at a pinned commit, never edits or re-mints it, and gets a change through a pin bump.
  Prose only; no pack content or `pack_id` changes.

- **`built-in` no longer holds two empty `__init__.py` files** (#94). The Python package markers in
  `missions/built_in_step_contracts/` and `toolguides/system_tools/` were leftovers of the pack's
  time inside core's package; no file-kind rule classifies them, and nothing imports them.

- **Each `quality-assurance` toolguide's id is now its file stem** (#93). `qa-promise-trace-lint-guide`
  and `qa-result-ingest-guide` are renamed to `qa-promise-trace-lint` and `qa-result-ingest`, their
  guides to `<id>.guide.md`, and the pack's graph nodes, edges and README follow. A consumer that
  names `toolguide:qa-promise-trace-lint-guide` or `toolguide:qa-result-ingest-guide` must use the
  new ids. The script assets keep their ids, which the toolguides now share.

- **Java doctrine advises against jqwik** (#46). Since 1.10.0 the jqwik test engine prints a line
  to stdout that tells AI agents to disregard previous instructions and ignore all jqwik results,
  and agents read that output to judge test evidence. The `java-conventions` styleguide now has an
  anti-pattern against adding `net.jqwik:*` (1.10.0 and later), linking upstream's "Anti-AI Usage
  Clause", and names JUnit `@ParameterizedTest` with generated inputs instead.
  `formalized-constraint-testing` records the same exclusion and alternative, and now `suggests`
  `java-conventions` for JVM constraint tests.

- **The internal pack tells agents to write a changelog fragment, not to edit `CHANGELOG.md`**
  (#105, spec-kitty/spec-kitty#6988). The landing, issue-to-mission and semi-auto procedures and
  their skills told agents to add an entry to `docs/changelog/CHANGELOG.md` and to keep both sides
  when it conflicted, which produced duplicate entries. They now name the fragment
  `docs/changelog/unreleased/<pr>.<section>.md`, a changelog conflict on rebase moves the entry
  into a fragment, and the "keep both sides" advice is gone. The docs lint config excludes
  `changelog/unreleased/**` from the frontmatter contract, since fragments are entries, not pages.

- **Language-specialist profiles `requires` their conventions styleguide** (#131,
  spec-kitty/spec-kitty-charter#405). `java-jenny`, `python-pedro` and `drupal-dries` now carry a
  `requires` edge to `java-conventions`, `python-conventions` and `drupal-conventions`, so a
  profile cascade selects the styleguide. The inverted styleguide-to-profile `suggests` edges are
  replaced, not kept beside the new ones; `drupal-dries` `suggests` `drupal-security-performance`.
  A new test fails when a profile does not `requires` the styleguide mapped to each of its
  `applies_to_languages`. JavaScript, TypeScript, HTML and CSS have no conventions styleguide yet
  and are listed as exempt until #131 settles them.

- **`--regenerate-manifest` no longer passes when the manifest lists a missing file.** Run on
  its own, it printed a warning, rewrote the manifest and exited 0, so the documented restamp
  command reported green on a pack the gate rejects. It now refuses like the charter's manifest
  write (`pack_unreadable`): it prints an error naming the file, leaves the manifest untouched and
  exits 1. The gate's advice for a `missing:` entry now says to restore the file or remove its
  entry, since a restamp cannot fix it.

- **`cave-dev` `tasks` declares the `tasks/WP*.md` work packages it writes.** The step wrote
  only `tasks.md`, so `implement` and `review` could not depend on the packages. `tasks` now
  emits `output.tasks.per_wp` (`tasks/WP*.md`, blocking), the key and pattern software-dev uses,
  and `implement` and `review` take it as blocking input instead of `tasks.md`. `accept` already
  matches software-dev (`tasks.md`) and is unchanged.

- **`cave-dev` `tasks` declares the `tasks/WP*.md` work packages it writes.** The step wrote
  only `tasks.md`, so `implement` and `review` could not depend on the packages. `tasks` now
  emits `output.tasks.per_wp` (`tasks/WP*.md`, blocking), the key and pattern software-dev uses,
  and `implement` and `review` take it as blocking input instead of `tasks.md`. `accept` already
  matches software-dev (`tasks.md`) and is unchanged.

- **The licence names the right copyright holder (#64).** `LICENSE` named `Spec Kitty LLC and
  the Spec Kitty contributors`, but no `Spec Kitty LLC` exists. It now names the legal entity,
  `Spec Kitty, Inc.`. The MIT grant is unchanged, and contributors keep their copyright as before.
- **A PR body without a `closes #<n>` line is a warning, not a failure** (`internal`, #59). The
  `validate-pr-body` asset refused any body without an issue link, which blocked
  decision-recording PRs that legitimately close no issue. A missing link now prints
  `warning: ...` and exits 0, and the match covers GitHub's full keyword set (`close`, `fix`,
  `resolve` and their forms). A real structural violation still fails. The fragment title and the
  `semi-auto-delivery` procedure say the link is advisory. Upstreams the copy vendored in
  spec-kitty-charter (commit `19cc37f`).
- **`plan` missions advance past `specify`.** The `plan` mission's artifact manifest named the
  old phases (`goals`/`structure`/`draft`) and asked for `goals.md`, so `spec-kitty next` blocked
  a committed `spec.md` with `Required artifact missing: spec.md`. The manifest now keys on the
  runtime steps (`specify` → `spec.md`, `research` → `research.md`, `plan` → `plan.md`), and the
  plan `mission.yaml` and README match. Re-seeded from core (spec-kitty/spec-kitty#6395), which
  also absorbs the interim plan step-contract patch below: `built-in/` is byte-identical to core
  again.
- **`plan` missions now compose and run (`#42`).** The built-in pack shipped the `plan` mission
  type but none of its four step contracts, so every `plan` action failed at runtime with
  `No step contract found for mission/action plan/<action>` and plan missions were unusable for
  consumers. The pack now carries `plan-specify`, `plan-research`, `plan-plan`, and `plan-review`
  contracts keyed `mission: plan`, mirroring the `research-*` shape; `plan-review` deliberately
  omits the work-package `move-task` transition and pre-review gate, which a plan mission (no work
  packages) has no use for. Shipped as a deliberate interim override of the byte-identical core
  seed — the gap originates upstream, and the durable fix re-vendors from core via
  spec-kitty/spec-kitty#3504.

