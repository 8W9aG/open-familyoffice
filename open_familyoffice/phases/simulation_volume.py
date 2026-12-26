"""Share the cached simulations through the Modal Volume, so any machine can rejudge (#3216).

``phases.simulated`` keeps each backtest's simulate phase on the machine that ran it. This
module copies a bundle, its sidecar and its checksum to ``simulations/`` on the Volume after
a backtest writes its record. ``scripts/rejudge.py`` copies them back when its machine lacks
them. A backtest on Modal writes its bundle there itself (``autoeval.evaluate_one``).

The Volume keeps each unit's newest bundles (:data:`NEWEST`) and the one that the record on
``origin/main`` names. An upload removes the unit's others. Where that record can't be read,
an upload removes nothing.

A bundle is a pickle, so reading one runs what it names. ``data.moved.Unpickler`` refuses each
name that a bundle doesn't need (#3846). Only holders of this project's Modal credentials can
write to the private Volume, and the bundles are never published.

Modal's client leaves threads in its process, which crashed backtests (#1771). So each remote
call runs in a child process. With no credentials, nothing here makes a remote call.
"""

from __future__ import annotations

import json
import multiprocessing
import subprocess
import sys
from collections.abc import Callable, Iterable, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any, Protocol

from labinacan.progress import Progress

from open_familyoffice.backtests import BACKTESTS, PORTFOLIO_BACKTESTS
from open_familyoffice.phases import simulated
from open_familyoffice.storage.files import digest, write_atomic
from open_familyoffice.store import volume_seed
from open_familyoffice.store.patient import patiently

NEWEST = 2  # the newest bundles of a unit that the Volume keeps, beside the one of main's record
BUNDLE = ".pkl.gz"  # a bundle's suffix (``simulated.path``)
MAIN = "origin/main"  # the branch whose records keep their bundles

Want = tuple[str, datetime | None, str | None]  # a unit, its as-of time, its record's text


class Volume(Protocol):
    """The part of ``modal.Volume`` that this module uses."""

    def listdir(self, path: str) -> list[Any]:
        """The entries of a folder, each with its ``path`` and ``size``.

        Args:
            path: The folder.
        """
        ...

    def read_file(self, path: str) -> Iterable[bytes]:
        """A file's contents, in chunks.

        Args:
            path: The file.
        """
        ...

    def batch_upload(self, force: bool = False) -> Any:
        """A context that uploads its files together when it ends.

        Args:
            force: Whether to replace a file that exists.
        """
        ...

    def remove_file(self, path: str) -> None:
        """Remove one file.

        Args:
            path: The file.
        """
        ...


def at_of(name: str) -> datetime:
    """The as-of time in a bundle's file name.

    Args:
        name: The file's name, as ``simulated.path`` makes it.

    Returns:
        The time.

    Examples:
        >>> at_of("2026-12-16T02-37-29.999797+00-00.pkl.gz").isoformat()
        '2026-12-16T02:37:29.999797+00:00'
    """
    day, clock = name.removesuffix(BUNDLE).split("T")
    return datetime.fromisoformat(f"{day}T{clock[:8].replace('-', ':')}{clock[8:-3]}:{clock[-2:]}")


def _remote(path: Path, root: Path) -> str:
    """The path on the Volume of a local cache file.

    Args:
        path: The local file.
        root: The local cache's root.

    Returns:
        Such as ``simulations/strategies/<unit>/<at>.pkl.gz``.
    """
    return (Path(simulated.SIMULATIONS) / path.relative_to(root)).as_posix()


def held(volume: Volume, kind: str, unit: str) -> dict[str, int]:
    """The files of one unit on the Volume.

    Args:
        volume: The Volume.
        kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        Each file's size in bytes, by its name. Empty only when the Volume has no such folder.
        Any other error goes to the caller: a refused listing doesn't show that the folder is
        empty, and :func:`share` would then replace a sidecar that it never read (#3963).
    """
    from modal.exception import NotFoundError  # noqa: PLC0415 (only a remote read needs it)

    try:
        entries = patiently(lambda: volume.listdir(f"{simulated.SIMULATIONS}/{kind}/{unit}"))
    except NotFoundError:
        return {}
    return {Path(e.path).name: e.size for e in entries}


def _add_lines(side: Path, text: str) -> None:
    """Add to a local sidecar the records that another copy of it names.

    Args:
        side: The local sidecar.
        text: The other copy's text.
    """
    own = side.read_text().split() if side.is_file() else []
    if lines := list(dict.fromkeys([*own, *text.split()])):
        write_atomic(side, "\n".join(lines))


