#!/usr/bin/env bash
# Check the drafts with Charter's own pack-doctor, built from the lifecycle branch. Research helper, not CI.
# Overlays each draft root on a scratch copy of packs/foundation and packs/writing, restamps the manifests
# (pack-doctor remediate), and runs `validate --round-trip --full`. Nothing under packs/ is written.
#
# Usage: pack_doctor_check.sh <pack-doctor.jar> <scratch-dir>
# Build the jar: git -C <charter> archive origin/lifecycle | tar -x -C <src>; (cd <src> && ./gradlew :pack-doctor:packDoctorJar)
set -euo pipefail
jar=$1; work=$2
here=$(cd "$(dirname "$0")" && pwd); packs=$(cd "$here/../../../packs" && pwd)
export LC_ALL=C.UTF-8
status=0
for variant in draft research-option-b research-strands; do
  dir="$work/$variant"; rm -rf "$dir"; mkdir -p "$dir"
  cp -r "$packs/foundation" "$packs/writing" "$dir/"
  cp -r "$here/draft/." "$dir/"
  if [ "$variant" != draft ]; then cp -r "$here/alternatives/$variant/." "$dir/"; fi
  if [ "$variant" = research-option-b ]; then
    # The new step needs its graph node and requires edge (else mission_step_unlinked) and a prompt.
    python3 - "$dir/foundation" <<'EOF'
import sys
root = sys.argv[1]
def add(name, anchor, extra):
    path = f"{root}/{name}"; text = open(path).read(); assert text.count(anchor) == 1
    open(path, "w").write(text.replace(anchor, anchor + extra))
add("action.graph.yaml", "- urn: action:research/output\n  kind: action\n  label: output\n",
    "- urn: action:research/assess-sources\n  kind: action\n  label: assess-sources\n")
add("mission_type.graph.yaml", "- source: mission_type:research\n  target: action:research/output\n  relation: requires\n",
    "- source: mission_type:research\n  target: action:research/assess-sources\n  relation: requires\n")
open(f"{root}/missions/research/steps/assess-sources.prompt.md", "w").write(
    "---\ndescription: The operator decides whether the registered sources suffice\n---\n# Source sufficiency decision\n")
EOF
  fi
  java -jar "$jar" remediate "$dir/foundation" "$dir/writing" > "$dir.remediate.txt" 2>&1
  for f in $(cd "$here/draft" && find . -name '*.yaml'); do
    [ -f "$here/alternatives/$variant/$f" ] && src="$here/alternatives/$variant/$f" || src="$here/draft/$f"
    cmp -s "$src" "$dir/$f" || { echo "$variant: remediate rewrote $f (not canonical)"; status=1; }
  done
  set +e
  java -jar "$jar" validate --pack "$dir/foundation" --pack "$dir/writing" --round-trip --full --report "$dir.report.yaml" > /dev/null 2>&1
  code=$?; set -e
  python3 -c "import sys,yaml; r=yaml.safe_load(open(sys.argv[1])); print(sys.argv[2], 'exit', sys.argv[3], r['checks'], r['summary'])" "$dir.report.yaml" "$variant" "$code"
  [ "$code" = 0 ] || status=1
done
exit $status
