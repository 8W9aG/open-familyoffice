"""Safe writes for a store that several processes use at once (#3198).

A local backtest's shared cache (``pullcache.SHARED``) can have more than one reader and
writer, such as the workers of ``scripts/backtest.py --jobs``. So:

- :func:`write_atomic` writes a whole file to a temporary file of its own, and then swaps it
  in. A reader sees the old file or the new one, never a part. Two writers never write to
  one temporary file.
- :func:`hold_file` holds an exclusive lock on one file, against the other processes of this
  machine only. It writes nothing beside the file, so it also suits the Modal Volume.
- :func:`hold_locks` holds an exclusive lock, by name, for the time of a block. A lock is a file
  under :data:`LOCKS`, and the kernel frees it when its process ends, also after a crash.
"""

from __future__ import annotations

import fcntl
import hashlib
import os
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from urllib.parse import quote

MACHINE = f"open-familyoffice-{os.getuid()}"  # this user's folder for locks of the machine
LOCKS = "locks"  # the folder of a store's lock files


def digest(text: str) -> str:
    """The SHA-256 of a file's text, as a simulation's sidecar names a record (#3216).

    Args:
        text: The text.

    Returns:
        The hash.
    """
    return hashlib.sha256(text.encode()).hexdigest()


def write_atomic(path: Path, data: str | bytes) -> None:
    """Write ``data`` to ``path`` whole: to a new temporary file, then swap it in.

    Args:
        path: The file. Its folder is made when it doesn't exist.
        data: The contents. A string is written as UTF-8.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode() if isinstance(data, str) else data
    handle, part = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".part")
    try:
        with os.fdopen(handle, "wb") as f:
            f.write(raw)
        os.replace(part, path)
    except BaseException:
        Path(part).unlink(missing_ok=True)
        raise


@contextmanager
def hold_locks(root: Path, names: Iterable[str]) -> Iterator[None]:
    """Hold an exclusive lock on each name under ``root`` for the time of the block.

    It takes the locks in sorted order. So two processes that want some of the same names
    can't each hold one that the other waits for. A name is quoted into one file name, so
    ``prices/SPY`` and ``prices%2FSPY`` are two locks, and no name can leave the folder.

    Args:
        root: The store's folder. The lock files go in ``<root>/locks/``.
        names: The names to lock, such as series keys (``store.series_key``). With none, it
            locks nothing and makes no folder.

    Yields:
        Nothing.
    """
    folder, wanted = root / LOCKS, sorted(set(names))
    if wanted:
        folder.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        for name in wanted:
            f = stack.enter_context((folder / f"{quote(name, safe='')}.lock").open("a"))
            fcntl.flock(f, fcntl.LOCK_EX)  # closing the file frees the lock
        yield


@contextmanager
def hold_file(path: Path) -> Iterator[None]:
    """Hold an exclusive lock on one file, for a block that reads it and writes it again (#4209).

    The lock file is in the machine's temporary folder. The Modal Volume has no file locks, and
    a lock file there would be uploaded with the data. So two machines don't exclude each other:
    on the Volume, :mod:`storage.run_lock` does that.

    Args:
        path: The file. It doesn't need to exist.

    Yields:
        Nothing.
    """
    with hold_locks(Path(tempfile.gettempdir()) / MACHINE, [digest(str(path.resolve()))]):
        yield
