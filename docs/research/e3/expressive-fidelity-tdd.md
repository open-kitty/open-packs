---
title: 'E3: expressive fidelity, with TDD as the reference case'
description: Whether existing Open-Packs material can convey a technique's philosophy, rationale, when to avoid or adapt it, its alternatives and the evidence it intends, tested against two reported agent failures. It identifies genuine gaps, not missing fields.
doc_status: draft
updated: '2026-12-12'
related:
- research/e3
---
# E3: expressive fidelity, with TDD as the reference case

**Commission.** K4 design transfer §10 item 2 (Wayfinder `claude/confident-sagan-5q30br@2ae3c03`,
`dispatch/2026-12-12-k4-charter-knowledge-composition-delegated-judgement.md`), relayed by the
dispatcher. **Lead:** E4. **Evidence:** `spec-kitty-open-packs@8cdc2ea` (main); upstream
`quickstart_agent-augmented-development@141d273`. Everything here is source inspection only.
Nothing was run against an agent.

**The two failures the Architect reported:**
- **(a)** A refactoring whose new tests asserted that private methods had been removed.
- **(b)** Documentation tests that asserted the document contained itself.

## 1. Can the material express each quality? (DIRECTIVE_034 and its relations)

| Quality | Present? | Where (✔ = read) |
| --- | --- | --- |
| **Philosophy** | **Yes, and well** | Paradigm `tests-as-scaffold-not-friction` ✔: "Tests exist to protect change, not to obstruct it. A test earns its place by failing exactly when the contract it guards is violated and passing otherwise." It also covers "False confidence and false friction" and "The desiderata are the value system". |
| **Rationale** | Yes | DIRECTIVE_034 intent ✔: "Behavior a future edit could break unnoticed ships with a test that detects that break". DIRECTIVE_056 ✔ says practices serve benefits. |
| **When to adapt** | Yes, for one case | DIRECTIVE_034 ✔: configuration and glue work take recorded run or gate evidence (`[evidenced-by-run]`) instead of a test. |
| **When to avoid** | **Implicit only** | DIRECTIVE_034 scope ✔ covers "refactoring **that changes observable output**". Behaviour-preserving refactors and documentation fall outside it only by omission. Nothing says "a behaviour-preserving refactor or a documentation change needs no new test". |
| **Alternatives** | Partly | The evidence route for configuration and glue [C]. `DISCIPLINED_REFACTORING` ✔: an existing green suite is the evidence, with characterization tests "before the first move" where coverage is missing. No alternative evidence is named for documentation. |
| **Intended evidence** | **Yes, precisely** | DIRECTIVE_034: "a test shown to fail when that behavior is broken". `acceptance-criteria-non-vacuity` ✔: "could this test fail?", "does red mean broken?", and the change-detector question ("would it only fail when someone changes the configuration on purpose? … do not write it"). |
| **Explicit prohibition of the failures** | Yes, in one place | DIRECTIVE_056 ✔: "Do not introduce tests solely to increase coverage …"; "Do not assert incidental implementation names, **private structure** or interaction sequences unless they represent an intentional guarantee." |

**Conclusion.** The *content* to prevent both failures exists:
- failure (a) is covered by DIRECTIVE_056 and the change-detector check;
- failure (b) is covered by the no-op and tautology checks: the paradigm names "a tautological or
  wiring-only assertion", and the non-vacuity tactic asks "could this test fail?".

What lets the failures through is not missing knowledge, but how the knowledge is **expressed and
connected**.

## 2. Genuine gaps (not missing fields)

**G1. Salience asymmetry between the obligation and the warning.**
- DIRECTIVE_034 (`required`, unconditioned) has about 35 inbound relations ✔. Every implementer
  profile `requires` it "when writing or reviewing the tests that accompany an implementation", and
  so do the paradigms, procedures and styleguides.
- DIRECTIVE_056 has **one** inbound relation, an internal refinement ✔. Its claim to prevail over
  contradicting doctrine is prose only, with no edge.
- The paradigm `tests-as-scaffold-not-friction` is reached only through 041, 054, one tactic and
  action scope.
- So an agent working through relations meets "write a test" far more often than "don't write a
  proxy test". Both failures are what you would expect from that imbalance.

**G2. The avoidance is implicit.**
- "Refactoring that changes observable output" excludes pure refactors only by contrast. The
  upstream source was explicit: UP 017 ✔, "Refactoring Phase — What You Cannot Touch: Test code or
  test logic … Tests must remain green throughout refactoring." That explicitness was lost.
- *Genuine gap:* an explicit qualification. "A behaviour-preserving refactor or a documentation
  change is not behaviour with a lasting regression risk. Its evidence is the existing suite
  staying green, or the documentation checks, not a new test. Asserting that a structure was
  removed, or that a document contains its own text, is a change detector."
- This is a content addition (a qualification under D7). No field is needed.

**G3. Context reachability.**
- The refactoring cluster (`DISCIPLINED_REFACTORING`, `disciplined-refactoring-cycle`, the refactoring
  tactics) has **no relation** ✔ to DIRECTIVE_056, the non-vacuity tactic or the scaffold paradigm.
