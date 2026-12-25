"""Which package source code a simulation used, as the key of its cached bundle (#3196, #4233).

``simulated.used_sources`` collects each function that runs in the simulate phase. This module
turns those functions into hashes of top-level definitions, not of whole files. So a change to a
fetcher that a strategy never calls keeps the strategy's bundle readable. The key holds:

- each function that ran, with its whole outermost function or class;
- each constant, class and import that this code names, followed to where the value is made;
- a function that is named but didn't run there, when its result can still reach the run:
  it ran earlier in the process, a constant calls it at import, or its decorator can keep a
  result on disk. For any other such function, the key says only that it is a function;
- the functions and the methods that prepare a run's inputs (:data:`PREPARING`);
- for a table with an entry for each ticker (:data:`TABLES`), only the entries of the assets
  that the run traded (#4297).

Where the reader can't tell which definition is used, it hashes the whole file.
"""

from __future__ import annotations

import ast
import hashlib
from collections.abc import Mapping, Sequence
from collections.abc import Set as AbstractSet
from pathlib import Path

from open_familyoffice.data.moved import moved_path
from open_familyoffice.phases.code_names import (
    Def,
    Module,
    Names,
    alias,
    caches,
    digest,
    parsed,
    plain_function,
    statements,
    table_entry,
)

PACKAGE = Path(__file__).resolve().parents[1]  # only this package's files are hashed
# The judge phase's own modules. :func:`source_hashes` doesn't follow a name into one, so a
# change to it keeps the bundle. It does hash one that the simulate phase runs.
JUDGING = frozenset({"evaluation/verdict.py", "evaluation/harness_checks.py", "costs/tax.py",
                     "evaluation/in_market.py", "evaluation/stats/overfitting.py",
                     "evaluation/out_of_sample.py", "evaluation/stats/selection.py"})  # fmt: skip
VERSIONED = "__init__.py"  # the root file has only a docstring and __version__: not hashed (#3738)
MARK = "::"  # between a file and a definition's name, in a key and in a used function
FUNCTION = "function"  # the value of a named function that didn't run, in place of its hash
RECORDS = f"strategies/__init__.py{MARK}records"  # reads every series of a run from the store
READ = f"store/store.py{MARK}Store.records"  # cleans each series as RECORDS reads it (#4320)
# These give a run its bars and its policy before the watched block starts. The walk can't
# follow a call on a parameter or on ``self``, so each method that READ calls is listed too
# (tests/test_source_keys.py). The whole class would bring methods that a run never uses.
PREPARING = (RECORDS, f"strategies/__init__.py{MARK}targets_for", READ,
             *(f"store/store.py{MARK}Store.{name}" for name in ("raw_records", "_lines",
                                                                "_series")))  # fmt: skip
# Each table that is hashed by entry, with the functions of its file that read it only for
# their own tickers. When another function of the file ran, or none did, the whole table
# counts. No other file of the package may read the table (tests/test_source_keys.py).
TABLES = {f"offshore_funds/__init__.py{MARK}FUNDS": frozenset({"marks", "disposal_days"})}


def _module(path: Path) -> Module:
    """The parsed module of a file as it is now.

    Args:
        path: The file.

    Returns:
        The module.
    """
    return parsed(path.read_text())


def _module_file(name: str) -> Path | None:
    """The package file of a dotted module name, or None when it isn't in the package.

    Args:
        name: Such as ``open_familyoffice.evaluation.harness`` or ``open_familyoffice.storage``.

    Returns:
        The module's file, or the package's ``__init__.py``.
    """
    parts = name.split(".")
    if parts[0] != PACKAGE.name:
        return None
    base = PACKAGE.joinpath(*parts[1:])
    for path in (base.with_suffix(".py"), base / "__init__.py"):
        if path.is_file():
            return path
    return None


def _judging(path: Path) -> bool:
    """Whether a package file is one of the judge phase's own modules (:data:`JUDGING`).

    Args:
        path: A package source file.

    Returns:
        True for a file whose path in the package is in :data:`JUDGING`.
    """
    return path.relative_to(PACKAGE).as_posix() in JUDGING


