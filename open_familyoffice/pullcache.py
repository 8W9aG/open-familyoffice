"""A cache of local backtests' pulls, so a rerun fetches only what is new (#1093).

``scripts/backtest.py`` once pulled each series into a new scratch folder on each run. So a
rerun fetched decades of bars again. And each strategy's store fetched the same series as the
others, such as SPY's daily bars. Now each local run pulls through one shared store,
:data:`SHARED` under :data:`CACHE`. It copies each series from there into the strategy's own
store. Each strategy keeps its own store, so daily and hourly bars stay apart (#840).
The copy follows the shared store. A bar or a value that the shared store no longer holds is
dropped from the strategy's store too. So a repair of the shared store reaches every run (#1608).

The shared store is an ordinary store. So ``tick.pull`` already fetches only what is newer
than a series' last bar, with an overlap for revisions. It also skips a series pulled within
its horizon. A copied bar is recorded as seen at the copy's time. That is never earlier than its
first fetch, so no bar looks known earlier than it was.

The cache stays outside the repo, and is never committed. :func:`clear` empties it, for a run
that must see the provider's current revisions from scratch.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path

from open_familyoffice.fetchers import Fetcher
from open_familyoffice.store import KNOWN, Bar, Store
from open_familyoffice.tick import Series, pull
from open_familyoffice.units import Source

SHARED = "shared"  # the cache's folder of one copy of each series


def cache_root(env: Mapping[str, str] | None = None) -> Path:
    """The folder of local backtests' stores, outside the repo.

    Args:
        env: The environment, or None for this process's.

    Returns:
        ``$XDG_CACHE_HOME/open-familyoffice/backtests``, or under ``~/.cache`` without it.
    """
    found = os.environ if env is None else env
    base = Path(found["XDG_CACHE_HOME"]) if found.get("XDG_CACHE_HOME") else Path.home() / ".cache"
    return base / "open-familyoffice" / "backtests"


CACHE = cache_root()  # the default root of every local backtest's store


def _cached(shared: Store, source: Source, horizon: str) -> list[Bar]:
    """Bars to copy from ``shared``: every vintage when any line carries :data:`KNOWN` (#1128).

    Args:
        shared: The shared cache (:data:`SHARED`).
        source: The series to read.
        horizon: Its bars' horizon.

    Returns:
        Every stored line as a :class:`Bar` when any line has :data:`KNOWN`, else each
        time's latest bar.
    """
    lines = shared.raw_records(source, horizon)  # the run's own store corrects them, once
    if any(KNOWN in line["values"] for line in lines):
        return [Bar(line["time"], line["values"]) for line in lines]
    latest = {line["time"]: line["values"] for line in lines}
    return [Bar(t, v) for t, v in latest.items()]


def pull_through(store: Store, shared: Store, fetchers: Mapping[str, Fetcher],
                 needed: dict[Series, str], now: datetime) -> dict[str, str]:  # fmt: skip
    """Pull each series into the shared cache, then copy it into a run's own store.

    Args:
        store: The run's own store, such as one strategy's.
        shared: The shared cache (:data:`SHARED`).
        fetchers: The fetcher of each dataset.
        needed: Each series' horizon, with its bars', as ``tick.pull`` takes them.
        now: The time at which the pull runs, not a pinned evaluation time. Each pulled or
            copied bar is recorded as seen then.

    Returns:
        Each series' status from the shared pull: "ok", "not due", or why it failed.

    Raises:
        ValueError: ``now`` is before a series' last pull in the shared cache. A rerun pinned to
            an earlier time once pulled at that time. Then the bars that it fetched were
            recorded as seen before they came out, and the rerun read them (#2834).
    """
    for source, bars in needed:
        last = shared.last_pull(source, bars)
        if last is not None and now < last:
            key = f"{source.dataset}/{source.symbol}"
            raise ValueError(f"{key}: a pull at {now.isoformat()} is before its last pull at "
                             f"{last.isoformat()}; pull at the real time")  # fmt: skip
    statuses = pull(shared, fetchers, needed, now)
    for source, bars in needed:
        cached = _cached(shared, source, bars)
        if cached:  # only new or revised bars are recorded
            _follow(store, shared, source, bars)
            store.record(source, cached, now, bars)
    return statuses


def _follow(store: Store, shared: Store, source: Source, horizon: str) -> None:
    """Drop each line of a run's series whose value the shared cache no longer holds (#1608).

    A repair of the shared cache, such as #1548's of the S&P 100's daily bars, can remove
    bars or values. ``Store.record`` only adds, so without this the run's store keeps the
    removed ones, and a rerun reads them again. A line is kept when some line of the shared
    series has its time and its values. A kept line keeps its ``seen_at``.

    Args:
        store: The run's own store.
        shared: The shared cache (:data:`SHARED`).
        source: The series.
        horizon: Its bars' horizon.
    """
    held = {(line["time"], _key(line["values"])) for line in shared.raw_records(source, horizon)}
    store.retain(source, lambda line: (line["time"], _key(line["values"])) in held, horizon)


def _key(values: Mapping[str, float]) -> tuple[tuple[str, float], ...]:
    """A bar's values as a hashable key, the same for the same values in any order.

    Args:
        values: The values, such as ``{"Close": 100.0}``.

    Returns:
        The sorted pairs of name and value.
    """
    return tuple(sorted(values.items()))


def clear(root: Path) -> None:
    """Empty the shared cache under ``root``, so the next run fetches each series from scratch.

    Args:
        root: The root of the local stores, such as :data:`CACHE`.
    """
    shutil.rmtree(root / SHARED, ignore_errors=True)
