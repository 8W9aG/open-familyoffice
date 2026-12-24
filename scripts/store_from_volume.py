"""Copy the store's evaluations, ledgers and graphs from the Modal Volume, for the site (#300).

It also copies the daily series that the ticker profiles read, for each ticker with a
research report in ``docs/tickers/`` (#2433). Without them, the site has no profile and no
chart for these tickers. It copies the membership series of the index baskets' members too,
for the baskets' pages (#3591). Another folder is Kalshi's order books at the paper trade's
decisions (#3725). The other series stay on the Volume.

The deploy runs this before the build (``make deploy-prepare``). The build then reads the
copy (``OPENFAMILYOFFICE_STORE``), and each tearsheet shows when it was read. The script
only reads the Volume: it never writes to it.

    uv run python scripts/store_from_volume.py .store

It needs ``MODAL_TOKEN_ID`` and ``MODAL_TOKEN_SECRET``, which the deploy job gives it. If
the Volume can't be read, it fails, so the site never shows empty paper parts in silence.
Some folders aren't on the Volume yet, such as ``ledgers`` before the first paper trade.
Each of those is copied as an empty folder, and the script says so.
"""

from __future__ import annotations

import shutil
import sys
import time
from collections.abc import Callable, Iterable, Sequence
from datetime import UTC, datetime
from functools import partial
from pathlib import Path, PurePosixPath
from typing import Any, Protocol, TypeVar

from open_familyoffice.autoeval import FAILURES
from open_familyoffice.baskets import pages as basket_pages
from open_familyoffice.paper_trading.kalshi_books import FOLDER as KALSHI_BOOKS
from open_familyoffice.research import profile, reports
from open_familyoffice.site.site import STORE_READ_AT
from open_familyoffice.store.store import EVALUATIONS, GRAPHS, LEDGERS, OBSERVATIONS, VOLUME, Store
from open_familyoffice.units import REGISTRY, load

# What the site build reads from the store.
FOLDERS = (EVALUATIONS, LEDGERS, GRAPHS, FAILURES, KALSHI_BOOKS)
FILE = 1  # modal.volume.FileEntryType.FILE
# The waits after Modal refuses a read for its rate limit, in seconds (#3953). Modal gives no
# time to wait. Together they are under 4 minutes, and the deploy job may run for 60.
PAUSES = (15, 30, 60, 120)
T = TypeVar("T")


class Volume(Protocol):
    """The part of ``modal.Volume`` that the copy uses."""

    def listdir(self, path: str, *, recursive: bool = False) -> list[Any]:
        """The entries under a path, each with its ``path`` and its ``type``.

        Args:
            path: The folder.
            recursive: True to list the folders inside it too.
        """
        ...

    def read_file(self, path: str) -> Iterable[bytes]:
        """A file's contents, in chunks.

        Args:
            path: The file.
        """
        ...


class VolumeError(Exception):
    """The Volume can't be read. Its message says why."""


def _patiently(read: Callable[[], T]) -> T:
    """What ``read`` gives, asked again after each of :data:`PAUSES` at Modal's rate limit.

    Modal's client asks again after a lost connection, but not after a rate limit (#3953).

    Args:
        read: Reads from the Volume. It must be safe to call again after it fails halfway.

    Returns:
        Its result.

    Raises:
        VolumeError: The read failed for another reason, or the rate limit outlasted the waits.
    """
    from modal.exception import ResourceExhaustedError  # noqa: PLC0415 (only a copy needs it)

    waits = iter(PAUSES)
    while True:
        try:
            return read()
        except Exception as error:  # noqa: BLE001 (any failure to read must stop the build)
            pause = next(waits, None) if isinstance(error, ResourceExhaustedError) else None
            if pause is None:
                raise VolumeError(f"can't read the Volume {VOLUME}: {error}") from error
            print(f"{error} Asking again in {pause} seconds.", flush=True)
        time.sleep(pause)


def _save(volume: Volume, path: str, target: Path) -> None:
    """Copy one file from the Volume, in place of any old or half-written copy.

    Args:
        volume: The Volume.
        path: The file's path on the Volume.
        target: The local file. Its folder is created if it doesn't exist.
    """

    def read() -> None:
        """Write the file from its start."""
        with target.open("wb") as out:
            for chunk in volume.read_file(path):
                out.write(chunk)

    target.parent.mkdir(parents=True, exist_ok=True)
    _patiently(read)


