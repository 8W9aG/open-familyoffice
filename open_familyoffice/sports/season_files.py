"""The current season of every registered football division, pulled once a day (#2612).

football-data.co.uk has one file for each division and season, and adds a match some days after it
is played. The tick keeps the history of a division that a live strategy holds
(:mod:`paper_trading.history`). No live strategy held Portugal's P1, so by December 2026 the store
had none of its 2026/27 matches. :func:`pull` closes that gap: it reads the current season of each
registered division that has no pull yet on that day.

Each new or changed row keeps the time of its pull, so a backtest at an earlier time doesn't see it.
"""

from __future__ import annotations

import urllib.error
from collections.abc import Mapping
from datetime import datetime
from functools import partial

from open_familyoffice.betting.betting import DATASET
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import history
from open_familyoffice.paper_trading.at_start import logged
from open_familyoffice.schedule import DAILY, due
from open_familyoffice.sports.matches import season
from open_familyoffice.store.store import Store
from open_familyoffice.units import Registry

NOT_OPEN = (7, 8)  # the months in which a new season can have no file yet


def divisions(registry: Registry) -> list[str]:
    """The code of each registered division of football-data.

    Args:
        registry: The registry.

    Returns:
        The codes, sorted, such as "D1" and "P1".
    """
    return sorted({x.symbol for t in registry.tickers.values() for x in t.sources
                   if x.dataset == DATASET})  # fmt: skip


def _save(store: Store, division: str, now: datetime, files: history.Files) -> None:
    """Pull a division's current season and keep its rows.

    Args:
        store: The store.
        division: The division's code.
        now: The tick's time.
        files: Reads one division's season file (:func:`football.fetch`).

    Raises:
        urllib.error.HTTPError: The site refused the file, or has none outside :data:`NOT_OPEN`.
    """
    # The division matters only for the AFL and the ATP, so its mutant is equivalent.
    current = season(now, division)  # pragma: no mutate
    try:
        text = files(division, current)
    except urllib.error.HTTPError as error:
        if error.code == history.NO_FILE and now.month in NOT_OPEN:
            return
        raise
    football.save(store.root, division, football.rows(text, division, current), now)


def pull(registry: Registry, store: Store, now: datetime, files: history.Files,
         before: Mapping[str, str]) -> dict[str, str]:  # fmt: skip
    """Pull the current season of each registered division with no pull on this day, and log it.

    Args:
        registry: The registry.
        store: The store.
        now: The tick's time.
        files: Reads one division's season file (:func:`football.fetch`).
        before: The statuses of this tick's earlier pulls. A live strategy's division has one.

    Returns:
        Each division's status by :func:`history.key`: "ok", or why the pull failed. A division
        that isn't due keeps its status in ``before``, or has "not due". A failed pull waits for
        the next day.
    """
    statuses = {}
    for division in divisions(registry):
        series, key = history.source(division), history.key(division)
        if due(store.last_pull(series), DAILY, now):
            work = partial(_save, store, division, now, files)
            statuses[key] = logged(store, series, now, work)
        else:
            statuses[key] = before.get(key, "not due")
    return statuses