def _read(volume: Volume, path: str) -> bytes:
    """A file's whole contents from the Volume.

    Args:
        volume: The Volume.
        path: The file.

    Returns:
        Its bytes.
    """
    return patiently(lambda: b"".join(volume.read_file(path)))


def share(volume: Volume, root: Path, kind: str, unit: str, at: datetime, fresh: bool,
          keep: datetime | None) -> list[datetime]:  # fmt: skip
    """Upload one bound bundle, its sidecar and its checksum, then remove the unit's old bundles.

    Args:
        volume: The Volume.
        root: The local cache's root.
        kind: "strategies" or "portfolios".
        unit: The unit's id.
        at: The bundle's as-of time.
        fresh: True after a simulation, which replaces the Volume's copy. False after a
            rejudge: a copy of the same size stays, and its sidecar gets the new record.
        keep: The ``run`` time of the unit's record on main, or None to remove nothing.

    Returns:
        The as-of times of the bundles removed.
    """
    bundle, side = (f(kind, unit, at, root) for f in (simulated.path, simulated.sidecar))
    if not bundle.is_file() or not side.is_file():  # nothing was cached, so no record is bound
        return []
    files = held(volume, kind, unit)
    same = not fresh and files.get(bundle.name) == bundle.stat().st_size
    if same and side.name in files:
        _add_lines(side, _read(volume, _remote(side, root)).decode())
    total = simulated.checksum(kind, unit, at, root)
    if not same and not total.is_file():  # a bundle from before #4372
        write_atomic(total, digest(bundle.read_bytes()))
    with volume.batch_upload(force=True) as batch:  # the files arrive together
        if not same:
            batch.put_file(bundle, f"/{_remote(bundle, root)}")
            batch.put_file(total, f"/{_remote(total, root)}")
        batch.put_file(side, f"/{_remote(side, root)}")
    if keep is None:
        return []
    times = sorted({at, *(at_of(n) for n in files if n.endswith(BUNDLE))})
    gone = [t for t in times[:-NEWEST] if t not in (at, keep)]
    for t in gone:
        for named in (simulated.path, simulated.sidecar, simulated.checksum):
            path = named(kind, unit, t, root)
            if path.name in files:
                volume.remove_file(_remote(path, root))
    return gone


def fetch(volume: Volume, root: Path, kind: str, want: Want) -> datetime | None:
    """Copy one bundle and its sidecar from the Volume, when they can judge the record.

    A bundle whose bytes don't match its checksum is damaged, and is not kept (#4372).

    Args:
        volume: The Volume.
        root: The local cache's root.
        kind: "strategies" or "portfolios".
        want: The unit, its as-of time and its record's text. With no time, the newest
            bundle. With a text, only a bundle that made that record.

    Returns:
        The bundle's as-of time, or None when the Volume has no such bundle.

    Raises:
        ValueError: The bundle on the Volume is damaged.
    """
    unit, at, text = want
    files = held(volume, kind, unit)
    if at is None:
        at = max((at_of(n) for n in files if n.endswith(BUNDLE)), default=None)
    if at is None or simulated.path(kind, unit, at).name not in files:
        return None
    bundle, side = (f(kind, unit, at, root) for f in (simulated.path, simulated.sidecar))
    made = _read(volume, _remote(side, root)).decode() if side.name in files else ""
    if text is not None and digest(text) not in made.split():
        return None
    if not bundle.is_file() or bundle.stat().st_size != files[bundle.name]:
        total = simulated.checksum(kind, unit, at, root)
        want_sum = _read(volume, _remote(total, root)).decode() if total.name in files else None
        found = _read(volume, _remote(bundle, root))
        if want_sum is not None and digest(found) != want_sum.strip():
            raise ValueError(f"{bundle.name} on the Volume is damaged: its SHA-256 differs")
        simulated.write_bundle(kind, unit, at, found, root)
    _add_lines(side, made)
    return at


def main_run(kind: str, unit: str) -> datetime | None:
    """The ``run`` time of a unit's record on :data:`MAIN`.

    Args:
        kind: "strategies" or "portfolios".
        unit: The unit's id.

    Returns:
        The time, or None when git can't read that record.
    """
    folder = BACKTESTS if kind == "strategies" else PORTFOLIO_BACKTESTS
    name = (folder / f"{unit}.json").relative_to(BACKTESTS.parent).as_posix()
    try:
        found = subprocess.run(["git", "show", f"{MAIN}:{name}"], cwd=BACKTESTS.parent,
                               capture_output=True, text=True, check=True)  # fmt: skip
    except (OSError, subprocess.CalledProcessError):  # no git, or no such record
        return None
    return datetime.fromisoformat(json.loads(found.stdout)["run"])


