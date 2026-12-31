"""Seed the local backtest cache from the Modal Volume, read only, given credentials (#1108).

The hourly tick already holds most series that the strategies read, in the Volume's store. A
local backtest (#1093) can start from a copy of each one, not download its history from the
provider. Then ``tick.pull`` tops up only what is newer.

A seeded series is closer to point in time than a fresh download. Each line keeps the time the
tick really fetched it, and each revision since is a line of its own. A fresh download stamps the
history with the ``BACKFILL`` delays instead. Seeding also avoids providers' limits, such as the
SEC's.

The seed reads the Volume only, with ``read_file``. It also refreshes a local series that is due
for a pull (``schedule.due``). It does this only if the Volume pulled the series later than the
local cache did (#2426). Without this, a copy that is days old stays, and the top-up asks the
provider for days that the Volume already holds. A local copy whose last pull is at or after the
Volume's is left alone. So is a local series that isn't due, and the Volume isn't read for it.
A correction of a stored series (``migrations.append_revisions``) isn't a pull. So a series that
is due is also refreshed when the Volume notes a correction that the local cache hasn't taken.
Before, a rerun kept the old values until the Volume's next pull of the series (#4892).
The copy is private data in the cache folder, outside the repo, and is never committed.

A refresh keeps each line that this machine pulled, and appends what the Volume saw later
(:func:`merged`, #2841). So a rerun pinned to a record's time reads the lines that the record read.
Before, the Volume's copy replaced the local file, and the lines that the record read were lost.
"""

from __future__ import annotations

import json
import multiprocessing
import os
from collections.abc import Collection, Iterable
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

from open_familyoffice.schedule import due
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.storage.state import CORRECTIONS, HISTORY
from open_familyoffice.store.records import KNOWN, line_text
from open_familyoffice.store.store import STATE, VOLUME, Store, series_key
from open_familyoffice.units import Source

SEEDED, LOCAL, MISSING = "seeded", "local", "not on the Volume"  # each series' status
REFRESHED = "refreshed"  # the status of a local series that took the Volume's newer lines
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


def _settled(shared: Store, source: Source, horizon: str, now: datetime) -> bool:
    """Whether the local cache holds the series and its last pull makes it not due at ``now``.

    The top-up (``tick.pull``) asks the provider only for a due series, so the seed needn't read
    the Volume for a settled one.

    Args:
        shared: The local shared cache.
        source: The series.
        horizon: Its bars' horizon.
        now: The time of the run.

    Returns:
        True when the series is local and not due.
    """
    local = (shared.root / shared.file(source, horizon)).is_file()
    return local and not due(shared.last_pull(source, horizon), horizon, now)


def _newer(theirs: datetime | None, local: datetime | None) -> bool:
    """Whether the Volume's last pull or correction of a series is later than the local cache's.

    Args:
        theirs: The Volume's time, or None.
        local: The local cache's time, or None.

    Returns:
        True when the Volume has a time, and the local cache has none or an earlier one.
    """
    if theirs is None:  # the Volume can't show that its copy is newer: keep the local one
        return False
    return local is None or theirs > local


def _time(state: dict[str, dict[str, str]], section: str, name: str) -> datetime | None:
    """One time from the Volume's state.

    Args:
        state: The state (``state.json``).
        section: "pulls" or "actions".
        name: The time's name in the section.

    Returns:
        The time, or None when the state doesn't have it.
    """
    at = state.get(section, {}).get(name)
    return None if at is None else datetime.fromisoformat(at)


def _own_pulls(shared: Store) -> dict[str, set[str]]:
    """The times of this machine's own pulls of each series, from the shared cache's log.

    ``tick.pull`` gives each line that it records the time of its pull as ``seen_at``, and logs
    the pull at that time. So these times tell a line of this machine from a copied one.

    Args:
        shared: The local shared cache.

    Returns:
        Each series' pull times, as the log writes them, by its key (:func:`store.series_key`).
    """
    out: dict[str, set[str]] = {}
    for line in shared.pulls():
        key = series_key(Source(line["dataset"], line["symbol"]), line["horizon"])
        out.setdefault(key, set()).add(line["at"])
    return out


