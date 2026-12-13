---
title: 'E3: rc.4 staged artefacts (I-1)'
description: The five add-only Open-Packs artefacts staged for Charter rc.4 increment I-1, in E1's candidate shape, with the expected consumer-scenario answers. Staged here until the Charter schema and the charter pin bump exist.
doc_status: draft
updated: '2026-12-13'
related:
- research/e3
---
# E3: rc.4 staged artefacts (I-1)

**Authority.** The Architect's I-1 authorisation of 2026-12-12 (staging B), relayed by the
dispatcher. These files are **staged, not pack content**. They move into `packs/` on a topic
branch, as a PR, once the Charter schema exists and open-packs' `charter.lock.yaml` is bumped to
it. Field names follow E1's candidate shape (design §4) and rulings D7 and D10, and are expected
to change with the schema.

## Architect's ruling on the derived conditions (2026-12-13), applied in #394 @d21c9e8

This ruling **supersedes** the `applicability` column of the table below, the "Every `applicability` condition is `derived`" note, and the expected answers that follow from it. Those are kept as the staging history.

**The principle, verbatim:** "Preserve the distinction between applicability conditions, enabling and resisting forces, and typical applications. The latter two must not accidentally become exhaustive applicability restrictions. Where a condition cannot be justified as an actual boundary, retain the knowledge without that restriction. Use existing considerations and explanatory material where appropriate."

| Artefact | Staged condition | Now | Why |
| --- | --- | --- | --- |
| `avoid-gold-plating` | activity ∈ {design, implementation, review} | **none**; a `qualifications` entry (basis `current`, ref `purpose`) names design, implementation, review and design review as typical applications | The activity list is not a boundary. The challenge applies wherever a proposed abstraction appears |
| `easy-to-change` | activity ∈ {design, design-review, review} | **none**; a `qualifications` entry: design, design review, implementation, review and the analysis of an existing design | Its purpose covers "a proposed or existing design". Implementation (where design decisions are made or revised) and analysis are counter-examples to any activity boundary |
| `safe-to-fail-experiment` | activity ∈ {exploration} | **none**; a `qualifications` entry: exploration is typical, and experimentation is available in any activity | Exploration is a typical application, not a boundary |
| `DIRECTIVE_034` | activity ∈ {implementation, review} | **medium ∈ {source-code, machine-output}**, plus a `qualifications` entry (basis `derived`, ref `scope`): in review it is the standard a change is checked against, not a test-first duty on the reviewer | Its scope is executable behaviour and its configuration and glue, and it excludes documentation, so the boundary is the medium. The obligation and its relevance in review are kept apart |
| `DIRECTIVE_041` | activity ∈ {implementation, review} | **medium ∈ {source-code}** | Its scope is "all test code" |
| `DIRECTIVE_047` | medium ∋ human-facing-text **and** activity ∈ {drafting, revision} | **medium ∋ human-facing-text** only | The medium is the scope's own boundary. Review of a human-facing text is now included |
| 20 language styleguides and toolguides | (added after the book-demo review) | **medium ∋ source-code**, with the 3 supply-chain toolguides on {source-code, machine-output} | Approved as is |

**Expected answers, revised.** The rule is the same as before: changing the stated activity never changes adoption (D4).
- **No longer marked:** the three tactics. They are applicable in every read, and their typical activities are served as considerations.
- **DIRECTIVE_034 and 041:**
  - applicable under `medium: source-code` (034 also under machine-output);
  - inapplicable under `medium: human-facing-text` alone;
  - undetermined when the medium is unstated.
- **DIRECTIVE_047:**
  - applicable under `medium: human-facing-text`, in drafting, revision and review alike;
  - inapplicable under `medium: source-code` alone;
  - undetermined when the medium is unstated.

## The seven artefacts (five plus DIRECTIVE_034 and DIRECTIVE_041)

