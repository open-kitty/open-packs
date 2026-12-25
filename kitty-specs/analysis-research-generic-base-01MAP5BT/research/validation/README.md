# Validation on Charter service-v0.1.0-rc.10 (2026-12-25)

Released jars only (service sha256 753b8546...c429, pack-doctor 316225b8...5207). The schema pass read the contract
locally (CHARTER_CONTRACT_DIR, a checkout of 03579a6e), because raw.githubusercontent.com is not reachable here.

## Gate

- scripts/ci/validate-packs.sh: exit 0.
- scripts/ci/charter_pack_doctor.py: every pack passes (PACK, CLOSURE, REFERENCES, RELATIONS, ROUND_TRIP), and all 7
  invalid fixtures are refused with their expected codes.
- scripts/ci/charter_service_check.py: exit 0. Every pack composes and registers, and the fixtures are refused.
- pytest: 597 passed, 16 skipped, with PACK_DOCTOR_JAR set to the rc.10 pack-doctor so the real-jar tests run.
- Vocabulary, links, digests and generated pages: all pass.

## research-inquiry, served by the running service

`GET /packs/analysis-research/artifacts/mission_type/research-inquiry` (file `research-inquiry-read.json`) serves:

- 5 states and 6 lifecycle edges, 4 of them guarded (every move out of `challenged` needs a recorded opposed verdict);
- `work_package_moves` on 2 steps and `completes_when` on 3;
- the guards `evidence-cited` and `opposed-review-recorded`.

Authored and validated, not executed by Core.

## Role selection on the running service

Activation `gp`: `general-purpose` with its `default` preset. The default preset selects no profiles, so the four
profiles are selected explicitly.

| Step | No env | env medium:source-code | env medium:human-facing-text |
|---|---|---|---|
| research-inquiry/challenge-findings | reviewer-renata | reviewer-renata-software | reviewer-renata |
| software-dev/review | reviewer-renata | reviewer-renata-software | reviewer-renata |
| research-inquiry/investigate | researcher-robbie | researcher-robbie-software | researcher-robbie |
| research/gathering | researcher-robbie | researcher-robbie-software | researcher-robbie |

For software-dev/review with `source-code`, both candidates are applicable, and the specialization is picked by
depth (`selection-review-source-code.json`).

In activation `ar`, which holds analysis-research only (with foundation), challenge-findings answers
reviewer-renata with or without `source-code`: the specialization is not in that closure.

No service log has a WARN line.
