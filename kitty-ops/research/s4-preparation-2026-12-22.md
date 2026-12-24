# S4 preparation: adopting Charter S2 in Open Packs (#459)

> **Superseded (2026-12-24).** This is a dated preparation record, kept as written. Its work landed in #493 and
> shipped in 0.4.0. Nothing here is a current instruction: paths, line numbers, "old"/"new" names and open
> questions reflect 22 Dec 2026 (Open Packs main `c29d6da`). The note was revised after its Op closed, to fold in
> the 22 Dec decisions and S2's answers. Two items did not happen as written: the S4 ADR that §2 asks for was not
> written, and the optional `replacement-of-locked` fixture was not added. For the current state, read the 0.4.0
> entry in `docs/changelog/CHANGELOG.md` and the packs on main.

Op `01MAFBN1AC55F2SJX55739EJMM` (architect-alphonso, analysis), 22 Dec 2026. This note is preparation only: no pack,
descriptor, script or test changed. Baseline: Open Packs main `c29d6da`. Charter refs: `main` `203b78a`;
`origin/s2a` (lane a, WP01, `70be870`); `origin/s2` (mission branch, `a8240f9`); `origin/s2d` (lane d, WP01–04,
`84c924c5`), which the S2 session names canonical for today. It builds on the earlier scoping report (architect lens, groups A
and C), whose findings I checked rather than re-derived. Items I could not check are marked **unverified**.

**Relayed by the S2 session on 22 Dec, now folded in:**
- WP07 opens the S2 draft PR. WP08, WP05 and WP06 follow, about a day later.
- ADR-0095 lands in that PR (WP06), before any RC tag.
- There is no further descriptor change. The 2.0 shape on `s2a` is final. WP07 adds only registration notices (`packsAwaitingUpgrade`).
- A descriptor without `pack_level` is accepted.
- WP05 renames Charter's example `built-in` pack to a neutral name and drops its tier labels. **Charter wants our name early, so that its example avoids it.**