class _Keys:
    """The walk from the functions that ran to each definition that they can read."""

    def __init__(self, ran: Mapping[Path, set[str]], started: Mapping[Path, set[str]],
                 assets: AbstractSet[str] | None = None) -> None:  # fmt: skip
        """Start the walk.

        Args:
            ran: The qualified names that ran in the block, by package file.
            started: Those that ran at any time in the process.
            assets: The assets that the run traded, or None when they aren't known.
        """
        self.ran, self.started, self.assets = ran, started, assets
        self.keys: dict[str, str] = {}
        self.done: set[tuple[Path, str, bool]] = set()
        self.todo: list[tuple[Path, str, bool]] = []

    def whole(self, path: Path) -> None:
        """Hash a whole file.

        Args:
            path: The file.
        """
        self.keys[path.relative_to(PACKAGE).as_posix()] = _file_hash(path)

    def walk(self) -> dict[str, str]:
        """Follow every name.

        Returns:
            The key (:func:`source_hashes`).
        """
        for path, quals in self.ran.items():
            for name in {q.split(".")[0] for q in quals} - {"<module>"}:
                if name in _module(path).names:
                    self.todo.append((path, name, False))
                else:  # such as a lambda in a constant, which has no name of its own
                    self.whole(path)
        for file, name in (key.split(MARK) for key in PREPARING):
            if name in self.started.get(PACKAGE / file, ()):
                self.todo.append((PACKAGE / file, name, False))
        while self.todo:
            item = self.todo.pop()
            if item not in self.done:
                self.done.add(item)
                self.define(*item)
        return dict(sorted(self.keys.items()))

    def define(self, path: Path, name: str, runs: bool) -> None:
        """Hash one definition and queue the names that it reads.

        Args:
            path: Its file.
            name: Its name, which the file binds, or a method's as ``<class>.<method>``.
            runs: Whether a function counts although the process never reported it.
        """
        module = _module(path)
        if path == PACKAGE / VERSIONED or (_judging(path) and path not in self.ran):
            return
        key = f"{path.relative_to(PACKAGE).as_posix()}{MARK}{name}"
        known = {q.split(".")[0] for q in self.started.get(path, ())}
        if plain_function(module, name) and name not in known and not runs:
            self.keys.setdefault(key, FUNCTION)
            return
        self.keys.update(self.entries(path, name, key) or {key: str(digest(module, name))})
        for node in statements(module, name):
            if isinstance(node, Def):
                self.function(path, node, name, runs)
            elif isinstance(node, ast.ClassDef):
                self.klass(path, node, runs)
            elif isinstance(node, ast.Import | ast.ImportFrom):
                self.follow(alias(node)[name], (), runs)
            else:
                self.read(path, [node], calls=True)

    def entries(self, path: Path, name: str, key: str) -> dict[str, str]:
        """The hash of each entry that the run can read, for a table in :data:`TABLES`.

        Args:
            path: The table's file.
            name: Its name.
            key: Its key.

        Returns:
            By ``<key>[<asset>]``, the entry's hash (:func:`code_names.table_entry`). Empty when the
            whole table counts.
        """
        ran = self.ran.get(path)  # with none, code of another file reads the table
        if self.assets is None or key not in TABLES or not ran or not ran <= TABLES[key]:
            return {}
        found = {f"{key}[{a}]": table_entry(_module(path), name, a) for a in self.assets}
        # A table that isn't one plain dict gives None for every asset.
        return {k: sha for k, sha in found.items() if sha is not None}

    def function(self, path: Path, node: Def, qual: str, runs: bool) -> None:
        """Queue the names that a function reads.

        Args:
            path: Its file.
            node: The function.
            qual: Its qualified name.
            runs: Whether each function that it names counts although it was never reported.
                They also count when this one can keep a result on disk and never started.
        """
        self.read(path, node.decorator_list, runs=True)
        self.read(path, [node.args], calls=True)
        kept = caches(node) and qual not in self.started.get(path, ())
        self.read(path, [node], runs=runs or kept)

    def klass(self, path: Path, node: ast.ClassDef, runs: bool) -> None:
        """Queue the names that a class reads.

        Args:
            path: Its file.
            node: The class. A method that never started reads nothing, unless it can keep a
                result on disk.
            runs: Whether each method counts although it was never reported.
        """
        quals = self.started.get(path, set())
        methods = [n for n in node.body if isinstance(n, Def)]
        rest = [n for n in node.body if not isinstance(n, Def)]
        self.read(path, node.decorator_list, runs=True)
        self.read(path, [*node.bases, *node.keywords, *rest], calls=True)
        for method in methods:
            qual = f"{node.name}.{method.name}"
            nested = any(q.startswith(f"{qual}.") for q in quals)
            if runs or qual in quals or nested or caches(method):
                self.function(path, method, qual, runs)

    def read(self, path: Path, nodes: Sequence[ast.AST], *, runs: bool = False,
             calls: bool = False) -> None:  # fmt: skip
        """Queue each name that some code reads.

        Args:
            path: Its file.
            nodes: The code.
            runs: Whether each function that it names counts although it didn't run.
            calls: Whether a function counts inside a call only. Code that runs at import
                can run a function there, and a table of functions runs none.
        """
        module, names = _module(path), Names(runs, calls)
        for node in nodes:
            names.visit(node)
        for name, chain, counts, target in names.found:
            if target:
                self.follow(target, chain, counts)
            elif name in module.names:
                self.reach(path, name, chain, counts)
            elif module.star:
                self.whole(path)

    def reach(self, path: Path, name: str, chain: tuple[str, ...], runs: bool) -> None:
        """Queue a name of a module, and go on through it when it is itself a module.

        Args:
            path: The module's file.
            name: The name.
            chain: The attributes read from it.
            runs: Whether a function counts although it didn't run.
        """
        nodes = _module(path).names[name]
        imports = [n for n in nodes if isinstance(n, ast.Import | ast.ImportFrom)]
        if chain and imports and not _judging(path) and path != PACKAGE / VERSIONED:
            key = f"{path.relative_to(PACKAGE).as_posix()}{MARK}{name}"
            self.keys[key] = str(digest(_module(path), name))
            for node in imports:
                self.follow(alias(node)[name], chain, runs)
            return
        self.todo.append((path, name, runs))

    def follow(self, target: tuple[str, str], chain: tuple[str, ...], runs: bool) -> None:
        """Queue what an import gives.

        Args:
            target: The module and the name taken from it (:func:`code_names.alias`).
            chain: The attributes read from the result.
            runs: Whether a function counts although it didn't run.
        """
        dotted, name = target
        steps = [step for step in (name, *chain) if step]
        while (found := _module_file(dotted)) is not None:
            module = _module(found)
            if not steps:  # the module itself is a value, so any of its names can be read
                if not _judging(found) and found != PACKAGE / VERSIONED:
                    self.whole(found)
                return
            step = steps.pop(0)
            nodes = module.names.get(step, ())
            # A package that imports its own submodule by name binds the submodule itself.
            own = any(isinstance(n, ast.ImportFrom) and alias(n)[step] == (dotted, step)
                      for n in nodes)  # fmt: skip
            if nodes and not own:
                self.reach(found, step, tuple(steps), runs)
                return
            if module.star or "__getattr__" in module.names:
                self.whole(found)
            dotted = f"{dotted}.{step}"


