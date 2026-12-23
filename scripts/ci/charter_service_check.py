#!/usr/bin/env python3
"""Prove every pack of this repository valid through the charter service (charter ADR-0070).

The charter no longer tests this repository's content; this repository proves its own packs against
the charter service at the commit pinned in ``charter.lock.yaml``. The service is the authority on
composition and on whole-pack registration. This script starts a built service jar and asks it, so
the same check runs in CI (``Charter service validation`` in ``.github/workflows/validate-packs.yml``)
and on a developer machine::

    python3 scripts/ci/charter_service_check.py --jar path/to/spec-kitty-charter-service.jar

Three phases, every one of which runs even when an earlier one failed:

1. **Composition (placement).** Every pack under ``packs/`` and ``tests/fixtures/valid/`` is placed in a
   configuration root, ``<root>/packs/<directory name>/``, and the service is started over it; a placed
   pack is served by its directory and needs no other configuration (charter ADR-0038, ADR-0095).
   ``GET /api/v1/offering`` must answer 200, name every pack and resolve every ``depends_on`` entry. The
   offering's ``level`` is only an echo of the optional ``pack_level`` display label (ADR-0095 decision 7):
   it must equal the label a pack declares, and be absent when it declares none. A refusal
   (``pack_unreadable``, a composition code) fails the run, printing the problem document.
2. **Registration.** Placing and registering are two ways to give the service any pack, and no pack has a
   special place (charter ADR-0094, ADR-0095; the charter's run-the-service guide). So a second, empty
   root starts with registration on, and every pack under ``packs/`` and ``tests/fixtures/valid/`` is
   sent whole, dependencies first (a registration is refused ``pack_dependency_unknown`` while a pack it
   depends on is not held), with ``PUT /api/v1/packs/{packId}`` and its registration polled until it
   ends. Nothing here reads ``pack_level`` to choose a pack (#459). A ``refused``
   registration fails the run, printing its problem and violations. A succeeded registration's
   diagnostics are printed as notices. Each ``file_not_held`` file is classified with the schema
   validator's mirror of the pinned contract: a file the mirror also leaves out (excluded, ignored or
   unmodelled) stays a notice, since operator ruling R34 (#331) lets authors keep notes and logs in a
   pack; only a file the mirror takes for held content fails the run, because the mirror has drifted. The composed offering of the resulting root must also
   answer 200.
3. **Non-vacuity.** Every pack under ``tests/fixtures/invalid/`` names, in its ``expected-code`` file,
   the code the service must refuse it with, once composed and once registered. Each is judged beside the
   dependency closure it names (the packs of ``packs/`` and ``tests/fixtures/valid/`` it reaches over
   ``depends_on``, by ``pack_id``): composed with them placed, and registered onto a root where they are
   placed. A fixture the service accepts, or refuses with another code, fails the run: a service that
   passes everything is not a gate.

``expected-code`` holds ``key: value`` lines (``#`` starts a comment)::

    composition: pack_unreadable     # the code GET /offering refuses it with (see composition_refusal)
    registration: validation_failed  # the code of the refused registration's problem
    precheck: accepted               # optional; ``accepted`` = the per-pack schema pass cannot see it
    pack-doctor: retired             # what pack-doctor must refuse it with (scripts/ci/charter_pack_doctor.py)

The service driver is standard library only; the ``file_not_held`` policy imports
``validate_pack_schemas`` (``pyyaml``, ``jsonschema``) and its pinned contract. Needs Java 25 for the jar (``JAVA_HOME`` is honoured). Exit 0 when every phase
passed, 1 when any check failed, 2 when the check could not run (no jar, the service would not start).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

EXIT_OK, EXIT_FAILED, EXIT_CANNOT_RUN = 0, 1, 2
API = "/api/v1"
START_TIMEOUT_SECONDS = 90
REGISTRATION_TIMEOUT_SECONDS = 120  # the service's own deadline for one registration is 90 s
MAX_ARCHIVE_BYTES = 32 * 1024 * 1024  # the service refuses a larger upload (413)
KEY_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")
PACK_ID_PATTERN = re.compile(r"[0-9A-Za-z]+")
#: ``pack-doctor`` is read by scripts/ci/charter_pack_doctor.py (#345); it is accepted here so one file holds every gate's code.
EXPECTED_CODE_KEYS = {"composition", "registration", "precheck", "pack-doctor"}
CODE_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
FILE_NOT_HELD = "file_not_held"


class CannotRun(Exception):
    """The check could not be performed (as opposed to a pack being refused)."""


# --------------------------------------------------------------------------- pack metadata


def read_descriptor(pack: Path) -> dict[str, Any]:
    """The ``key: value`` and ``depends_on`` fields of ``pack.yaml`` this script needs.

    A small reader, not a YAML parser: the script is standard-library only so the CI job installs
    nothing. It reads the flat scalars and the ``pack_id`` of each ``depends_on`` entry; the service
    judges the file itself, so a descriptor this reader cannot understand is the service's to refuse.
    """
    descriptor: dict[str, Any] = {"depends_on": []}
    path = pack / "pack.yaml"
    if not path.is_file():
        return descriptor
    in_depends = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0] not in " -":
            in_depends = raw.startswith("depends_on:")
            key, separator, rest = raw.partition(":")
            value = rest.split("#", 1)[0].strip()
            if separator and KEY_PATTERN.fullmatch(key) and value not in ("", "null", "~"):
                descriptor[key] = value.strip("'\"")
        elif in_depends:
            entry = raw.strip().removeprefix("-").strip()
            if entry.startswith("pack_id:"):
                pack_id = entry.removeprefix("pack_id:").split("#", 1)[0].strip()
                if PACK_ID_PATTERN.fullmatch(pack_id):
                    descriptor["depends_on"].append(pack_id)
    return descriptor


def pack_dirs(*parents: Path) -> list[Path]:
    found = sorted(child for parent in parents if parent.is_dir() for child in parent.iterdir() if child.is_dir())
    names = [pack.name for pack in found]
    duplicated = sorted({name for name in names if names.count(name) > 1})
    if duplicated:
        raise CannotRun(f"two pack directories are both named {duplicated}; a configuration root holds one directory per name")
    return found


def parse_expected_code(fixture: Path) -> dict[str, str]:
    """The ``expected-code`` file of an invalid fixture, validated: a fixture without one is an error."""
    path = fixture / "expected-code"
    if not path.is_file():
        raise CannotRun(f"{fixture}: no expected-code file; an invalid fixture must name the code it is refused with")
    expected: dict[str, str] = {}
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        key, separator, value = (part.strip() for part in line.partition(":"))
        if not separator or key not in EXPECTED_CODE_KEYS or not value:
            raise CannotRun(f"{path}:{number}: expected 'composition|registration|precheck|pack-doctor: <value>', got {raw!r}")
        if key == "precheck":
            if value != "accepted":
                raise CannotRun(f"{path}:{number}: precheck is only ever 'accepted' (omit it otherwise), not {value!r}")
        elif key == "pack-doctor":
            pass  # charter_pack_doctor.py validates it
        elif not CODE_PATTERN.match(value):
            raise CannotRun(f"{path}:{number}: {value!r} is not a refusal code (lower-case words joined by underscores)")
        expected[key] = value
    for key in ("composition", "registration"):
        if key not in expected:
            raise CannotRun(f"{path}: no '{key}:' line; both refusal paths must be proven")
    return expected


# --------------------------------------------------------------------------- the service


class Response:
    def __init__(self, status: int, headers: dict[str, str], body: bytes) -> None:
        self.status, self.headers, self.body = status, headers, body

    def json(self) -> Any:
        try:
            return json.loads(self.body)
        except ValueError:
            return {"unparsable": self.body[:500].decode("utf-8", "replace")}


class Service:
    """A running charter service over one configuration root."""

    def __init__(self, base: str, token: str) -> None:
        self.base, self.token = base, token

    def request(self, method: str, path: str, body: bytes | None = None, content_type: str | None = None) -> Response:
        request = urllib.request.Request(self.base + path, data=body, method=method)
        request.add_header("Authorization", f"Bearer {self.token}")
        if content_type:
            request.add_header("Content-Type", content_type)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # straight to loopback
        try:
            with opener.open(request, timeout=60) as answer:
                return Response(answer.status, dict(answer.headers), answer.read())
        except urllib.error.HTTPError as error:
            return Response(error.code, dict(error.headers), error.read())

    def get(self, path: str) -> Response:
        return self.request("GET", path)


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def trusted_jar(jar: Path) -> Path:
    """An existing ``.jar`` file, as an absolute path that cannot be read as an option."""
    resolved = jar.resolve(strict=True)
    if resolved.suffix != ".jar" or not resolved.is_file():
        raise CannotRun(f"{jar} is not a jar file")
    return resolved


def trusted_dir(path: Path) -> Path:
    """An existing directory, as an absolute path that cannot be read as an option."""
    resolved = path.resolve(strict=True)
    if not resolved.is_dir():
        raise CannotRun(f"{path} is not a directory")
    return resolved


@contextmanager
def running_service(jar: Path, root: Path, *, registration: bool, log_dir: Path) -> Iterator[Service]:
    """Start the jar over ``root``, wait until it answers, stop it afterwards."""
    java = Path(os.environ["JAVA_HOME"]) / "bin" / "java" if os.environ.get("JAVA_HOME") else "java"
    jar, root = trusted_jar(jar), trusted_dir(root)
    port, token = free_port(), secrets.token_hex(20)
    command = [str(java), "-jar", str(jar), f"--server.port={int(port)}", "--configRootLocation", str(root)]
    if registration:
        command.append("--charter.registration.enabled=true")
    log_path = log_dir / f"service-{port}.log"
    # The charter reads its token from CHARTER_TOKEN since contract 0.2.0-rc.4 (ADR-0087, charter #746) and from
    # CHARTER_WORKTREE_TOKEN before it. Both are set while the pin can be either side of that release; the service
    # ignores the name it does not read. Drop CHARTER_WORKTREE_TOKEN once charter.lock.yaml pins rc.4 or later.
    env = {**os.environ, "CHARTER_TOKEN": token, "CHARTER_WORKTREE_TOKEN": token}
    with log_path.open("wb") as log:
        try:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT, env=env)  # noqa: S603
        except OSError as error:
            raise CannotRun(f"cannot start {command[0]}: {error}") from error
        service = Service(f"http://127.0.0.1:{port}{API}", token)
        try:
            deadline = time.monotonic() + START_TIMEOUT_SECONDS
            while True:
                if process.poll() is not None:
                    raise CannotRun(f"the service exited ({process.returncode}) before it answered:\n{tail(log_path)}")
                try:
                    if service.get("/info").status == 200:
                        break
                except OSError:
                    pass
                if time.monotonic() > deadline:
                    raise CannotRun(f"the service did not answer within {START_TIMEOUT_SECONDS} s:\n{tail(log_path)}")
                time.sleep(0.2)
            yield service
        finally:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def tail(path: Path, lines: int = 40) -> str:
    return "\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-lines:])


# --------------------------------------------------------------------------- the checks


class Report:
    """Collects the failures; every check runs, so one run reports all of the red."""

    def __init__(self) -> None:
        self.failures: list[str] = []

    def ok(self, message: str) -> None:
        print(f"ok: {message}")

    def fail(self, message: str, problem: Any = None) -> None:
        self.failures.append(message)
        print(f"::error::{message}")
        if problem is not None:
            print(json.dumps(problem, indent=2, sort_keys=True))


def is_invalid_fixture(pack: Path) -> bool:
    """Whether ``pack`` is an invalid fixture (``…/fixtures/invalid/<name>``), whose ``expected-code`` is its own."""
    parent = pack.resolve().parent
    return parent.name == "invalid" and parent.parent.name == "fixtures"


def _left_out(pack: Path) -> tuple[str, ...]:
    return (".git", "expected-code") if is_invalid_fixture(pack) else (".git",)


def stage(root: Path, packs: list[Path]) -> None:
    """Copy ``packs`` into ``<root>/packs/<directory name>/``: the layout of charter ADR-0038."""
    for pack in packs:
        shutil.copytree(pack, root / "packs" / pack.name, ignore=shutil.ignore_patterns(*_left_out(pack)))


def archive_members(pack: Path) -> list[Path]:
    """The files and directories ``archive`` uploads, sorted: the tree less ``.git`` and a fixture's ``expected-code``."""
    left_out = _left_out(pack)
    members = []
    for path in sorted(pack.rglob("*")):
        relative = path.relative_to(pack)
        if ".git" in relative.parts or (relative.as_posix() in left_out):
            continue
        members.append(path)
    return members


