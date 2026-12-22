# Can Open Packs exercise its authored lifecycle definitions against current Charter validation? Would a dev build help?

Op 01MAFJQMYTXH8M22ER8HZ7YQFM (architect-alphonso, audit), 22 Dec 2026. This was a read-only investigation. Nothing was pushed. No repository under /home/user/open-packs or /home/user/wt-* was edited by hand. Closing the Op writes an Op record into /home/user/open-packs, and that record is left uncommitted.

Scope note from the dispatcher: a separate session is checking Charter main against published Open Packs v0.3.0 and may open an interim Charter RC. This report does not repeat that check. It treats the interim RC as an existing option.

## Revisions

| what | ref | commit |
|---|---|---|
| S2, lane-d (canonical for WP01–04) | kitty/mission-composition-without-levels-01MACFJ0-lane-d | 84c924c5db1442f595438c9c07504ca782118895 |
| S2 mission branch (WP07 status, not used) | kitty/mission-composition-without-levels-01MACFJ0 | 4ba15f1a70a9 |
| Lifecycle provision (draft PR #845) | kitty/mission-lifecycle-provision-01MAE74A | 2caef3fc1d26006c30686af590b38955fa299d74 (unchanged since the earlier validation) |
| Charter main | main | 8766289e6f26 |
| Probe merge (local only, never pushed) | /home/user/charter-combo, detached | 6b34b8a8050ac237bf8953d05bfc2384c3017a1a = lane-d + lifecycle |
| C2 drafts | /home/user/wt-c2 | 012bb49; pack_doctor_check.sh sha256 da2bfc95…8e35 at copy time |
| Open Packs | /home/user/open-packs main | a8e769e |

## 1. What the 2caef3fc validation establishes, and what it does not

**Established.** The C2 drafts are well formed under lifecycle-provision's schemas and pack-doctor. Pack-doctor ran PACK, CLOSURE, REFERENCES, RELATIONS and ROUND_TRIP over foundation and writing with the drafts overlaid. The result was 0 violations, and the drafts are in canonical form. Planted faults were refused, so the check is not vacuous.

**Not established:**
- **S2 is not in that build.** Lifecycle branched from 203b78a4, which is main minus one commit. S2 branched from 7c17cba3, which is older (main had 5 more commits by 203b78a4). The merge-base of lifecycle with S2 and with every lane is 7c17cba3. No S2 lane is an ancestor of lifecycle. Lifecycle's merges are its own lane merges only.
- **No running service.** Composition, registration and reads were not exercised: only the pack-doctor jar was used.
- **No service reads of lifecycle.** WP04 (reads) has not been built; it waits on S2. The combo's `contracts/charter` does not mention `work_package_lifecycle` in any read schema. Commit ea19919d adds a resolver in missions-edge, and whether that resolver is served is uncertain.
- **No Core consumption.** Nothing reaches Core.

## 2. A combined S2 + lifecycle build is practical

Commands:
```
git -C /home/user/open-kitty/charter fetch --depth 200 origin <each branch>:refs/remotes/origin/<branch>
git -C /home/user/open-kitty/charter worktree add --detach /home/user/charter-combo origin/kitty/mission-composition-without-levels-01MACFJ0-lane-d
cd /home/user/charter-combo && git merge --no-ff origin/kitty/mission-lifecycle-provision-01MAE74A
./gradlew -q :pack-doctor:packDoctorJar :deployable:bootJar
```

**Merge.** There were two conflicts, both trivial:
- `contracts/packs/CHANGELOG.md`: I kept both sections (S2 under Breaking, lifecycle under Added).
- `QualifierParityTest.java`: S2 renames org-fragment to drg-fragment (3 sites), and lifecycle raises the mission-type qualifier sites from 2 to 4. The merged mission-type schema has 4 `pattern … ::` sites, so I set mission-type to 4 and drg-fragment to 3.

Everything else auto-merged, including the three pack schemas. I did not run the test suite.

**Build.** It took about 12 minutes wall-clock (19:14 to 19:26 UTC) with a warm Gradle cache and Java available.
- pack-doctor-0.1.0-SNAPSHOT.jar: sha256 d427fbd698dac64869a05e27836b9b0c9a8d9c38c85bb80bfd37ee3f36e81884
- deployable-0.1.0-SNAPSHOT.jar: sha256 c58f0973f2b7ae31a73a2124c43b60e91ce420e8d9315e264f69bf942b0057a9

The combo already contains main's 89a81a05, which removes the level from the registration result.

**Results** (logs and reports are in /tmp/claude-0/s/129310858611/scratchpad/probe/):

| run | result |
|---|---|
| Open Packs main, 19 packs, unmodified, `validate --round-trip --full` | **exit 1**: 19/19 `pack_unreadable` at `pack.yaml#/schema_version` (unsupported '1.0', or none declared). CLOSURE, REFERENCES and RELATIONS were skipped. This is S2 behaving as designed. |
| PROBE ONLY: a scratch copy with every `pack.yaml` set to `schema_version: '2.0'`, nothing else changed (no pack uses `overrides` or `org-fragment`) | exit 0. All 5 checks ran over 19 packs: 0 violations, 19 warnings (all `file_not_held` on READMEs). |
| C2 drafts: the wt-c2 `pack_doctor_check.sh`, unchanged, over a probe copy of wt-c2 `packs/` bumped to 2.0 | draft, research-strands and research-executable-guard all exit 0, with all 5 checks and 0 violations |
| Planted fault on the combo (an implement move planned→done) | exit 1, `artifact_schema_error … declares no edge from 'planned' to 'done'` |
| PROBE ONLY: Open Packs' own `charter_service_check.py --jar <combo service> --repo <bumped copy>` with `CHARTER_CONTRACT_DIR=<combo>/contracts/packs` | exit 0. Composition gave 20 packs. Registration created the 13 org packs, each read back. All 5 invalid fixtures were refused with their expected codes. |
| The same, with foundation and writing replaced by the C2 draft overlay | exit 0. **The C2 drafts compose through the S2+lifecycle service.** foundation and writing are built-in, so this check composes them but does not register them. |

**What the 2.0 bump means.** The bump is a probe, not a migration. Real Open Packs content cannot be validated against S2 until S4 (the Open Packs move to descriptor 2.0) is applied. Charter's `scripts/migrate/s2_descriptor_2_0.py` shows that the move is mechanical. With the bump, the evidence says S2 + lifecycle accepts today's Open Packs content and the C2 drafts with no other change. There are three caveats:
- the probe ran only the S2 WP01–04 code on lane-d (WP05–08 were not covered);
- the invalid fixtures were bumped too, so their refusals could come from other causes;
- the probe does not show that the drafts are served by reads, because WP04 is not built.

## 3. The existing charter-track `ref` mode

- **Dispatch `track: ref, charter_ref: <branch|pull/<n>/head|sha>`.** This builds the service and pack-doctor from source (`charter_service_jar.sh` and `charter_pack_doctor_jar.sh`, which run bootJar and packDoctorJar). It needs no published jar and no secret. It reports in the run summary and never bumps the lock.
- **The `charter:head` label** checks against charter **main** only, because `CHARTER_REF` is `main` for pull_request events. It cannot target S2 or lifecycle.

Limits for this question:
1. It builds **one** remote ref. An S2+lifecycle combination must therefore exist as a pushed Charter branch or PR head. The probe merge 6b34b8a8 exists only locally.
2. It checks the packs of the Open Packs ref the workflow runs on. The C2 drafts live under `kitty-ops/research/` and would need to be in `packs/` on an Open Packs branch.
3. Before checking, it runs `charter_pin.py apply`, which runs `remediate`. The 1.0 descriptors would come out red until S4 is applied. That makes it an S4-readiness check, not a probe.
4. Each run rebuilds both jars on the runner, which takes about 10–15 minutes.

Even so, it already does what a dev build would mainly provide for Open Packs CI: an identified Charter revision built reproducibly.

## 4. Would a published dev build materially help?

**Context.** Open Packs needs to check authored lifecycle definitions (C2) against Charter capabilities that are unreleased (S2 and lifecycle provision) and not yet merged together.

**Problem.** There is no single Charter artefact that contains both. Each consumer rebuilds one themselves.

**Consumers, and what each does today:**
- **Open Packs authors and C2 research.** They build locally in about 12 minutes per revision (this report and the earlier run). How often: a few times, while C2 and S2 move.
- **Open Packs CI.** The `ref` track builds from source; nothing is missing except a pushed combined ref.
- **Core's receiving-side investigation.** It needs a running service with reads of lifecycle. Those reads do not exist yet (WP04), so no build today would serve Core's question.
- **Qualification runs.** These need a real Charter release plus Core: the release jar, the attestation and the lock pin. A dev build does not qualify the released ecosystem.

**Validation versus qualification.**
- *Validation of authored material*: do the C2 definitions satisfy Charter's rules at revision X? A source build from an identified commit answers this fully, and it has done so here.
- *Qualification of the released ecosystem*: do a released Charter, the released packs and Core work together? Only a Charter release (pinned by `charter.lock.yaml` with sha256s and an attestation) plus Core consumption can answer this. A dev build or snapshot cannot.

**Options:**
- **A. Do nothing extra.** Validation keeps building from source locally or through charter-track `ref`. Cost: about 12 minutes per build. Risk: an unpushed merge such as 6b34b8a8 is not reproducible by others.
- **B. Use the existing `ref` track once a combined ref is pushed.** The combined ref could be an S2 integration branch carrying lifecycle, or lifecycle rebased onto S2. This needs no new release administration and no new tooling. It does need S4 (or the S4 branch) on the Open Packs side to come out green.
- **C. The interim RC (in progress elsewhere).** This covers Charter main for the v0.3.0 packs. For C2 it covers **nothing** new: it carries no S2 and no lifecycle provision unless those merge first. It is still useful as the qualification baseline, and its contract changes need the tooling checks below.
- **D. A published dev or snapshot build of S2+lifecycle** (for example a CI artefact on a Charter branch, or a pre-release). It saves about 12 minutes per consumer per revision. Its only distinctive consumer would be Core, and Core cannot use it until WP04 exists. It adds release or artefact administration, and doing it now would interrupt or redirect S2.

**Recommendation.** Do not publish a dev build now. Use A for C2 validation (the method is recorded above and is reproducible from the listed commits). Use B once S2 and lifecycle share a pushed ref. Revisit D only when lifecycle WP04 (reads) has landed on top of S2 and Core needs a running service with lifecycle reads repeatedly. At that point, a CI-produced jar with a digest from an identified branch head would be the lightest form, and it would not need a release. Qualification waits for a real Charter release that carries S2 and lifecycle, plus Core.

**For the Operator's judgement:**
1. Should S2 and lifecycle get a shared pushed integration ref before #845 merges? This is a Charter sequencing call; WP04 already waits on S2.
2. When does S4 (Open Packs descriptor 2.0) start relative to S2's merge? Until then, every S2-based check of real packs is probe-only.
3. Is Core's receiving-side need concrete enough to justify D once WP04 exists?

## Interim RC contract changes and Open Packs tooling

These are the changes the dispatcher listed, checked against `scripts/ci/charter_service_check.py`:
- **PackRegistration.level removed.** Not used. The check compares the *offering* entry's `level` with `pack_level` (lines 430 and 436). OfferingPack.level remains as a display label, "absent when it declares none". It is still affected, but only if a pack omits `pack_level`. Phase 2 also chooses built-in versus registrable packs from the descriptor's `pack_level` (line 447 onwards). S2 makes `pack_level` decide nothing, so this logic will need revisiting when S4 lands.
- **registrationState required.** Not read. The check polls the operation document's `state` (line 385) and does not read `registrationState`.
- **DELETE answers 200 with a body.** No DELETE is issued anywhere in scripts/, the workflows or the tests.
- **Evidence:** the combo service already contains 89a81a05 (level removed from the registration result), and the service check passed against it (§2).

## Left behind

- `/home/user/charter-combo`: a detached worktree of the Charter clone with local merge commit 6b34b8a8 and the built jars, kept for reuse. Remove it with `git -C /home/user/open-kitty/charter worktree remove --force /home/user/charter-combo`.
- Remote-tracking refs fetched into the Charter clone.
- The Op record in /home/user/open-packs, uncommitted.
