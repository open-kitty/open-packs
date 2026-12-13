---
title: 'Open Book B: Open-Packs intellectual congruence'
description: Operation Open Book workstream B. A bounded sample of Open-Packs guidance, checked against its upstream sources, its pack text, its structured representation, Charter's resolved presentation and the Doc Kitty site, for what a consumer can actually understand.
doc_status: draft
updated: '2026-12-13'
related:
- research/e3
---
# Open Book B: Open-Packs intellectual congruence

**Commission.** The Architect, via K4 and the dispatcher, on 2026-12-13. Consumers should be able to understand each piece of guidance:

- its purpose and philosophy;
- its applicability and suitability: forces, contraindications, typical applications;
- its normative significance;
- who owns decisions, and where to escalate;
- its adaptation: alternatives, leeway, misapplication;
- its relationships and provenance.

These are qualities of the offering, not fields to fill in.

**What was read.**

- **Open-Packs** `main` at `7bb23fb` (#394 merged), pinned to charter `main` at `68ec4a5`.
- **The sample:**
  - DIRECTIVE_032, 034, 041, 046, 047 and 050;
  - the tactics avoid-gold-plating, easy-to-change and safe-to-fail-experiment;
  - the language guide java-conventions;
  - the tool guide python-supply-chain;
  - the paradigm tests-as-scaffold-not-friction, with DIRECTIVE_041.
- **Upstream sources:**
  - Pragmatic Penguin Patterns at `fbffe04`, and patterns.sddevelopment.be;
  - quickstart_agent-augmented-development at `141d273` (directives 016, 017, 022, 023 and 038).

  No source in the sample was unreachable. DIRECTIVE_041, 046 and 050 have no upstream counterpart; they are core-native. I did not reconstruct authorial intent.
- **Charter:** the service built from `68ec4a5`, over all 19 packs. I read the pack-level artefacts and an activation's effective items under `env=medium:*`.
- **Doc Kitty:** a site build of `main` with doc-toolkit 0.8.0 (66 pages, exit 0), and the generator `scripts/docs/gen_pack_reference.py`.
- **Remedy quotations:** an audit of all 51 anti-pattern quotations.

Each finding below keeps apart five things:

- **S:** source intent;
- **P:** the current pack text;
- **R:** the structured representation;
- **C:** Charter's resolved presentation;
- **O:** the observed consequence for a consumer.

## Findings, most consequential first

### 1. A human reader of the docs site sees none of it

- **R:** the sample carries purpose, scope, conditions, considerations (with basis and ref), steps, failure modes, provenance notes, and relations with `when` and `reason`.
- **Site:** each artefact appears only as a file name, in a collapsed list on its pack page, without a link. No id, title or text is shown. `gen_pack_reference.py` never reads an artefact file (`build_inventory` / `render_inventory`). It reads no `*.graph.yaml` or `drg/fragment.yaml`, and no `notes`. A companion `*.guide.md` (for example `python-supply-chain.guide.md`) is not published either.
- **C:** everything is served, see finding 2.
- **O:** every quality this workstream asks about reaches agents through Charter, but reaches no human reader of the published docs. The pack page's "Provenance & integrity" section concerns the pack checksum, not where guidance came from.
- **Class:** a new capability (artefact pages), not an editorial defect. **Referred.**

### 2. Charter serves the content faithfully, but its effective item blurs normative force

- **C, artefact read:** the pack-level read (`/packs/{pack}/artifacts/{kind}/{id}`) serves `enforcement`, `applicability` (`mode`, values), all ten considerations sections (with `basis` and `ref`), and `explicitAllowances` as a state. DIRECTIVE_050 reads `unspecified`, as intended after #394.
- **C, activation read:** the effective item (`/activations/{id}/artifacts/directive/DIRECTIVE_034?include=considerations`) carries applicability, considerations and allowances. It does **not** carry `enforcement`, and it shows `"required": false, "policy": "open"`.
- **O:** a consumer reading the item can take DIRECTIVE_034, which is `enforcement: required`, as not required. The I-1 specification (§3) says enforcement is passed through on each directive item.
- **Class:** Charter behaviour. **Referred to E2.**
- **Resolved (2026-12-13):** Charter #754 (`07a0cc34`) serves `enforcement` on every effective read. Re-read over Open-Packs `main`:
  - DIRECTIVE_034 carries `enforcement: required`, both when applicable and when inapplicable under `env=medium:human-facing-text`, so an inapplicable directive still shows its force and does not read as exempt;
  - DIRECTIVE_047 carries `enforcement: advisory`;
  - `required: false, policy: open` stays on every item, as the adoption state.

### 3. One enforcement level covers statements of different force

- **S:** UP 017 is absolute: "This way of working is not optional. Tests are to be written before any code is crafted."
- **P:** DIRECTIVE_034, after #367, separates two things:
  - an obligation: behaviour with a lasting regression risk ships with a test shown to fail;
  - a default: test-first ordering where it gives useful feedback.
- **R:** a single `enforcement: required` covers both.
- **C:** enforcement is passed through only on the artefact read (finding 2).
- **O:** a consumer cannot tell, from structure, which statements are the author's recommendation, an adopter's preference, or an established obligation. Only the prose tells them. DIRECTIVE_039's `required` with its suitability prose (#371) has the same shape.
- **Class:** this is D-C (outcome against procedural force), which was deferred. **Referred.** No pack edit is proposed before D-C.

### 4. Decision ownership and escalation from the sources were lost

- **S, UP 017 (DIRECTIVE_034):**
  - "If code changes cannot be driven through TDD (legacy tangles, external limitations), document the impediment, create safety nets (characterization tests), and notify an architect for remediation planning";
  - an exception for disposable scripts, with a recorded rationale.
- **S, UP 022 (DIRECTIVE_047):**
  - "If no persona fits … alert the Curator";
  - "Escalate … if persona guidance conflicts or is outdated";
  - split a document when audiences diverge too far, and signpost multi-persona sections.
- **P:** neither directive carries an escalation path or a named decision owner. 047 carries none of UP 022's adaptation advice. DIRECTIVE_032 does keep its escalation: a consequential ambiguity "waits for the requester or is referred".
- **R:** there is no structured home for "who decides / where to escalate". It lives in integrity rules or prose.
- **O:** on the "cannot drive this through TDD" and "no persona fits" paths, a consumer meets a rule with no route.
- **Class:**
  - Restoring the escalations adds duties, so it changes normative meaning. **Referred.**
  - 047's adaptation advice (split, signpost) is source-stated and non-normative, so it could be recorded as considerations (`mitigations` against `dis-seg`). That is an editorial candidate after a decision on finding 5.

### 5. Provenance is uneven, and directives have no place for it

- **S:** DIRECTIVE_032 ← UP 038 (and 023 for its allowances), 034 ← UP 017 and 016, and 047 ← UP 022. The three tactics come from Pragmatic Penguin Patterns.
- **P:** the three tactics record provenance in `notes`. DIRECTIVE_032 records it inside its `intent`, because the directive kind has no `notes`. DIRECTIVE_034 and 047 record no upstream at all; 047's considerations cite the Penguin persona article, not UP 022. The language guide records none, which is fine for content authored in Open-Packs, but nothing says so.
- **R and C:** a directive has no provenance field, so provenance in `intent` is served as part of its purpose.
- **O:** a consumer cannot tell where DIRECTIVE_034's absolute-to-default change came from, or that 047 has an upstream directive at all.
- **Class:** where a directive's provenance lives is a representation question. **Referred.** Once it is decided, adding provenance for 034 and 047 is editorial.

### 6. Applicability works as designed; adopters need to establish every medium they use

- **C:** with established facts `medium: [human-facing-text, source-code]`:
  - under `env=medium:human-facing-text`, 034, 041 and python-supply-chain are **inapplicable** and 047 is applicable;
  - under `env=medium:source-code`, the reverse holds;
  - each inapplicable item names the failed facet, the expected values and what was stated;
  - the tactics and 050, which have no condition, carry no mark.
- **O:** a request for `env=medium:machine-output`, such as editing a lockfile, *contradicts* that established set. 034, 041, 047 and the supply-chain guide all come back **undetermined** (`reason: contradicted`). That is correct under D2, but a project that also works on configuration must establish `machine-output`.
- **Class:** guidance for adopters (the authoring guide), not a pack defect. Editorial.

### 7. The conditions now mark boundaries, and typical applications sit in considerations

- **P and R:** after the #394 ruling:
  - the three tactics carry no condition;
  - their typical activities are a `derived` qualification ("These are typical applications, not a boundary");
  - forces and contraindications stay source-stated.
- **C:** the qualifications are served with their basis.
- **O:** a consumer sees suitability (forces, contraindications) apart from applicability. No resisting force reads as a prohibition.
- **Sources:** every Penguin article section (Enablers, Deterrents, Rationale, Consequences, Mitigation, Criticism) is represented. The Easy to Change article is `draft = true` upstream, and the pack does not call it published.

### 8. DIRECTIVE_041's medium follows from its own text

The circumvention argument aside, 041's own rules concern test configuration, not only test source:

- VC1: "no new `file.py:NNN`-keyed ratchet entries", which live in baseline files;
- IR4: never "retried-to-green", where retries are runner or CI configuration;
- skip and xfail markers, which can sit in config as well as in source.

`{source-code, machine-output}` is therefore justified on its own terms.

### 9. The 13/7 guide split is faithful

The spot-check confirms each inclusion against the guide's own words. Two inclusions rest on a single tooling-table line naming a dependency check:

- java-conventions: `dependency_audit: OWASP Dependency-Check`;
- typescript-conventions: lockfile-driven installs, pointing to the supply-chain guide.

Both are defensible. go-conventions and python-conventions mention `go.mod` or config only in code examples, so they rightly stay source-code only.

### 10. Remedy quotations: verbatim, six lost context (fixed in #398)

- **Mechanical:** all 51 quotations are verbatim, and every named procedure has a `rejects` edge.
- **Context:** in six, the quote omitted a sentence it depends on, or the rule itself. The clearest cases:
  - `no-domain-expert-validation` dropped "Do not proceed to aggregate design with an unvalidated event set";
  - `arming-auto-merge-before-the-fix-is-complete` dropped who decides, and the default.

  [#398](https://github.com/spec-kitty/spec-kitty-open-packs/pull/398) extends the six quotes, still verbatim, with no change to force.

### 11. Philosophy and relationships work where the kinds are used as intended

DIRECTIVE_041 holds the rules, and the paradigm tests-as-scaffold-not-friction holds the reasons. They are linked by `refines` with `when: an agent needs the reasons behind the rules`, and the paradigm's `rejects` edges carry reasons. Charter serves this. The docs site does not (finding 1).

### 12. Tool guides keep their hazards in prose

python-supply-chain names its main hazard in the companion guide: dependency confusion through `--extra-index-url`. Charter at `68ec4a5` accepts `considerations` on tool guides (the read carries an empty block), so the hazard could be a source-stated `resisting_forces` or `contraindications` entry. This is an editorial candidate, not done here: no bulk change before the representative cases are decided.

## Edits made

- [#398](https://github.com/spec-kitty/spec-kitty-open-packs/pull/398): six remedy quotations regain their context (finding 10).

Nothing else was changed. Findings 1–5 are referred, and 4 (the adaptation part), 6 and 12 are editorial candidates.

## For decision

1. **Artefact pages on the docs site** (finding 1). Should `gen_pack_reference.py` render per-artefact pages? Each page would show purpose, scope, enforcement, conditions, considerations, allowances, provenance and relations.
2. **Enforcement on the effective item** (finding 2), for E2: pass `enforcement` through, and make it clear that `required` and `policy` are about activation.
3. **Statement-level force** (finding 3), for D-C.
4. **Escalation and decision ownership** (finding 4). Restore UP 017's and UP 022's escalation paths into DIRECTIVE_034 and 047? This changes normative meaning.
5. **Directive provenance** (finding 5): which field (`notes`, a considerations `ref`, or a new field)? 032's in-`intent` provenance is the current workaround.
