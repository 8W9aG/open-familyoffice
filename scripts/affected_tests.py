"""The test files that a branch's changes can affect, for ``make test BASE=<ref>`` (#3131).

A test file depends on code and on data, and each kind has its own source of truth:

- **Code** comes from the code itself. A file uses what it imports, also inside a function.
  It uses the scripts that it names, such as ``"backtest.py"``, and the modules that it loads
  by name.
- **Data** comes from the test file, in a comment line such as ``# Reads data: units, papers``.
  It names files and folders of the repository, or a group of ``[tool.labinacan.reads]`` in
  pyproject.toml. ``tests/reads_guard.py`` fails a test that reads what its file doesn't
  declare, so the line can't go stale without a sign.

The full suite is the safe answer. :func:`select` gives it when it can't be sure, and says why.
A change to a file of :data:`FULL_RUN` always gives it. ``main`` always runs the full suite.

A strategy's module is loaded by its id, so each test that can load one uses them all. A
change to most package modules therefore gives the full suite.

    python3 scripts/affected_tests.py --base origin/main            # one test file a line
    python3 scripts/affected_tests.py --base origin/main --github   # CI's job outputs

With no output, every test runs. The script needs only the standard library and git.
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tomllib
from collections import defaultdict
from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from changed_files import names  # noqa: E402  (a script beside this one, as the next is)
from repo_config import packages  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# A change to one of these can change any test's result, or which tests run.
FULL_RUN = (
    "pyproject.toml",
    "uv.lock",
    ".python-version",
    "Makefile",
    "labinacan.mk",
    ".coveragerc",
    ".diff-cover.toml",
    ".github/workflows/labinacan-ci.yml",
    "scripts/ci-install.sh",
    "scripts/affected_tests.py",
    "scripts/changed_files.py",
    "scripts/repo_config.py",
    "tests/conftest.py",
    "tests/load_clock.py",
    "tests/reads_guard.py",
)
# These run on every selection, so that it is never empty.
ALWAYS = ("tests/test_affected_tests.py",)
# Above this share of the test files, the full suite costs little more, and it also checks
# the total coverage.
MOST = 0.5
# CI gives each shard at least this many test files, up to its number of shards.
FILES_PER_SHARD = 25
SHARDS = 6

READS = re.compile(r"^# Reads data: (.+)$", re.M)
TEST = re.compile(r"^\s*(?:async )?def (test_\w+)")
LOADERS = ("import_module", "__import__")


@dataclass(frozen=True)
class Selection:
    """What to run.

    Attributes:
        tests: The test files, sorted, or ``None`` for the full suite.
        reason: Why, in one line for the log.
        coverage: Whether the run must measure coverage: package code changed.
    """

    tests: tuple[str, ...] | None
    reason: str
    coverage: bool = True


def declared(text: str, groups: dict[str, list[str]]) -> frozenset[str]:
    """The files and folders that a test file's ``# Reads data:`` lines declare.

    Args:
        text: The test file's source.
        groups: The groups of ``[tool.labinacan.reads]``, by name.

    Returns:
        The paths, relative to the repository's root, with each group replaced by its paths.

    Examples:
        >>> sorted(declared("# Reads data: units, docs/\\n", {"units": ["registry/tickers"]}))
        ['docs', 'registry/tickers']
    """
    entries = [e.strip().rstrip("/") for line in READS.findall(text) for e in line.split(",")]
    return frozenset(path for e in entries if e for path in groups.get(e, [e]))


def is_full_run(name: str) -> bool:
    """Whether a change to ``name`` gives the full suite, whatever the tests declare.

    Args:
        name: A file, relative to the repository's root.

    Returns:
        True when it matches :data:`FULL_RUN`.

    Examples:
        >>> is_full_run("uv.lock"), is_full_run("README.md")
        (True, False)
    """
    return any(fnmatch(name, pattern) for pattern in FULL_RUN)


def read_groups(root: Path = ROOT) -> dict[str, list[str]]:
    """The groups of ``[tool.labinacan.reads]`` in pyproject.toml.

    Args:
        root: The repository's root.

    Returns:
        Each group's paths, by its name.
    """
    tool = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8")).get("tool", {})
    return tool.get("labinacan", {}).get("reads", {})


def covers(paths: frozenset[str], name: str) -> bool:
    """Whether ``name`` is one of ``paths`` or is in one of them.

    Args:
        paths: Files and folders.
        name: A file or a folder.

    Returns:
        True when a path covers it.

    Examples:
        >>> covers(frozenset({"docs"}), "docs/a.md"), covers(frozenset({"docs"}), "docs2/a.md")
        (True, False)
    """
    parts = name.split("/")
    return any("/".join(parts[:n]) in paths for n in range(1, len(parts) + 1))


class Graph:
    """Which code file uses which, from the source of each ``.py`` and ``.sh`` file.

    Attributes:
        uses: The files that each file uses directly.
    """

    def __init__(self, root: Path, folders: tuple[str, ...]):
        """Read every code file in ``folders``.

        Args:
            root: The repository's root.
            folders: The packages, ``scripts`` and ``tests``.
        """
        self.files = sorted(
            str(p.relative_to(root))
            for folder in folders
            for suffix in ("*.py", "*.sh")
            for p in (root / folder).rglob(suffix)
        )
        self.modules: dict[str, str] = {}
        self.named: dict[str, set[str]] = defaultdict(set)
        for path in self.files:
            self.named[Path(path).name].add(path)
            if path.endswith(".py"):
                parts = path[:-3].split("/")
                parts = parts[:-1] if parts[-1] == "__init__" else parts
                self.modules[".".join(parts)] = path
                if parts[0] in ("scripts", "tests"):  # these folders are on sys.path
                    self.modules.setdefault(".".join(parts[1:]), path)
        self.uses = {p: self._uses(p, (root / p).read_text(encoding="utf-8")) for p in self.files}

    def _module(self, dotted: str) -> set[str]:
        """The files that an import of ``dotted`` runs: the module and its parent packages.

        Args:
            dotted: A dotted name. Its end can be a name in a module.

        Returns:
            The files of this repository, or an empty set for a library.
        """
        parts = dotted.split(".")
        prefixes = (".".join(parts[:n]) for n in range(1, len(parts) + 1))
        return {self.modules[p] for p in prefixes if p in self.modules}

    def _uses(self, path: str, text: str) -> set[str]:
        """The files that ``path`` imports, names or loads by name.

        Args:
            path: The file.
            text: Its source.

        Returns:
            The files, without ``path``.
        """
        if path.endswith(".sh"):
            words = re.findall(r"[\w.-]+\.(?:py|sh)\b", text)
            return {f for word in words for f in self.named.get(word, ())} - {path}
        found: set[str] = set()
        tree = ast.parse(text)
        loads = any(name in text for name in LOADERS)
        strings = [n.value for n in ast.walk(tree)
                   if isinstance(n, ast.Constant) and isinstance(n.value, str)]  # fmt: skip
        for node in ast.walk(tree):
            if isinstance(node, ast.Import | ast.ImportFrom):
                for name in _imported(node, path):
                    found |= self._module(name)
            elif loads and isinstance(node, ast.JoinedStr):
                found |= self._loaded(node, path, strings)
        for value in strings:
            found |= self._of_string(value, path)
        return found - {path}

    def _of_string(self, value: str, path: str) -> set[str]:
        """The code files that a string names: ``"scripts/a.py"``, ``"a.py"`` or a module.

        Outside the packages, a bare name such as ``"backtest"`` also counts, because the
        tests load scripts by it.

        Args:
            value: The string.
            path: The file that holds it.

        Returns:
            The files.
        """
        if len(value) > 200 or value.endswith("__init__.py"):
            return set()
        found = set(self.named.get(value.rpartition("/")[2], ()))
        if re.fullmatch(r"\w+(\.\w+)+", value):
            found |= self._module(value)
        elif path.startswith(("scripts/", "tests/")) and value in self.modules:
            found.add(self.modules[value])
        return found

    def _loaded(self, node: ast.JoinedStr, path: str, strings: list[str]) -> set[str]:
        """The modules that an f-string such as ``f"{__name__}.{name}"`` can name.

        Args:
            node: The f-string.
            path: The file that holds it.
            strings: The file's strings. When some of them complete the name, only those count.

        Returns:
            The files: the named ones, or else every module below the f-string's fixed start.
        """
        start, rest = "", list(node.values)
        if isinstance(rest[0], ast.FormattedValue) and ast.unparse(rest[0].value) == "__name__":
            start = ".".join(path.removesuffix(".py").removesuffix("/__init__").split("/"))
            rest = rest[1:]
        if rest and isinstance(rest[0], ast.Constant):
            start += str(rest[0].value)
        if not start.endswith(".") or start[:-1] not in self.modules:
            return set()
        exact = {self.modules[start + s] for s in strings if start + s in self.modules}
        return exact or {f for name, f in self.modules.items() if name.startswith(start)}

    def users(self, changed: set[str]) -> set[str]:
        """The files that use any of ``changed``, directly or through other files.

        Args:
            changed: The changed files.

        Returns:
            Those files, with ``changed`` itself.
        """
        used_by: dict[str, set[str]] = defaultdict(set)
        for path, uses in self.uses.items():
            for used in uses:
                used_by[used].add(path)
        seen, todo = set(changed), list(changed)
        while todo:
            new = used_by[todo.pop()] - seen
            seen |= new
            todo += new
        return seen


def _imported(node: ast.Import | ast.ImportFrom, path: str) -> list[str]:
    """The dotted names that an import statement can load.

    Args:
        node: The statement.
        path: Its file, for a relative import.

    Returns:
        Each module, and for ``from a import b`` also ``a.b``, which can be a module.
    """
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    base = node.module or ""
    if node.level:
        folder = path.split("/")[:-1]
        base = ".".join([*folder[: len(folder) - node.level + 1], *([base] if base else [])])
    return [base, *(f"{base}.{alias.name}" for alias in node.names)]


def _git(root: Path, *args: str) -> list[str]:
    """The lines that a git command prints, or none when it fails.

    Args:
        root: The repository's root.
        *args: The command's arguments.

    Returns:
        The lines.
    """
    run = subprocess.run(["git", *args], capture_output=True, text=True, cwd=root)
    return run.stdout.splitlines()


def removed_tests(base: str, root: Path = ROOT) -> set[str]:
    """The test functions that the branch removes and doesn't add again.

    Without them, code that didn't change can lose its coverage, which only the full suite
    shows.

    Args:
        base: The git ref to compare with.
        root: The repository's root.

    Returns:
        The functions' names.
    """
    fork = _git(root, "merge-base", base, "HEAD")[0]
    diff = _git(root, "diff", "-U0", "--no-renames", fork, "--", "tests")
    gone = {m[1] for line in diff if line[:1] == "-" and (m := TEST.match(line[1:]))}
    return gone - {m[1] for line in diff if line[:1] == "+" and (m := TEST.match(line[1:]))}


def _why_full(changed: set[str], code: set[str], base: str, root: Path) -> str | None:
    """Why these changes need the full suite, or ``None`` when a selection is safe.

    Args:
        changed: The changed files.
        code: The changed code files.
        base: The git ref to compare with.
        root: The repository's root.

    Returns:
        The reason.
    """
    if config := sorted(filter(is_full_run, changed)):
        return f"{config[0]} changed"
    if gone := sorted(n for n in code if not (root / n).is_file()):
        return f"{gone[0]} was removed or moved"
    if removed := sorted(removed_tests(base, root)):
        return f"the test {removed[0]} was removed"
    return None


def select(base: str | None, root: Path = ROOT) -> Selection:
    """The tests that the branch's changes against ``base`` can affect.

    Args:
        base: The git ref, such as ``origin/main``. ``None`` or an empty string asks for the
            full suite.
        root: The repository's root.

    Returns:
        The selection.
    """
    changed = names(base, root) if base else None
    if changed is None:
        return Selection(None, "no base to compare with" if not base else f"no git ref {base}")
    ours = packages(root)
    folders = (*ours, "scripts", "tests")
    code = {n for n in changed if n.endswith((".py", ".sh")) and n.split("/")[0] in folders}
    if why := _why_full(changed, code, str(base), root):
        return Selection(None, why)
    every = {str(p.relative_to(root)) for p in (root / "tests").rglob("test_*.py")}
    found = {t for t in ALWAYS if t in every}
    groups = read_groups(root)
    for test in every - found:
        reads = declared((root / test).read_text(encoding="utf-8"), groups)
        if any(covers(reads, name) for name in changed):
            found.add(test)
    if code:  # the graph takes some seconds, and a change to data alone doesn't need it
        users = Graph(root, folders).users(code)
        found |= {n for n in users if n in every or n.startswith(tuple(f"{p}/" for p in ours))}
    tests = found & every
    if len(tests) > MOST * len(every):
        return Selection(None, f"{len(tests)} of the {len(every)} test files are affected")
    package = any(n.startswith(tuple(f"{p}/" for p in ours)) for n in code)
    reason = f"{len(tests)} of the {len(every)} test files are affected"
    return Selection((*sorted(tests), *sorted(found - every)), reason, package)


def shards(selection: Selection) -> list[int]:
    """The numbers of CI's shards for a selection.

    Args:
        selection: What runs.

    Returns:
        ``[1, 2, ...]``, up to :data:`SHARDS`.

    Examples:
        >>> shards(Selection(None, "")), shards(Selection(("tests/test_a.py",), ""))
        ([1, 2, 3, 4, 5, 6], [1])
    """
    if selection.tests is None:
        return list(range(1, SHARDS + 1))
    return list(range(1, min(SHARDS, -(-len(selection.tests) // FILES_PER_SHARD)) + 1))


def main(argv: list[str] | None = None) -> int:
    """Print the selection: a file a line, or CI's job outputs.

    Args:
        argv: The command line, without the program's name.

    Returns:
        The exit code, 0.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", help="the git reference to compare with, such as origin/main")
    parser.add_argument("--github", action="store_true", help="print CI's job outputs")
    args = parser.parse_args(argv)
    selection = select(args.base)
    what = "every test" if selection.tests is None else "the affected tests"
    print(f"affected_tests: {what}: {selection.reason}", file=sys.stderr)
    tests = selection.tests or ()
    if args.github:
        print(f"tests={' '.join(tests)}")
        print(f"shards={json.dumps(shards(selection))}")
        print(f"coverage={json.dumps(selection.coverage)}")
    else:
        print(*tests, sep="\n", end="\n" if tests else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
