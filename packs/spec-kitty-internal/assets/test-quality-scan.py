#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "tree-sitter==0.25.2",
#   "tree-sitter-java==0.23.5",
# ]
# ///
"""Static test-quality triage for pytest and JUnit corpora: rank files for squad review.

Maintainer tooling for the ``test-suite-quality-assessment`` procedure. It runs no
tests. It parses every test module with ``ast``, flags weak-oracle and
test-smell patterns per test function, optionally attaches git provenance
(when the file was added, when it was last touched, which commit added it), and
writes a ranked worklist per domain so review squads read the worst files first.

The flags are heuristics, not verdicts. A flagged test is a candidate for a
human or agent read against the Test Desiderata; an unflagged test is not
proven good. Codes map to the review rubric in the procedure:

    no-assertion         R1 vacuous: no assert, no raises, no assert-like call, no
                         call to an asserting helper, no stated does-not-raise contract
    weak-only-assert     R1 vacuous: the only assert is ``True`` or ``x is not None``
    type-only-assert     R1 vacuous: the only assert is isinstance/callable/hasattr
    broad-raises         R1 vacuous: ``pytest.raises(Exception)``
    over-mocking         R2 over-mock: four or more patches/mocks in one test
    interaction-assert   R3 implementation-coupled: asserts on mock calls
    private-attr         R3 implementation-coupled: three or more private attributes
    literal-source-scan  R4 literal scan: reads source text and asserts substrings
    line-number-pin      R6 line pin: asserts a ``file.py:NN`` location
    fake-short-ulid      R7 fabricated data: a mission_id that is not a ULID
    long-test            R8 multi-behaviour: more than 80 lines
    many-asserts         R8 multi-behaviour: fifteen or more asserts
    sleep / wallclock    R9 non-deterministic: real sleeps or unfrozen clocks
    skip-or-xfail        a skip or xfail that is not a platform/tool guard
    vague-name           the name does not say what behaviour is promised
    provenance-tokens    development-assist hint: WP/FR/T-ids or issue numbers
                         in the test name or docstring

Usage (from the repository root; the asset resolves through the charter offering)::

    python "$(spec-kitty charter pack asset path test-quality-scan)" \
        --out work/test-quality/$(date +%F)

    # one domain only, or only tests new/changed since a revision:
    python "$(spec-kitty charter pack asset path test-quality-scan)" --paths tests/status
    python "$(spec-kitty charter pack asset path test-quality-scan)" --since origin/main~50

Outputs, all under ``--out``:

    tests.json          one row per flagged test (file, line, name, flags, score)
    files.json          one row per file (domain, score, flag counts, git provenance)
    summary.md          per-domain totals and the top-ranked files
    ledger/<domain>.md  a review checklist per domain; never overwritten, so a
                        squad run can be resumed where it stopped

Python 3.11+. The Python front end is standard-library only. The Java front end uses the exact tree-sitter pins in the PEP 723 metadata above when ``uv run`` resolves the script; plain ``python`` needs those optional packages installed first.
"""

from __future__ import annotations

import argparse
import ast
import importlib.util
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Protocol

#: Weight of each flag code in a file's triage score. Vacuous oracles weigh the
#: most: they pass on a broken product. Style-level smells weigh the least.
WEIGHTS: dict[str, int] = {
    "no-assertion": 5,
    "weak-only-assert": 4,
    "type-only-assert": 3,
    "broad-raises": 3,
    "literal-source-scan": 3,
    "line-number-pin": 3,
    "over-mocking": 2,
    "private-attr": 2,
    "fake-short-ulid": 2,
    "sleep": 2,
    "wallclock": 2,
    "interaction-assert": 1,
    "skip-or-xfail": 1,
    "long-test": 1,
    "many-asserts": 1,
    "vague-name": 1,
    "provenance-tokens": 1,
}

#: Domains this large are split one level deeper so a squad gets a readable slice.
DEEP_DOMAINS = frozenset({"specify_cli"})

_ASSERT_LIKE_CALL = re.compile(r"assert_|\.assert|expect|check_|_assert|verify")
_NO_RAISE_CONTRACT = re.compile(r"\b(does|do|must|should|will)\s*n[o']?t\s+raise\b|\bno\s+(exception|error)\s+(is\s+)?raised\b", re.IGNORECASE)
_MOCK_CALL = re.compile(r"(^|\.)(patch|patch\.object|MagicMock|Mock|AsyncMock|create_autospec)$")
_INTERNAL_TARGET = re.compile(r"(specify_cli|charter|runtime|mission_runtime|kernel|glossary)\.")
_INTERACTION = re.compile(
    r"\.(assert_called|assert_called_once|assert_called_with|assert_called_once_with"
    r"|assert_not_called|assert_any_call|assert_has_calls)\b|\.call_count\b|\.call_args"
)
_SOURCE_READ_ATTRS = frozenset({"read_text", "read_bytes", "open"})
_SOURCE_PATH = re.compile(r"src/|Path\(.*(specify_cli|charter|runtime)")
_SOURCE_PACKAGES = frozenset({"specify_cli", "charter", "runtime", "kernel", "glossary", "mission_runtime"})
_PLATFORM_GUARD = re.compile(r"skipif\(.*(platform|sys\.|win|shutil\.which|os\.name|environ)")
_WALLCLOCK = re.compile(r"(datetime\.now|datetime\.utcnow|time\.time)\(\)")
_FROZEN_CLOCK = re.compile(r"freeze|monkeypatch|clock")
_LINE_PIN = re.compile(r"\.py:\d+")
_BROAD_RAISES = re.compile(r"pytest\.raises\((Exception|BaseException)\)")
_PRIVATE_ATTR = re.compile(r"\b[a-z_]+\._[a-z][a-z0-9_]*\b(?!\()")
_PRIVATE_ATTR_NOISE = ("self.", "monkeypatch", "mock", "os.", "sys.", "pytest", "tmp_path", "capsys", "re.", "json.")
_VAGUE_NAME = re.compile(r"test_?\d*|test_(it_works|basic|smoke|misc|foo|bar|simple|ok|works)")
_ULID = re.compile(r"[0-9A-HJKMNP-TV-Z]{26}")
#: A folded ``"0" * n`` longer than this cannot be a 26-character ULID anyway.
_MAX_FOLD_REPEAT = 64
_PROVENANCE = re.compile(r"\b(WP\d{2}|FR-\d{3}|NFR-\d{3}|T\d{3}|#\d{3,5})\b|_(wp|fr|t)\d{2,3}(_|$)|_issue_?\d{3,5}")


