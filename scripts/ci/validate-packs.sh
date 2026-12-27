#!/usr/bin/env bash
# Validate every Charter Pack in this repository against the charter pack schemas.
#
# The shapes are owned by spec-kitty-charter (contracts/packs/schemas/*.schema.json, mapped
# to files by contracts/packs/file-kinds.yaml), not by the spec-kitty core CLI; this repository
# no longer treats compatibility with core's pack validator as a requirement. The pinned charter
# commit lives in charter.lock.yaml, the one pin of every charter check.
#
# This is the fast pre-check; the charter service is the authority on composition and registration
# and judges every pack in its own job (scripts/ci/charter_service_check.py).
#
#   1. Every file of every pack under packs/ and of tests/fixtures/valid/
#      validates against the schema the contract maps it to. The pass refuses a symbolic link or any
#      other entry that is not a regular file or directory: its read guard, so it never reads a file
#      outside the pack (decisions 01M8SNNT5FWVS6TWVA55TCZC1W, 01M8SPC3274JKBSQ8Z3R0GWZ92; pack-doctor
#      refuses a link as pack_entry_linked). The per-file rules pack-doctor judges at PACK (a preset id
#      that is its file stem, a pack.yaml beside a README.md or manifest, the asset sidecar payloads, the
#      step enhancements' ids, slots and companions, the prompt slots and the fragment markers) are
#      pack-doctor's only (ruling 01M8SJ3BTTP00SNQ9Y8FGBC6WB). A file is classified as the charter does
#      (a root case variant of a ruled file is retired; Markdown nothing models falls to `ignored`):
#      a file no rule models is warned as `file_not_held` (#309), and so is an ignored file other than a README.md
#      note (operator ruling R34, #331: a stray file warns; a skill body its skill's body_path names is held).
#      Two per-pack house rules on the manifest: a pack with no pack-manifest.yaml is refused, naming
#      `pack-doctor remediate <pack>` (pack-doctor treats the manifest as optional; decision 01M8HRXNHS6BR5NMN4JDW7FC7X),
#      and a graph node no file of the pack declares is reported unless the manifest lists it; the fix is
#      to declare it in a file or drop the node (#182; decisions 01M8BMA8, 01M8HRXT).
#   2. Non-vacuity: every pack under tests/fixtures/invalid/ must FAIL validation, so a
#      validator that silently passes everything turns this job red. A fixture whose expected-code
#      says `precheck: accepted` is well formed file by file and refused only by the service
#      (a dependency no pack holds, or a redefinition of an id or preset of a pack it builds on); it is left to the
#      service job and pack-doctor.
#
#   3. Cross-pack (--cross-pack, all packs together): only the house rules, what the charter does not judge by
#      ruling (#348; C-005, ADR-0083 decision 18), each named in validate_pack_schemas.py with its ruling:
#      - a bare DRG fragment edge endpoint that resolves to no node of any pack (DIV-007);
#      - a prompt-fragment slot the target step's prompt does not declare (C38).
#      With the two per-pack manifest rules of step 1, these are the schema pass's four house rules. The fifth, an id
#      re-declared by a pack of another level (ADR-0053 decision 6), retired with the level in S4 (#459): since charter
#      ADR-0095 the charter refuses a bare redefinition itself (pack_sibling_conflict). Everything else
#      across packs is pack-doctor's (`validate --round-trip --full`, scripts/ci/charter_pack_doctor.py, charter
#      docs/guides/check-packs.md): composition, the preset items (preset_item_undeclared, preset_item_not_held),
#      the graph and agent-profile references, the specializes_from cycles, the step enhancements' targets and the
#      manifests (manifest_stale, manifest_membership; `pack-doctor remediate <pack>` writes a manifest). The two
#      stricter agent-profile rules and the pooled specializes_from cycle rule are retired by operator ruling, and
#      no one judges what only they refused (docs/guides/validate-a-pack.md, "The house rules").
#
#   4. Pack content (every pack under packs/): two more house rules, each its own script with a closed grandfathered
#      list (ALLOWED) of the offenders present when it landed; a new offender fails, and so does an entry that no
#      longer occurs:
#      - a pack other than packs/spec-kitty-internal cites no file of the Spec Kitty source repository (src/specify_cli/...,
#        tests/architectural/...); a path pinned to a commit (spec-kitty/<repo>@<sha> <path>) is provenance
#        (scripts/ci/check_source_repo_citations.py);
#      - a relative markdown link resolves to a file inside its own pack; mission templates are skipped, since they
#        are rendered into the consumer's Mission directory (scripts/ci/check_relative_links.py).
#      With the four of steps 1 and 3, six house rules in all.
#
# The schema validator fails closed (exit 2) on an unloadable schema, a known-kind file with no schema
# mapping, or a pack with zero files checked.
#
# Needs python3 with pyyaml and jsonschema. Usage: scripts/ci/validate-packs.sh (repository root)
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"

for dir in packs tests/fixtures/valid tests/fixtures/invalid; do
  [[ -d "$dir" ]] || { echo "::error::$dir/ is missing; run from a repository checkout"; exit 1; }
done

mapfile -t packs < <(find packs tests/fixtures/valid -mindepth 1 -maxdepth 1 -type d | sort)
mapfile -t invalid < <(find tests/fixtures/invalid -mindepth 1 -maxdepth 1 -type d | sort)
(( ${#packs[@]} > 0 )) || { echo "::error::no pack found under packs/ or tests/fixtures/valid/; the validation would prove nothing"; exit 1; }
(( ${#invalid[@]} > 0 )) || { echo "::error::tests/fixtures/invalid/ holds no fixture; the non-vacuity check would prove nothing"; exit 1; }

# A manifest's membership and hashes are pack-doctor's (manifest_membership, manifest_stale), not this pass's (#347);
# the pass refuses only a missing manifest (a house rule, decision 01M8HRXNHS6BR5NMN4JDW7FC7X; an invalid fixture is
# exempt) and a graph node no file declares that the manifest leaves out (a house rule, decision 01M8BMA8).
args=(--cross-pack "${packs[@]}")
service_only=()
for pack in "${invalid[@]}"; do
  [[ -f "$pack/expected-code" ]] || { echo "::error::$pack has no expected-code file; an invalid fixture must name the code the service refuses it with"; exit 1; }
  if grep -Eq '^precheck:[[:space:]]*accepted' "$pack/expected-code"; then
    service_only+=("$pack")  # only the service can refuse it; the schema pass must still accept its files
  else
    args+=(--expect-invalid "$pack")
  fi
done

status=0
python3 scripts/ci/validate_pack_schemas.py "${args[@]}" || status=$?
# A `precheck: accepted` fixture claims its files are well formed: prove it, alone (not in the cross-pack set).
if (( ${#service_only[@]} > 0 )); then
  python3 scripts/ci/validate_pack_schemas.py "${service_only[@]}" || status=$?
fi
# Pack-content house rules: a consumer pack cites no Spec Kitty source file, and its relative links stay in the pack.
# Keep the highest status, so a fail-closed exit 2 above is not lowered to 1.
for check in scripts/ci/check_source_repo_citations.py scripts/ci/check_relative_links.py; do
  rc=0
  python3 "$check" || rc=$?
  if (( rc > status )); then status=$rc; fi
done
# Advisory only (Operator guidance, 27 Dec 2026): a busy flat directory is a warning light, never a failure.
python3 scripts/ci/check_flat_dirs.py || true
exit "$status"