**Decided by the Operator on 22 Dec, relayed by the dispatcher:**
- The aggregator is renamed **`general-purpose`** (§1).
- **Open Packs keeps `pack_id` `01ARWG13C000000000000000FG`.** Charter WP05 gives its renamed example pack a fresh ULID and a name other than `general-purpose` (§2). No fallback is needed.
- `pack_level` labels stay as optional display labels. The release is 0.4.0 (#483).
- Charter's S2 renames its example pack `built-in` to **`baseline`**, with a fresh ULID `01MAFKF3P1FPM2JN46QW7EB9SE` (dispatcher, 22 Dec). It collides with neither `general-purpose` nor Open Packs' pack id.
- **Decided (Operator, 22 Dec, #492):** S4 renames `packs/qa/` to `packs/quality-assurance/` and `packs/internal/` to `packs/spec-kitty-internal/`. The declared names stay unchanged. Archive and ghcr names change in the same release as the aggregator rename, as one break. Under Charter ADR-0038, placement takes a pack's id from its directory, so before this the same release read under two ids. S4's rename scope therefore also covers every path naming `packs/qa` and `packs/internal`, their `.source.yaml` files, the pack pages and the registration index, while history stays as written.

**S2's answers of 22 Dec, now folded in:**
- **Bare artifact and preset redefinition** are both refused with `pack_sibling_conflict` (HTTP 422). The refusal applies at closure composition, at registration, at activation and on a per-artifact PUT. pack-doctor reports the same code; there is no registration-only code.
- Dropping an artifact that a dependent's entry replaces is refused with 409 `artifact_referenced`.
- **`packsAwaitingUpgrade`** is a notice only. Separately, a written pack that builds on a pre-2.0 pack is refused with `pack_unreadable`, which names its remedy.
- **`OfferingPack.level`** echoes `pack_level` verbatim when present and is omitted when absent. Nothing reads it. Per-artifact reads no longer carry a level.

---

## 1. Aggregator name: recommendation `general-purpose`

**Recommendation: rename `packs/built-in` to `general-purpose`.** The release archive becomes
`general-purpose-vX.Y.Z.tar.gz`, the OCI package `ghcr.io/open-kitty/open-packs/general-purpose`, and cross-pack
references take the qualifier `general-purpose::`.

**Why this name:**
- **It names the rule that already decides membership.** `packs/built-in/README.md:8` and `docs/packs/built-in.md:36` say: "Built-in is the aggregate of the general-purpose open-packs". The six members (foundation, writing, testing, refactoring, architecture, planning-analysis) are the stack-neutral and domain-neutral packs. Stacks (`python`, `java`, …) and topical packs (`qa`, `spdd`, …) stay out (README:10-12). A reader can therefore predict the membership from the name.
- **It claims no rank, origin or authority**, as D3 requires (`wayfinder: docs/context/architect-handover-2026-12-21-keystone-consolidated.md:144-150`).
- **It pre-empts no open decision.** Wayfinder still leaves open what the product default or a "starter Charter" contains (`docs/plans/roadmap.md:338`, `open-decisions.md:560-566`). That open question rules out `default-*` and `starter`.

**Scoring.** Criteria: (a) no tier or authority connotation; (b) no collision with a glossary term, pack directory or pack name; (c) it describes the curated selection; (d) it is stable as an archive and OCI name (`^[a-z0-9]+(-[a-z0-9]+)*$`, at most 63 characters; `origin/s2a:contracts/packs/schemas/pack-descriptor.schema.json` `name`).

| Candidate | (a) | (b) collision evidence | (c) | (d) | Verdict |
|---|---|---|---|---|---|
| **`general-purpose`** | yes | No glossary term in Wayfinder, Charter `docs/glossary/**`, Open Packs `docs/glossary/index.md` or `packs/*/glossaries`. Used only as ordinary prose ("general-purpose Go doctrine", `packs/go/README.md:7`; Charter `profiles.feature:132`). No pack directory, pack name or artifact id uses it. | yes: it names the membership rule | yes | **Recommend** |
| `starter` | yes | Wayfinder uses "starter Charter" and "starter packs" for an undecided product concept (`roadmap.md:338`, `establishment-by-interview-2026-12/README.md:435`). Charter `journey-01-getting-started.feature:36` says "The starter pack's directives", meaning `qa`. | partly: suggests adoption, which D3 keeps separate | yes | Reject: pre-empts an open decision |
| `essentials` | **no**: implies "required", which blurs the required-presence floor (ruling B) | Clean in every glossary | weak | yes | Reject |
| `default-selection` | yes | "selection" is a Decided Wayfinder term for the consumer's act (`glossary.md:216`). `default` is already a preset id (`packs/built-in/presets/default.yaml:2`). | yes | yes | Reject: term collision, and it pre-empts the product default |
| `curated` | yes | Clean ("curation record" in `spk-internal-glossary.glossary.yaml:72` is unrelated) | weak: every Open Packs pack is curated | yes | Runner-up |

Also excluded under (a) or (b), as the scoping report found: `base`, `core`, `official`, `standard`, `baseline` (Core term "Parity Baseline", `spec-kitty-core.glossary.yaml:1081`) and `bundle` ("charter bundle", `:671`). `distribution` is also excluded: it is Charter's term "Distribution pack" (`origin/s2a:docs/glossary/charter/README.md:272`).

**Pack directories and names checked.** None of the 19 Open Packs directories or names collides with a candidate. Nor do Charter's example packs on `s2a`/`s2d`: book-facets, book-project, built-in, org-alt, org-base, org-mandate, project and tensions. **Ask for Charter WP05:** do not name the renamed example `general-purpose` or `curated`.

**`pack_level` label.** The Operator keeps the labels, and DC-20 says the 19 `pack_level` lines need not change (design §14.6, `origin/s2:…/design.md:1202`). The seven `pack_level: built-in` labels therefore stay. The docs must state that this label is display text, unrelated to the pack's name, and decides nothing (§4).

## 2. The synthetic `pack_id` collision

**The facts:**
- `packs/built-in/pack.yaml:2` declares `pack_id: 01ARWG13C000000000000000FG`. This is a hand-made constant, not a tool-minted ULID (`kitty-specs/foundation-writing-split-01M75HV3/research/2-architecture.md:223`).
- Charter's example pack carries the same id:
  - main: `service/packs/src/testFixtures/resources/example-packs/built-in/pack.yaml:3`;
  - `origin/s2a`: the same path, `:3`;
  - `origin/s2d`: the same path, which still says `name: built-in` at `:6`.
- Charter also uses the id as a generic test constant in 79 files on `s2a`. Among them:
  - 8 published contract scenarios, for example `contracts/charter/scenarios/journeys/journey-07-add-a-mission-type.feature:67`;
  - its example `org-base` names the id in a preset replacement: `origin/s2a:…/example-packs/org-base/pack.yaml:14,17` (`replaces: 01ARWG13C000000000000000FG`).

**Why it matters under S2:**
- The ULID is the sole stable identity ("immutable sole runtime identity", in the descriptor schema `pack_id`). Override entries name the replaced pack by it (`replaces`).
- The aggregator holds the `default` and `minimal` presets. From 2.0 on, a consumer that keeps its own `default` must write `{preset: default, replaces: <aggregator pack_id>, version}`. Charter's canonical example of exactly that entry names the same id, so a reader cannot tell the two packs apart, and a copied entry targets whichever one is configured.
- A deployment that holds both packs is refused: `PACK_DUPLICATE_ID` (`origin/s2d:service/packs/src/main/java/…/domain/PackCompositionResolver.java:178,1358`), and `requireFreePackId` at registration (`origin/s2a:…/application/PackRegistrationService.java:500-509`).

**Who pinned the old id:**
- **Open Packs scripts and release: none.** `scripts/ci/built_in_digest.py`, `scripts/release/registration_index.py`, `release_assets.py`, `publish_packages.py`, `.github/workflows/release.yml` and `charter.lock.yaml` all key on the directory name, not the id.
- **No Open Packs pack depends on it.** The only occurrence under `packs/` is its own `pack.yaml:2`, and `docs/guides/compose-packs.md:80` states that no pack depends on it.
- **Mentions that change with any decision:**
  - `docs/guides/compose-packs.md:72`: a stale example in which `qa`, under the old name `quality-assurance`, depends on the aggregator;
  - `docs/contracts/index.md:54`;
  - test constants `tests/ci/test_prompt_fragments.py:19`, `tests/ci/test_validate_pack_schemas.py:658` and `tests/docs/test_gen_pack_reference.py:257` (synthetic packs; they do not read the real descriptor).
- **External, unverified:**
  - Core 3.x hard-coded `_BUILTIN_PACK_ID` (`kitty-specs/foundation-writing-split-01M75HV3/research/3-consumers.md:19`). Core 4.0 "no longer pins, fetches or ships a pack" (scoping report), so this pin is probably gone.
  - Consumers' own `depends_on` entries naming the id.

**Recommendation: keep the aggregator's `pack_id` and ask Charter WP05 to give its renamed example a fresh ULID.**
- Keeping the id honours S2's own principle: identity survives a rename, and S3 compares across renames by ULID (design `:771`, §14.6 `:1200`).
- Open Packs' aggregator is the lineage holder. It was seeded from Core's built-in (`packs/built-in.source.yaml:10-14`); Charter's example copied it.
- WP05 is already rewriting that example's name and labels, so a new id there costs Charter one fixture and the scenarios that read it. Its many other uses of the constant are for unrelated synthetic packs and can stay.
- **Fallback:** if Charter declines, Open Packs mints a fresh ULID in S4. That is acceptable only because S4 is the single break and no consumer has written 2.0 override entries yet. It departs from design §14.6, so it needs an Operator ruling.
- Either way, record the decision in the S4 ADR that supersedes `docs/architecture/adr/2026-11-11-1-split-built-in-…`.

## 3. Rename blast radius

The grep counts 326 files mentioning `built-in` outside `.git` and `site/`. Many use "built-in" in another sense and are **not** the pack:
- Core's built-in mission types or actions, for example `packs/cave-kitty/missions/cave-dev/steps/*.prompt.md:5`;
- the tier;
- plain English, for example `packs/python/styleguides/python-conventions.styleguide.yaml:11` and the `--self-test` help text in the `qa/assets/*` scripts.

S4 renames the pack and rewrites the tier prose. Other senses stay.

**Must change in S4:**
- **The pack itself:** `packs/built-in/` (directory, `pack.yaml:4` `name`, `README.md`, `presets/default.yaml:3` description); `packs/built-in.source.yaml` (rename it, and rewrite its stale "core fetches" text at `:1-9`); `pack-manifest.yaml` and the digests, regenerated.
- **Scripts:**
  - `scripts/ci/charter_service_check.py`: docstring `:16-24` and `:72` (`BUILT_IN`), plus the level logic `:430-437,443-451,503-518,545-547`. Registration becomes "every pack, dependencies first", and `check_invalid` stages each fixture with its dependency closure rather than "the built-in level".
  - `scripts/ci/built_in_digest.py:2,21,28,30-31`: point it at the new directory and keep the file name, because kitty-stack calls it (see external below).
  - `scripts/docs/gen_pack_reference.py:156-170`, which puts the aggregator first, and `:494` ("Pack level" stays as a label).
  - `scripts/ci/check_vocabulary.py:5`; `scripts/ci/validate-packs.sh:12,23`; `scripts/ci/validate_pack_schemas.py:1185-1216` (the house rule, §5).
  - `scripts/release/registration_index.py:49`: make `pack_level` optional, and at `:123` pass the label through as `level` when present (Operator: `level` follows the label).
- **Tests:**
  - `tests/ci/test_validate_pack_schemas.py` (44 lines);
  - `tests/docs/test_gen_pack_reference.py` (25);
  - `tests/release/test_release_assets.py` (10) and `test_registration_index.py` (3);
  - `tests/ci/test_pack_digest.py` (10), `test_prompt_fragments.py:174,201,209` (`built-in::` qualifier) and `test_charter_pack_doctor.py:1225-1234`;
  - `tests/vocabulary/test_check_vocabulary.py`.
- **Repository docs:**
  - `README.md:34-40,62-68,117,136` and `packs/README.md:5,42-54`;
  - `docs/index.md:44-59`, the 8 tier docs (§4), `docs/packs/built-in.md` (generated) and `docs/packs/index.md`;
  - `docs/guides/{contribute-a-pack:78,getting-started:116,use-a-charter-pack:14,99,contributing:51-68,index:31}.md`;
  - `.github/workflows/validate-packs.yml:218`.
- **Member and pack READMEs:**
  - the six members (for example `packs/foundation/README.md:3`: "a member of the `built-in` distribution"; "Place the pack beside `built-in`" in `testing`, `architecture` and `refactoring` `README.md:16`);
  - the opt-in stacks (`go`, `rust` `README.md:46`: "`built-in` does not include this pack");
  - `packs/internal/README.md:6-21`, which speaks of the "built-in tier".
- **Pack artifacts naming the pack or tier:**
  - `packs/foundation/glossaries/spec-kitty-core.glossary.yaml:639,693,863,962,970,1216` (the pack-tier term);
  - `packs/foundation/agent_profiles/README.md:3`;
  - `packs/internal/directives/spec-kitty-*.directive.yaml` ("the built-in DIRECTIVE_…" means "the foundation pack's"; reword it).
  - These change artifact content, so they ride the version bumps S4 makes anyway.
- **#379's id rename** rides the same break: `packs/architecture/pack-manifest.yaml:149`, `drg/fragment.yaml:134,157`.

**Historical record, leave as written:**
- `docs/changelog/CHANGELOG.md` (for example `:546`);
- `docs/architecture/adr/*` (supersede by a new ADR with pointers);
- `docs/research/*` and `docs/plans/*`;
- every `kitty-specs/**` file (226 files) and every `kitty-ops/**` file;
- the per-member provenance paragraphs "carved out of `packs/built-in/` by #73" (for example `packs/java/README.md:22-29`). They describe history, but they link `packs/built-in.source.yaml`: point the link at the renamed sidecar, or drop it.

**Not ours (Core-generated project config), leave:** `.kittify/agent_profiles_manifest.json` and `.kittify/charter/{charter.yaml,charter.md,interview/answers.yaml}`. These use Core's `source_layer: built-in` and `${SPEC_KITTY_PACKS_ROOT}/built-in/…` layout.

**External consumers (all unverified):**
- the OCI package `ghcr.io/open-kitty/open-packs/built-in`. A new package name starts a new package (`publish_packages.py:151` builds `namespace/<pack>`), and the old package keeps its published versions;
- the archive `built-in-vX.Y.Z.tar.gz` (`release_assets.py:223`);
- kitty-stack's `open-packs digest`, which calls `built_in_digest.py` (`packs/built-in.source.yaml:20-21`);
- the registered pack slug, which must equal `name`, so consumers re-register under the new name;
- consumers' `built-in::` qualifiers and their `depends_on`;
- open #212 ("built-in: add java-ddd preset").

## 4. Docs drafts (the tier docs)

The eight docs come from design §14.6 (`origin/s2:…/design.md:1192-1195`), confirmed by a grep for `pack_level`, tier and level under `docs/`.

**Common message.** Packs compose only through dependencies.
- A pack built on others (`depends_on`, `parent_pack`) wins over them for an artifact only where it says so: `{artifact, replaces, version}`, or `{preset, replaces, version}` for a preset.
- A bare redefinition of a dependency's id is refused (`pack_sibling_conflict`).
- Unordered holders need a settlement `{artifact, member, version}` from a common dependent that holds no copy.
- Must-haves are the union of every governing copy.
- Only an `open` copy can be replaced. Foundation locks `agent_profile:generic-agent` (`packs/foundation/policy.yaml`).
- `pack_level` is a free label that decides nothing.
- **Where the break falls:** no Open Packs pack changes outcome (design §8, re-verified at `c29d6da` by the scoping report), so the break falls on **consumers' own packs**. Those packs need `schema_version: "2.0"`, and an explicit entry wherever they redefine an id or a preset (`default`, `minimal`) of a pack they build on.

1. **`docs/architecture/overview.md:51,62-65`.** Replace "merge built-in → org → project" and the three numbered levels with:
   - the closure of a project's activation: its packs and their `depends_on`/`parent_pack` dependencies;
   - one rule: a pack that builds on another may replace that pack's copies explicitly, and nothing is decided by where a pack comes from or by its label;
   - the aggregator, introduced as an ordinary pack that gathers the general-purpose packs and holds the default presets.
2. **`docs/contracts/index.md:36,50-58,147`.**
   - Descriptor table: `schema_version` is the required `"2.0"`; `pack_level` is optional display text of at most 64 characters, one line; add an `overrides` row covering the three forms.
   - Delete `PACK_LEVEL_MISMATCH`/`MISSING` (gone, design §14.6).
   - Rewrite the example descriptor with the new name.
   - Replace "built-in-level packs ship per-kind shards" with "packs that ship per-kind shards", naming them.
3. **`docs/glossary/index.md:23-25`.**
   - "Charter Pack": drop "declares its tier".
   - Retire "Pack tier"; replace it with **"Pack label (`pack_level`)"**: optional display text, decides nothing.
   - Add **"Override entry"** (replacement, preset replacement, settlement) and **"Dependency specificity"**, which links to Wayfinder's term (`glossary.md:211`).
4. **`docs/organisations/index.md:3,16-30`.** Replace "The three tiers" with "How an organisation governs":
   - its pack depends on the packs it builds on (for example the aggregator);
   - it states replacements explicitly;
   - it makes artefacts mandatory with a preset, and the must-haves bind as the union;
   - it locks with `policy.yaml`;
   - where a project's own pack sits is its business, not a level.
5. **`docs/guides/compose-packs.md:3,23-38,60-80,105-110`.**
   - Remove field-merge, `replaceable-builtins.yaml` and the layer order.
   - Show worked YAML for a replacement and a preset replacement, plus the refusal a consumer sees without one.
   - Fix the stale `qa` example (`:60-73`).
6. **`docs/guides/author-a-charter-pack.md:58,178-191,209`.**
   - Replace the "id collides with a built-in → field-merge, `overrides` edge, `replaceable-builtins.yaml`" section with "Replacing something you build on": declare `overrides` in `pack.yaml`; the copy must be `open`.
   - Set `pack.yaml`'s field list to 2.0.
7. **`docs/packs/index.md:48,99`.** "`pack_level`/`depends_on`" becomes "`depends_on`". Replace "org-tier pack" with plain wording. Name the aggregator and its membership rule.
8. **`docs/guides/validate-a-pack.md:82,235,262-271,346,379,478`.**
   - Drop "built-in-level ones included" and the level-based staging.
   - Remove the house-rule row "An id declared by a pack of another level" (`:346`, `:379`) and the count it adds to ("five" → "four" schema-pass house rules; seven → six in all, per `validate-packs.sh:38,54`).
   - Extend the `pack_sibling_conflict` row (`:478`) with bare redefinition and missing preset replacement.

**Also in S4:** the member READMEs ("built-in-level pack … decision 7"), `packs/README.md:42-51` and `packs/internal/README.md:9-21`, the same message, shorter.

## 5. Fixture plan

**Every fixture moves to `schema_version: "2.0"`.** These are the 5 invalid fixtures and `valid/example-pack`, none of which declares it today (`tests/fixtures/*/*/pack.yaml`). Without it, each is refused `pack_unreadable` first:
- `unknown-dependency` (expects `pack_dependency_unknown`) would then fail `check_invalid` (`charter_service_check.py:503-528`);
- the four that expect `pack_unreadable` would pass for the wrong reason.

`parent_pack: null` and `pack_level: org` remain valid (`s2a` schema properties; `pack_level` is optional). Keep the labels there, as in the packs.

**New invalid fixtures (S2 refusal witnesses).** Each depends on a real member, by ULID and exact range.

| Fixture | Shape | composition | registration | pack-doctor |
|---|---|---|---|---|
| `bare-redefinition` | Depends on `foundation` and holds a directive with a foundation id (for example `DIRECTIVE_001`), with no `overrides` | `pack_sibling_conflict`: `origin/s2d:…/PackCompositionResolver.java:179-184` (doc: "a holder that redefines a copy of a pack it builds on without a replacement entry"), `:1030`, `:1049-1060`; design §3 Refusals `origin/s2:…/design.md:233` | `pack_sibling_conflict` (422; S2, 22 Dec) | `pack_sibling_conflict` (S2, 22 Dec) |
| `preset-redefinition` | Depends on the aggregator and holds `presets/default.yaml` with no `{preset, replaces, version}` | `pack_sibling_conflict`: `origin/s2d:…/PackCompositionResolver.java:1242`, `:1268-1272` ("… without a preset replacement entry"); design `:238` | `pack_sibling_conflict` (422; S2, 22 Dec) | `pack_sibling_conflict` (S2, 22 Dec) |
| optional: `replacement-of-locked` | Depends on `foundation` and replaces `agent_profile:generic-agent` with a well-formed entry | `override_not_permitted` (design `:239`, C21); not checked on `s2d` | **pending S2** | **pending S2** |

Two harness changes:
- `check_invalid` must stage each fixture with its dependency closure, not "the built-in level" (`:507`, `:518`).
- The precheck (`validate_pack_schemas.py --cross-pack`) accepts all three. Mark each `precheck: accepted`: Open Packs adds no local copy of the rule (Decision 4 in the scoping report).

**House-rule retirement:**
- **Delete the rule:** `scripts/ci/validate_pack_schemas.py:1185-1216`, the levels map `:1204` and the first bullet of the docstring.
- **Delete its unit test:** the cross-level half of `tests/ci/test_validate_pack_schemas.py:605-622`. Keep the dangling-bare-edge half.
- **Invert, rather than delete:** `tests/ci/test_charter_pack_doctor.py:1225-1234` (`id-re-declared-at-another-level`, `assert_clean`). It is the tripwire the file describes ("when one fails, the pinned pack-doctor judges that rule, and the Python copy can go", `:1217-1222`). Under S2, `top` builds on `base` with no replacement entry, so pack-doctor refuses it. Rewrite it as `bare-redefinition-is-the-charters`, asserting pack-doctor's refusal; the code is `pack_sibling_conflict` (S2, 22 Dec).
- Update the docstrings at `scripts/ci/validate-packs.sh:33-54` and `.github/workflows/validate-packs.yml:156`.

## 6. Open questions for the S2 session

Answered on 22 Dec, see the top of this note: the `pack_id`, the refusal codes, `packsAwaitingUpgrade` and the offering's `level`. One remains:

1. **The release.** Which tag carries S1+S2 (`charter.lock.yaml` moves from `service-v0.1.0-rc.7`), and does the lifecycle provision (#845) ride it?

The optional `replacement-of-locked` fixture's code (`override_not_permitted`) was not confirmed; check it on the S2 PR when it opens.

**Open Packs-side decisions, for the Operator:**
- the name (§1): decided, `general-purpose`;
- the `pack_id` fallback (§2): not needed, Charter changes its example's id;
- the per-pack `pack_version` bumps, including whether the aggregator's members move in lockstep;
- the 0.4.0 release notes.
