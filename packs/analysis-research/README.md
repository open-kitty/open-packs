# Analysis and research pack (`analysis-research`)

Research and analysis for any undertaking, whether a research inquiry, a policy analysis or a planning question, with nothing that assumes software development. It holds:

- the generic researcher and reviewer profiles;
- the runnable `research-inquiry` Mission Type, with its lifecycle and two executable guards;
- the research method guidance.

It builds on `foundation` and is a member of `general-purpose`. `planning-analysis` extends it for software work.

## Contents

- **Agent profiles:**
  - `researcher-robbie` (role `researcher`) investigates a question against sources, keeps evidence apart from interpretation, and synthesises findings with cited evidence and stated confidence.
  - `reviewer-renata` (role `reviewer`) reviews any work product for correctness, evidence and consistency. In an opposed review she takes the stance against one finding and records a verdict: accept, reject or more evidence. She never reviews work she produced.
  - Their code specializations, `researcher-robbie-software` and `reviewer-renata-software`, are in `planning-analysis`. They apply where the environment states `foundation::medium` `source-code`; elsewhere these generic profiles answer. A specialization replaces whole fields, so each one restates the generic research and opposed-review method (modes, tactics, DIRECTIVE_056, the independence boundary) beside its code content, and a research inquiry run in a software environment keeps its opposed review.
- **Mission type:** `research-inquiry`, with four steps:
  - `frame-question` frames the question, its evidential standard and one Work Package per line of inquiry.
  - `investigate` gathers the evidence.
  - `challenge-findings` (role `reviewer`) attacks each finding, and can send the Mission back to `investigate`.
  - `publish-findings` ends it.
- **Lifecycle:** `research-inquiry`. A line of inquiry is `proposed`, then `investigating`, then `challenged`. It is decided `accepted` or `rejected`, and may be sent back from `challenged` to `investigating`. Landing takes a decided line, accepted or rejected, to `consolidated`, where it ends. That state declares no outcome: whether the finding held is the decision the line was consolidated from.
- **Guards** (`guard/1`, asset-backed, python 3.11 or later, 30-second limit, no network):
  - `evidence-cited` guards `investigating` to `challenged`. The line's evidence note must hold a `source:` line. It checks that a citation is present, not that the evidence is adequate.
  - `opposed-review-recorded` guards every move out of `challenged`: to `accepted` (verdict `accept`), to `rejected` (verdict `reject`) and back to `investigating` (verdict `more-evidence`). At least `min_opposed` reviews with `stance: opposed`, that verdict and the SHA-256 of the line's current evidence note must be recorded, so a review of earlier evidence does not let revised evidence through. Opposed reviews of the current evidence that record conflicting verdicts block every move out of `challenged` until the conflict is resolved. This deliberately departs from the Crossroads specimen, which asks only that an opposed review be recorded: the verdict, the evidence hash, the guard on the move back to `investigating` and the block on conflicts were confirmed by the Operator.
- **Both decisions land.** What a line contributes is its record: its inquiry file, evidence note and reviews. A refuted line is a finding too, and `findings.md` cites the record of every line, so `accepted` and `rejected` both lead to `consolidated` by a transition with `executor_action: land`, and no state declares `incorporation: excluded`. The landing is a move of its own, after the findings are published: were it on the moves out of `challenged`, a line could not be decided without landing it. These transitions have no guard, so nothing checks that an evidence note is still the one that was reviewed when its line lands.
- **`rejected` covers three reasons:** the finding was refuted, it could not meet the evidential standard, or the line was out of scope. The record says which. The Operator's ruling fixed the five states up to the decision. Separate terminal states for each reason would be expressible in Charter rc.10, and are left for the method's authors to decide.
- **Method:**
  - procedures: `spike-timebox-policy` and `domain-aware-decision-interview`;
  - tactics: `analysis-extract-before-interpret` and `opposed-review`;
  - their anti-patterns;
  - the `lightweight-prestudy-template.md` and `risk-identification-assessment-template.md` templates.
  - It also uses `foundation`'s `dialectic-research`, `review-intent-and-risk-first` and DIRECTIVE_056.

## Status of research-inquiry

