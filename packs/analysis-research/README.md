# Research inquiry pack (`research-inquiry`)

A runnable Mission Type for research by lines of inquiry. Each line is a Work Package that is investigated,
challenged by an opposed reviewer, and accepted or rejected. Two executable guards check that a finding cites a
source and that an opposed review is recorded. It builds on `foundation` and is not a member of `general-purpose`:
a project adopts it, and trusts its executable guards, on purpose.

## Contents

- **Mission type:** `research-inquiry`, with four steps:
  - `frame-question`: the question, its evidential standard and one Work Package per line of inquiry;
  - `investigate`;
  - `challenge-findings` (role `reviewer`), which can send the Mission back to `investigate`;
  - `publish-findings`, which ends it.
- **Lifecycle:** `research-inquiry`. A line goes from `proposed` to `investigating`, then `challenged`, then
  `accepted` (outcome `complete`) or `rejected` (outcome `complete-negative`), and may be sent back from
  `challenged` to `investigating`.
- **Guards** (`guard/1`, asset-backed, python 3.11 or later, 30-second limit, no network):
  - `evidence-cited` guards `investigating` to `challenged`: the line's evidence note holds a `source:` line. It
    checks that a citation is present, not that the evidence is adequate.
  - `opposed-review-recorded` guards `challenged` to `accepted` and to `rejected`: at least `min_opposed` (here 1)
    reviews with `stance: opposed` are recorded for the line.

## Status

**Authored and validated, not yet executed.** The pack passes Charter `service-v0.1.0-rc.10`'s pack-doctor and its
running service. No Spec Kitty Core release runs it yet; Core's rebuild plans to.

## What the guards assume

`guard/1`'s input keys are not published (spec-kitty-charter #879). The guards read `repository_root`,
`work_package_id` and `config`, and, in a generic key-value field `details`, this pack's own key:

- **`details.inquiry_workspace`**: the research-inquiry Mission's directory, absolute or relative to
  `repository_root`. A client that runs these guards passes it through the generic field. It is not a
  Mission-specific `guard/1` key (Operator ruling, 25 Dec 2026).

Every one of these names is an assumption until #879 publishes the input shape. A request without them is "could
not evaluate", so the move is blocked: the guards fail closed. Each guard reads a bounded amount: one file, or at
most 200 review files, each of at most 1 MiB, with no network.

They read these files in the Mission's directory, which the step prompts tell performers to write:

- `evidence/<work-package-id>.md`, with one `source: <citation>` line per source;
- `challenges/<work-package-id>/*.review.md`, with a `stance: opposed` line.

## What the definition cannot say yet

These parts of the research method have no field in the Charter contract. They are left out, not approximated:

- **Which back-edge to take from challenge** (spec-kitty-charter #881). `challenge-findings` declares `more_evidence`
  to `investigate` and `sufficient` to `publish-findings`. Nothing states that `more_evidence` applies while a line
  is `investigating`, or `sufficient` once every line is decided. The prompt says so.
- **Reviewer independence** (#882). The opposed reviewer should not be the investigator. No field states it, and no
  published guard input carries the performers.
- **What an action is performed for** (`per`, #882).
- **The undertaking's outcome and completion condition** (#883). `publish-findings` declares
  `completes_when [accepted, rejected]`, and `findings.md` is a blocking output. The Mission's own outcome, published
  or inconclusive, has no field.
- **Decomposition.** No field states that `frame-question` opens one Work Package per line of inquiry.
- **Transition actions.** They are not in a released Charter.