def merged(local: list[dict[str, Any]], theirs: list[dict[str, Any]],
           own: Collection[str], last: datetime | None = None) -> list[dict[str, Any]]:  # fmt: skip
    """A local series' lines with the Volume's newer lines after them (#2841).

    A line that this machine pulled always stays, with its ``seen_at``. A line that came from the
    Volume stays while the Volume holds it. So a repair of the Volume, which drops or rewrites
    lines, still reaches the local cache (#1608). When no line is this machine's alone, and its
    last pull was the Volume's, the result is the Volume's copy.

    A line of the Volume is appended when the local series has no line of its bar. A line of a
    bar that it holds is appended when both of these are true:

    - It has other values than the bar's newest local line, and the Volume saw it later.
    - The Volume saw it after the local ``last`` pull. Before that, it would enter the past of
      a run that never read it.

    A vintage (:data:`store.KNOWN`) counts as a bar of its own here. Its ``known`` says when it
    was public, so ``last`` doesn't hold it back. Each correction of a vintage is taken
    (``migrations.append_revisions``).

    Args:
        local: The local series' lines, in the order written.
        theirs: The lines of the Volume's copy, in the order written.
        own: The ``seen_at`` of each pull that this machine made of the series.
        last: The local cache's last pull of the series, or None when it has none.

    Returns:
        The lines for the local series' file.
    """
    held = {line_text(line) for line in theirs}
    kept = [(line, line_text(line) in held) for line in local]
    pulled = last is not None and last.isoformat() in own  # this machine made the last pull
    if not pulled and all(copied or line["seen_at"] not in own for line, copied in kept):
        return theirs
    out = [line for line, copied in kept if copied or line["seen_at"] in own]
    newest = {(line["time"], line["values"].get(KNOWN)): line for line in out}
    for line in theirs:
        bar = line["time"], line["values"].get(KNOWN)
        before = newest.get(bar)
        if before is not None:
            if line["values"] == before["values"] or _seen(line) <= _seen(before):
                continue
            if last is not None and KNOWN not in line["values"] and _seen(line) <= last:
                continue
        out.append(line)
        newest[bar] = line
    return out


def _seen(line: dict[str, Any]) -> datetime:
    """When a line was seen.

    Args:
        line: A series' line.

    Returns:
        Its ``seen_at``.
    """
    return datetime.fromisoformat(line["seen_at"])


def seed(volume: Volume, shared: Store, needed: Iterable[tuple[Source, str]],
         now: datetime | None = None) -> dict[str, str]:  # fmt: skip
    """Copy each needed series from the Volume when the local cache lacks it or holds an older copy.

    A local series is refreshed only when it is due at ``now`` and the Volume has something newer.
    That is a later last pull than the local one (#2426), or a correction that the local cache
    hasn't taken (#4892). A refresh keeps the lines that this machine pulled
    (:func:`merged`, #2841). The series takes the Volume's last pull with it, unless the local one
    is later. It also takes the Volume's notes: the time of its last correction, and
    that a company's whole history was read (``corporate_events.noted``).

    Args:
        volume: The Volume.
        shared: The local shared cache (``pullcache.SHARED``).
        needed: Each series, with its bars' horizon.
        now: The time of the run, or None for the current time.

    Returns:
        Each series' status by its key (:func:`store.series_key`): :data:`SEEDED`,
        :data:`REFRESHED`, :data:`LOCAL` or :data:`MISSING`.
    """
    now = datetime.now(UTC) if now is None else now
    state: dict[str, dict[str, str]] | None = None  # the Volume's, read at the first read
    own: dict[str, set[str]] | None = None  # this machine's pulls, read at the first refresh
    out = {}
    with shared.batch():  # one write of the state, not one for each series (#2229)
        for source, horizon in needed:
            key = series_key(source, horizon)
            target = shared.root / shared.file(source, horizon)
            local = target.is_file()
            if _settled(shared, source, horizon, now):
                out[key] = LOCAL
                continue
            if state is None:
                raw = _read(volume, PurePosixPath(STATE))
                state = json.loads(raw) if raw is not None else {}
            pulled = _time(state, "pulls", key)
            corrected = _time(state, "actions", f"{CORRECTIONS}/{key}")
            later = _newer(pulled, shared.last_pull(source, horizon))
            if local and not later and not _newer(corrected, shared.last_action(CORRECTIONS, key)):
                out[key] = LOCAL
                continue
            found = _read(volume, PurePosixPath(*shared.file(source, horizon).parts))
            if found is None:
                out[key] = LOCAL if local else MISSING
                continue
            if local:
                own = _own_pulls(shared) if own is None else own
                theirs = [json.loads(line) for line in found.splitlines()]
                lines = merged(shared.raw_records(source, horizon), theirs, own.get(key, ()),
                               shared.last_pull(source, horizon))  # fmt: skip
                shared.mirror(source, lines, horizon)
            else:
                write_atomic(target, found)  # a reader never sees a part of it (#3198)
            if pulled is not None and (later or not local):  # so a series that the tick pulled
                shared.pulled(source, pulled, horizon)  # within its horizon is "not due"
            _take_notes(shared, state, key)
            out[key] = REFRESHED if local else SEEDED
    return out