def archive(pack: Path) -> bytes:
    """The pack as a gzip tar with ``pack.yaml`` at its root, the form ``PUT /packs/{packId}`` takes.

    The real tree, less ``.git`` and an invalid fixture's own ``expected-code``: what the charter does not hold, it
    leaves out itself and reports (``file_not_held``), and what it does not model, it refuses (up to charter #554) or
    leaves out with a ``file_not_held`` warning (since)."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for path in archive_members(pack):
            tar.add(path, arcname=path.relative_to(pack).as_posix(), recursive=False)
    return buffer.getvalue()


def _validator() -> Any:
    try:
        import validate_pack_schemas
    except ImportError as error:
        raise CannotRun(f"the file_not_held policy needs the schema validator's dependencies: {error}") from error
    return validate_pack_schemas


def not_held_findings(result: dict[str, Any], pack_name: str, files: set[str], contract: Any) -> tuple[list[str], list[str]]:
    """The diagnostics of a succeeded registration of ``pack_name``, as (notices, failures).

    Every diagnostic is a notice. A ``file_not_held`` detail (``<file>: not held (<reason>)``) is matched to the
    longest uploaded file (``files``, pack-relative) it starts with, and that file is classified with the validator's
    mirror of ``contract``: a file the mirror also leaves out (excluded, ignored or unmodelled) is a notice, never a
    failure (operator ruling R34, #331: a stray file warns). Only a file the mirror classifies as held content fails:
    the mirror has drifted from the pin.
    A diagnostic that is not a ``{code, detail}`` object, or that names no uploaded file, fails: the check fails
    closed rather than guess."""
    validator = _validator()
    notices: list[str] = []
    failures: list[str] = []
    for diagnostic in (result.get("result") or {}).get("diagnostics") or []:
        if not isinstance(diagnostic, dict) or not isinstance(diagnostic.get("detail"), str):
            failures.append(f"cannot read a diagnostic of the registration: {diagnostic!r}")
            continue
        code, detail = diagnostic.get("code"), diagnostic["detail"]
        if code != FILE_NOT_HELD:
            notices.append(f"{code}: {detail}")
            continue
        notices.append(detail)
        named = [name for name in files if detail.startswith(f"{name}: not held (")]
        if not named:
            failures.append(f"cannot read the uploaded file a file_not_held diagnostic names: {detail!r}")
            continue
        file = max(named, key=len)
        relative = f"{pack_name}/{file}"
        kind, _ = validator.classify(contract, relative)
        # Charter #554 ruling Q1 and operator ruling R34 (#331): a file the charter leaves out is a notice here too.
        if kind in ("excluded", "unmodelled", "ignored"):
            continue
        failures.append(f"{detail}; this repository's mirror classifies it as {kind}, not as a file the charter "
                        "leaves out: scripts/ci/validate_pack_schemas.py has drifted from the pin")
    return notices, failures


def register(service: Service, pack: Path) -> dict[str, Any]:
    """Send ``pack`` whole and poll its registration to an end; returns the final status document."""
    body = archive(pack)
    if len(body) > MAX_ARCHIVE_BYTES:
        raise CannotRun(f"{pack.name}: the archive is {len(body)} bytes; the service accepts at most {MAX_ARCHIVE_BYTES}")
    accepted = service.request("PUT", f"/packs/{pack.name}", body, "application/gzip")
    if accepted.status != 202:
        return {"state": "refused", "problem": {**accepted.json(), "status": accepted.status}, "synchronous": True}
    location = accepted.headers.get("Location") or accepted.json().get("_links", {}).get("self", {}).get("href")
    if not location or "/pack-registrations/" not in location:
        raise CannotRun(f"{pack.name}: the 202 names no registration status: {accepted.headers!r}")
    path = location[location.index("/pack-registrations/") :]
    deadline = time.monotonic() + REGISTRATION_TIMEOUT_SECONDS
    while True:
        status = service.get(path)
        document = status.json()
        if status.status != 200:
            raise CannotRun(f"{pack.name}: GET {path} answered {status.status}: {document}")
        if document.get("state") in ("succeeded", "refused"):
            return document
        if time.monotonic() > deadline:
            raise CannotRun(f"{pack.name}: the registration did not end within {REGISTRATION_TIMEOUT_SECONDS} s: {document}")
        time.sleep(0.2)


def registration_order(packs: list[Path]) -> list[Path]:
    """Dependencies first among ``packs`` (a registration is judged over the closure it joins)."""
    by_id = {read_descriptor(pack).get("pack_id"): pack for pack in packs}
    ordered: list[Path] = []
    seen: set[Path] = set()

    def visit(pack: Path, trail: tuple[Path, ...]) -> None:
        if pack in seen or pack in trail:  # a cycle is the service's to refuse
            return
        for dependency in read_descriptor(pack)["depends_on"]:
            if dependency in by_id:
                visit(by_id[dependency], (*trail, pack))
        seen.add(pack)
        ordered.append(pack)

    for pack in packs:
        visit(pack, ())
    return ordered


def label_echo_fault(descriptor: dict[str, Any], entry: dict[str, Any]) -> str | None:
    """What is wrong with the offering's ``level`` for a pack, or None.

    The level decides nothing (charter ADR-0095 decision 7). ``OfferingPack.level`` only echoes the ``pack_level``
    label verbatim when the descriptor declares one and is omitted when it does not (DC-23); this checks that echo
    and nothing else."""
    label = descriptor.get("pack_level")
    if label is None:
        if "level" in entry:
            return f"declares no pack_level label, but the offering has level {entry.get('level')!r}"
        return None
    if entry.get("level") != label:
        return f"declares the pack_level label {label!r}, but the offering has level {entry.get('level')!r}"
    return None


def dependency_closure(pack: Path, packs: list[Path]) -> list[Path]:
    """The packs of ``packs`` that ``pack`` reaches over ``depends_on`` (by ``pack_id``), without ``pack`` itself.

    A dependency no pack of ``packs`` declares is left out: the service refuses it (``pack_dependency_unknown``)."""
    by_id = {read_descriptor(candidate).get("pack_id"): candidate for candidate in packs}
    found: list[Path] = []
    pending = list(read_descriptor(pack)["depends_on"])
    while pending:
        dependency = by_id.get(pending.pop(0))
        if dependency is None or dependency in found or dependency == pack:
            continue
        found.append(dependency)
        pending.extend(read_descriptor(dependency)["depends_on"])
    return sorted(found)


def check_composition(jar: Path, packs: list[Path], scratch: Path, report: Report) -> None:
    root = scratch / "composition"
    stage(root, packs)
    with running_service(jar, root, registration=False, log_dir=scratch) as service:
        answer = service.get("/offering")
        if answer.status != 200:
            report.fail(f"composition: GET /offering answered {answer.status}", answer.json())
            return
        for refused in answer.json().get("refusedClosures", []):
            report.fail(f"composition: {refused.get('root')} does not compose: {refused.get('code')}", refused)
        offered = {entry["packId"]: entry for entry in answer.json().get("packs", [])}
        report.ok(f"composition: GET /offering composes {len(offered)} packs")
        by_id = {read_descriptor(pack).get("pack_id"): pack.name for pack in packs}
        for pack in packs:
            descriptor, entry = read_descriptor(pack), offered.get(pack.name)
            if entry is None:
                report.fail(f"composition: {pack.name} is configured but the offering does not name it")
                continue
            echo = label_echo_fault(descriptor, entry)
            if echo:
                report.fail(f"composition: {pack.name}: {echo}")
            resolved = {item.get("descriptorPackId") for item in entry.get("dependsOn", [])}
            missing = [by_id.get(dep, dep) for dep in descriptor["depends_on"] if dep not in resolved]
            if missing:
                report.fail(f"composition: {pack.name} depends on {missing}, which the offering does not resolve")
            elif not echo:
                report.ok(f"composition: {pack.name} composes, {len(descriptor['depends_on'])} dependencies resolved")
        extra = sorted(set(offered) - {pack.name for pack in packs})
        if extra:
            report.fail(f"composition: the offering names packs nobody configured: {extra}")


def check_registration(jar: Path, packs: list[Path], scratch: Path, report: Report) -> None:
    root = scratch / "registration"
    (root / "packs").mkdir(parents=True)
    validator = _validator()
    try:
        contract = validator.contract_for(None)
    except validator.GateError as error:
        raise CannotRun(f"the file_not_held policy cannot load the pinned contract: {error}") from error
    with running_service(jar, root, registration=True, log_dir=scratch) as service:
        for pack in registration_order(packs):
            result = register(service, pack)
            if result["state"] == "succeeded":
                files = {path.relative_to(pack).as_posix() for path in archive_members(pack) if path.is_file()}
                notices, failures = not_held_findings(result, pack.name, files, contract)
                for notice in notices:
                    print(f"::notice::registration: {pack.name}: {notice}")
                for failure in failures:
                    report.fail(f"registration: {pack.name}: {failure}; move the file where a rule models it, or delete it")
                stored = service.get(f"/packs/{pack.name}")
                outcome = result.get("result", {}).get("outcome", "?")
                if stored.status == 200:
                    report.ok(f"registration: {pack.name} registered ({outcome}) and read back")
                else:
                    report.fail(f"registration: {pack.name} registered but GET /packs/{pack.name} answered {stored.status}", stored.json())
            else:
                report.fail(f"registration: {pack.name} was refused", result.get("problem"))
        offering = service.get("/offering")
        refused = offering.json().get("refusedClosures", []) if offering.status == 200 else []
        if offering.status == 200 and not refused:
            report.ok(f"registration: the registered packs compose ({len(offering.json().get('packs', []))} in the offering)")
        elif refused:
            report.fail(f"registration: GET /offering over the registered packs refuses {[item.get('root') for item in refused]}", refused)
        else:
            report.fail(f"registration: GET /offering over the registered packs answered {offering.status}", offering.json())


def refusal_code(document: Any) -> str | None:
    return document.get("code") if isinstance(document, dict) else None


def composition_refusal(status: int, document: Any, pack: str) -> str | None:
    """The code GET /offering refuses ``pack`` with, or None when the offering composes it.

    Since charter contract 0.2.0-rc.4 (B3-3, charter #704) the offering judges each configured pack over its own
    closure: it answers 200 and names a pack whose closure does not compose in ``refusedClosures`` (``root``, ``code``).
    Before it, and still for ``pack_unreadable`` and ``stale_input``, the whole answer is refused with the code.
    """
    if status != 200:
        return refusal_code(document)
    refused = document.get("refusedClosures", []) if isinstance(document, dict) else []
    return next((item.get("code") for item in refused if isinstance(item, dict) and item.get("root") == pack), None)


def check_invalid(jar: Path, fixtures: list[Path], packs: list[Path], scratch: Path, report: Report) -> None:
    for fixture in fixtures:
        expected = parse_expected_code(fixture)
        closure = dependency_closure(fixture, packs)
        compose_root = scratch / f"invalid-compose-{fixture.name}"
        stage(compose_root, [*closure, fixture])
        with running_service(jar, compose_root, registration=False, log_dir=scratch) as service:
            answer = service.get("/offering")
            code = composition_refusal(answer.status, answer.json(), fixture.name)
            if code is None:
                report.fail(f"non-vacuity: {fixture.name} composes, but must be refused {expected['composition']}")
            elif code != expected["composition"]:
                report.fail(f"non-vacuity: {fixture.name} composition refused {code!r}, expected {expected['composition']!r}", answer.json())
            else:
                report.ok(f"non-vacuity: {fixture.name} refused at composition with {code}")
        register_root = scratch / f"invalid-register-{fixture.name}"
        stage(register_root, closure)
        (register_root / "packs").mkdir(parents=True, exist_ok=True)
        with running_service(jar, register_root, registration=True, log_dir=scratch) as service:
            result = register(service, fixture)
            code = refusal_code(result.get("problem"))
            if result["state"] == "succeeded":
                report.fail(f"non-vacuity: {fixture.name} was registered, but must be refused {expected['registration']}")
            elif code != expected["registration"]:
                report.fail(f"non-vacuity: {fixture.name} registration refused {code!r}, expected {expected['registration']!r}", result.get("problem"))
            else:
                report.ok(f"non-vacuity: {fixture.name} refused at registration with {code}")


def main(argv: list[str] | None = None) -> int:
    here = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jar", type=Path, required=True, help="the charter service jar (Spring Boot, Java 25)")
    parser.add_argument("--repo", type=Path, default=here, help="the repository root (default: this checkout)")
    parser.add_argument("--keep", action="store_true", help="keep the scratch directory (roots and service logs)")
    args = parser.parse_args(argv)
    repo = args.repo
    scratch = Path(tempfile.mkdtemp(prefix="charter-service-check-"))
    report = Report()
    try:
        if not args.jar.is_file():
            raise CannotRun(f"no jar at {args.jar}")
        packs = pack_dirs(repo / "packs", repo / "tests" / "fixtures" / "valid")
        fixtures = pack_dirs(repo / "tests" / "fixtures" / "invalid")
        if not packs or not fixtures:
            raise CannotRun("no pack under packs/ or tests/fixtures/valid/, or no invalid fixture: the check would prove nothing")
        for fixture in fixtures:
            parse_expected_code(fixture)  # fail closed before any service starts
        check_composition(args.jar, packs, scratch, report)
        check_registration(args.jar, packs, scratch, report)
        check_invalid(args.jar, fixtures, packs, scratch, report)
    except CannotRun as error:
        print(f"::error::cannot run the charter service check: {error}")
        return EXIT_CANNOT_RUN
    finally:
        if args.keep:
            print(f"scratch kept at {scratch}")
        else:
            shutil.rmtree(scratch, ignore_errors=True)
    if report.failures:
        print(f"FAIL: {len(report.failures)} charter service check(s) failed")
        return EXIT_FAILED
    print("ok: the charter service accepts every pack and refuses every invalid fixture")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
