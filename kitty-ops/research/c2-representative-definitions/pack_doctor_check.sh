#!/usr/bin/env bash
# Check the record's definitions with Charter's own pack-doctor, built from the lifecycle branch. Research helper, not CI.
# Overlays each root (draft/, alternatives/research-strands/, specimens/research-executable-guard/) on a scratch copy of
# packs/foundation and packs/writing, adds the pack wiring the research steps need (stand-ins, below), restamps the
# manifests (pack-doctor remediate) and runs `validate --round-trip --full`. Nothing under packs/ is written.
#
# Usage: pack_doctor_check.sh <pack-doctor.jar> <scratch-dir>
# Build the jar: git -C <charter> archive origin/lifecycle | tar -x -C <src>; (cd <src> && ./gradlew :pack-doctor:packDoctorJar)
set -euo pipefail
jar=$1; work=$2
here=$(cd "$(dirname "$0")" && pwd); packs=$(cd "$here/../../../packs" && pwd)
export LC_ALL=C.UTF-8
status=0
for variant in draft alternatives/research-strands specimens/research-executable-guard; do
  dir="$work/${variant##*/}"; rm -rf "$dir"; mkdir -p "$dir"
  cp -r "$packs/foundation" "$packs/writing" "$dir/"
  cp -r "$here/draft/." "$dir/"
  if [ "$variant" != draft ]; then cp -r "$here/$variant/." "$dir/"; fi
  # Wiring a shipped change would author: the new research steps' graph nodes, requires edges and prompts
  # (stand-in text), and the retired research accept step's node, edges and prompt removed.
  python3 - "$dir/foundation" <<'PY'
import os, re, sys
root = sys.argv[1]
for name in ("action.graph.yaml", "mission_type.graph.yaml"):
    path = f"{root}/{name}"; text = open(path).read()
    text = text.replace("- urn: action:research/accept\n  kind: action\n  label: accept\n", "")
    text = re.sub(r"- source: [^\n]+\n  target: action:research/accept\n  relation: \w+\n", "", text)
    text = re.sub(r"- source: action:research/accept\n  target: [^\n]+\n  relation: \w+\n", "", text)
    for step in ("assess-sources", "authorize-publication"):
        if name == "action.graph.yaml":
            anchor = "- urn: action:research/output\n  kind: action\n  label: output\n"
            extra = f"- urn: action:research/{step}\n  kind: action\n  label: {step}\n"
        else:
            anchor = "- source: mission_type:research\n  target: action:research/output\n  relation: requires\n"
            extra = f"- source: mission_type:research\n  target: action:research/{step}\n  relation: requires\n"
        assert text.count(anchor) == 1
        text = text.replace(anchor, anchor + extra)
    open(path, "w").write(text)
steps = f"{root}/missions/research/steps"
os.remove(f"{steps}/accept.prompt.md")
for step in ("assess-sources", "authorize-publication"):
    open(f"{steps}/{step}.prompt.md", "w").write(f"---\ndescription: Stand-in prompt for {step}\n---\n# {step}\n")
PY
  java -jar "$jar" remediate "$dir/foundation" "$dir/writing" > "$dir.remediate.txt" 2>&1
  for f in $(cd "$here/$variant" && find . -name '*.yaml'); do
    cmp -s "$here/$variant/$f" "$dir/$f" || { echo "$variant: remediate rewrote $f (not canonical)"; status=1; }
  done
  set +e
  java -jar "$jar" validate --pack "$dir/foundation" --pack "$dir/writing" --round-trip --full --report "$dir.report.yaml" > /dev/null 2>&1
  code=$?; set -e
  python3 -c "import sys,yaml; r=yaml.safe_load(open(sys.argv[1])); print(sys.argv[2], 'exit', sys.argv[3], r['checks'], r['summary']); [print('  ', v['code'], v['detail'][:200]) for p in (r.get('problems') or []) for v in p.get('violations', []) if v['code'] != 'round_trip_red']" "$dir.report.yaml" "$variant" "$code"
  [ "$code" = 0 ] || status=1
done
exit $status