def _file_hash(path: Path) -> str:
    """The SHA-256 of a whole file.

    Args:
        path: The file.

    Returns:
        The hash.
    """
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _by_file(used: AbstractSet[str]) -> dict[Path, set[str]]:
    """The functions of the package, by their file.

    Args:
        used: Functions, each as ``<file>::<qualified name>``.

    Returns:
        Their qualified names by file, without files that are gone and :data:`VERSIONED`.
    """
    names: dict[str, set[str]] = {}
    for entry in used:
        file, _, qual = entry.partition(MARK)
        names.setdefault(file, set()).add(qual)
    out: dict[Path, set[str]] = {}
    for file, quals in names.items():
        path = Path(file).resolve()
        if path.is_relative_to(PACKAGE) and path.is_file() and path != PACKAGE / VERSIONED:
            out.setdefault(path, set()).update(quals)
    return out


def source_hashes(used: AbstractSet[str], started: AbstractSet[str],
                  assets: AbstractSet[str] | None = None) -> dict[str, str]:  # fmt: skip
    """The SHA-256 of each definition that the simulate phase ran or that this code reads.

    The walk goes through imports, but not into :data:`JUDGING`.

    Args:
        used: The functions that ``simulated.used_sources`` collected.
        started: Each function that ran in the process, so that a value from before the block
            brings the code that made it, such as a warm cache.
        assets: The assets that the runs traded, which are the entries of :data:`TABLES` that
            count. With None, or with no asset, the whole table counts.

    Returns:
        By ``<path in the package>::<name>``, the definition's hash, or :data:`FUNCTION`. By a
        path alone, a whole file's hash. By ``<path>::<table>[<asset>]``, an entry's hash or
        ``code_names.ABSENT``. Sorted.
    """
    return _Keys(_by_file(used), _by_file(used | started), assets).walk()


def stale(sources: Mapping[str, str]) -> list[str]:
    """The hashed code that changed or went since the simulation, without :data:`VERSIONED`.

    Args:
        sources: The bundle's hashes (:func:`source_hashes`). A bundle from before #4233 has
            only whole files.

    Returns:
        Each such key, sorted. :data:`READ` is one when the bundle has :data:`RECORDS` without
        it. Such a bundle is from before #4320, and nothing says which cleaning its bars had.
    """

    def same(key: str, sha: str) -> bool:
        """Whether one key's code is as it was.

        Args:
            key: The file, the file and the definition, or these and a table's entry.
            sha: Its hash then, or :data:`FUNCTION`.

        Returns:
            True when it is.
        """
        name, _, definition = key.partition(MARK)
        path = PACKAGE / moved_path(name)  # a bundle from before a move names the old path
        if not path.is_file():
            return False
        if not definition:
            return _file_hash(path) == sha
        module = _module(path)
        if sha == FUNCTION:
            return plain_function(module, definition)
        table, bracket, asset = definition.removesuffix("]").partition("[")
        if bracket:
            return table_entry(module, table, asset) == sha
        return digest(module, definition) == sha

    unknown = {READ} if RECORDS in sources and READ not in sources else set()
    changed = {k for k, sha in sources.items() if k != VERSIONED and not same(k, sha)}
    return sorted(changed | unknown)