| File | Released artefact | Added |
| --- | --- | --- |
| `avoid-gold-plating.tactic.yaml` | foundation tactic | `applicability` (activity); considerations: 4 enabling, 5 resisting, 2 benefits, 3 disadvantages, 2 mitigations, 2 rationale (one from the never-shipped DIRECTIVE_007), 1 qualification; 2 failure modes from upstream 021. **The gate step is unchanged** (R-E3-1), and there is no importance item that would contradict it. |
| `safe-to-fail-experiment.tactic.yaml` | foundation tactic | `applicability` (exploration); considerations: 5 enabling, 5 resisting (incl. safety-critical and regulatory), 1 benefit, 5 disadvantages, 5 mitigations with `addresses`, 1 qualification, 1 alternative; 2 failure modes. |
| `easy-to-change.tactic.yaml` | foundation tactic | `applicability` (design, design-review, review); considerations: 5 enabling, 4 resisting, 2 benefits, 2 disadvantages, 1 mitigation, 1 qualification, 1 alternative. |
| `050-credential-handling-discipline.directive.yaml` | foundation directive | `explicit_allowances: {none_declared: {note}}` (D10). **No `applicability`**: a content decision, because the obligation scopes itself. Force is unchanged (`required`). |
| `034-test-first-development.directive.yaml` | foundation directive | `applicability` (implementation, review) only. It encodes the existing scope prose, so it is a D1 example: inapplicable while drafting or analysing, which is not an exemption. When the activity is unstated it reads "binding if applicable". Agreed with E1 as the sixth artefact. |
| `041-tests-as-scaffold-not-friction.directive.yaml` | foundation directive | `applicability` (implementation, review) only. Accepted on its own merits: 041's scope is "all test code", which pertains to implementation and review. It does not stop DIRECTIVE_034 being reached in documentation actions. Under the I-1 spec (E1 requirements FR-10) the walk runs over the in-force set and each item is judged on its own conditions. In drafting, 041 and 034 are both listed as inapplicable, and 034 carries marker (d), "reached only through inapplicable roots". That listing is the intended answer under D3 and D4. |
| `047-audience-oriented-writing.directive.yaml` | writing directive | `applicability` (medium is human-facing text, activity is drafting or revision); considerations: 4 enabling, 3 resisting, 2 benefits, 4 disadvantages, 3 mitigations, 2 qualifications (1 derived). Force is unchanged (`advisory`). The R-E3-4 rewording is **not** included. |

**What "add-only" means here.** Every existing field keeps its released value. New keys are added,
and new items are appended to `failure_modes`. No obligation, force, gate or step changes, so no
referral is needed.

**Basis of each item:**
- Every consideration is `source-stated`, quoting PPP `fbffe04`, core `623057f97`, or the current
  artefact, with one exception: the second qualification of 047 is `derived`.
- **Every `applicability` condition is `derived`** and needs the author's confirmation, together
  with the facet values. That is one batched review by the Architect.

**Provenance.** U-1's PR #386 adds the PPP provenance lines to the `notes` of the three tactics.
Those lines are not duplicated here. Rebase on #386 when it lands.

## Expected consumer-scenario answers

These are the executable check's expectations, consumed through E2's effective list and action
context with `?env=facet:value`. The scenario is the COBOL-to-Java migration book: one established
activation, with activities that change (D4).

| Stated environment | avoid-gold-plating | safe-to-fail-experiment | easy-to-change | DIRECTIVE_050 | DIRECTIVE_047 |
| --- | --- | --- | --- | --- | --- |
| `activity: analysis` (COBOL analysis) | inapplicable (`activity`) | inapplicable | inapplicable | applicable, `required` | inapplicable (`activity`); `medium` not stated |
| `activity: implementation` (Java) | applicable; considerations served | inapplicable | inapplicable | applicable, `required` | inapplicable (`activity`) |
| `activity: design-review` | inapplicable | inapplicable | applicable; considerations served | applicable, `required` | inapplicable |
| `activity: exploration` | inapplicable | applicable; `rf-domain` and its sandbox mitigation served | inapplicable | applicable, `required` | inapplicable |
| `activity: drafting`, `medium: human-facing-text` (book chapter) | inapplicable | inapplicable | inapplicable | applicable, `required` | **applicable**, `advisory`; considerations served |
| `activity: drafting`, `medium` not stated | inapplicable | inapplicable | inapplicable | applicable, `required` | **undetermined** (`medium` open, D3). Not dropped and not treated as applicable. |
| No environment stated | undetermined (`activity` open) | undetermined | undetermined | applicable, `required` | undetermined |

**DIRECTIVE_034**, under the same reads:
- `implementation`: **applicable**, `required`.
- `analysis`, `exploration`, `design-review` and `drafting`: **inapplicable**, which is not an exemption.
- No activity stated: **undetermined**, binding if applicable.

**Invariants the check asserts:**
1. Changing the stated activity never changes the activation (D4).
2. Charter returns no suitability verdict. Considerations are served unevaluated, with their
   `basis` and `ref` (D7, D8).
3. DIRECTIVE_050's allowances read "none declared" and never as "no exception possible" (D10).
4. An inapplicable directive is reported as inapplicable, not as exempted (D1).
5. No item is silently dropped while its applicability is undetermined (D3).

## Aligned with E1's I-1 specification

Source: charter `claude/e1-applicable-environments@24ec4c3`, `i1-specification.md`.