**Authored and validated, not yet executed.** The pack passes Charter `service-v0.1.0-rc.10`'s pack-doctor, and the running service composes it and serves its definition. No Spec Kitty Core release runs it yet: Core refuses to create a Mission from a lifecycle whose states are not Core's own.

- **The executor must supply the three `parameters` keys** named below. Without them, every guarded move answers "could not evaluate" and is blocked.
- **It is opt-in.** `general-purpose`'s `default` preset does not activate it. Activate the mission type `research-inquiry` in a project's activation or preset to use it.
- **Every Mission frames at least one line of inquiry,** as the Crossroads specimen requires. `question.md`, the inquiry files and `findings.md` are blocking outputs. A question with no sub-questions is framed as a single line.

## What the guards read

Both guards are run to `guard/1` (Charter ADR-0054 decision 4, as amended on 2026-12-25). Their input is one JSON object, as Charter's `contracts/packs/interfaces/guard-1.input.schema.json` defines it. Of that object they read `interface`, which must be `guard/1`, and these keys of `parameters`, the execution-time input the executor supplies:

- **`parameters.repository_root`**: the repository the Mission runs in, an absolute path.
- **`parameters.work_package_id`**: the Work Package being moved, here one line of inquiry.
- **`parameters.mission_directory`**: the research-inquiry Mission's directory inside that repository, absolute or relative to `parameters.repository_root`.

The names are generic, not specific to this Mission Type, by the Operator's ruling of 25 Dec 2026 (generic names: `repository_root`, `mission_directory`, `work_package_id` and `workspace`). Under the `guard/1` contract, `parameters` carries no Mission-specific key: this pack's guidance names the keys its guards read, and the executor supplies them.

A request whose top level is not a `guard/1` input (a key other than `interface`, `definition`, `config` and `parameters`, no `definition` object, or a `config` that is not an object) counts as "could not evaluate". Other keys inside `parameters`, such as `workspace`, are allowed and ignored.

`opposed-review-recorded` also reads `config`, the guard entry's authored configuration: `min_opposed` and `verdict`.

A request without one of these keys, or with any unreadable or unsafe value, counts as "could not evaluate", so the move is blocked: the guards fail closed. Each guard reads a bounded amount: one file, or at most 200 review files, each of at most 1 MiB.

The guards look for these files in the Mission's directory, which the step prompts ask performers to write:

- `evidence/<work-package-id>.md`, with one `source: <citation>` line per source;
- `challenges/<work-package-id>/*.review.md`, each with a `stance: opposed` line, a `verdict:` line and an `evidence-sha256:` line.

## What the definition cannot say yet

These parts of the research method have no field in the Charter contract. Each is recorded on its Charter issue. Two are approximated, as marked; the rest are left out:

- **Which transition to take out of challenge** (spec-kitty-charter #881). The method takes `reinvestigate` while a line is `investigating`, and `all_decided` once every line is decided. Nothing states that condition. **Approximated:** if `all_decided` is taken too early, `publish-findings` cannot complete, and its own `reinvestigate` transition returns the Mission to investigate. The specimen has no such edge; this one stands in for the missing condition.
- **The Mission's directory.** The Crossroads specimen had a static `path_conventions.workspace`. The directory differs for each Mission, so the guards take it from the executor (`parameters.mission_directory`) instead.
- **A line of inquiry opened during challenge** (the specimen's "units may be added by challenge-findings", #880). The challenge prompt records it as an open question instead.
- **Reviewer independence, and what an action is performed for** (#882).
- **The undertaking's outcome, published or inconclusive, and its `step_reached`** (#883). Its work-unit completion clause is **approximated** by `publish-findings`' `completes_when` (every line `accepted` or `rejected`). Here `rejected` also covers a line that could not meet the evidential standard, wider than the specimen's "refuted or out of scope".
- **Decomposition into one Work Package per line of inquiry** (#880).

## Adopt

Take it with `general-purpose`, or register it after `foundation`. Reference its artifacts as `analysis-research::<kind>:<id>`. A project that wants research without software doctrine activates `foundation` and `analysis-research` alone.

## Authored and generated files

This README and `pack.yaml` are authored. `pack-manifest.yaml` and the pack's reference page are generated and never edited by hand.