def copy(
    volume: Volume,
    dest: Path,
    now: datetime,
    folders: Sequence[str] = FOLDERS,
    kind: str | None = None,
) -> list[str]:
    """Copy each of the store's ``folders`` from the Volume into ``dest``, then stamp the time.

    Each folder in ``dest`` is replaced, so a file deleted from the Volume is gone from the
    copy too.

    Args:
        volume: The Volume.
        dest: The folder to copy into. It is created if it doesn't exist.
        now: The time of the copy, written to ``dest``'s :data:`STORE_READ_AT` file.
        folders: The folders to copy, by default all that the site build reads.
        kind: Copy only this folder inside each one, such as "portfolios" (#1835). None
            copies everything.

    Returns:
        One note per folder: how many files it copied, or that the Volume has no such folder.

    Raises:
        VolumeError: The Volume can't be read, or an entry's path leaves its folder.
    """
    top = {PurePosixPath(e.path).name for e in _patiently(lambda: volume.listdir("/"))}
    notes = []
    for folder in folders:
        shutil.rmtree(dest / folder, ignore_errors=True)
        (dest / folder).mkdir(parents=True)
        if folder not in top:
            notes.append(f"{folder}/ isn't on the Volume yet, so the copy is empty")
            continue
        found = _patiently(partial(volume.listdir, folder, recursive=True))
        files = [e for e in found if int(e.type) == FILE]
        copied = 0
        for entry in files:
            # The Volume's paths are data from outside: one with `..` could write outside dest.
            parts = PurePosixPath(entry.path.lstrip("/")).parts
            if ".." in parts or parts[0] != folder:
                raise VolumeError(f"{entry.path} is not inside {folder}/")
            if kind is not None and parts[1] != kind:
                continue
            copied += 1
            _save(volume, entry.path, dest.joinpath(*parts))
        notes.append(f"{folder}/: {copied} file(s)")
    (dest / STORE_READ_AT).write_text(now.isoformat() + "\n", encoding="utf-8")
    return notes


def series(registry: Path = REGISTRY, folder: Path = reports.REPORTS) -> list[str]:
    """The files of the daily series that the site's pages read from the store.

    They are the series that the profiles of the reported tickers read (#2433), and the
    membership series of the index baskets' members (#3591).

    Args:
        registry: The registry's folder.
        folder: The research reports' folder.

    Returns:
        Each file's path on the Volume, such as ``observations/fred/DTB3.jsonl``.
    """
    loaded = load(registry)
    sources = profile.inputs(loaded, sorted(reports.load(folder)))
    # The index baskets' pages show each member's stays in the index (#3591).
    sources = list(dict.fromkeys([*sources, *basket_pages.inputs(loaded)]))
    return [Store(Path()).file(s).as_posix() for s in sources]


def copy_series(volume: Volume, dest: Path, files: Sequence[str]) -> str:
    """Copy some series' files from the Volume into ``dest``, in place of its old copy.

    A file that is not on the Volume is not copied.

    Args:
        volume: The Volume.
        dest: The folder to copy into.
        files: The files' paths on the Volume, each in :data:`OBSERVATIONS`.

    Returns:
        A note of how many files it copied.

    Raises:
        VolumeError: A path is not inside :data:`OBSERVATIONS`, or the Volume can't be read.
    """
    shutil.rmtree(dest / OBSERVATIONS, ignore_errors=True)
    for path in files:
        parts = PurePosixPath(path).parts
        if ".." in parts or parts[0] != OBSERVATIONS:
            raise VolumeError(f"{path} is not inside {OBSERVATIONS}/")
    found = _patiently(lambda: volume.listdir(OBSERVATIONS, recursive=True))
    on_volume = {e.path.lstrip("/") for e in found if int(e.type) == FILE}
    copied = [f for f in files if f in on_volume]
    for path in copied:
        _save(volume, path, dest / path)
    return f"{OBSERVATIONS}/: {len(copied)} of {len(files)} series"


def main(argv: Sequence[str], volume: Volume | None = None) -> int:
    """Copy the store from the Volume into the folder that the arguments name.

    Args:
        argv: The folder, as the only argument.
        volume: The Volume. None looks it up with the token from the environment.

    Returns:
        0 when the copy is done, 1 when the Volume can't be read, and 2 for bad arguments.
    """
    if len(argv) != 1:
        print("usage: store_from_volume.py <folder>", file=sys.stderr)
        return 2
    if volume is None:
        import modal  # noqa: PLC0415 (only the deploy needs it, and only here)

        volume = modal.Volume.from_name(VOLUME)
    try:
        notes = copy(volume, Path(argv[0]), datetime.now(UTC))
        notes.append(copy_series(volume, Path(argv[0]), series()))
    except VolumeError as error:
        print(f"::error::{error}. The deploy needs MODAL_TOKEN_ID and MODAL_TOKEN_SECRET.")
        return 1
    for note in notes:
        print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
