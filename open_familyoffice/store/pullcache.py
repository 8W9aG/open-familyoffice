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
its horizon. The copy is the shared series' file, line for line (:meth:`Store.mirror`, #3429).
So each copied line keeps its ``seen_at``: the time at which this machine or the Volume's tick
fetched it, never earlier than its release. Each strategy's store then has the same revision
history as the shared cache, which has the Volume's. Before, a copied line got the time of the
copy. So the bars known at a time, and the count of revisions, differed by store.

Several processes can pull through one shared store at once, such as the workers of
``scripts/backtest.py --jobs`` (#3198). :func:`shared_store` opens it with a lock on its state,
and :func:`pull_through` holds a lock on each series that it seeds, pulls and copies. So a
second process waits, then finds the series not due, and copies the first one's bars. The
pull's time is read after that wait, so the first one's pull is never later than it (#4390).

The cache stays outside the repo, and is never committed. :func:`clear` empties it, for a run
that must see the provider's current revisions from scratch.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path

from open_familyoffice.data.markets.fetchers import Fetcher
from open_familyoffice.storage.files import hold_locks
from open_familyoffice.store.store import Store, series_key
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


def shared_store(root: Path) -> Store:
    """The shared cache under ``root``, which several processes can write at once (#3198).

    Args:
        root: The root of the local stores, such as :data:`CACHE`.

    Returns:
        The store at ``<root>/shared``, which writes its state under a lock.
    """
    return Store(root / SHARED, locked=True)


def pull_through(store: Store, shared: Store, fetchers: Mapping[str, Fetcher],
                 needed: dict[Series, str], now: datetime | None = None,
                 seed: Callable[[Store, dict[Series, str]], object] | None = None,
                 ) -> dict[str, str]:  # fmt: skip
    """Pull each series into the shared cache, then copy it into a run's own store.

    It holds the lock of each series (:func:`storage.files.hold_locks`) from the seed to the
    copy. So another process that pulls a series of ``needed`` at the same time waits for it.

    Args:
        store: The run's own store, such as one strategy's.
        shared: The shared cache (:data:`SHARED`).
        fetchers: The fetcher of each dataset.
        needed: Each series' horizon, with its bars', as ``tick.pull`` takes them.
        now: The time at which the pull runs, not a pinned evaluation time. Each pulled bar is
            recorded as seen then. A copied line keeps the shared line's ``seen_at``. With
            None, it is the current time, read after the locks are held and the seed is done.
            So a pull that another process, or the Volume's tick, made during the wait is
            earlier (#4390). A real pull passes None, and a test passes a time.
        seed: A function that fills the shared cache first, under the same locks, such as the
            seed from the Modal Volume (``scripts/backtest.py``'s ``seed_cache``), or None.

    Returns:
        Each series' status from the shared pull: "ok", "not due", or why it failed.

    Raises:
        ValueError: ``now`` is before a series' last pull in the shared cache. A rerun pinned to
            an earlier time once pulled at that time. Then the bars that it fetched were
            recorded as seen before they came out, and the rerun read them (#2834).
    """
    with hold_locks(shared.root, [series_key(s, b) for s, b in needed]):
        if seed is not None:
            seed(shared, needed)
        now = datetime.now(UTC) if now is None else now
        for source, bars in needed:
            last = shared.last_pull(source, bars)
            if last is not None and now < last:
                key = f"{source.dataset}/{source.symbol}"
                raise ValueError(f"{key}: a pull at {now.isoformat()} is before its last pull "
                                 f"at {last.isoformat()}; pull at the real time")  # fmt: skip
        statuses = pull(shared, fetchers, needed, now)
        for source, bars in needed:
            lines = shared.raw_records(source, bars)
            if lines:  # an empty shared series leaves the run's store as it is
                store.mirror(source, lines, bars)
    return statuses


def clear(root: Path) -> None:
    """Empty the shared cache under ``root``, so the next run fetches each series from scratch.

    Args:
        root: The root of the local stores, such as :data:`CACHE`.
    """
    shutil.rmtree(root / SHARED, ignore_errors=True)
