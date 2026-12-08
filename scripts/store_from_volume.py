"""Copy the store's evaluations, ledgers and graphs from the Modal Volume, for the site (#300).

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
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from open_familyoffice.autoeval import FAILURES
from open_familyoffice.site import STORE_READ_AT
from open_familyoffice.store import EVALUATIONS, GRAPHS, LEDGERS, VOLUME

FOLDERS = (EVALUATIONS, LEDGERS, GRAPHS, FAILURES)  # what the site build reads from the store
FILE = 1  # modal.volume.FileEntryType.FILE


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
    try:
        top = {PurePosixPath(e.path).name for e in volume.listdir("/")}
    except Exception as error:  # noqa: BLE001 (any failure to read must stop the build)
        raise VolumeError(f"can't read the Volume {VOLUME}: {error}") from error
    notes = []
    for folder in folders:
        shutil.rmtree(dest / folder, ignore_errors=True)
        (dest / folder).mkdir(parents=True)
        if folder not in top:
            notes.append(f"{folder}/ isn't on the Volume yet, so the copy is empty")
            continue
        files = [e for e in volume.listdir(folder, recursive=True) if int(e.type) == FILE]
        copied = 0
        for entry in files:
            parts = PurePosixPath(entry.path.lstrip("/")).parts
            if ".." in parts or parts[0] != folder:
                raise VolumeError(f"{entry.path} is not inside {folder}/")
            if kind is not None and parts[1] != kind:
                continue
            copied += 1
            target = dest.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("wb") as out:
                for chunk in volume.read_file(entry.path):
                    out.write(chunk)
        notes.append(f"{folder}/: {copied} file(s)")
    (dest / STORE_READ_AT).write_text(now.isoformat() + "\n", encoding="utf-8")
    return notes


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
    except VolumeError as error:
        print(f"::error::{error}. The deploy needs MODAL_TOKEN_ID and MODAL_TOKEN_SECRET.")
        return 1
    for note in notes:
        print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