def share_all(volume: Volume, root: Path, kind: str, items: Sequence[tuple[str, datetime]],
              fresh: bool) -> list[str]:  # fmt: skip
    """:func:`share` for each unit. One that fails doesn't stop the others.

    Args:
        volume: The Volume.
        root: The local cache's root.
        kind: "strategies" or "portfolios".
        items: Each unit, with its bundle's as-of time.
        fresh: As :func:`share` takes it.

    Returns:
        One line for each unit that failed.
    """
    failed, bar = [], Progress("simulations shared", len(items))
    for unit, at in items:
        try:
            share(volume, root, kind, unit, at, fresh, main_run(kind, unit))
        except Exception as error:  # noqa: BLE001 (a backtest never fails on its cache)
            failed.append(f"{unit}: simulation not shared: {type(error).__name__}: {error}")
        bar.step()
    return failed


def fetch_all(volume: Volume, root: Path, kind: str,
              wants: Sequence[Want]) -> dict[str, datetime]:  # fmt: skip
    """:func:`fetch` for each unit. One that fails counts as not on the Volume.

    Args:
        volume: The Volume.
        root: The local cache's root.
        kind: "strategies" or "portfolios".
        wants: What to fetch.

    Returns:
        The as-of time of each bundle that is now local, by unit.
    """
    out, bar = {}, Progress("simulations looked up", len(wants))
    for want in wants:
        try:
            at = fetch(volume, root, kind, want)
        except Exception as error:  # noqa: BLE001 (the rejudge then refuses the record)
            print(f"{want[0]}: simulation not fetched: {error}", file=sys.stderr)
            at = None
        if at is not None:
            out[want[0]] = at
        bar.step()
    return out


def _from_env(work: Callable[..., Any], args: tuple[Any, ...]) -> Any:
    """Call ``work`` with the credentials' Volume: the child process's task.

    Args:
        work: :func:`share_all` or :func:`fetch_all`.
        args: Its arguments after the Volume.

    Returns:
        Its result.
    """
    return work(volume_seed.from_env(), *args)


def _apart(work: Callable[..., Any], *args: Any) -> Any:
    """Run ``work`` on the Volume in a child process, whose Modal threads end with it (#1771).

    Args:
        work: :func:`share_all` or :func:`fetch_all`.
        *args: Its arguments after the Volume.

    Returns:
        Its result.
    """
    spawn = multiprocessing.get_context("spawn")  # a fork would copy this process's state
    with ProcessPoolExecutor(max_workers=1, mp_context=spawn) as child:
        return child.submit(_from_env, work, args).result()


def share_apart(kind: str, items: Sequence[tuple[str, datetime]], fresh: bool = True,
                root: Path | None = None) -> None:  # fmt: skip
    """Upload the bundles of records just written, when this machine has Modal credentials.

    It prints a line for each one that failed, and never raises for one.

    Args:
        kind: "strategies" or "portfolios".
        items: Each unit, with its bundle's as-of time.
        fresh: True after a simulation, False after a rejudge (:func:`share`).
        root: The local cache's root, or None for ``simulated.default_root``.
    """
    if not items or volume_seed.from_env() is None:
        return
    try:
        failed = _apart(share_all, root or simulated.default_root(), kind, items, fresh)
    except Exception as error:  # noqa: BLE001 (the child died: the record is already written)
        failed = [f"simulations not shared: {type(error).__name__}: {error}"]
    for line in failed:
        print(line, file=sys.stderr)


def fetch_apart(kind: str, wants: Sequence[Want],
                root: Path | None = None) -> dict[str, datetime]:  # fmt: skip
    """Fetch bundles from the Volume, when this machine has Modal credentials.

    Args:
        kind: "strategies" or "portfolios".
        wants: What to fetch (:func:`fetch`).
        root: The local cache's root, or None for ``simulated.default_root``.

    Returns:
        The as-of time of each bundle that is now local, by unit. Empty with no credentials.
    """
    if not wants or volume_seed.from_env() is None:
        return {}
    found: dict[str, datetime] = _apart(
        fetch_all, root or simulated.default_root(), kind, wants)  # fmt: skip
    return found
