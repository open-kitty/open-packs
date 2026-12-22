#!/usr/bin/env python3
"""Validate the C2 draft definitions against a Charter ref's pack schemas.

Not shipped and not CI: a research helper (see README.md).

Two layers:
1. JSON Schema (draft 2020-12, jsonschema) against the schemas at the Charter ref,
   read with `git show <ref>:contracts/packs/schemas/<kind>.schema.json`.
2. This helper's own cross-file checks, an approximation of the refusals in Charter
   ADR-0089 decision 7 and ADR-0050 decisions 8-11. They are NOT Charter's closure checks.

Usage:
  python3 validate.py [--charter /home/user/open-kitty/charter] [--ref origin/lifecycle]
Exit 0 when every file passes both layers.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
PACKS = HERE.parents[2] / "packs"  # the repository's shipped packs, read only
ROOTS = [HERE / "draft", HERE / "alternatives" / "research-strands", HERE / "specimens" / "research-executable-guard"]
KINDS = {
    ".mission-type.yaml": "mission-type",
    ".lifecycle.yaml": "lifecycle",
    ".guard.yaml": "guard",
    ".asset.yaml": "asset",
}
REF_KEYS = {"$ref", "$dynamicRef", "$dynamicAnchor", "$recursiveRef", "$recursiveAnchor", "$anchor"}


def git(charter, *args):
    return subprocess.run(["git", "-C", str(charter), *args], check=True, capture_output=True, text=True).stdout


def kind_of(path):
    for suffix, kind in KINDS.items():
        if path.name.endswith(suffix):
            return kind
    return None


def find(root, pack, folder, stem, suffix):
    """Resolve an artefact: the draft root first, then draft/, then the shipped pack."""
    for base in (root, HERE / "draft", PACKS):
        candidate = base / pack / folder / f"{stem}{suffix}"
        if candidate.is_file():
            return candidate
    return None


def split_ref(ref, own_pack, kind):
    if "::" in ref:
        pack, rest = ref.split("::", 1)
        return pack, rest.split(":", 1)[1]
    return own_pack, ref


def edges(lifecycle):
    states = [s["id"] for s in lifecycle["states"]]
    terminal = {s["id"] for s in lifecycle["states"] if s.get("terminal")}
    out = set()
    for t in lifecycle["transitions"]:
        src = t["from"]
        if src == "*":
            src = [s for s in states if s not in terminal and s != t["to"]]
        elif isinstance(src, str):
            src = [src]
        out.update((f, t["to"]) for f in src)
    return out


def has_ref_keyword(node):
    if isinstance(node, dict):
        return any(k in REF_KEYS for k in node) or any(has_ref_keyword(v) for v in node.values())
    if isinstance(node, list):
        return any(has_ref_keyword(v) for v in node)
    return False


def check_guard_entries(entries, root, pack, where, problems):
    for entry in entries:
        gpack, gid = split_ref(entry["ref"], pack, "guard")
        gpath = find(root, gpack, "guards", gid, ".guard.yaml")
        if gpath is None:
            problems.append(f"{where}: guard {entry['ref']} does not resolve")
            continue
        guard = yaml.safe_load(gpath.read_text())
        if "config" in entry:
            schema = guard.get("config_schema")
            if schema is None:
                problems.append(f"{where}: guard {gid} declares no config_schema but the entry has config")
            else:
                for err in Draft202012Validator(schema).iter_errors(entry["config"]):
                    problems.append(f"{where}: config of {gid}: {err.message}")


def semantic(path, doc, kind, root):
    problems = []
    pack = path.relative_to(root).parts[0]
    if kind == "lifecycle":
        ids = [s["id"] for s in doc["states"]]
        if doc["initial"] not in ids:
            problems.append("initial is not a state")
        if not any(s.get("terminal") for s in doc["states"]):
            problems.append("no terminal state")
        for s in doc["states"]:
            if "outcome" in s and not s.get("terminal"):
                problems.append(f"state {s['id']}: outcome on a non-terminal state")
        for t in doc["transitions"]:
            for f in ([t["from"]] if isinstance(t["from"], str) else t["from"]):
                if f != "*" and f not in ids:
                    problems.append(f"transition from unknown state {f}")
            if t["to"] not in ids:
                problems.append(f"transition to unknown state {t['to']}")
            check_guard_entries(t.get("guard", []), root, pack, f"{t['from']}->{t['to']}", problems)
        reach, frontier = {doc["initial"]}, [doc["initial"]]
        pairs = edges(doc)
        while frontier:
            here = frontier.pop()
            for f, t in pairs:
                if f == here and t not in reach:
                    reach.add(t)
                    frontier.append(t)
        for s in ids:
            if s not in reach:
                problems.append(f"state {s} is unreachable from initial")
    elif kind == "guard":
        schema = doc.get("config_schema")
        if schema is not None:
            try:
                Draft202012Validator.check_schema(schema)
            except Exception as err:  # noqa: BLE001
                problems.append(f"config_schema is not a draft 2020-12 schema: {err}")
            if has_ref_keyword(schema):
                problems.append("config_schema uses a reference keyword")
        impl = doc["implemented_by"]
        if impl.startswith("asset:"):
            aid = impl.split(":", 1)[1]
            sidecars = [p for p in (path.parent.parent / "assets").glob("*.asset.yaml")]
            match = [p for p in sidecars if yaml.safe_load(p.read_text()).get("id") == aid]
            if not match:
                problems.append(f"asset {aid} not found beside the guard's pack")
            else:
                asset = yaml.safe_load(match[0].read_text())
                if "executable" not in asset:
                    problems.append(f"asset {aid} declares no executable block")
                elif not (match[0].parent / asset["executable"]["entry"]).is_file():
                    problems.append(f"asset {aid}: entry {asset['executable']['entry']} is not in the pack's assets")
    elif kind == "mission-type":
        steps = doc["steps"]
        ids = [s["id"] for s in steps]
        all_ids = ids + [s["id"] for s in doc.get("on_demand_steps", [])]
        if len(all_ids) != len(set(all_ids)):
            problems.append("a step id repeats")
        lifecycle = None
        if "work_package_lifecycle" in doc:
            ref = doc["work_package_lifecycle"]["lifecycle"]
            lpack, lid = split_ref(ref, pack, "lifecycle")
            lpath = find(root, lpack, "lifecycles", lid, ".lifecycle.yaml")
            if lpath is None:
                problems.append(f"lifecycle {ref} does not resolve")
            else:
                lifecycle = yaml.safe_load(lpath.read_text())
            for added in doc["work_package_lifecycle"].get("add_guards", []):
                check_guard_entries(added["guard"], root, pack, "add_guards", problems)
        lstates = {s["id"] for s in lifecycle["states"]} if lifecycle else set()
        ledges = edges(lifecycle) if lifecycle else set()
        for step in steps + doc.get("on_demand_steps", []):
            sid = step["id"]
            for t in step.get("transitions", []):
                if t["to"] != "end" and t["to"] not in ids:
                    problems.append(f"step {sid}: transition to {t['to']}, neither a step nor end")
                check_guard_entries(t.get("guard", []), root, pack, f"step {sid} -> {t['to']}", problems)
            moves = [(m["transition"]["from"], m["transition"]["to"]) for m in step.get("work_package_moves", [])]
            if (moves or "completes_when" in step) and "work_package_lifecycle" not in doc:
                problems.append(f"step {sid}: moves or completes_when without work_package_lifecycle")
            if len(moves) != len(set(moves)):
                problems.append(f"step {sid}: a move is declared twice")
            if lifecycle:
                for move in moves:
                    if move not in ledges:
                        problems.append(f"step {sid}: move {move[0]}->{move[1]} is no edge of the lifecycle")
                for state in step.get("completes_when", {}).get("work_packages_in", []):
                    if state not in lstates:
                        problems.append(f"step {sid}: completes_when state {state} is not a lifecycle state")
            for key in ("prompt_path", "guidelines_path"):
                if key in step:
                    rel = path.relative_to(root).parent / step[key]
                    if not (PACKS / rel).is_file() and not (root / rel).is_file():
                        problems.append(f"step {sid}: {step[key]} is not in the shipped pack (to be written)")
    return problems


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--charter", default="/home/user/open-kitty/charter")
    parser.add_argument("--ref", default="origin/lifecycle")
    args = parser.parse_args()
    commit = git(args.charter, "rev-parse", args.ref).strip()
    print(f"Charter {args.ref} = {commit}")
    validators = {}
    for kind in ("mission-type", "lifecycle", "guard", "asset"):
        rel = f"contracts/packs/schemas/{kind}.schema.json"
        blob = git(args.charter, "rev-parse", f"{commit}:{rel}").strip()
        schema = json.loads(git(args.charter, "show", f"{commit}:{rel}"))
        Draft202012Validator.check_schema(schema)
        validators[kind] = Draft202012Validator(schema)
        print(f"  {rel} blob {blob}")
    failures = notes = 0
    for root in ROOTS:
        for path in sorted(root.rglob("*.yaml")):
            kind = kind_of(path)
            if kind is None:
                continue
            doc = yaml.safe_load(path.read_text())
            errors = [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in validators[kind].iter_errors(doc)]
            sem = [] if errors else semantic(path, doc, kind, root)
            pending = [p for p in sem if p.endswith("(to be written)")]
            sem = [p for p in sem if p not in pending]
            status = "FAIL" if errors or sem else "ok"
            print(f"{status:4} {kind:12} {path.relative_to(HERE)}")
            for line in errors:
                print(f"     schema: {line}")
            for line in sem:
                print(f"     check:  {line}")
            for line in pending:
                print(f"     note:   {line}")
            failures += bool(errors or sem)
            notes += len(pending)
    print(f"{failures} file(s) failed; {notes} note(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