- **Conditions** are `{facet, any_of}`, with no per-condition `basis`. Foundation artefacts use
  the bare `activity`. DIRECTIVE_047 (writing pack) uses `foundation::activity` and
  `foundation::medium`. That the conditions are E3 derivations awaiting the author's confirmation
  is recorded in each file's header and goes in the PR body.
- **Considerations.** An omitted section means unspecified; there is no "none" form for sections.
- **DIRECTIVE_050** uses `explicit_allowances: {none_declared: {note, ref}}` and stays unconditional.
- **`foundation-facets.yaml`** is the staged `packs/foundation/facets.yaml`:
  - `activity` (one): analysis, design, design-review, implementation, review, exploration, drafting, revision;
  - `medium` (many): human-facing-text, source-code, machine-output.

  `medium` is `many` because the book activation's established fact is
  `medium: [human-facing-text, source-code]`. **E1 should confirm this**: the design §4 draft said `one`.
- **`book-project-copies/`** holds labelled copies of the five artefacts for Charter's example
  book-project pack, which E2 assembles. Facet references in the copies are bare, for the example
  facet pack to qualify.

Validation waits for the rc.4 pack-doctor. The PR follows this repository's rules: CI, ready on
green, and the operator merges.

## Contraindications (spec @f8fbf78 §1.4, added 2026-12-12)

A contraindication is the author's advice to avoid or adapt the practice in a named circumstance.
It differs from a resisting force, which only reduces suitability, and it is never a prohibition
on the adopter. Three items move to `contraindications`:

| Artefact | Item | Source |
| --- | --- | --- |
| avoid-gold-plating | "Teams in safety-critical or highly regulated domains may need more upfront investment: adapt the heuristic …" | PPP, Criticism & Clarifications |
| safe-to-fail-experiment | "Some domains (safety-critical, regulatory) cannot absorb repeated failures: adapt the pattern with simulations or sandboxes …" | PPP, Criticism & Clarifications, and the core import ledger |
| easy-to-change | "Some legacy systems cannot be made nimble overnight: use strangler or facade patterns …" (previously an alternative) | PPP, Criticism & Clarifications |

PPP's Deterrents lists stay `resisting_forces`.

The authoring rule for PPP "Criticism & Clarifications" now has four branches:

| The item is … | It goes to |
| --- | --- |
| a correction of meaning | `qualifications` |
| a precondition | `enabling_forces` |
| advice to avoid or adapt in a named circumstance | `contraindications` |
| a description of something done wrongly | `failure_modes` |

## Language convergence inside I-1 (Architect reversed A1; spec @b1adb45 §1.3, §2)

Staging option B is gone, and the language mechanism converges inside I-1.

- **Facet.** Add `language` (cardinality many, use applicability) to `foundation/facets.yaml`, with
  no `reserved_by`. The values are the census plus cobol: css, go, html, java, javascript, kotlin,
  php, python, rust, twig, typescript and cobol. The census was taken at open-packs `7aeb335` over
  every `applies_to_languages`.
- **Lift.** 27 artefacts and 6 drg fragments move from `applies_to_languages: [...]` to
  `applicability: [{facet: language, any_of: [...]}]`. Inside foundation the facet name is bare,
  and elsewhere it is `foundation::language`. The packs affected are javascript 8, python 6, drupal
  5, java 5, go 4, rust 4 and internal 1. The lift also covers the vocabulary-guard rule rewrite and
  routine major bumps for the stack packs under DIRECTIVE_018.
- **Overriders (L22).** No pack uses an `overrides` relation, so there is no conditional
  specialisation to report. The nearest case is `specializes_from`: seven language-conditioned agent
  profiles specialise `foundation::agent_profile:implementer-ivan`:
  - go-gwen;
  - java-jenny;
  - python-pedro;
  - rust-ruben;
  - frontend-freddy;
  - node-norris;
  - drupal-dries.

  Whether `specializes_from` with a language condition should behave like L22 is the C-2
  profile-specialisation question (ADR-0078 D4), so it is flagged and not decided here.

### Agent profiles: `specialization-context.languages` and `.frameworks` (spec §3.1)

The census below was taken at open-packs `main` after #390. Sixteen profiles carry one or both lists.

