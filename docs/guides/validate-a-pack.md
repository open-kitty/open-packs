---
title: Validate a pack
description: Validate a Charter Pack against the charter pack schemas, pack-doctor and the charter service, read the findings, and understand the CI gate run on every pull request.
doc_status: wip
updated: '2026-12-30'
kind: How-To
related:
- guides/author-a-charter-pack
- guides/publish-a-pack
---
# Validate a pack

A Charter Pack is valid when every file in it matches the JSON Schema the charter assigns to
that kind of file. The schemas are owned by
[`spec-kitty-charter`](https://github.com/open-kitty/spec-kitty-charter) (`contracts/packs/schemas/`,
mapped to files by `contracts/packs/file-kinds.yaml`). This repository validates against them
directly; it does not use the spec-kitty core CLI as its validator, and compatibility with core's
own pack validator is not a requirement.

## Run the validator

```bash
pip install pyyaml jsonschema
python3 scripts/ci/validate_pack_schemas.py ./packs/my-pack
```

The script reads the charter's pack contract at the pin in
[`charter.lock.yaml`](../../charter.lock.yaml) (see [The charter pin](#the-charter-pin)).
`scripts/ci/charter_contract.sh` obtains it under `~/.cache/open-packs/charter-contract/<commit>` (or
`$XDG_CACHE_HOME`), once per run:

- **On a release pin**, it uses the versioned artifact the charter publishes (#524): the `contract_tag` release's
  `packs-contract.tar.gz`. The archive is refused unless its SHA-256 is `contract_sha256`, and the release's
  published sums must agree. `packs-contract.tar.gz.sha256` must state the same digest, and every file of the archive
  must match `packs-contract.sha256`, with nothing missing or extra. The archive's `RELEASE.json` must name the pinned
  tag and commit.
- **On a main pin**, it fetches `contracts/packs` at `commit` with one `git` fetch, retried.

So with no contract directory given, a run needs network access to github.com. Without it, the schema tests and the
guard-1 test error, because they cannot obtain the contract; they do not skip. Point `--contract DIR` (or
`$CHARTER_CONTRACT_DIR`) at a local copy of the contract to work offline; a copy the resolver stamped for another
commit is refused. Name several directories to check
several packs in one run.

Exit codes:

- `0` — every pack passes.
- `1` — at least one schema violation or a file in a retired layout. Each is
  printed with the file, and a schema violation with the schema and the location inside the file.
  Fix and re-run.
- `2` — the validator cannot judge and fails closed: the contract cannot be obtained, a contract
  directory is stamped for another commit than the pin, a schema does not load, a file of a known
  kind has no schema mapping, or a pack has no file checked.

Each file is mapped to its schema by name: `*.directive.yaml` to the directive schema,
`pack.yaml` to the pack descriptor, `presets/<id>.yaml` to the preset schema, `*.mission-type.yaml`
to the mission-type schema, and so on. Markdown files (the pack document `README.md`, toolguide guides, mission
step prompts and guidelines) are read into a title, preamble and sections model and validated as
that. Assets, templates, other READMEs (a mission template's or an asset's notes) and other files the contract lists as exclusions or payloads are
not schema-checked.

The validator classifies a file as the charter at the pin does (`file-kinds.yaml`): the `files`,
`exclusions`, `retired` and `payloads` rules first, as written and in lower case (charter #661); then a root file that differs only in letter case
from a ruled root file (`Readme.md`, `PROVENANCE.MD`, `Pack.yaml`), refused as `retired` under the rule it
shadows; last the `ignored` rule, which takes Markdown nothing else models, in any letter case. The charter
leaves an ignored file out without refusing it, and a registration reports it as `file_not_held`.
Operator ruling R34 (#331) lets authors keep notes and logs in a pack, so a stray file never fails here:
- orientation notes (a `README.md` at any depth) are carried silently;
- any other ignored file (a stray `docs/notes.md`, a guide or prompt in the wrong place, a skill body no
  skill's `body_path` names) is warned as `file_not_held`;
- a file no rule takes at all (a `.txt` or `.json` beside the artifacts, a misspelt artifact name, a shard
  below the pack root, a `charter.yaml`) is warned as `file_not_held` too, as the charter does (charter #554,
  ruling Q1).

**Misspelled companions (R38).** The schema pass lints companion names. Each finding is a PR annotation on the
file itself, never a failure:
- **Missing companion**, on an artifact whose `*_path` key (`prompt_path`, `guide_path`, `body_path`) names a
  file the pack lacks, read from the artifact's directory or, as a DRG node's `body_path` is, from the pack root.
  This also catches a stem typo whose name still matches a rule (`implemnet.prompt.md`).
- **Possible misspelled companion**, on a stray file with the companion it was probably meant to be:
  - a file beside such a missing companion with a similar name (`implement.promt.md` beside a missing
    `implement.prompt.md`);
  - otherwise, a file whose suffix is close to a companion suffix the contract models (`.guide.md`,
    `.prompt.md`, `.guidelines.md`, `.prompt-fragment.md`, or `.skill.md` for skill bodies). A suffix of five
    letters or fewer may differ by one inserted, dropped or swapped letter (`.gudie.md`, `.skil.md`), a
    six-to-nine-letter one by one edit (`.promt.md`), a longer one by two. So ordinary words such as
    `still.md` or `slide.md` are not flagged.

A reference that cannot be resolved (an overlong name, a NUL byte) is not judged by the lint.

A misnamed companion does not slip through: pack-doctor still refuses the pack, because the companion its
artifact names is missing (`<ref>: missing`, e.g. `steps/implement.prompt.md: missing`). Only a stray file that
nothing names is left as a warning.

A file a skill's `body_path` names is held as that skill's companion, whatever its name. pack-doctor warns on
the same stray files, as `file_not_held`, and its round trip leaves them out, so they never fail the gate. The
checks run on every pack.

## What the schemas catch

| Condition | Result |
| --- | --- |
| A required field is missing, or a field has the wrong type or pattern (for example a lowercase directive `id`) | Violation |
| A field the schema does not define (the schemas are closed), such as an `anti_patterns` list in a styleguide or a procedure | Violation |
| A DRG fragment with a provenance header, or an edge end that is a bare id rather than `<kind>:<id>` | Violation |
| A preset in the old shape (`name`, bare id strings, `mission_type_activations`) | Violation |
| A file in a retired layout (for example `mission.yaml` beside a mission type), or a root case variant of a ruled file (`Readme.md`) | Violation |
| A file no rule models (`notes.txt`, `x.tactic.yml`, `drg/tactic.graph.yaml`) | Warning (`file_not_held`), not held |
| Markdown only the `ignored` rule takes, other than a `README.md` (an orphan skill body included) | Warning (`file_not_held`), not held (R34, #331) |

The schemas check each file on its own. The checks that look at packs together are the charter's:
pack-doctor and the charter service judge them, see [The charter service job](#the-charter-service-job).

## The CI gate in this repository

Every pull request runs two jobs of `.github/workflows/validate-packs.yml`, and the one required
check, `Validate packs gate`, needs both.

Each job reads the charter's pack contract once (#519), through the local action
[`.github/actions/charter-contract`](../../.github/actions/charter-contract/action.yml), after any move of the
pin. [`scripts/ci/charter_contract.sh`](../../scripts/ci/charter_contract.sh) downloads the pinned contract release
and verifies it, as above; nothing caches it. Every later step reads it through `$CHARTER_CONTRACT_DIR`. A contract
that cannot be had or checked fails the job. With the contract present,
the guard-1 interface test runs through `scripts/ci/run_unskipped_tests.py`, so a skip fails the gate.

**`Charter Pack validation`** is the fast pre-check. It runs
[`scripts/ci/validate-packs.sh`](../../scripts/ci/validate-packs.sh), which:

1. validates every pack under `packs/` and `tests/fixtures/valid/`
   against the charter schemas, refuses a symbolic link or any other entry that is not a regular file
   or directory (its read guard, see [The read guard](#the-read-guard)), and runs the two manifest
   house rules (see [Pack manifests](#pack-manifests)). The other per-file rules are pack-doctor's
   (see [The per-file rules](#the-per-file-rules));
2. checks that every pack under `tests/fixtures/invalid/` **fails** schema validation, so a
   validator that passes everything turns the job red (a fixture marked `precheck: accepted` in its
   `expected-code` file is well formed file by file, so it must pass here and is refused by the
   service instead);
3. checks the packs together for the house rules, what the charter does not judge by ruling (see
   [The house rules](#the-house-rules));
4. checks the content of every pack for the two pack-content house rules: no citation of a Spec Kitty
   source file in a consumer pack, and no relative link that leaves its pack (see
   [The house rules](#the-house-rules)).

The vocabulary guard and the release and vocabulary tests run even when validation fails, so one
run shows all the red.

### Recorded pack digests

Every pack records a digest of its own files, so no pack content changes unnoticed. The digest
covers every file in the pack directory except the root `pack-manifest.yaml`, and is recorded in
`packs/<name>.source.yaml`, beside the directory and outside what it hashes. A pack with a
`pack.yaml` and no sidecar fails, as does a stale sidecar or a sidecar with no pack.

- After editing a pack, run `python3 scripts/ci/pack_digest.py --update` and commit the changed
  sidecar. It restamps stale sidecars, creates missing ones and leaves a fresh one untouched. The
  script needs pyyaml: `pip install pyyaml`, or `uv run --with pyyaml python3 scripts/ci/pack_digest.py --update`.
  Only git-tracked files count, so `git add` a new file first; untracked and ignored files never
  change the digest.
- To run what CI runs, use
  [`scripts/ci/check-pack-digests.sh`](../../scripts/ci/check-pack-digests.sh), which calls
  [`pack_digest.py --check`](../../scripts/ci/pack_digest.py).

Three digests are not interchangeable. The sidecar's `tree_digest.value` is the snapshot with
`pack-manifest.yaml` excluded. A core pin's `tree_digest.value` is the clean-tree-sha256, and a core
pin's `snapshot_sha256` includes the manifest. Never copy one into the other's place.

### Pack manifests

Every pack, and every valid fixture, carries the `pack-manifest.yaml` the charter derives (#255; charter
ADR-0042 as amended 2026-11-12). The schema pass refuses a pack or valid fixture without one (a house rule,
below). Its lists come from the pack itself, never from an author:
- one constituent for each artifact file the pack holds, with its kind, id and path (an anti-pattern file
  included);
- one entry for each `presets/<id>.yaml`.

Both lists are in path order, and the hashes are stamped from the files. pack-doctor judges the manifest
(#347): a manifest with any other lists is `manifest_membership`, and a `content_hash` or `manifest_hash`
that does not match the pack's bytes is `manifest_stale`, one violation per field. The schema pass derives,
restamps and verifies no manifest.

After adding, removing, renaming or editing an artifact or a preset, restamp the manifests with the
pinned charter's `pack-doctor remediate`. The easiest way is to re-apply the pin you already have:

```bash
python3 scripts/ci/charter_pin.py apply \
  --commit "$(python3 scripts/ci/charter_lock.py commit)" \
  --release-tag "$(python3 scripts/ci/charter_lock.py release_tag)" \
  --jar-sha256 "$(python3 scripts/ci/charter_lock.py jar_sha256)" \
  --pack-doctor-sha256 "$(python3 scripts/ci/charter_lock.py pack_doctor_sha256)" \
  --contract-tag "$(python3 scripts/ci/charter_lock.py contract_tag)" \
  --contract-sha256 "$(python3 scripts/ci/charter_lock.py contract_sha256)"
```

This leaves the lock's values as they are. It gets the jar of the pin with
[`charter_pack_doctor_jar.sh`](../../scripts/ci/charter_pack_doctor_jar.sh) (Java 25; on a `main` pin it builds
the jar, so it also needs github.com and the Gradle repositories). It then runs `remediate` once over every pack
and valid fixture, from the repository root, and restamps the digests (`pack_digest.py --update`) and the pack
pages. It exits non-zero when `remediate` refuses a pack or leaves the tree red, and prints the command that
restores the tree.

`remediate` does more than stamp the manifest: it rewrites every file the charter models in the round trip's
canonical form. The meaning stays the same, but comments, quoting, key order and line folding may change
(charter ADR-0036), and a key whose value is null or empty is dropped. Neither a comment in a modelled file, a
`pack.yaml` included, nor such a key survives a restamp (operator ruling `01M8A5ZNJTETCBFCC4H5G0VHQ6`). Files the
charter does not hold are left as they are. What `remediate` repairs and refuses is in the charter's guide,
[Check packs](https://github.com/open-kitty/spec-kitty-charter/blob/acb4b140b0a69172556ad168fe66f54be82297d5/docs/guides/check-packs.md#repair-a-pack).

The schema pass keeps two manifest checks of its own, both house rules in
[`validate_pack_schemas.py`](../../scripts/ci/validate_pack_schemas.py):
- **A missing manifest** (decision `01M8HRXNHS6BR5NMN4JDW7FC7X`). A pack or valid fixture without a
  `pack-manifest.yaml` is refused, and the message names the fix, `pack-doctor remediate <pack>`, which writes
  one. pack-doctor treats the manifest as optional and accepts a pack with none. An invalid fixture is exempt:
  its `expected-code` names its own refusal.
- **A graph node that no file of the pack declares** (#182; decision `01M8BMA8KVQH0CXKAT05RW7Z9X`). Such a node is
  reported unless the manifest lists it, because `manifest_membership` derives its lists from the files and does
  not see it. The fix is to declare the node in a file the pack holds, or to drop the node. Listing it in the
  manifest is no fix: a constituent needs a `path`, `manifest_membership` refuses an entry the pack does not
  hold, and `remediate` drops it (decision `01M8HRXTV087JETYTTQ8121J4F`). Actions, templates and mission types are
  exempt (`MANIFEST_EXEMPT_NODE_KINDS`); a node kind the script does not know fails closed.

## The charter service job

**`Charter service validation`** asks the charter service itself (charter
[ADR-0070](https://github.com/open-kitty/spec-kitty-charter/blob/main/docs/adr/0070-charter-tests-own-example-packs-not-open-packs-content.md):
the charter no longer tests this repository's content, so this repository proves its own packs
valid through the service, at a pinned charter version). The job:

1. reads the pin, and obtains the service: the release jar `spec-kitty-charter-service-<version>.jar`
   with its SHA-256 checked when the pin names a release, otherwise the pinned commit
   built with `./gradlew :deployable:bootJar` (Java 25);
2. **gates every pack on the charter's pack-doctor** (#252, #345; charter ADR-0075 decision 9, ADR-0083,
   ADR-0070 decision 4 as amended 2026-11-13). pack-doctor is the charter's own whole-pack check, a CLI over
   the same validation a registration runs. The gate runs `pack-doctor validate --round-trip --full`, which
   runs five checks:
   - each pack (`PACK`);
   - the closure of the set with its presets (`CLOSURE`);
   - each pack's substep delegations, references and step enhancements' targets over its `depends_on`
     closure, the references an agent profile writes included (`REFERENCES`);
   - the relation rules a registration runs on each root's closure, such as a cycle among its agent profiles'
     `specializes_from` edges (`RELATIONS`);
   - the round trip through the charter's model, compared by meaning (`ROUND_TRIP`).

   The report lists `RELATIONS` only when pack-doctor judged a root with it, which needs a root whose closure
   composes and has no `REFERENCES` problem. What each check judges, the report and the exit codes are in the
   charter's guide,
   [Check packs](https://github.com/open-kitty/spec-kitty-charter/blob/acb4b140b0a69172556ad168fe66f54be82297d5/docs/guides/check-packs.md).
   What pack-doctor judges and what stays in this repository is in
   [What pack-doctor covers and what stays here](#what-pack-doctor-covers-and-what-stays-here).
   - **The jar.** [`charter_pack_doctor_jar.sh`](../../scripts/ci/charter_pack_doctor_jar.sh) gets the jar of
     the pin. On a release pin, it checks that the tag points at the lock's `commit`, downloads
     `pack-doctor-<version>.jar` from the pinned release, and refuses any digest but `pack_doctor_sha256`. On a
     `main` pin, it fetches `commit` and builds the jar with `./gradlew :pack-doctor:packDoctorJar`
     (Java 25). Both release jars, this one and the service jar, pass the same two checks
     ([`charter_release_asset.sh`](../../scripts/ci/charter_release_asset.sh)): the tag must point at `commit`,
     and the download goes to `<jar>.part`, which takes the jar's name only once its digest matches. A failed,
     partial or mismatched download leaves nothing behind. Getting the jar and running it are one step, so a
     jar that cannot be had fails the gate.
   - **The run.** [`charter_pack_doctor.py`](../../scripts/ci/charter_pack_doctor.py) runs it over every pack
     and valid fixture together, one `--pack <dir>` each, under
     `LC_ALL=C.UTF-8`. The JSON on standard output, the `PackDoctorReport`, is what the gate reads.
   - **What fails the job:**
     - any exit but 0, **exit 2 included**: exit 2 is a usage fault or a failure outside a pack read, and
       nothing was judged. That is a failure, never a skip;
     - a problem in the report;
     - a check that was skipped or did not run: all five must run. After a refusal, a check that did not run
       is listed under the refusal as its consequence, not as a second fault;
     - a warning other than `file_not_held`, or a warning line it cannot read. `file_not_held` is printed as
       a notice: a stray file warns, never fails (R34, #331);
     - a report it cannot read as this run's `PackDoctorReport`: a top-level key besides `tool`, `inputs`,
       `checks`, `packs`, `skipped`, `problems` and `summary`, a `tool.name` other than `pack-doctor`, options
       that do not record `--full` and `--round-trip`, or a `summary.exit_code` that is not the run's own. Each
       of these is also a fault, named on its own:
       - a check in `checks` that the charter does not define, or checks out of the charter's order;
       - a check in `skipped` other than `CLOSURE`, `REFERENCES` and `RELATIONS`, a check skipped twice, or a
         check both run and skipped;
     - a pack left out of the verdict, or reported twice.
   - **The invalid fixtures.** The same script then checks each pack under `tests/fixtures/invalid/`, from
     a copy without its `expected-code` (pack-doctor models no such file), beside the dependency closure it
     names: the packs of `packs/` and `tests/fixtures/valid/` it reaches over `depends_on` (none for most
     fixtures; the pack a redefinition fixture redefines, #459). It must exit 1 with the code the
     fixture's `pack-doctor:` line names, in a problem or one of its violations. A fixture accepted, or refused
     with another code, fails the job.
   - **The pin's own answers.** The same step then runs `tests.ci.test_charter_pack_doctor.RealPackDoctor`
     against the jar: the invalid fixtures, this checkout's packs, and scratch packs that pin what the jar
     judges and what it leaves to this repository (see
     [What pack-doctor covers and what stays here](#what-pack-doctor-covers-and-what-stays-here)).
   - **The report.** Each run's `--report` file and its standard error are uploaded as the
     `charter-pack-doctor-report` artifact.
   - **It replaced** the charter's `driftTest`, which the job used to build from the pinned source: the same
     round trip under the same rule.
3. **composes**: places every pack of `packs/` and `tests/fixtures/valid/` in a configuration root as
   `<root>/packs/<directory name>/` (a placed pack is served by its directory; there is no other
   configuration), starts the service over it and calls `GET /api/v1/offering`. It must answer 200 and
   name every pack with every `depends_on` resolved. The offering's `level` only echoes the optional
   `pack_level` label: it must equal the label when the pack declares one and be absent when it does not
   (charter ADR-0095 decision 7). A refusal
   (`pack_unreadable` or a composition code) fails the job and prints the problem document;
4. **registers**: on a second, empty root with registration on, sends every pack of `packs/` and
   `tests/fixtures/valid/` whole with `PUT /api/v1/packs/{packId}`, dependencies first (placing and
   registering are two ways to give the service any pack, and none has a special place: charter ADR-0094,
   ADR-0095; nothing reads `pack_level` to choose a pack, #459), and polls `GET /api/v1/pack-registrations/{id}` until it ends. A `refused`
   registration fails the job and prints its problem and violations. The whole tree is uploaded
   (less a fixture's `expected-code`). A registration holds only files the service models: a retired
   file (`pack.md`, `PROVENANCE.md`, `org-charter.yaml`, or a root case variant of a ruled file) is
   refused as `retired`, any other file the service does not model is warned as `file_not_held` and
   left out (charter #554, ruling Q1), and a file an exclusion or the `ignored` rule takes is left out and reported as a `file_not_held`
   diagnostic. Every diagnostic of a succeeded registration is printed as a notice. Each
   `file_not_held` file is classified with the schema validator's mirror of the pinned contract: a file the
   mirror also leaves out (excluded, ignored or unmodelled) stays a notice, as R34 (#331) asks; a file the
   mirror classifies as held content fails the job, because the mirror has drifted from the pin;
5. **proves it is not vacuous**: every pack under `tests/fixtures/invalid/` must be refused with the code
   its `expected-code` file names, once when composed and once when registered, each time beside the
   dependency closure it names (placed). A fixture accepted, or refused
   with another code, fails the job. pack-doctor's check of the fixtures runs in step 2.

The `expected-code` file of a fixture holds `key: value` lines:

```text
composition: pack_unreadable      # the code of the refusal of GET /offering
registration: validation_failed   # the code of the refused registration's problem
precheck: accepted                # optional: the schema pre-check cannot see this refusal
pack-doctor: case_variant         # a code pack-doctor's report must carry, in a problem or a violation
```

`legacy-shapes` holds 3.x-era files and is refused as unreadable and invalid;
`unknown-dependency` is well formed and refused only for composing with a pack nobody configured.
`malformed-pack-version` is the valid example pack with a `pack_version` that is not a version. The schema
pass accepts it, and the service and pack-doctor refuse it (`pack_version_invalid`).
`bare-redefinition` depends on `foundation` and holds `DIRECTIVE_001` with no `{artifact, replaces, version}` entry;
`preset-redefinition` depends on `general-purpose` and holds a `default` preset with no `{preset, replaces, version}`
entry. Charter S2 refuses each `pack_sibling_conflict`, the same code at composition, at registration and in
pack-doctor (charter ADR-0095), and the schema pass accepts both.

Run it locally, with the jar of the pin (Java 25 on the `PATH` or in `JAVA_HOME`):

```bash
jar="$(scripts/ci/charter_service_jar.sh /tmp/charter-service)"
python3 scripts/ci/charter_service_check.py --jar "$jar"
```

and pack-doctor, at the pin (Java 25):

```bash
jar="$(scripts/ci/charter_pack_doctor_jar.sh /tmp/charter-service)"
python3 scripts/ci/charter_pack_doctor.py --jar "$jar"
```

`charter_service_check.py` takes any service jar, so a jar you built from a charter branch tells you
whether a pending charter change would break these packs. It exits `0` when everything passed, `1` when a
check failed and `2` when it could not run. `charter_pack_doctor.py` exits the same way; add
`--report-dir DIR` to keep each run's report and standard error.

### What pack-doctor covers and what stays here

<a id="what-pack-check-covers-and-what-stays-here"></a>

Each row below was tried against the jar of the pin with a scratch pack holding the fault, run as the gate runs
it: every row has a test in `RealPackDoctor` (above), which also checks, for a refused row, that the fault alone
causes the refusal. What pack-doctor refuses is retired from the schema pass: the charter's answer is the rule
(#348). What it accepts stays here as a house rule, unless an operator ruling retires it (see
[The house rules](#the-house-rules)). For what pack-doctor judges beyond these rows, see the charter's
[Check packs](https://github.com/open-kitty/spec-kitty-charter/blob/acb4b140b0a69172556ad168fe66f54be82297d5/docs/guides/check-packs.md#check-what-registration-checks).

| Fault | pack-doctor at the pin | Judged by |
| --- | --- | --- |
| A preset item that no pack of the preset pack's own closure (over `depends_on` and `parent_pack`) declares | refused: `preset_item_undeclared` (`CLOSURE`) | pack-doctor |
| A `must_have` preset item that no pack of that closure holds as a file | refused: `preset_item_not_held` (`CLOSURE`) | pack-doctor |
| A graph edge end that is bare and held only by another pack, qualified with a pack outside the `depends_on` closure, or qualified with a pack that does not hold it | refused: `pack_reference_unqualified`, `pack_reference_pack_missing`, `pack_reference_artifact_missing` (`REFERENCES`) | pack-doctor |
| A step enhancement whose target step does not exist | refused: `pack_reference_artifact_missing` or `pack_reference_pack_missing` (`REFERENCES`) | pack-doctor |
| A step enhancement whose target step's prompt is missing | refused: `artifact_schema_error` at the target's mission type file (`PACK`) | pack-doctor |
| A manifest whose lists differ from those the files derive (an unlisted anti-pattern file included) | refused: `manifest_membership` | pack-doctor |
| A stale `content_hash` or `manifest_hash` in `pack-manifest.yaml` | refused: `manifest_stale` | pack-doctor |
| An agent-profile reference that is bare and held only by another pack of the writer's `depends_on` closure, qualified with a pack outside that closure, or qualified with a pack that does not hold it. pack-doctor reads all five reference lists and their `excluding` values; the real-jar tests cover `directive-references`, `tactic-references` and `collaboration.operating-procedures` | refused: `pack_reference_unqualified`, `pack_reference_pack_missing`, `pack_reference_artifact_missing` (`REFERENCES`) | pack-doctor |
| A directive reference written as a short code (`010`, `foundation::003`) | refused: `validation_failed`, holding `artifact_schema_error` at `#/directive-references/<n>/code` (`PACK`) | pack-doctor |
| An agent-profile reference that is bare and held by no pack, or qualified with the profile's own pack | accepted ([spec-kitty-charter#685](https://github.com/open-kitty/spec-kitty-charter/issues/685)) | no one: retired by operator ruling `01M8M3NHYPEKR3B1NMKQ0C0SPE` |
| An agent-profile reference that is bare and held only by a pack outside the writer's `depends_on` closure | accepted ([spec-kitty-charter#685](https://github.com/open-kitty/spec-kitty-charter/issues/685)) | no one: retired by operator ruling `01M8SJ36Y18B648M35W63E3MEB`, which extends `01M8M3NHYPEKR3B1NMKQ0C0SPE` |
| A cycle among agent profiles' `specializes_from` edges within one closure | refused: `specialization_cycle` (`RELATIONS`) | pack-doctor |
| A `specializes_from` cycle between packs that are never in one closure | accepted: from each root, the other pack's profile is a bare endpoint the root does not hold ([spec-kitty-charter#685](https://github.com/open-kitty/spec-kitty-charter/issues/685)) | no one: retired by operator ruling `01M8M3NX792SNKX0EYTHMNTS36` |
| An id redefined by a pack that builds on its holder, with no `overrides` entry (a bare redefinition, of an artefact or a preset) | refused: `pack_sibling_conflict` (`CLOSURE`) | pack-doctor (the level house rule that refused an id of another level retired with the level, #459) |
| A bare graph edge end that resolves to no node of any pack | accepted | `--cross-pack` (DIV-007) |
| A graph node that no file of the pack declares, left out of the manifest | accepted: `manifest_membership` derives its lists from the files | the schema pass (`unlisted_nodes`) |
| A pack without a `pack-manifest.yaml` | accepted: the manifest is optional to the charter | the schema pass (decision `01M8HRXNHS6BR5NMN4JDW7FC7X`) |
| A prompt-fragment slot the target step's prompt does not declare | accepted | `--cross-pack` |
| A preset whose `id` is not its file stem | refused: `validation_failed`, holding `artifact_schema_error` at `presets/<stem>.yaml#/id` (`PACK`) | pack-doctor |
| A pack with a `README.md` or a `pack-manifest.yaml` and no `pack.yaml` | refused: `validation_failed`, holding `pack_unreadable` at `pack.yaml` (`PACK`) | pack-doctor |
| An asset sidecar whose `path` names no payload the pack holds under `assets/` | refused: `validation_failed`, holding `asset` at the sidecar: `payload assets/<path> does not exist`, or `asset path '<path>' escapes the pack's assets/ root` (`PACK`) | pack-doctor |
| A step enhancement whose `id` is not its file stem, that fills a slot more than once, or whose companion fragment does not exist | refused: `validation_failed`, holding `artifact_schema_error` at the enhancement's `#/id`, or `prompt_fragment_invalid` (`PACK`) | pack-doctor |
| A step prompt slot that is malformed (an invalid id, declared twice, nested, an end marker with no start, an end marker closing another slot, no end marker) or that holds text | refused: `validation_failed`, holding `prompt_slot_malformed` or `prompt_slot_not_empty` (`PACK`). Under a descriptor with no `schema_version`, a slot holding text is a `prompt_slot_not_empty` warning, and the gate fails on it | pack-doctor |
| A slot marker in a prompt fragment | refused: `validation_failed`, holding `prompt_fragment_invalid` (`PACK`) | pack-doctor |
| An HTML comment that names `:start` or `:end` without ending in it (`<!-- see x:end of the list -->`), in a step prompt or a prompt fragment | accepted: the charter reads it as text | no one: retired by operator ruling `01M8SNNQNV1398X8HQ7T98XS26` |
| A symbolic link in a pack, to a file or a directory, inside the pack or outside it | refused: `validation_failed`, holding `pack_entry_linked`: `<entry>: is a symbolic link; a pack holds no links` (`PACK`) | pack-doctor, and the schema pass's read guard |

**Directive references.** The `code` of a `directive-references` entry in an agent profile is the directive's
id, written `[<pack>::]DIRECTIVE_NNN`: bare for a directive of the profile's own pack (`DIRECTIVE_010`), and
qualified for one of another pack (`foundation::DIRECTIVE_003`). The pinned charter refuses a short code (`010`,
`foundation::003`), because the `code` does not match the schema's pattern. pack-doctor reports
`validation_failed` holding `artifact_schema_error` at `#/directive-references/<n>/code`
([spec-kitty-charter#673](https://github.com/open-kitty/spec-kitty-charter/issues/673)). It then runs only
`PACK` and `ROUND_TRIP`, and lists `CLOSURE`, `REFERENCES` and `RELATIONS` under `skipped`. Write the id, not a
number to expand.

**Stray files (R34, #331).** A stray file, ignored (`notes.md`) or unmodelled (`notes.txt`, a log), is a
`file_not_held` warning in the schema pass, the service check and pack-doctor alike: pack-doctor's round trip
leaves out a file the charter does not hold. Nothing fails it.

### The house rules

`--cross-pack` judges only the house rules: what the charter does not judge, by ruling (#348; C-005, charter
ADR-0083 decision 18). Each is named in [`validate_pack_schemas.py`](../../scripts/ci/validate_pack_schemas.py)
beside its ruling:

- a bare graph edge end that resolves to no node of any pack (DIV-007);
- a prompt fragment whose slot the target step's prompt does not declare. The charter refuses one only for a
  stored activation that has it in force (C38). A step with no `prompt_path` has no prompt, so it declares no
  slot.

The schema pass also keeps two per-pack house rules, a missing manifest and the graph node no file declares
(`unlisted_nodes`; see [Pack manifests](#pack-manifests)). Each of these four has a test in
`RealPackDoctor` that pins the charter's acceptance and fails when a later pin refuses the case. A fifth, an id
re-declared by a pack of another level (charter ADR-0053 decision 6), retired with the level in S4 (#459): under
charter ADR-0095 the charter refuses a bare redefinition itself, and its tripwire now asserts that refusal
(`test_a_bare_redefinition_is_the_charters`).

Two pack-content house rules read what a pack says rather than its shape. Each is its own script, run by
`validate-packs.sh` after the schema pass:

- a pack other than `packs/spec-kitty-internal` cites no file of the Spec Kitty source repository
  ([`check_source_repo_citations.py`](../../scripts/ci/check_source_repo_citations.py)). A consumer project
  does not have `src/specify_cli/` or `tests/architectural/`, so such a path sends the reader nowhere. Spec
  Kitty vocabulary a consumer does have (`kitty-specs/<mission>/`, `WP01`, `FR-001`) is not a citation, and
  neither is a path pinned to a commit (`open-kitty/spec-kitty@623057f97 src/doctrine/...`), which is
  provenance;
- a relative markdown link resolves to a file inside its own pack
  ([`check_relative_links.py`](../../scripts/ci/check_relative_links.py)). A pack is installed on its own,
  so a link into the rest of this repository is dead where the pack is used. Mission templates are skipped:
  they are rendered into the consumer's Mission directory, where their links resolve.

Each script keeps a closed grandfathered list, `ALLOWED`, of the offenders present when it landed, with one
reason per entry. The list takes no new entry and only loses entries: a new offender is fixed, not listed, and
an entry that no longer occurs fails until it is removed. So six house rules remain in all.

Everything else across packs is pack-doctor's, the agent-profile references and the `specializes_from` cycles
included. These Python rules are retired:
- the three agent-profile reference rules pack-doctor now refuses at `REFERENCES` (a bare reference held
  only by another pack of the closure, a qualifier outside the `depends_on` closure, a named pack that does
  not hold the reference). Each has a real-jar test of the refusal;
- by operator ruling `01M8M3NHYPEKR3B1NMKQ0C0SPE`, the two stricter agent-profile reference rules, which
  were never charter rules (charter
  [`kitty-specs/pack-doctor-coverage-01M7YMQK/research/rule-coverage.md`](https://github.com/open-kitty/spec-kitty-charter/blob/acb4b140b0a69172556ad168fe66f54be82297d5/kitty-specs/pack-doctor-coverage-01M7YMQK/research/rule-coverage.md)
  row 6): a bare reference that no pack holds, and a reference qualified with the profile's own pack.
  pack-doctor accepts both;
- by operator ruling `01M8SJ36Y18B648M35W63E3MEB`, which extends `01M8M3NHYPEKR3B1NMKQ0C0SPE`, the refusal
  of a bare reference held only by a pack outside the writer's `depends_on` closure. pack-doctor accepts it;
- by operator ruling `01M8M3NX792SNKX0EYTHMNTS36`, the `specializes_from` cycle rule. It pooled every pack's
  edges, so it also refused a cycle between packs that are never composed together. pack-doctor refuses a
  cycle within one closure (`specialization_cycle`, at `RELATIONS`) and accepts one across closures;
- by operator ruling `01M8SJ3BTTP00SNQ9Y8FGBC6WB`, the schema pass's per-file copies of charter rules (see
  [The per-file rules](#the-per-file-rules));
- by operator ruling `01M8SNNQNV1398X8HQ7T98XS26`, the slot-word comment rule. It refused an HTML comment that
  names `:start` or `:end` without ending in it, in a step prompt or a prompt fragment. The charter takes a
  comment as a slot marker only when its trimmed text ends in `:start` or `:end`, so it reads this one as
  text, and pack-doctor accepts the pack.

`RealPackDoctor` pins the charter's acceptance of each case the retired house rules refused that pack-doctor accepts. Its tests cite
[open-kitty/spec-kitty-charter#685](https://github.com/open-kitty/spec-kitty-charter/issues/685), the charter
issue the reference and cycle rulings asked for. A `--cross-pack` test checks that nothing is reported for
an own-pack-qualified profile reference, a bare profile reference no pack holds, or a two-profile
`specializes_from` cycle, so a retired rule cannot come back under another name.

#### The per-file rules

Operator ruling `01M8SJ3BTTP00SNQ9Y8FGBC6WB` retires the schema pass's copies of the per-file rules that
pack-doctor's `PACK` check judges. Each copy was deleted after a `RealPackDoctor` test showed the pinned jar
refuses the case, with the same pack without the fault as its control. These rules are now judged only by
pack-doctor (see the rows in [What pack-doctor covers](#what-pack-doctor-covers-and-what-stays-here)):

- a preset's `id` is its file stem: `artifact_schema_error` at `presets/<stem>.yaml#/id`;
- a pack with a `README.md` or a `pack-manifest.yaml` has a `pack.yaml`: `pack_unreadable` at `pack.yaml`.
  The pack-doctor gate also refuses any directory under `packs/` without a `pack.yaml`;
- an asset sidecar names, by a `path` relative to `assets/`, a payload the pack holds: `asset`;
- a step enhancement's `id` is its file stem, it fills each slot once, and each companion it names exists:
  `artifact_schema_error` at `#/id`, and `prompt_fragment_invalid`;
- a step prompt's slot markers are well formed and each slot is empty: `prompt_slot_malformed` and
  `prompt_slot_not_empty` (a warning under a descriptor with no `schema_version`, on which the gate fails);
- a prompt fragment holds no slot marker: `prompt_fragment_invalid`.

#### The read guard

The schema pass refuses a symbolic link in a pack, to a file or a directory, and any entry that is not a
regular file or a directory. This is the pass's own read guard, not a house rule. Without it, the pass would
follow a link to a file and read and validate the file it points at, outside the pack too, and would pass a link
to a directory silently (decision
`01M8SNNT5FWVS6TWVA55TCZC1W`, amended by `01M8SPC3274JKBSQ8Z3R0GWZ92`). pack-doctor refuses the same links at
`PACK` as `pack_entry_linked`, which `test_a_symlinked_entry_is_refused_as_pack_entry_linked` pins.

### What the service owns

The Python composition rules this repository used to run under `--cross-pack` were each tried against
the service with a deliberately broken scratch pack. The service refuses these, so they are no longer
judged by the validator:

| Rule (was `--cross-pack`) | The service refuses it as |
| --- | --- |
| A pack with no `pack.yaml` | `pack_unreadable` |
| A shared `pack_id` / a shared `name` | `pack_duplicate_id` / `pack_name_conflict` |
| A `depends_on` naming no pack | `pack_dependency_unknown` |
| A `depends_on` cycle | `pack_dependency_cycle` |
| An edge joining a node to itself | `pack_unreadable` |
| A bare edge end held only by another pack | `pack_reference_unqualified` |
| A qualifier outside the pack's `depends_on` closure | `pack_reference_pack_missing` |
| A qualified edge end the named pack does not hold | `pack_reference_artifact_missing` |
| The same id held by two packs that do not build on one another, unsettled; a pack that redefines an id or a preset of a pack it builds on without an `overrides` entry; an `overrides` entry naming a pack it does not build on | `pack_sibling_conflict` |
| An enhancement without exactly one `enhances` edge, or one whose target is not `action:<type>/<step>` | `pack_unreadable` (`validation_failed` at registration) |

## The charter pin

[`charter.lock.yaml`](../../charter.lock.yaml) is the one pin of the charter. The schema validator and
the service job both read it, so the schemas, the service and pack-doctor always come from the same charter.
Today it names a charter release:

```yaml
commit: 583749b19814ebc191022d6db233c2b73acb16a6   # 40 lowercase hex characters; never a branch or a tag
release_tag: v0.3.0   # the vX.Y.Z[-pre] release of `commit` (service-v… up to 0.1.0); empty for a main pin
jar_sha256: 4fd95735371d989de3821a944c30409bed2dee4d9afd3c855130bf24df888483   # the service jar's SHA-256; required with release_tag
pack_doctor_sha256: 544f033a50b643ac17f55a28d4f7948b85666fcc27798585e496f3b1300bd56d   # the pack-doctor jar's SHA-256; required with release_tag
contract_tag: v0.3.0   # the same vX.Y.Z[-pre] tag (contract-packs-v… up to 0.1.0); required with release_tag
contract_sha256: 5d195bb2dddc2c2b25384d6b5c3348785e4cd4465656689e59137037dfa3137c   # its packs-contract.tar.gz's SHA-256
```

Every script fails closed on anything but a full commit. The pin names a charter release or pre-release
by default (operator ruling, 2026-11-18). For a release pin, set:
- `release_tag`;
- `jar_sha256` and `pack_doctor_sha256`, from the release's two `.sha256` assets;
- `contract_tag`, the release that holds the packs contract (the same `v*` tag; for a `service-v*` release, the
  `contract-packs-v*` one at the same commit), and `contract_sha256`, from its
  `packs-contract.tar.gz.sha256` asset (#524);
- `commit`, the commit the tags point at.

The job then downloads both jars and the contract archive, and refuses any other digest. A bump takes those digests from the release's
own `.sha256` assets, so a tampered release would carry matching ones. Two checks stand apart from those
assets: the build attestation of each jar, which the release track verifies before a bump, and the
reviewer of the bump pull request, who confirms the digests against the release pages. No Gradle build runs. Pin a `main` HEAD
commit, with the five release keys empty, only on demand: the job then builds the service and pack-doctor
from `commit`, and fetches the contract from it by git.

The pin is on charter release `v0.3.0`, which serves guidance over MCP (charter ADR-0105) and changes no pack schema.
Before, it was on `v0.2.0`, the first release under one tag for the service, pack-doctor and the packs
contract (charter ADR-0103), which lets a lifecycle state declare `incorporation: excluded` (charter #914, ADR-0099).
Earlier on 2026-12-29 it was on charter `main` `2bdd7a64`, on demand, until a release held that. Before, it was on charter
release `service-v0.1.0-rc.13` (packs contract `contract-packs-v0.1.0-rc.8`), which carries the
built-in review-independence guard (`builtin:review-independent`, charter #897; #531). Before that, it was on
`service-v0.1.0-rc.12` (packs contract `contract-packs-v0.1.0-rc.7`), which lets a lifecycle transition declare the
authority kind taking it requires (`authority`, ADR-0097, charter #893). Earlier, it was on
`service-v0.1.0-rc.11` (packs contract `contract-packs-v0.1.0-rc.6`), which carries lifecycle transition actions
(charter #885, ADR-0096) and the published `guard/1` input (charter #886, ADR-0054 as amended on 2026-12-25). Earlier,
it was on `service-v0.1.0-rc.10` (packs contract `contract-packs-v0.1.0-rc.5`), which
carried Charter S2 (charter #858, ADR-0095), with S4 (#459); S4 was first written against charter `main` `1cb1a234`, on
demand by the Operator's instruction of 2026-12-23, before that release was tagged; rc.10 descends from it.
Earlier, it was on charter release `service-v0.1.0-rc.7`, moved from `service-v0.1.0-rc.6` (#429) by the rc.7 alignment. From 2026-11-25 to 2026-12-20 it was a `main` pin
taken on demand, because no `service-v*` release carried pack-doctor yet (operator ruling, 2026-11-25; #345): first
`acb4b140`, where pack-doctor adds the `RELATIONS` check (#358), then `68ec4a5f`, which carries charter I-1 (#394).
rc.6 and rc.7 descend from both, so they keep those checks. While the lock names a release, the release track below
proposes each newer release itself; it never replaces a `main` pin.

The easiest way to move the pin is `scripts/ci/charter_pin.py apply`, which also re-derives everything the
pin decides: every pack restamped by that pin's `pack-doctor remediate`, every digest and the pack pages. Move
the pin in the pull request that migrates the packs to what changed.

### Following charter releases

[`charter-track.yml`](../../.github/workflows/charter-track.yml) moves the pin for you, or tells you why it
cannot (#253). It runs the required check's own jobs (it calls `validate-packs.yml` with a charter target),
so it judges exactly what the gate judges. A called run first moves the pin and re-derives every pack
manifest, digest and pack page at the target (`scripts/ci/charter_pin.py apply --allow-red`, so a tree that
`remediate` leaves red still reaches the gate's own checks, which report it).

- **Release track, daily.** It lists the charter's releases and takes the newest `v*` or `service-v*` release or
  pre-release. When that is newer than the lock's `release_tag`, it runs the checks with that release's
  service and pack-doctor jars, each checked against its `.sha256` asset, and with `commit` set to the tag's
  commit. Only a run on
  `main` acts on the verdict:
  - green: it opens one pull request, from `charter/service-release-<tag>`, that bumps the six pin
    values and carries the re-derived files and a changelog entry. An open bump pull request for an
    older release is closed in its favour. Before that, both jars are checked once more (see *Release
    provenance* below): a jar that is not the file the pin names stops the bump;
  - red: it opens one issue labelled `charter:release-red`, or rewrites the open one, naming the
    release and the errors of the failing jobs. A scheduled run that cannot resolve the release (the
    listing, the tag, one of its `.sha256` assets or its packs contract release) says so on the same issue. A release without a
    pack-doctor asset cannot resolve: the gate needs both jars.

  While the bump pull request of the newest release is open, the track does not check that release again.
  A bump pull request closed unmerged is not proposed again until a newer release. Once `main`'s lock
  reaches the release an open red issue names, by any pull request, the next run closes the issue.

  A lock without a `release_tag` (a `main` pin, taken on demand) is never replaced by this track. From
  the Actions tab, dispatch **Charter track** with `track: release` to run it now; a `release_tag` input
  checks a given release, which is acted on only when it is the newest and newer than the lock.
- **On demand, against unreleased charter.** Dispatch **Charter track** with `track: ref` and a
  `charter_ref` (default `main`; a branch, a tag, `pull/<n>/head` or a commit), or label a pull request
  `charter:head` to run its packs against charter `main`. The charter is built from source and every
  check runs, pack-doctor (built from the same source) included. The verdict is in the run's summary; this track never bumps the
  lock and uses no secret. Like every run against a target, it re-derives the manifests, digests and pack
  pages first, so a pull request's own gate, not this run, judges those files as committed.
- **Nightly, against charter `main`** (#311). At 02:23 UTC every night, at a different hour from the release
  track's 05:41, the track checks the packs against charter `main`, built from source, with the same
  checks as the on-demand track, pack-doctor included. It reports only: it never bumps the lock and it
  is not a required check. Only a run on `main` acts on the verdict:
  - red: it opens one issue labelled `charter:main-red`, or rewrites the open one, naming the charter
    commit and the errors of the failing jobs. A run that cannot resolve charter `main` says so on the
    same issue;
  - green: it closes the open `charter:main-red` issue.

  It keeps clear of the release track: its own label, its own issue and its own run queue. A red night
  blocks nothing; it warns that an unreleased charter change will fail the packs once it is released.
  Dispatch **Charter track** with `track: main` to run it now (any `charter_ref` is ignored); off `main`,
  it reports what it would open or close and touches no issue.

A green release is turned into a pull request by two jobs, so that no token is in reach of the code that
reads the new release's contract (#310):

- **`derive`** runs `charter_pin.py apply` and the changelog entry. It has no write token and no secret, and
  no token is exposed to the pin tooling: the job's read-only token is in no step's environment and is not
  persisted in its checkout. It hands on only the changed files and the commit it started from.
- **`bump`** holds the tokens and runs no repository code: no checkout, no Python. It accepts only the
  files a bump writes and refuses anything else before it pushes: `charter.lock.yaml`, the changelog, the
  pack digests, the pack pages, and any YAML or Markdown file inside a pack or valid fixture, since
  `pack-doctor remediate` rewrites every modelled file there (#347) and modelled files are YAML or Markdown
  only. A script, an image or any other file type is refused. Only a generated pack page may be deleted. The lock it commits must pin
  exactly the release, commit and digests the checks ran. It builds the commit request itself, on this
  run's commit.

The bump job uses two tokens (operator ruling on #314; the organization does not let GitHub Actions
create pull requests):

- **The workflow's own token** pushes the bump branch and makes its commit through the GitHub API, so
  GitHub signs the commit. Only the bump job is given `contents: write`.
- **`PR_CREATION_TOKEN`**, a repository secret, opens the bump pull request and closes a superseded one.
  It is a fine-grained PAT on `spec-kitty-charter` and `spec-kitty-open-packs` with **Actions** and
  **Pull requests** read and write, and **no Contents** access. A pull request opened with it starts the
  `pull_request` workflows, so the required check runs on the bump pull request itself, like any other
  pull request. Only the step that opens and closes pull requests holds it, and that step runs nothing
  but `gh`. This workflow uses only its Pull requests scope. If the secret is missing, the bump job fails
  before it pushes anything, and its error names `PR_CREATION_TOKEN`.

**Release provenance** (#310). Before a bump, a read-only job downloads both jars of the release again:

- A jar that is not the file the pin names (another SHA-256) is an error, and nothing is derived or
  opened.
- Each jar's build attestation is verified against the charter's release workflow and the tag, under the
  charter's current release identity, `open-kitty/spec-kitty-charter` (the `v0.3.0` jars verify so):

  ```bash
  gh attestation verify <jar> --repo open-kitty/spec-kitty-charter \
    --signer-workflow open-kitty/spec-kitty-charter/.github/workflows/service-release.yml \
    --source-ref refs/tags/<tag>
  ```

  A missing or failing attestation, or a jar that cannot be downloaded again, is only a warning
  (operator ruling): the pull request is opened anyway, and its body says, per jar, *verified* or
  *not verified*. When either is not verified, compare both digests with the release page by hand
  before merging.

A superseded bump pull request that cannot be closed, or whose branch cannot be deleted, fails the bump
job with an error naming it. Close or delete it by hand: no later run looks at a closed pull request again.

The required check judges the bump branch as cut from `main`. If `main` moves before the merge, use
**Update branch**: that push runs the gate on the merge result. A pack added since then needs its
manifest restamped at the new pin (see [Pack manifests](#pack-manifests)).

To move the pin by hand, the same tool resolves and applies a target:

```bash
python3 scripts/ci/charter_pin.py resolve-release v<version>   # commit=, release_tag=, the four digests and tags
python3 scripts/ci/charter_pin.py apply --commit <commit> --release-tag <tag> \
  --jar-sha256 <digest> --pack-doctor-sha256 <digest> --contract-tag <contract tag> --contract-sha256 <digest>
```

`apply` needs Java 25 to run `remediate`. It stops when `remediate` refuses a pack or leaves the tree red;
only the gate's own check jobs pass `--allow-red`.

Run it locally before opening a PR:

```bash
scripts/ci/validate-packs.sh
```

## Next

- [Publish a pack](publish-a-pack.md)
