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
- **Lifecycle:** `research-inquiry`. A line of inquiry is `proposed`, then `investigating`, then `challenged`. It ends `accepted` (outcome `complete`) or `rejected` (outcome `complete-negative`), and may be sent back from `challenged` to `investigating`.
- **Guards** (`guard/1`, asset-backed, python 3.11 or later, 30-second limit, no network):
  - `evidence-cited` guards `investigating` to `challenged`. The line's evidence note must hold a `source:` line. It checks that a citation is present, not that the evidence is adequate.
  - `opposed-review-recorded` guards every move out of `challenged`: to `accepted` (verdict `accept`), to `rejected` (verdict `reject`) and back to `investigating` (verdict `more-evidence`). At least `min_opposed` reviews with `stance: opposed`, that verdict and the SHA-256 of the line's current evidence note must be recorded, so a review of earlier evidence does not let revised evidence through. Opposed reviews of the current evidence that record conflicting verdicts block every move out of `challenged` until the conflict is resolved. This deliberately departs from the Crossroads specimen, which asks only that an opposed review be recorded: the verdict, the evidence hash, the guard on the move back to `investigating` and the block on conflicts were confirmed by the Operator.
- **`rejected` covers three reasons:** the finding was refuted, it could not meet the evidential standard, or the line was out of scope. The record says which. The Operator's ruling fixed the five states. Separate terminal states for each reason would be expressible in Charter rc.10, and are left for the method's authors to decide.
- **Method:**
  - procedures: `spike-timebox-policy` and `domain-aware-decision-interview`;
  - tactics: `analysis-extract-before-interpret` and `opposed-review`;
  - their anti-patterns;
  - the `lightweight-prestudy-template.md` and `risk-identification-assessment-template.md` templates.
  - It also uses `foundation`'s `dialectic-research`, `review-intent-and-risk-first` and DIRECTIVE_056.

## Status of research-inquiry

**Authored and validated, not yet executed.** The pack passes Charter `service-v0.1.0-rc.10`'s pack-doctor, and the running service composes it and serves its definition. No Spec Kitty Core release runs it yet.

- **A client must supply `details.inquiry_workspace`** (below). Without it, every guarded move answers "could not evaluate" and is blocked: no current client can run the guarded moves until it passes that key.
- **It is opt-in.** `general-purpose`'s `default` preset does not activate it. Activate the mission type `research-inquiry` in a project's activation or preset to use it.
- **Every Mission frames at least one line of inquiry,** as the Crossroads specimen requires. `question.md`, the inquiry files and `findings.md` are blocking outputs. A question with no sub-questions is framed as a single line.

## What the guards assume

`guard/1`'s input keys are not published (spec-kitty-charter #879). The guards read `repository_root`, `work_package_id` and `config`. They also read this pack's own key in a generic key-value field `details`:

- **`details.inquiry_workspace`**: the research-inquiry Mission's directory, absolute or relative to `repository_root`.

These names are assumptions until #879 publishes the input shape. A request without them counts as "could not evaluate", so the move is blocked and the guards fail closed. Each guard reads a bounded amount: one file, or at most 200 review files, each of at most 1 MiB.

The guards look for these files in the Mission's directory, which the step prompts ask performers to write:

- `evidence/<work-package-id>.md`, with one `source: <citation>` line per source;
- `challenges/<work-package-id>/*.review.md`, each with a `stance: opposed` line, a `verdict:` line and an `evidence-sha256:` line.

## What the definition cannot say yet

These parts of the research method have no field in the Charter contract. Each is recorded on its Charter issue. Two are approximated, as marked; the rest are left out:

- **Which transition to take out of challenge** (spec-kitty-charter #881). The method takes `reinvestigate` while a line is `investigating`, and `all_decided` once every line is decided. Nothing states that condition. **Approximated:** if `all_decided` is taken too early, `publish-findings` cannot complete, and its own `reinvestigate` transition returns the Mission to investigate. The specimen has no such edge; this one stands in for the missing condition.
- **The Mission's workspace.** The Crossroads specimen had a static `path_conventions.workspace`. The workspace differs for each Mission, so the guards take it from the client (`details.inquiry_workspace`) instead.
- **A line of inquiry opened during challenge** (the specimen's "units may be added by challenge-findings", #880). The challenge prompt records it as an open question instead.
- **Reviewer independence, and what an action is performed for** (#882).
- **The undertaking's outcome, published or inconclusive, and its `step_reached`** (#883). Its work-unit completion clause is **approximated** by `publish-findings`' `completes_when` (every line `accepted` or `rejected`). Here `rejected` also covers a line that could not meet the evidential standard, wider than the specimen's "refuted or out of scope".
- **Decomposition into one Work Package per line of inquiry** (#880).
- **Transition actions:** none of them is in a released Charter.

## Adopt

Take it with `general-purpose`, or register it after `foundation`. Reference its artifacts as `analysis-research::<kind>:<id>`. A project that wants research without software doctrine activates `foundation` and `analysis-research` alone.

## Authored and generated files

This README and `pack.yaml` are authored. `pack-manifest.yaml` and the pack's reference page are generated and never edited by hand.