| Profile | Languages | Frameworks |
|---|---|---|
| architecture/architect-alphonso | python, typescript, java, go | django, spring, react, fastapi |
| architecture/paula-patterns | python, typescript, javascript, go, java | — |
| drupal/drupal-dries | php, twig, yaml | drupal, symfony-components, composer, drush, phpunit, twig |
| foundation/implementer-ivan | python, typescript, javascript, java, go, rust | django, fastapi, react, vue, spring |
| foundation/reviewer-renata | python, typescript, javascript, java, go, rust | django, fastapi, react, vue, spring |
| go/go-gwen | go | net/http, database/sql, log/slog, errgroup, testing, shopspring/decimal |
| java/java-jenny | java | junit5, assertj, spring, hibernate, maven, archunit |
| javascript/designer-dagmar | css, html | tailwind, material-ui, storybook |
| javascript/frontend-freddy | javascript, typescript, html, css | react, vue, svelte, tailwind, vite, vitest, playwright, storybook |
| javascript/node-norris | javascript, typescript | express, fastify, nestjs, vitest, jest, supertest, prisma, typeorm |
| pack-authoring/doctrine-daphne | markdown, yaml | — |
| planning-analysis/researcher-robbie | markdown | — |
| python/python-pedro | python | pytest, pydantic, typer, rich, fastapi, ruamel-yaml |
| rust/rust-ruben | rust | cargo, thiserror, anyhow, serde, tokio, proptest, rust_decimal |
| testing/debugger-debbie | python, typescript, javascript, go, rust, java | — |
| writing/curator-carla | markdown, yaml | — |

**Findings.**

1. **Two values fall outside the `language` facet.** `markdown` appears in three profiles and `yaml` in three, and the language census in §1.3 has neither. Both describe the medium of the work, not a programming language. The proposal is to express them on `foundation::medium` and not to widen `language`:
   - markdown maps to `human-facing-text`;
   - yaml maps to `machine-output`.

   The other way is to add `markdown` and `yaml` as language values. This is flagged for E1 and the Architect.
2. **The generalist lists are illustrative, not conditions.** Five profiles carry lists of four to six languages: implementer-ivan, reviewer-renata, debugger-debbie, architect-alphonso and paula-patterns. Each list names where the profile commonly works. Lifting a list to `applicability: any_of` would make these base profiles *inapplicable* to kotlin, php or cobol work. That contradicts the A2 outcome E1 confirmed: for COBOL work, the base implementer is the profile selected. The proposal is that these five profiles carry **no** language applicability, meaning they apply everywhere. The lists either move into the profile's prose or are dropped. Only the eight stack-specialist profiles keep a language condition.
3. **A `framework` facet is not warranted now.** The lists hold 48 distinct values, and no artefact other than a profile conditions on a framework (`applies_to_frameworks` has no uses). Only about ten values are application frameworks: django, fastapi, spring, react, vue, svelte, express, fastify, nestjs and drupal. The rest are other kinds of tool:
   - libraries: pydantic, serde, tokio, hibernate, prisma and others;
   - test tools: pytest, junit5, vitest, jest, playwright, phpunit, proptest, supertest and archunit;
   - build tools: maven, cargo, composer, vite and drush;
   - standard-library packages: net/http, database/sql, log/slog, testing and errgroup;
   - UI kits: tailwind, material-ui and storybook.

   A facet made from these lists would mostly not be a framework vocabulary. The lists record what each profile knows, not a condition for its use. The proposal is no `framework` facet in I-1, with the framework lists kept as profile prose.
   - **If the Architect wants a framework facet anyway:** it would be cardinality many, with the ten values above and no runtime families (#202). Only a specialist profile whose framework is a genuine condition would use it; today that is drupal-dries with `drupal`.
4. **Twig appears twice.** drupal-dries lists twig both as a language and as a framework. Under the lift only the `language` value remains.

**Effect on the lift.**
- 16 profile edits:
  - 8 specialists gain `applicability: [{facet: foundation::language, any_of: [...]}]`;
  - 3 markdown/yaml profiles gain a medium condition, or none;
  - 5 generalists lose their lists into prose or drop them.
- The `specialization-context.languages` and `.frameworks` keys are removed.
- **Estimate:** about half a day on top of whatever the language lift is already counted at. A framework facet, if wanted, adds about a quarter of a day more.

**E1 rulings (2026-12-12, within FR-5, so nothing goes to the Architect).** All three proposals are adopted.
1. The five generalists carry no language applicability. Their lists move to prose.
2. markdown and yaml go on `foundation::medium` (markdown → human-facing-text, yaml → machine-output), and only where a profile genuinely pertains to that medium. Otherwise they become prose.
3. There is no framework facet in I-1. The framework lists move to profile prose, and twig survives only as a language on drupal-dries.

The +0.5 day is in E1's plan.

**Applied on open-packs `claude/e3-i1-representative-content` @eb28404, accepted by E1.** There are three further content calls:
- (a) doctrine-daphne, researcher-robbie and curator-carla carry no medium condition, only prose;
- (b) drupal-dries's `yaml` goes to prose, because a conjunction would make PHP-only Drupal work inapplicable;
- (c) designer-dagmar takes no language condition. This corrects the census above: a designer is not confined to CSS and HTML.

So 7 profiles carry a language condition and 9 carry prose only.