- The documentation cluster (DIRECTIVE_037, DIRECTIVE_042 and their procedures) has none either ✔.
  DIRECTIVE_037 even asks that "acceptance checks or recorded manual verification map back to the
  updated canonical examples" ✔, which an agent may read as a request for documentation tests.
- The guidance exists, but it is not where failures (a) and (b) happen.
- *Fix:* pack content. Relations from the refactoring and documentation directives to the
  non-vacuity tactic and DIRECTIVE_056. No schema change.

**G4. Applicability.** DIRECTIVE_034 is unconditioned, so it is served during drafting and analysis.
The I-1 sixth artefact (activity is implementation or review) addresses this: inapplicable while
drafting, which is not an exemption.

**G5. No anti-pattern artefacts for the two failures.** No anti-pattern describes "a test that
asserts a refactor's structural change" or "a self-confirming documentation test" ✔. Searched for
change-detector, tautolog, self-confirm and structure. The anti-pattern kind is the natural carrier:
bad example, good example, remedy.

## 3. Would the current material steer an agent away from both failures?

**Only an agent that already holds DIRECTIVE_056 and the non-vacuity tactic in context, and weighs
them against DIRECTIVE_034.**

- Under the `default` preset all three are in force, so the material is *available*.
- It is not *salient* at the point of action (G1 and G3), and the avoidance is implicit (G2).
- An agent following DIRECTIVE_034's relations from an implementer profile reaches the obligation
  without the warning.

The fault lies in expression and composition, not in a missing schema field.

## 4. Proposed content changes (pack content only, for the continuing recovery)

All of these are within E3's remit. None changes force.

1. **DIRECTIVE_034 qualification.** Add the explicit avoidance from G2. It restates the scope's
   intent, which was explicit upstream in UP 017.
2. **Relations:**
   - `DISCIPLINED_REFACTORING` → `suggests` → `tactic:acceptance-criteria-non-vacuity`, when
     tempted to add a test for a behaviour-preserving move;
   - DIRECTIVE_037 and DIRECTIVE_042 → `suggests` → the same tactic, when verifying documentation;
   - DIRECTIVE_034 → `suggests` → DIRECTIVE_056, when deciding whether a test is the right evidence.
3. **Two anti-patterns, in the testing pack:**
   - `asserting-a-refactors-structural-change`: bad example asserts a private method no longer
     exists; good example has no new test, the existing behaviour tests stay green, and any test
     that pinned the old structure is updated to assert behaviour (per `DISCIPLINED_REFACTORING`);
   - `self-confirming-documentation-test`: bad example reads the page and asserts it contains the
     sentence just written; good example uses a link, lint or render check, or an example that is
     executed against the system it documents.
4. **The I-1 DIRECTIVE_034 condition** (already staged).

**Open for E4.** Whether the "prevails" relationship of DIRECTIVE_056 should be a relation at all,
for example a meta relation over a family of practices, rather than prose. This is a relationship
grammar question (K4 §10 item 1), not E3's to decide.

## 5. Additions from E4 (charter `claude/e4-values-creeds@2e5b233`)

**How DIRECTIVE_034 reaches documentation work.** In a local charter build (`914d0e6`, with
open-packs `8cdc2ea`), DIRECTIVE_034 is served in `documentation/generate` and
`documentation/design` with `appliesThrough: project`:
- the path is DIRECTIVE_041, which is project-wide (no action or mission-type scope) and
  `requires` DIRECTIVE_034;
- three project-wide tactics also `suggest` DIRECTIVE_034: `bdd-scenario-formulation`,
  `test-minimisation` and `work-package-completion-validation`.

E3 response: the I-1 staged set now also conditions DIRECTIVE_041 on activity implementation or
review, on its own merits (its scope is "all test code").

*Correction from E1 and E4:* this does **not** stop the reach. The walk runs over the in-force set and
each item is judged on its own conditions, so in drafting both directives are listed as
inapplicable, and DIRECTIVE_034 carries marker (d). That is the intended answer under D3 and D4.
Whether 041 should be project-wide at all is a separate content question. It would be expressed by
adoption scope, not by I-1.

**Precedence of DIRECTIVE_056.** E4's answer to the open question in §4: "prevails" is precedence
on conflict, which is the adopter's governance, so it stays prose. Salience is solved with
existing relations instead. PR #389 accordingly uses DIRECTIVE_034 `refines` DIRECTIVE_056 and
DISCIPLINED_REFACTORING `requires` DIRECTIVE_056. `suggests` does not raise salience in the action
context; E4 refers that mismatch as P-2.

**Existing capital that is inconsistently expressed.** The paradigm `tests-as-scaffold-not-friction`
links to DIRECTIVE_041 and DIRECTIVE_054 only in its prose summary. A comparable paradigm,
`trunk-based`, uses `requires` relations. The philosophy is present, but the paradigm does not
carry its directives along.

**Procedure title, outcome intent.** DIRECTIVE_034 is titled "Test-First Development", a
procedure, while its intent is mostly about an outcome: "Behavior a future edit could break
unnoticed ships with a test that detects that break, whatever order it was written in". A single
`enforcement: required` covers both, so an adopter cannot hold the outcome binding and leave the
procedure as advice. This is an input to D-C (outcome obligations against procedure obligations).
It is not a content change E3 makes.
