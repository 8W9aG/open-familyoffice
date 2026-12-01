"""A cache of local backtests' pulls, so a rerun fetches only what is new (#1093).

``scripts/backtest.py`` once pulled each series into a new scratch folder on each run. So a
rerun fetched decades of bars again. And each strategy's store fetched the same series as the
others, such as SPY's daily bars. Now each local run pulls through one shared store,
:data:`SHARED` under :data:`CACHE`. It copies each series from there into the strategy's own
store. Each strategy keeps its own store, so daily and hourly bars stay apart (#840).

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
from open_familyoffice.store import Store
from open_familyoffice.tick import Series, pull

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


def pull_through(store: Store, shared: Store, fetchers: Mapping[str, Fetcher],
                 needed: dict[Series, str], now: datetime) -> dict[str, str]:  # fmt: skip
    """Pull each series into the shared cache, then copy it into a run's own store.

    Args:
        store: The run's own store, such as one strategy's.
        shared: The shared cache (:data:`SHARED`).
        fetchers: The fetcher of each dataset.
        needed: Each series' horizon, with its bars', as ``tick.pull`` takes them.
        now: The time of the run. Each copied bar is recorded as seen then.

    Returns:
        Each series' status from the shared pull: "ok", "not due", or why it failed.
    """
    statuses = pull(shared, fetchers, needed, now)
    for source, bars in needed:
        cached = shared.bars(source, bars)
        if cached:  # only new or revised bars are recorded
            store.record(source, cached, now, bars)
    return statuses


def clear(root: Path) -> None:
    """Empty the shared cache under ``root``, so the next run fetches each series from scratch.

    Args:
        root: The root of the local stores, such as :data:`CACHE`.
    """
    shutil.rmtree(root / SHARED, ignore_errors=True)