def _take_notes(shared: Store, state: dict[str, dict[str, str]], key: str) -> None:
    """Copy the Volume's notes on a series, after the local cache took its lines.

    Args:
        shared: The local shared cache.
        state: The Volume's state.
        key: The series' key (:func:`store.series_key`).
    """
    for kind in (CORRECTIONS, HISTORY):  # HISTORY: the older pages aren't read again (#2762)
        noted = _time(state, "actions", f"{kind}/{key}")
        if noted is not None:
            shared.acted(kind, key, noted)


def seed_apart(shared: Store, needed: Iterable[tuple[Source, str]],
               now: datetime | None = None) -> dict[str, str]:  # fmt: skip
    """:func:`seed` from the credentials' Volume, in a child process, so no Modal thread stays here.

    Modal's client starts two threads at its first remote call: its event loop and an executor.
    They then run for the life of the process, beside the harness's numpy and pandas work. An
    hourly crypto backtest died now and then with a segfault in the interpreter while they ran
    (#1771). So the seed runs in a child process, and its threads end with the child. When every
    series is already local and not due, no child starts and the Volume isn't read.

    Args:
        shared: The local shared cache (``pullcache.SHARED``).
        needed: Each series, with its bars' horizon.
        now: The time of the run, or None for the current time.

    Returns:
        Each series' status by its key, as :func:`seed` gives it.
    """
    needed, now = list(needed), datetime.now(UTC) if now is None else now
    if all(_settled(shared, s, h, now) for s, h in needed):
        return {series_key(s, h): LOCAL for s, h in needed}
    spawn = multiprocessing.get_context("spawn")  # a fork would copy this process's state
    with ProcessPoolExecutor(max_workers=1, mp_context=spawn) as child:
        return child.submit(seed_from_env, shared.root, needed, now, shared.locked).result()


def seed_from_env(root: Path, needed: list[tuple[Source, str]], now: datetime,
                  locked: bool = False) -> dict[str, str]:  # fmt: skip
    """:func:`seed` from the credentials' Volume into the store at ``root``: the child's work.

    Args:
        root: The local shared cache's folder.
        needed: Each series, with its bars' horizon.
        now: The time of the run.
        locked: True to write the state under a lock, as the parent's store does
            (``Store``'s ``locked``, #3198).

    Returns:
        Each series' status by its key. With no credentials, each series that isn't local is
        :data:`MISSING`.
    """
    volume = from_env()
    shared = Store(root, locked)
    if volume is None:
        return {series_key(s, h): LOCAL if (root / shared.file(s, h)).is_file() else MISSING
                for s, h in needed}  # fmt: skip
    return seed(volume, shared, needed, now)


def report(statuses: dict[str, str]) -> str:
    """One line on what the seed did, for the backtest's output.

    Args:
        statuses: Each series' status (:func:`seed`).

    Returns:
        Such as "seeded 3 series from the Volume, 2 refreshed from it, 1 already local, 2 not
        on the Volume".
    """
    counts = {s: sum(v == s for v in statuses.values())
              for s in (SEEDED, REFRESHED, LOCAL, MISSING)}  # fmt: skip
    return (f"seeded {counts[SEEDED]} series from the Volume, {counts[REFRESHED]} refreshed from "
            f"it, {counts[LOCAL]} already local, {counts[MISSING]} not on the Volume")  # fmt: skip
