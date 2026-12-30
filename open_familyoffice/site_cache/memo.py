"""A disk memo of the slow pure functions of the site's build (#3353).

The build calls a few functions again for each page, such as a tearsheet's part and a
series' summary. These take most of its time. Their arguments stay the same from one build
to the next until the records change. :func:`memo` keeps each result on disk, by a hash of
the function's arguments. The results go in the project's cache folder (``make -s
cache-dir``), which the deploy restores.

A memo is on only inside :func:`active`, which ``site.main`` enters. Anywhere else, such
as in the harness and in the tests, each call computes its result as before.

New results are saved during the build too, every :data:`SAVE_SECONDS`, not only at its end.
So a build that the kernel kills keeps what it computed, and the next build goes on from there
(#3578).

A function that is memoed must be pure: its result depends only on its arguments. It must
not read a file, the store or the clock. Its arguments and its result must pickle.

Each function's file name holds its code's version (:func:`version`). The version is a hash
of the function's module and of each module of the package that it imports, at any depth.
It also covers the installed distributions. So a change to the function's code starts a new
file, and a change to another module does not.
"""

from __future__ import annotations

import ast
import functools
import hashlib
import importlib.metadata
import importlib.util
import pickle  # noqa: S403  (the memo reads only the files that this module writes)
import sqlite3
import sys
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, ParamSpec, TypeVar

PACKAGE = "open_familyoffice"  # the modules that a version follows
FOLDER = "site-memo"  # the memo's subfolder of the cache folder
# The longest time in seconds that a new result waits for a save when the next one comes. A save
# adds only the new results, so a short wait costs little and a killed build loses little.
SAVE_SECONDS = 10.0
# The SQL of each function's file. SQL reads its words in any case, so no mutant of their case
# changes what a file holds.
CREATE = "CREATE TABLE IF NOT EXISTS memo (key TEXT PRIMARY KEY, value BLOB)"  # pragma: no mutate
INSERT = "INSERT OR IGNORE INTO memo VALUES (?, ?)"  # pragma: no mutate, equivalent: case
SELECT = "SELECT key, value FROM memo"  # pragma: no mutate, equivalent: case

P = ParamSpec("P")
R = TypeVar("R")

# The folder of the active memo, or None when no memo is active (:func:`active`).
_ACTIVE: list[Path | None] = [None]
# The memoed functions, so that :func:`active` saves each one's new results when it ends.
_MEMOS: list[_Memo] = []
_BY_FN: dict[Callable[..., Any], _Memo] = {}  # each wrapped function's memo, for parallel warming
# When the memos were last saved, or the active memo began, on time.monotonic's clock.
_SAVED: list[float] = [0.0]  # pragma: no mutate, equivalent: active sets it before any use


def _imports(path: Path, name: str) -> set[str]:
    """The modules of :data:`PACKAGE` that one module's source imports.

    Args:
        path: The module's file.
        name: The module's dotted name. A package's ``__init__`` has the package's name.

    Returns:
        The dotted names. A name in ``from package import x`` counts when ``x`` is a module.
    """
    is_package = path.name == "__init__.py"
    base = name if is_package else name.rpartition(".")[0]  # what a relative import starts from
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_bytes())):
        if isinstance(node, ast.Import):
            found.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            parts = base.split(".")
            # level 1 is the base itself, each further level one package up
            head = ".".join(parts[: len(parts) - node.level + 1]) if node.level else ""
            module = ".".join(p for p in (head, node.module or "") if p)
            found.add(module)
            found.update(f"{module}.{a.name}" for a in node.names)
    # An import runs each package above the module too, such as ``a/__init__.py`` for ``a.b``.
    # One more step would add only the name itself, which the set has already.
    parents = {".".join(m.split(".")[:i])
               for m in found for i in range(1, m.count(".") + 1)}  # pragma: no mutate  # fmt: skip
    return {m for m in found | parents if m == PACKAGE or m.startswith(PACKAGE + ".")}