@dataclass
class TestRow:
    """One flagged test function."""

    file: str
    line: int
    test: str
    flags: list[str]
    score: int


@dataclass
class FileRow:
    """Aggregated triage for one test module."""

    file: str
    domain: str
    tests: int = 0
    flagged_tests: int = 0
    score: int = 0
    flags: dict[str, int] = field(default_factory=dict)
    added: str | None = None
    added_by: str | None = None
    last_touched: str | None = None


def domain_of(path: str) -> str:
    """Return the review domain of a test path (``tests/<a>`` or ``tests/<a>/<b>``)."""
    parts = Path(path).parts
    if len(parts) < 3:
        return "(root)"
    if parts[1] in DEEP_DOMAINS and len(parts) >= 4:
        return f"{parts[1]}/{parts[2]}"
    return parts[1]


def iter_tests(tree: ast.Module) -> list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    """Return ``(qualified_name, node)`` for every test function, classes included."""
    found: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []

    def walk(body: list[ast.stmt], prefix: str) -> None:
        for node in body:
            if isinstance(node, ast.ClassDef):
                walk(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test"):
                found.append((f"{prefix}{node.name}", node))

    walk(tree.body, "")
    return found


def _has_oracle(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """Whether ``fn`` asserts, or checks with ``pytest.raises`` / ``pytest.fail``, anywhere in its body."""
    for node in ast.walk(fn):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call) and re.search(r"(^|\.)(raises|fail)$", ast.unparse(node.func)):
            return True
    return False


def asserting_helpers(tree: ast.Module) -> frozenset[str]:
    """Names of non-test functions and methods in ``tree`` that carry an oracle of their own.

    A test whose only check is a call to one of these is not vacuous: the
    helper asserts on its behalf.
    """
    return frozenset(
        node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and not node.name.startswith("test") and _has_oracle(node)
    )


def _states_no_raise_contract(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """The test says its contract is that the call does not raise."""
    return bool(_NO_RAISE_CONTRACT.search(f"{fn.name.replace('_', ' ')}\n{ast.get_docstring(fn) or ''}"))


def _oracle_flags(fn: ast.FunctionDef | ast.AsyncFunctionDef, call_names: list[str], helpers: frozenset[str] = frozenset()) -> list[str]:
    """Flags about whether the test can fail at all (R1)."""
    asserts = [n for n in ast.walk(fn) if isinstance(n, ast.Assert)]
    raises = [n for n in ast.walk(fn) if isinstance(n, ast.With | ast.AsyncWith) and any("raises" in ast.unparse(i.context_expr) for i in n.items)]
    checked_by_call = any(_ASSERT_LIKE_CALL.search(c) or c.rsplit(".", 1)[-1] in helpers for c in call_names)
    if not asserts and not raises and not checked_by_call and not _states_no_raise_contract(fn):
        return ["no-assertion"]
    if len(asserts) != 1 or raises:
        return []
    only = ast.unparse(asserts[0].test)
    if only in ("True", "1") or re.fullmatch(r"\w+ is not None", only):
        return ["weak-only-assert"]
    if re.fullmatch(r"(isinstance|callable|hasattr)\(.*\)", only):
        return ["type-only-assert"]
    return []


def _coupling_flags(fn: ast.FunctionDef | ast.AsyncFunctionDef, calls: list[ast.Call], seg: str) -> list[str]:
    """Flags about coupling to implementation rather than behaviour (R2, R3)."""
    flags: list[str] = []
    mocks = sum(1 for c in calls if _MOCK_CALL.search(ast.unparse(c.func)))
    internal_setattrs = sum(1 for c in calls if ast.unparse(c.func).endswith("monkeypatch.setattr") and c.args and _INTERNAL_TARGET.search(ast.unparse(c.args[0])))
    patch_decorators = sum(1 for d in fn.decorator_list if "patch" in ast.unparse(d))
    if mocks + internal_setattrs + patch_decorators >= 4:
        flags.append("over-mocking")
    if _INTERACTION.search(seg):
        flags.append("interaction-assert")
    private = {p for p in _PRIVATE_ATTR.findall(seg) if not p.startswith(_PRIVATE_ATTR_NOISE)}
    if len(private) >= 3:
        flags.append("private-attr")
    return flags


def _text_flags(fn: ast.FunctionDef | ast.AsyncFunctionDef, seg: str) -> list[str]:
    """Flags read off the test's source text or, for R6 and R7, its AST (R4, R6, R7, R9, skips)."""
    checks = (
        ("literal-source-scan", _scans_source_literally(fn)),
        ("line-number-pin", _asserts_line_pin(fn)),
        ("broad-raises", _BROAD_RAISES.search(seg)),
        ("fake-short-ulid", _has_fake_ulid(fn)),
        ("sleep", "time.sleep(" in seg),
        ("wallclock", _WALLCLOCK.search(seg) and not _FROZEN_CLOCK.search(seg)),
        ("skip-or-xfail", _skips_or_xfails(fn)),
    )
    return [code for code, hit in checks if hit]


def _asserts_line_pin(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """True when a ``file.py:NN`` literal is part of an oracle, not prose (R6).

    Counts an assert's test expression (never its message) and a
    ``pytest.raises(..., match=...)`` pattern. Docstrings, comments and
    assertion messages cite locations for the reader and are not pins.
    """
    oracles: list[ast.expr] = []
    for node in ast.walk(fn):
        if isinstance(node, ast.Assert):
            oracles.append(node.test)
        elif isinstance(node, ast.With | ast.AsyncWith):
            oracles.extend(_raises_match_patterns(node))
    return any(_mentions_line(oracle) for oracle in oracles)


def _raises_match_patterns(node: ast.With | ast.AsyncWith) -> list[ast.expr]:
    calls = [item.context_expr for item in node.items if isinstance(item.context_expr, ast.Call)]
    return [kw.value for call in calls if ast.unparse(call.func).endswith("raises") for kw in call.keywords if kw.arg == "match"]


def _mentions_line(expr: ast.expr) -> bool:
    return any(isinstance(n, ast.Constant) and isinstance(n.value, str) and _LINE_PIN.search(n.value) for n in ast.walk(expr))


def _fold_str(node: ast.expr) -> str | None:
    """Constant-fold a string expression built from literals, ``+`` and ``* int``.

    Returns ``None`` for anything else, so an unfoldable value is never judged.
    """
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, str) else None
    if not isinstance(node, ast.BinOp):
        return None
    if isinstance(node.op, ast.Add):
        left, right = _fold_str(node.left), _fold_str(node.right)
        return None if left is None or right is None else left + right
    if isinstance(node.op, ast.Mult):
        folded = _fold_repeat(node.left, node.right)
        return folded if folded is not None else _fold_repeat(node.right, node.left)
    return None


def _fold_repeat(text_node: ast.expr, count_node: ast.expr) -> str | None:
    text = _fold_str(text_node)
    count = count_node.value if isinstance(count_node, ast.Constant) else None
    if text is None or not isinstance(count, int) or isinstance(count, bool) or not 0 <= count <= _MAX_FOLD_REPEAT:
        return None
    return text * count


def _mission_id_values(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[ast.expr]:
    """Every expression the test binds to a ``mission_id`` (kwarg, dict key, assignment)."""
    values: list[ast.expr] = []
    for node in ast.walk(fn):
        if isinstance(node, ast.keyword) and node.arg == "mission_id":
            values.append(node.value)
        elif isinstance(node, ast.Dict):
            values.extend(v for k, v in zip(node.keys, node.values, strict=True) if isinstance(k, ast.Constant) and k.value == "mission_id")
        elif isinstance(node, ast.Assign):
            values.extend(node.value for target in node.targets if _names_mission_id(target))
        elif isinstance(node, ast.AnnAssign) and node.value is not None and _names_mission_id(node.target):
            values.append(node.value)
    return values


def _names_mission_id(target: ast.expr) -> bool:
    return (isinstance(target, ast.Name) and target.id == "mission_id") or (isinstance(target, ast.Attribute) and target.attr == "mission_id")


def _has_fake_ulid(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """True when a ``mission_id`` folds to a string that is not a 26-character ULID (R7)."""
    folded = (_fold_str(value) for value in _mission_id_values(fn))
    return any(text is not None and not _ULID.fullmatch(text) for text in folded)


_SKIP_CALLS = frozenset({"pytest.skip", "pytest.xfail"})
_SKIP_MARKERS = frozenset({"skip", "skipif", "xfail"})


def _skips_or_xfails(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """True for a real ``pytest.skip()``/``xfail()`` call or an unguarded marker.

    Matches on the AST, so a string such as ``"skipped: drain off"`` (a
    parametrize id, an expected outcome) is data, not a skip. A ``skipif``
    whose condition is a platform or tool guard is not flagged.
    """
    if any(isinstance(n, ast.Call) and ast.unparse(n.func) in _SKIP_CALLS for n in ast.walk(fn)):
        return True
    return any(_unguarded_marker(decorator) for decorator in fn.decorator_list)


def _unguarded_marker(decorator: ast.expr) -> bool:
    """A ``pytest.mark.skip|skipif|xfail`` inside the decorator (``pytest.param(marks=...)`` included)."""
    markers = {n.attr for n in ast.walk(decorator) if isinstance(n, ast.Attribute) and n.attr in _SKIP_MARKERS and ast.unparse(n.value).endswith("mark")}
    if markers == {"skipif"}:
        return not _PLATFORM_GUARD.search(ast.unparse(decorator))
    return bool(markers)


def _scans_source_literally(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """True when the test reads text under ``src/`` and asserts a substring of it (R4).

    Judged on the AST, so a ``src/`` named only in a comment, docstring or
    assertion message does not count, and neither does a read of a fixture file.
    A test that parses the source with ``ast`` is structural, not a literal scan.
    """
    reads = any(isinstance(n, ast.Call) and _is_read_call(n) for n in ast.walk(fn))
    return reads and _names_source_path(fn) and _asserts_substring(fn) and not _parses_ast(fn)


def _is_read_call(call: ast.Call) -> bool:
    func = call.func
    return (isinstance(func, ast.Attribute) and func.attr in _SOURCE_READ_ATTRS) or (isinstance(func, ast.Name) and func.id == "open")


def _names_source_path(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    """A live string literal or ``Path(...)`` argument that points under ``src/``."""
    skip = _prose_nodes(fn)
    for node in ast.walk(fn):
        if node in skip:
            continue
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and "src/" in node.value:
            return True
        if isinstance(node, ast.Call) and ast.unparse(node.func).endswith("Path") and _SOURCE_PATH.search(ast.unparse(node)):
            return True
        if isinstance(node, ast.BinOp) and _is_src_join(node):
            return True
    return False


def _join_parts(node: ast.expr) -> list[str | None]:
    """Left-to-right operands of a ``/`` chain: the string value, or ``None`` for a non-literal."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
        return [*_join_parts(node.left), *_join_parts(node.right)]
    return [node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None]


def _is_src_join(node: ast.BinOp) -> bool:
    """True for a ``... / "src" / "<package>" ...`` path-join chain."""
    parts = _join_parts(node)
    return any(a == "src" and b in _SOURCE_PACKAGES for a, b in zip(parts, parts[1:], strict=False))


def _prose_nodes(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> set[ast.AST]:
    """String constants that are prose for the reader: the docstring and assertion messages."""
    prose: set[ast.AST] = set()
    first = fn.body[0] if fn.body else None
    if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
        prose.update(ast.walk(first))
    for node in ast.walk(fn):
        if isinstance(node, ast.Assert) and node.msg is not None:
            prose.update(ast.walk(node.msg))
    return prose


def _asserts_substring(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    return any(
        isinstance(n, ast.Assert) and any(isinstance(c, ast.Compare) and any(isinstance(op, ast.In | ast.NotIn) for op in c.ops) for c in ast.walk(n.test))
        for n in ast.walk(fn)
    )


def _parses_ast(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    return any(isinstance(n, ast.Call) and ast.unparse(n.func) == "ast.parse" for n in ast.walk(fn))


def _shape_flags(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    """Flags about the test's shape and naming (R8, dev-assist hints)."""
    flags: list[str] = []
    end = fn.end_lineno or fn.lineno
    if end - fn.lineno + 1 > 80:
        flags.append("long-test")
    if sum(1 for n in ast.walk(fn) if isinstance(n, ast.Assert)) >= 15:
        flags.append("many-asserts")
    if _VAGUE_NAME.fullmatch(fn.name):
        flags.append("vague-name")
    if _PROVENANCE.search(f"{fn.name}\n{ast.get_docstring(fn) or ''}"):
        flags.append("provenance-tokens")
    return flags


def flags_for(fn: ast.FunctionDef | ast.AsyncFunctionDef, lines: list[str], helpers: frozenset[str] = frozenset()) -> list[str]:
    """Return every flag code the test function trips, in rubric order.

    ``helpers`` names the module's own asserting helpers (see :func:`asserting_helpers`).
    """
    seg = "\n".join(lines[fn.lineno - 1 : fn.end_lineno])
    calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
    call_names = [ast.unparse(c.func) for c in calls]
    return [
        *_oracle_flags(fn, call_names, helpers),
        *_coupling_flags(fn, calls, seg),
        *_text_flags(fn, seg),
        *_shape_flags(fn),
    ]


def score(flags: list[str]) -> int:
    return sum(WEIGHTS.get(flag, 1) for flag in flags)


class LanguageFrontend(Protocol):
    """Language-specific discovery, parsing, flag detection and domain mapping."""

    def matches(self, path: str) -> bool:
        """Whether this front end owns ``path`` during discovery and window scans."""

    def discover(self, base: Path) -> list[Path]:
        """Return test files below a directory root."""

    def domain_of(self, path: str) -> str:
        """Return the review domain for a test file."""

    def scan(self, repo: Path, rel: str, only: set[str] | None) -> tuple[FileRow, list[TestRow]]:
        """Scan one test file, optionally restricting scoring to qualified test names."""

    def changed_names(self, old_source: str, new_source: str) -> set[str]:
        """Return test names whose source differs between two revisions."""


class PythonFrontend:
    """Python/pytest front end; deliberately standard-library only."""

    def matches(self, path: str) -> bool:
        return bool(re.search(r"(^|/)(test_[^/]*|[^/]*_test)\.py$", path))

    def discover(self, base: Path) -> list[Path]:
        return [*base.rglob("test_*.py"), *base.rglob("*_test.py")]

    def domain_of(self, path: str) -> str:
        return domain_of(path)

    def scan(self, repo: Path, rel: str, only: set[str] | None) -> tuple[FileRow, list[TestRow]]:
        return _scan_python_file(repo, rel, only)

    def changed_names(self, old_source: str, new_source: str) -> set[str]:
        return _python_changed_names(old_source, new_source)


JAVA_TEST_ANNOTATIONS = frozenset({"Test", "ParameterizedTest", "RepeatedTest", "TestFactory", "TestTemplate"})
JAVA_BROAD_EXCEPTIONS = frozenset({"Exception", "Throwable", "RuntimeException"})
JAVA_CLOCK_TYPES = frozenset({"Instant", "LocalDate", "LocalDateTime", "LocalTime", "OffsetDateTime", "OffsetTime", "ZonedDateTime", "Year", "YearMonth"})
JAVA_ASSERTJ_BASE = frozenset({"assertThat", "assertThatThrownBy", "assertThatCode", "assertThatExceptionOfType"})
JAVA_TYPE_ASSERTIONS = frozenset({"assertInstanceOf", "assertThrows", "isInstanceOf"})
JAVA_CHAIN_DECORATION = frozenset({"as", "describedAs", "withFailMessage", "withRepresentation"})
JAVA_DISCOVERY_PRUNE = frozenset(
    {
        ".git", ".claude", ".gradle", ".idea", ".svn", "__pycache__",
        "build", "target", "out", "dist", "node_modules",
        "generated", "generated-sources", "generated-test-sources",
    }
)
JAVA_VAGUE_NAME = re.compile(
    r"test_?\d*|test_(?:it_works|basic|smoke|misc|foo|bar|simple|ok|works)"
    r"|test(?:ItWorks|Basic|Smoke|Misc|Foo|Bar|Simple|Ok|Works)"
)


class JavaDependencyError(RuntimeError):
    """The optional Java parser packages are not installed."""


def _java_dependencies_available() -> bool:
    return all(importlib.util.find_spec(name) is not None for name in ("tree_sitter", "tree_sitter_java"))


def _java_parser() -> Any:
    """Build the Java parser only when a Java file is actually scanned."""
    try:
        import tree_sitter_java
        from tree_sitter import Language, Parser
    except ImportError as exc:
        raise JavaDependencyError(
            "Java scanning requires tree-sitter==0.25.2 and tree-sitter-java==0.23.5. "
            "Run `uv run packs/spec-kitty-internal/assets/test-quality-scan.py ...`, or install them with "
            "`python -m pip install tree-sitter==0.25.2 tree-sitter-java==0.23.5`."
        ) from exc
    return Parser(Language(tree_sitter_java.language()))


def _java_text(node: Any, source: bytes) -> str:
    return source[node.start_byte : node.end_byte].decode("utf-8", errors="replace")


def _walk_java(node: Any):
    yield node
    for child in node.children:
        yield from _walk_java(child)


def _java_annotations(node: Any) -> list[Any]:
    modifiers = next((child for child in node.children if child.type == "modifiers"), None)
    return [] if modifiers is None else [child for child in modifiers.children if child.type in {"annotation", "marker_annotation"}]


def _java_annotation_name(annotation: Any, source: bytes) -> str:
    name = annotation.child_by_field_name("name")
    return "" if name is None else _java_text(name, source).rsplit(".", 1)[-1]


def _java_calls(node: Any) -> list[Any]:
    return [child for child in _walk_java(node) if child.type == "method_invocation"]


def _java_call_name(call: Any, source: bytes) -> str:
    name = call.child_by_field_name("name")
    return "" if name is None else _java_text(name, source)


def _java_is_oracle_name(name: str) -> bool:
    return (
        name.startswith("assert")
        or name.startswith(("hasMessage", "hasCause", "hasRootCause"))
        or name in {"fail", "verify", "verifyNoInteractions", "andExpect", "satisfies", "extracting", "isInstanceOfSatisfying"}
    )


def _java_archrule_names(class_node: Any, source: bytes) -> frozenset[str]:
    names: set[str] = set()
    for node in _walk_java(class_node):
        if node.type not in {"field_declaration", "local_variable_declaration", "formal_parameter"}:
            continue
        type_node = node.child_by_field_name("type")
        if type_node is None or _java_text(type_node, source).rsplit(".", 1)[-1] != "ArchRule":
            continue
        declarators = [node] if node.type == "formal_parameter" else [child for child in node.named_children if child.type == "variable_declarator"]
        for declarator in declarators:
            name = declarator.child_by_field_name("name")
            if name is not None:
                names.add(_java_text(name, source))
    return frozenset(names)


def _java_is_archunit_check(call: Any, class_node: Any, source: bytes) -> bool:
    if re.search(rb"(?m)^\s*import\s+(?:static\s+)?com\.tngtech\.archunit(?:\.|;)", source):
        return True
    receiver = call.child_by_field_name("object")
    if receiver is None:
        return False
    name_node = receiver.child_by_field_name("field") if receiver.type == "field_access" else receiver
    return name_node is not None and name_node.type == "identifier" and _java_text(name_node, source) in _java_archrule_names(class_node, source)


def _java_is_oracle_call(call: Any, class_node: Any, source: bytes) -> bool:
    name = _java_call_name(call, source)
    if name == "check":
        return _java_is_archunit_check(call, class_node, source)
    return _java_is_oracle_name(name)


def _java_oracle_calls(node: Any, class_node: Any, source: bytes) -> list[Any]:
    return [call for call in _java_calls(node) if _java_is_oracle_call(call, class_node, source)]


def _java_asserting_helpers(class_node: Any, source: bytes) -> frozenset[str]:
    body = class_node.child_by_field_name("body")
    if body is None:
        return frozenset()
    helpers = set()
    for method in body.named_children:
        if method.type != "method_declaration":
            continue
        annotations = {_java_annotation_name(a, source) for a in _java_annotations(method)}
        if annotations & JAVA_TEST_ANNOTATIONS:
            continue
        if _java_oracle_calls(method, class_node, source):
            name = method.child_by_field_name("name")
            if name is not None:
                helpers.add(_java_text(name, source))
    return frozenset(helpers)


def _java_iter_tests(tree: Any, source: bytes) -> list[tuple[str, Any, Any]]:
    found: list[tuple[str, Any, Any]] = []

    def visit(container: Any, prefix: str) -> None:
        body = container if container.type == "program" else container.child_by_field_name("body")
        if body is None:
            return
        for child in body.named_children:
            if child.type in {"class_declaration", "record_declaration"}:
                name = child.child_by_field_name("name")
                visit(child, f"{prefix}{_java_text(name, source) if name is not None else ''}.")
            elif child.type == "method_declaration":
                annotations = {_java_annotation_name(a, source) for a in _java_annotations(child)}
                if annotations & JAVA_TEST_ANNOTATIONS:
                    name = child.child_by_field_name("name")
                    found.append((f"{prefix}{_java_text(name, source)}", child, container))

    visit(tree.root_node, "")
    return found


def _java_bodies(source: str) -> dict[str, str]:
    raw = source.encode("utf-8")
    tree = _java_parser().parse(raw)
    if tree.root_node.has_error:
        return {}
    return {name: _java_text(node, raw) for name, node, _ in _java_iter_tests(tree, raw)}


def _java_assertj_chain_calls(call: Any) -> list[Any]:
    calls: list[Any] = []
    current = call
    while current.parent is not None and current.parent.type == "method_invocation" and current.parent.child_by_field_name("object") == current:
        calls.append(current.parent)
        current = current.parent
    return calls


def _java_assertj_chain(call: Any, source: bytes) -> list[str]:
    """Names called after an AssertJ base invocation in its fluent chain."""
    return [_java_call_name(chained, source) for chained in _java_assertj_chain_calls(call)]


def _java_is_empty_satisfies(call: Any) -> bool:
    arguments = call.child_by_field_name("arguments")
    if arguments is None:
        return False
    lambdas = [argument for argument in arguments.named_children if argument.type == "lambda_expression"]
    return bool(lambdas) and all(
        (body := lambda_.child_by_field_name("body")) is not None and body.type == "block" and not body.named_children
        for lambda_ in lambdas
    )


def _java_assertj_chain_has_value_assertion(call: Any, source: bytes) -> bool:
    for chained in _java_assertj_chain_calls(call):
        name = _java_call_name(chained, source)
        if name in JAVA_CHAIN_DECORATION | JAVA_TYPE_ASSERTIONS or name == "extracting":
            continue
        if name == "satisfies" and _java_is_empty_satisfies(chained):
            continue
        return True
    return False


def _java_is_type_only_assertj(call: Any, source: bytes) -> bool:
    return "isInstanceOf" in _java_assertj_chain(call, source) and not _java_assertj_chain_has_value_assertion(call, source)


def _java_is_other_oracle(call: Any, source: bytes, fail_catches: list[Any]) -> bool:
    name = _java_call_name(call, source)
    if name in JAVA_TYPE_ASSERTIONS or (name == "fail" and fail_catches):
        return False
    if name == "extracting" or (name == "satisfies" and _java_is_empty_satisfies(call)):
        return False
    if name in JAVA_ASSERTJ_BASE and _java_is_type_only_assertj(call, source):
        return False
    return True


def _java_try_fail_catches(method: Any, source: bytes) -> list[Any]:
    """Catch clauses in try/fail/catch, excluding fail handlers for does-not-raise tests."""
    catches: list[Any] = []
    for node in _walk_java(method):
        if node.type != "try_statement":
            continue
        body = node.child_by_field_name("body")
        if body is None or not any(_java_call_name(call, source) == "fail" for call in _java_calls(body)):
            continue
        catches.extend(child for child in node.children if child.type == "catch_clause")
    return catches


def _java_assertthrows_result_names(method: Any, source: bytes) -> frozenset[str]:
    names: set[str] = set()
    for node in _walk_java(method):
        if node.type != "variable_declarator":
            continue
        value = node.child_by_field_name("value")
        name = node.child_by_field_name("name")
        if value is not None and value.type == "method_invocation" and _java_call_name(value, source) == "assertThrows" and name is not None:
            names.add(_java_text(name, source))
    return frozenset(names)


def _java_is_redundant_assertthrows_notnull(call: Any, source: bytes, result_names: frozenset[str]) -> bool:
    if _java_call_name(call, source) != "assertNotNull":
        return False
    arguments = call.child_by_field_name("arguments")
    first = arguments.named_children[0] if arguments is not None and arguments.named_children else None
    return first is not None and first.type == "identifier" and _java_text(first, source) in result_names


def _java_oracle_flags(method: Any, class_node: Any, source: bytes, annotations: list[Any]) -> list[str]:
    calls = _java_calls(method)
    names = [_java_call_name(call, source) for call in calls]
    oracles = [call for call in calls if _java_is_oracle_call(call, class_node, source)]
    helpers = _java_asserting_helpers(class_node, source)
    expected_exception = any(
        _java_annotation_name(annotation, source) == "Test" and re.search(r"\bexpected\s*=", _java_text(annotation, source))
        for annotation in annotations
    )
    if not oracles and not expected_exception and not helpers.intersection(names):
        return ["no-assertion"]

    flags: list[str] = []
    if len(oracles) == 1:
        only = oracles[0]
        name = _java_call_name(only, source)
        arguments = only.child_by_field_name("arguments")
        arg_text = "" if arguments is None else _java_text(arguments, source).removeprefix("(").removesuffix(")").strip()
        weak = name == "assertNotNull" or (name == "assertTrue" and arg_text == "true")
        weak = weak or (name == "assertThat" and "isNotNull" in names)
        if weak:
            flags.append("weak-only-assert")

    fail_catches = _java_try_fail_catches(method, source)
    type_only = "isInstanceOf" in names or "assertInstanceOf" in names or bool(fail_catches)
    if "assertThrows" in names and not {"getMessage", "getLocalizedMessage", "getCause"}.intersection(names):
        type_only = True
    type_only = type_only or expected_exception
    assertthrows_results = _java_assertthrows_result_names(method, source)
    other_oracles = [
        call
        for call in oracles
        if not _java_is_redundant_assertthrows_notnull(call, source, assertthrows_results)
        and _java_is_other_oracle(call, source, fail_catches)
    ]
    if type_only and not other_oracles and "weak-only-assert" not in flags:
        flags.append("type-only-assert")
    return flags


def _java_mock_fields(class_node: Any, source: bytes) -> frozenset[str]:
    body = class_node.child_by_field_name("body")
    if body is None:
        return frozenset()
    fields: set[str] = set()
    for field in body.named_children:
        if field.type != "field_declaration" or not any(_java_annotation_name(a, source) == "Mock" for a in _java_annotations(field)):
            continue
        for node in _walk_java(field):
            if node.type == "variable_declarator":
                name = node.child_by_field_name("name")
                if name is not None:
                    fields.add(_java_text(name, source))
    return frozenset(fields)


def _java_coupling_flags(method: Any, class_node: Any, source: bytes, names: list[str]) -> list[str]:
    mock_annotations = sum(
        1
        for node in _walk_java(method)
        if node.type in {"annotation", "marker_annotation"} and _java_annotation_name(node, source) == "Mock"
    )
    identifiers = {_java_text(node, source) for node in _walk_java(method) if node.type == "identifier"}
    referenced_mock_fields = len(identifiers & _java_mock_fields(class_node, source))
    flags = ["over-mocking"] if sum(name in {"mock", "when"} for name in names) + mock_annotations + referenced_mock_fields >= 4 else []
    if {"verify", "verifyNoInteractions", "inOrder"}.intersection(names) or any(
        node.type == "type_identifier" and _java_text(node, source) == "InOrder" for node in _walk_java(method)
    ):
        flags.append("interaction-assert")
    return flags


def _java_throws_broad_exception(call: Any, source: bytes) -> bool:
    if _java_call_name(call, source) != "assertThrows":
        return False
    arguments = call.child_by_field_name("arguments")
    first = arguments.named_children[0] if arguments is not None and arguments.named_children else None
    return first is not None and _java_text(first, source).removesuffix(".class") in JAVA_BROAD_EXCEPTIONS


def _java_reads_unfrozen_clock(call: Any, source: bytes) -> bool:
    arguments = call.child_by_field_name("arguments")
    receiver = call.child_by_field_name("object")
    receiver_name = "" if receiver is None else _java_text(receiver, source).rsplit(".", 1)[-1]
    return _java_call_name(call, source) == "now" and receiver_name in JAVA_CLOCK_TYPES and arguments is not None and not arguments.named_children


def _java_text_flags(method: Any, class_node: Any, source: bytes, annotations: list[Any], names: list[str]) -> list[str]:
    text = _java_text(method, source)
    broad = any(_java_throws_broad_exception(call, source) for call in _java_calls(method))
    broad = broad or any(
        re.search(r"\bexpected\s*=\s*(?:Exception|Throwable|RuntimeException)\.class", _java_text(annotation, source))
        for annotation in annotations
    )
    broad = broad or any(
        re.search(r"catch\s*\(\s*(?:final\s+)?(?:Exception|Throwable|RuntimeException)\b", _java_text(catch, source))
        for catch in _java_try_fail_catches(method, source)
    )
    disabled = any(_java_annotation_name(annotation, source) in {"Disabled", "Ignore"} for annotation in annotations)
    disabled = disabled or any(
        _java_annotation_name(annotation, source) in {"Disabled", "Ignore"} for annotation in _java_annotations(class_node)
    )
    checks = (
        ("broad-raises", broad),
        ("sleep", "Thread.sleep" in text),
        ("wallclock", any(_java_reads_unfrozen_clock(call, source) for call in _java_calls(method))),
        ("skip-or-xfail", disabled or any(name.startswith("assume") for name in names)),
    )
    return [code for code, hit in checks if hit]


def _java_shape_flags(method: Any) -> list[str]:
    return ["long-test"] if method.end_point.row - method.start_point.row + 1 > 80 else []


def _java_flags_for(qualified_name: str, method: Any, class_node: Any, source: bytes) -> list[str]:
    annotations = _java_annotations(method)
    names = [_java_call_name(call, source) for call in _java_calls(method)]
    oracle_flags = _java_oracle_flags(method, class_node, source, annotations)
    flags = [
        *oracle_flags,
        *_java_coupling_flags(method, class_node, source, names),
        *_java_text_flags(method, class_node, source, annotations, names),
        *_java_shape_flags(method),
    ]
    assertion_count = sum(
        (name := _java_call_name(call, source)).startswith("assert") or name == "fail" for call in _java_calls(method)
    )
    if assertion_count >= 15:
        flags.append("many-asserts")
    short_name = qualified_name.rsplit(".", 1)[-1]
    if JAVA_VAGUE_NAME.fullmatch(short_name):
        flags.append("vague-name")
    if _PROVENANCE.search(short_name):
        flags.append("provenance-tokens")
    return flags


class JavaFrontend:
    """JUnit 4/5 front end backed by the optional tree-sitter Java parser."""

    def matches(self, path: str) -> bool:
        return bool(re.search(r"(^|/)src/test/java/.+[^/]+(?:Test|Tests|IT)\.java$", path))

    def discover(self, base: Path) -> list[Path]:
        candidates: list[Path] = []
        for directory, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(name for name in dirnames if name not in JAVA_DISCOVERY_PRUNE)
            for filename in sorted(filenames):
                if filename.endswith(("Test.java", "Tests.java", "IT.java")):
                    path = Path(directory) / filename
                    if self.matches(path.as_posix()):
                        candidates.append(path)
        return sorted(candidates)

    def domain_of(self, path: str) -> str:
        parts = Path(path).parts
        for index in range(len(parts) - 2):
            if parts[index : index + 3] == ("src", "test", "java"):
                package = parts[index + 3 : -1]
                return package[-1] if package else "(root)"
        return "(root)"

    def scan(self, repo: Path, rel: str, only: set[str] | None) -> tuple[FileRow, list[TestRow]]:
        row = FileRow(file=rel, domain=self.domain_of(rel))
        source = (repo / rel).read_bytes()
        tree = _java_parser().parse(source)
        if tree.root_node.has_error:
            row.flags = {"unparseable": 1}
            return row, []
        counts: Counter[str] = Counter()
        rows: list[TestRow] = []
        for name, method, class_node in _java_iter_tests(tree, source):
            if only is not None and name not in only:
                continue
            row.tests += 1
            flags = _java_flags_for(name, method, class_node, source)
            if flags:
                rows.append(TestRow(file=rel, line=method.start_point.row + 1, test=name, flags=flags, score=score(flags)))
                counts.update(flags)
        row.flagged_tests = len(rows)
        row.score = sum(r.score for r in rows)
        row.flags = dict(counts.most_common())
        return row, rows

    def changed_names(self, old_source: str, new_source: str) -> set[str]:
        old, new = _java_bodies(old_source), _java_bodies(new_source)
        return {name for name, body in new.items() if old.get(name) != body}


PYTHON_FRONTEND = PythonFrontend()
JAVA_FRONTEND = JavaFrontend()
FRONTENDS: tuple[LanguageFrontend, ...] = (PYTHON_FRONTEND, JAVA_FRONTEND)


def frontend_for(path: str) -> LanguageFrontend:
    """Resolve a file to its language front end, retaining Python for explicit paths."""
    return next((frontend for frontend in FRONTENDS if frontend.matches(path)), PYTHON_FRONTEND)


def scan_file(repo: Path, rel: str, only: set[str] | None) -> tuple[FileRow, list[TestRow]]:
    """Scan one module through its language front end."""
    return frontend_for(rel).scan(repo, rel, only)


def _scan_python_file(repo: Path, rel: str, only: set[str] | None) -> tuple[FileRow, list[TestRow]]:
    """Scan one Python module; ``only`` restricts scoring to qualified test names."""
    row = FileRow(file=rel, domain=domain_of(rel))
    source = (repo / rel).read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        row.flags = {"unparseable": 1}
        return row, []
    lines = source.splitlines()
    helpers = asserting_helpers(tree)
    counts: Counter[str] = Counter()
    rows: list[TestRow] = []
    for name, fn in iter_tests(tree):
        if only is not None and name not in only:
            continue
        row.tests += 1
        flags = flags_for(fn, lines, helpers)
        if flags:
            rows.append(TestRow(file=rel, line=fn.lineno, test=name, flags=flags, score=score(flags)))
            counts.update(flags)
    row.flagged_tests = len(rows)
    row.score = sum(r.score for r in rows)
    row.flags = dict(counts.most_common())
    return row, rows


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=False)
    return result.stdout if result.returncode == 0 else ""


def collect_paths(repo: Path, roots: list[str]) -> list[str]:
    """Every test file discovered by a language front end, repo-relative."""
    found: set[str] = set()
    for root in roots:
        base = repo / root
        candidates = [base] if base.is_file() else [path for frontend in FRONTENDS for path in frontend.discover(base)]
        for path in candidates:
            if "__pycache__" not in path.parts:
                found.add(path.relative_to(repo).as_posix())
    return sorted(found)


def changed_tests_since(repo: Path, since: str, roots: list[str], defer_java: bool = False) -> dict[str, set[str] | None]:
    """Map each test file added or changed since ``since`` to the tests to score.

    A new file scores every test (``None``). A changed file scores only the test
    functions whose source text differs from the ``since`` revision.
    """
    out: dict[str, set[str] | None] = {}
    listing = git(repo, "diff", "--name-status", "--diff-filter=AMR", f"{since}...HEAD", "--", *roots)
    for line in listing.splitlines():
        parts = line.split("\t")
        status, path = parts[0], parts[-1]
        frontend = next((candidate for candidate in FRONTENDS if candidate.matches(path)), None)
        if frontend is None:
            continue
        if defer_java and frontend is JAVA_FRONTEND:
            out[path] = None
            continue
        old_path = parts[1] if status.startswith("R") else path
        old_source = git(repo, "show", f"{since}:{old_path}") if not status.startswith("A") else ""
        out[path] = None if not old_source else frontend.changed_names(old_source, (repo / path).read_text(encoding="utf-8"))
    return out


def _changed_names(old_source: str, new_source: str) -> set[str]:
    return _python_changed_names(old_source, new_source)


def _python_changed_names(old_source: str, new_source: str) -> set[str]:
    def bodies(source: str) -> dict[str, str]:
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return {}
        lines = source.splitlines()
        return {name: "\n".join(lines[fn.lineno - 1 : fn.end_lineno]) for name, fn in iter_tests(tree)}

    old, new = bodies(old_source), bodies(new_source)
    return {name for name, body in new.items() if old.get(name) != body}


def attach_provenance(repo: Path, files: dict[str, FileRow], roots: list[str]) -> None:
    """Fill ``added``/``added_by``/``last_touched`` from one ``git log -M`` pass.

    The log runs newest first, so the newest commit sets ``last_touched`` and the
    oldest one wins ``added``. Renames are followed: a rename maps the old path
    onto the file's current path, so older commits keep counting toward it. The
    log covers each root's top-level directory, so a move in from a sibling
    directory (``tests/merge`` to ``tests/consolidation``) reads as a rename, not
    an add. On a shallow clone the oldest reachable commit stands in for "added".
    """
    log = git(repo, "log", "-M", "--format=@@%h\t%as\t%s", "--name-status", "--", *_log_scope(roots))
    alias: dict[str, str] = {}
    commit: tuple[str, str, str] | None = None
    for line in log.splitlines():
        if line.startswith("@@"):
            sha, date, subject = (line[2:].split("\t", 2) + ["", ""])[:3]
            commit = (sha, date, subject)
            continue
        path = _current_path(line, alias)
        row = files.get(path) if path else None
        if row is None or commit is None:
            continue
        if row.last_touched is None:
            row.last_touched = commit[1]
        row.added, row.added_by = commit[1], f"{commit[0]} {commit[2][:90]}"


def _log_scope(roots: list[str]) -> list[str]:
    """The top-level directory of each relative root, so cross-directory renames pair up."""
    scope = {Path(root).parts[0] if Path(root).parts and not Path(root).is_absolute() else root for root in roots}
    return sorted(scope)


def _current_path(status_line: str, alias: dict[str, str]) -> str | None:
    """Resolve a ``--name-status`` row to the path the file has today.

    ``alias`` maps an older path to its current one; a rename row records the
    mapping for the older commits still to come.
    """
    parts = status_line.split("\t")
    if len(parts) < 2:
        return None
    if parts[0].startswith("R") and len(parts) == 3:
        current = alias.get(parts[2], parts[2])
        alias[parts[1]] = current
        return current
    return alias.get(parts[-1], parts[-1])


def render_summary(files: list[FileRow], top: int) -> str:
    by_domain: dict[str, list[FileRow]] = defaultdict(list)
    for row in files:
        by_domain[row.domain].append(row)
    lines = [
        "# Test-quality triage",
        "",
        "Static heuristics only; every flag is a candidate for review, not a verdict.",
        "",
        "| Domain | Files | Tests | Flagged tests | Score | Top flags |",
        "|---|---:|---:|---:|---:|---|",
    ]
    ranked = sorted(by_domain.items(), key=lambda kv: -sum(r.score for r in kv[1]))
    for domain, rows in ranked:
        flags: Counter[str] = Counter()
        for r in rows:
            flags.update(r.flags)
        top_flags = ", ".join(f"{k} {v}" for k, v in flags.most_common(3))
        tests = sum(r.tests for r in rows)
        flagged = sum(r.flagged_tests for r in rows)
        lines.append(f"| {domain} | {len(rows)} | {tests} | {flagged} | {sum(r.score for r in rows)} | {top_flags} |")
    lines += ["", f"## Top {top} files overall", ""]
    for row in sorted(files, key=lambda r: -r.score)[:top]:
        if row.score:
            lines.append(f"- `{row.file}` score {row.score}: {_flag_text(row)}")
    return "\n".join(lines) + "\n"


def _flag_text(row: FileRow) -> str:
    return ", ".join(f"{k} {v}" for k, v in row.flags.items())


def write_ledgers(out: Path, files: list[FileRow], tests: list[TestRow], top: int) -> list[Path]:
    """Seed one review checklist per domain; an existing ledger is left untouched."""
    ledger_dir = out / "ledger"
    ledger_dir.mkdir(parents=True, exist_ok=True)
    tests_by_file: dict[str, list[TestRow]] = defaultdict(list)
    for t in tests:
        tests_by_file[t.file].append(t)
    written: list[Path] = []
    for domain in sorted({f.domain for f in files}):
        path = ledger_dir / f"{domain.replace('/', '__')}.md"
        ranked = [f for f in sorted(files, key=lambda r: -r.score) if f.domain == domain and f.score][:top]
        if path.exists() or not ranked:
            continue
        body = [f"# Review ledger: {domain}", "", "Verdicts: KEEP, FIX, RETIRE (name the covering guard), SPLIT-BY-KIND.", ""]
        for f in ranked:
            provenance = f" (added {f.added} by {f.added_by})" if f.added else ""
            body.append(f"- [ ] `{f.file}` score {f.score}{provenance}")
            for t in sorted(tests_by_file[f.file], key=lambda r: -r.score)[:5]:
                body.append(f"  - `{t.test}` line {t.line}: {', '.join(t.flags)}")
            body.append("  - Verdict:")
        path.write_text("\n".join(body) + "\n", encoding="utf-8")
        written.append(path)
    return written


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="repository root (default: cwd)")
    parser.add_argument("--paths", nargs="+", default=["tests"], help="test roots or files to scan (default: tests)")
    parser.add_argument("--since", help="only score tests added or changed since this git revision")
    parser.add_argument("--out", type=Path, default=Path("work/test-quality"), help="output directory")
    parser.add_argument("--top", type=int, default=25, help="files per domain ledger and in the summary")
    parser.add_argument("--no-git", action="store_true", help="skip git provenance (faster, works outside git)")
    return parser.parse_args(argv)


def _java_path_requested(roots: list[str]) -> bool:
    for root in roots:
        path = Path(root)
        if path.suffix == ".java" or any(path.parts[index : index + 3] == ("src", "test", "java") for index in range(len(path.parts) - 2)):
            return True
    return False


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo = args.repo.resolve()
    defer_java = not _java_path_requested(args.paths) and not _java_dependencies_available()
    try:
        targets: dict[str, set[str] | None] = changed_tests_since(repo, args.since, args.paths, defer_java) if args.since else dict.fromkeys(collect_paths(repo, args.paths))
        if defer_java:
            skipped = [path for path in targets if JAVA_FRONTEND.matches(path)]
            if skipped:
                print(
                    f"warning: skipped {len(skipped)} Java test file{'s' if len(skipped) != 1 else ''}; "
                    "Java parser dependencies are not installed. Run `uv run test-quality-scan.py ...`, "
                    "or install tree-sitter==0.25.2 and tree-sitter-java==0.23.5.",
                    file=sys.stderr,
                )
                for path in skipped:
                    del targets[path]
        file_rows: dict[str, FileRow] = {}
        test_rows: list[TestRow] = []
        for rel, only in sorted(targets.items()):
            row, rows = scan_file(repo, rel, only)
            file_rows[rel] = row
            test_rows.extend(rows)
    except JavaDependencyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not args.no_git:
        attach_provenance(repo, file_rows, args.paths)
    out = args.out if args.out.is_absolute() else repo / args.out
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(file_rows.values(), key=lambda r: (-r.score, r.file))
    (out / "tests.json").write_text(json.dumps([asdict(t) for t in test_rows], indent=1), encoding="utf-8")
    (out / "files.json").write_text(json.dumps([asdict(f) for f in files], indent=1), encoding="utf-8")
    (out / "summary.md").write_text(render_summary(files, args.top), encoding="utf-8")
    ledgers = write_ledgers(out, files, test_rows, args.top)
    total_tests = sum(f.tests for f in files)
    print(
        f"scanned {len(files)} files, {total_tests} tests; {len(test_rows)} flagged; "
        f"{len(ledgers)} new ledgers; wrote {out.relative_to(repo) if out.is_relative_to(repo) else out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
