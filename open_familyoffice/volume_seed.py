"""Seed the local backtest cache from the Modal Volume, read only, given credentials (#1108).

The hourly tick already holds most series that the strategies read, in the Volume's store. A
local backtest (#1093) can start from a copy of each one, not download its history from the
provider. Then ``tick.pull`` tops up only what is newer.

A seeded series is closer to point in time than a fresh download. Each line keeps the time the
tick really fetched it, and each revision since is a line of its own. A fresh download stamps the
history with the ``BACKFILL`` delays instead. Seeding also avoids providers' limits, such as the
SEC's.

The seed reads the Volume only, with ``read_file``. A series that the local cache already holds is
left alone, so a newer local copy is never replaced. The copy is private data in the cache folder,
outside the repo, and is never committed.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from open_familyoffice.store import STATE, VOLUME, Store, series_key
from open_familyoffice.units import Source

SEEDED, LOCAL, MISSING = "seeded", "local", "not on the Volume"  # each series' status
TOKENS = ("MODAL_TOKEN_ID", "MODAL_TOKEN_SECRET")  # the environment's Modal credentials


class Volume(Protocol):
    """The part of ``modal.Volume`` that the seed reads."""

    def read_file(self, path: str) -> Iterable[bytes]:
        """A file's contents, in chunks.

        Args:
            path: The file, from the Volume's root.
        """
        ...


def from_env(env: dict[str, str] | None = None, home: Path | None = None) -> Any:
    """The Volume, when this machine has Modal credentials, else None.

    Args:
        env: The environment, or None for this process's.
        home: The home folder, whose ``.modal.toml`` holds a user's credentials, or None for
            this user's.

    Returns:
        ``modal.Volume.from_name(VOLUME)``, or None with no credentials.
    """
    found = os.environ if env is None else env
    config = (Path.home() if home is None else home) / ".modal.toml"
    if not all(found.get(t) for t in TOKENS) and not config.is_file():
        return None
    import modal  # noqa: PLC0415 (only a machine with credentials needs it)

    return modal.Volume.from_name(VOLUME)


def _read(volume: Volume, path: PurePosixPath) -> bytes | None:
    """A file from the Volume, or None when it can't be read there.

    Args:
        volume: The Volume.
        path: The file, from the store's root.

    Returns:
        Its bytes.
    """
    try:
        return b"".join(volume.read_file(str(path)))
    except Exception:  # noqa: BLE001 (a missing file is an error of Modal's own: use the provider)
        return None


def seed(volume: Volume, shared: Store, needed: Iterable[tuple[Source, str]]) -> dict[str, str]:
    """Copy each needed series that the local cache lacks from the Volume, with its last pull.

    Args:
        volume: The Volume.
        shared: The local shared cache (``pullcache.SHARED``).
        needed: Each series, with its bars' horizon.

    Returns:
        Each series' status by its key (:func:`store.series_key`): :data:`SEEDED`,
        :data:`LOCAL` or :data:`MISSING`.
    """
    raw = _read(volume, PurePosixPath(STATE))
    pulls = json.loads(raw).get("pulls", {}) if raw is not None else {}
    out = {}
    for source, horizon in needed:
        key = series_key(source, horizon)
        target = shared.root / shared.file(source, horizon)
        if target.is_file():
            out[key] = LOCAL
            continue
        found = _read(volume, PurePosixPath(*shared.file(source, horizon).parts))
        if found is None:
            out[key] = MISSING
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(found)
        if key in pulls:  # so a series the tick pulled within its horizon is "not due"
            shared.pulled(source, datetime.fromisoformat(pulls[key]), horizon)
        out[key] = SEEDED
    return out


def report(statuses: dict[str, str]) -> str:
    """One line on what the seed did, for the backtest's output.

    Args:
        statuses: Each series' status (:func:`seed`).

    Returns:
        Such as "seeded 3 series from the Volume; 1 local; 2 not on the Volume".
    """
    counts = {s: sum(v == s for v in statuses.values()) for s in (SEEDED, LOCAL, MISSING)}
    return (f"seeded {counts[SEEDED]} series from the Volume, {counts[LOCAL]} already local, "
            f"{counts[MISSING]} not on the Volume")  # fmt: skip