def _file(name: str) -> Path | None:
    """The source file of a module of :data:`PACKAGE`, or None when no module has that name.

    Args:
        name: The module's dotted name, or the name of a thing in a module.

    Returns:
        The file.
    """
    try:
        spec = importlib.util.find_spec(name)
    except ModuleNotFoundError:  # a thing in a module of a package: its parent is no package
        return None
    return Path(spec.origin) if spec is not None and spec.origin else None


def closure(module: str) -> dict[str, Path]:
    """The source files of a module and of each module of :data:`PACKAGE` that it imports.

    Args:
        module: The module's dotted name.

    Returns:
        Each module's file, by its dotted name, at any depth of imports.
    """
    found: dict[str, Path] = {}
    todo = [module]
    while todo:
        name = todo.pop()
        if name in found or (path := _file(name)) is None:
            continue
        found[name] = path
        todo.extend(_imports(path, name) - found.keys())
    return found


@functools.cache
def _distributions() -> bytes:
    """The Python version and each installed distribution's name and version."""
    names = sorted(f"{d.metadata['Name']}=={d.version}" for d in importlib.metadata.distributions())
    return "\n".join([sys.version, *names]).encode()


def version(fn: Callable[..., Any]) -> str:
    """The version of a function's code: a hash of its module's :func:`closure`.

    Args:
        fn: The function.

    Returns:
        16 hexadecimal digits. The hash covers each module's name and source, and
        the installed distributions.
    """
    digest = hashlib.sha256(_distributions())
    for name, path in sorted(closure(fn.__module__).items()):
        digest.update(f"\0{name}\0".encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def key(args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    """The key of one call: a hash of its pickled arguments.

    Args:
        args: The positional arguments.
        kwargs: The keyword arguments.

    Returns:
        64 hexadecimal digits.
    """
    # Any protocol keys each call alike, and the version covers the Python that pickles.
    found = pickle.dumps((args, sorted(kwargs.items())), protocol=5)  # pragma: no mutate
    return hashlib.sha256(found).hexdigest()


class _Memo:
    """One function's results: read from its file at its first call, and new ones to save."""

    def __init__(self, fn: Callable[..., Any]) -> None:
        """Start with no results read.

        Args:
            fn: The function whose results these are.
        """
        self.fn = fn
        self.name = f"{fn.__module__}.{fn.__qualname__}"
        # The folder that :attr:`_stored` was read from. Any value that is not a folder works.
        self._folder: Path | None = None  # pragma: no mutate, equivalent: never a folder
        self._stored: dict[str, bytes] = {}  # pragma: no mutate, equivalent: set by lookup
        # lookup sets it before any use, and save keeps nothing while it is empty.
        self._new: dict[str, bytes] = {}  # pragma: no mutate, equivalent: set by lookup
        self._version: str | None = None  # read at the first call, as the code then is

    def path(self, folder: Path) -> Path:
        """The function's file in a folder, which names its version.

        Args:
            folder: The memo's folder.

        Returns:
            The file.
        """
        if self._version is None:
            self._version = version(self.fn)
        return folder / f"{self.name}-{self._version}.sqlite"

    def load(self, folder: Path) -> None:
        """Read the function's file once when switching to ``folder``.

        Args:
            folder: The active memo's folder.
        """
        if self._folder != folder:  # the first call in this folder: read the file once
            self._folder, self._new = folder, {}
            self._stored = _read(self.path(folder))

    def lookup(self, folder: Path, found: str) -> bytes | None:
        """The pickled result of one call, or None when it hasn't run.

        Args:
            folder: The active memo's folder.
            found: The call's :func:`key`.

        Returns:
            The bytes.
        """
        self.load(folder)
        return self._new.get(found, self._stored.get(found))

    def keep(self, found: str, result: Any) -> bytes:
        """Keep a new result, to add to the file at the next :meth:`save`.

        Args:
            found: The call's :func:`key`.
            result: What the function gave.

        Returns:
            The pickled result.
        """
        # Any protocol gives back the same value.
        stored = self._new[found] = pickle.dumps(result, protocol=5)  # pragma: no mutate
        return stored

    def save(self) -> None:
        """Add the results kept since the last save to the function's file."""
        if self._folder is None or not self._new:
            return
        path = self.path(self._folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        # The timeout is only how long to wait for another build's lock.
        with sqlite3.connect(path, timeout=30) as db:  # pragma: no mutate, equivalent: lock wait
            db.execute(CREATE)
            db.executemany(INSERT, self._new.items())
        db.close()  # the context manager commits, but leaves the connection open
        self._stored.update(self._new)
        self._new = {}


def _read(path: Path) -> dict[str, bytes]:
    """Every result in a function's file, or none when there is no file yet.

    Args:
        path: The file.

    Returns:
        The pickled results, by key.
    """
    if not path.is_file():
        return {}
    with sqlite3.connect(path, timeout=30) as db:  # pragma: no mutate, equivalent: lock wait
        rows = dict(db.execute(SELECT))
    db.close()
    return rows


def _save_all() -> None:
    """Save each memo's new results, and start the wait for the next save again."""
    for kept in _MEMOS:
        kept.save()
    _SAVED[0] = time.monotonic()


def memo(fn: Callable[P, R]) -> Callable[P, R]:
    """Keep a pure function's results on disk while a memo is :func:`active`.

    Each call that hits gives a new copy of the result, unpickled from its bytes. So a
    caller that changes the result does not change what the memo keeps.

    Args:
        fn: The function. Its result must depend only on its arguments.

    Returns:
        The function, memoed.
    """
    kept = _Memo(fn)
    _MEMOS.append(kept)

    @functools.wraps(fn)
    def memoed(*args: P.args, **kwargs: P.kwargs) -> R:
        """The function's result: from the memo when it is active and has it.

        Args:
            *args: The function's positional arguments.
            **kwargs: The function's keyword arguments.

        Returns:
            What the function gives for them.
        """
        folder = _ACTIVE[0]
        if folder is None:
            return fn(*args, **kwargs)
        found = key(args, kwargs)
        stored = kept.lookup(folder, found)
        if stored is None:
            stored = kept.keep(found, fn(*args, **kwargs))
            if time.monotonic() - _SAVED[0] >= SAVE_SECONDS:
                _save_all()
        result: R = pickle.loads(stored)  # noqa: S301  (bytes that this module pickled)
        return result

    _BY_FN[memoed] = kept
    return memoed


def active_folder() -> Path | None:
    """The active memo folder, or None when no memo is active.

    Returns:
        The active memo folder path, or None.
    """
    return _ACTIVE[0]


def has(fn: Callable[..., Any], found: str) -> bool:
    """Whether ``fn`` has a cached result for ``found`` in the active memo.

    Args:
        fn: A function wrapped by :func:`memo`.
        found: The call's :func:`key`.

    Returns:
        True when a memo is active and holds ``found``.
    """
    folder = _ACTIVE[0]
    return folder is not None and _BY_FN[fn].lookup(folder, found) is not None


def put(fn: Callable[..., Any], found: str, blob: bytes) -> None:
    """Store a pre-pickled result for ``fn`` in the active memo (#5013).

    Args:
        fn: A function wrapped by :func:`memo`.
        found: The call's :func:`key`.
        blob: The pickled result bytes.
    """
    folder = _ACTIVE[0]
    if folder is None:
        return
    kept = _BY_FN[fn]
    kept.load(folder)
    kept._new[found] = blob
    if time.monotonic() - _SAVED[0] >= SAVE_SECONDS:
        _save_all()


def flush() -> None:
    """Write every memo's unsaved results to disk now (#5013)."""
    _save_all()


@contextmanager
def active(folder: Path) -> Iterator[Path]:
    """Turn on every memo, kept in a folder, and save their new results.

    The results are saved during the build (:data:`SAVE_SECONDS`) and at its end.

    Args:
        folder: The cache folder. The memo keeps its files in its :data:`FOLDER`.

    Yields:
        The memo's folder.
    """
    chosen = folder / FOLDER
    previous = _ACTIVE[0]
    _ACTIVE[0] = chosen
    _SAVED[0] = time.monotonic()
    try:
        yield chosen
    finally:
        _ACTIVE[0] = previous
        _save_all()
