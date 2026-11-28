"""How the hourly tick pulls each dataset's series.

A fetcher takes a symbol, the horizon to pull it at, and the time of the series' last
known value. That time is None for a first pull. It returns the series' bars from a little before
that time, so that a value the source revised since is seen again. :data:`FETCHERS` maps
each dataset's id to its fetcher. A dataset with no fetcher isn't pulled, and the tick logs
that.
"""

from __future__ import annotations

import json
import math
import os
import urllib.parse
import urllib.request
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING

from open_familyoffice.store import Bar

if TYPE_CHECKING:
    import pandas as pd

OVERLAP = timedelta(days=7)  # how far back a later pull starts, to see revisions
YAHOO_INTERVALS = {"hourly": "1h", "daily": "1d", "weekly": "1wk", "monthly": "1mo",
                   "quarterly": "3mo"}  # fmt: skip
YAHOO_HOURLY_HISTORY = "730d"  # the most hourly history that Yahoo gives
FRED_URL = "https://api.stlouisfed.org/fred/series/observations"
# Yahoo's event fields. A bar keeps one only when it is not 0, that is, on an ex-date (#272).
YAHOO_ACTIONS = ("Dividends", "Stock Splits")


class FetchSkipped(Exception):
    """A pull that can't run yet, such as one whose key isn't set. Its message says why."""


def _start(last: str | None) -> str | None:
    """The date to pull from: the overlap before the last known value, or None for all.

    Args:
        last: The time of the series' last known value, or None.

    Returns:
        The date, as YYYY-MM-DD, or None.
    """
    if last is None:
        return None
    return (datetime.fromisoformat(last) - OVERLAP).date().isoformat()


def _utc(stamp: pd.Timestamp) -> str:
    """A pandas timestamp as an ISO 8601 time in UTC. A time with no zone is taken as UTC.

    Args:
        stamp: The timestamp.

    Returns:
        The time.
    """
    utc = stamp.tz_localize(UTC) if stamp.tzinfo is None else stamp.tz_convert(UTC)
    return str(utc.isoformat())


def yahoo(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a Yahoo Finance series through yfinance, with its splits and dividends.

    The fields are Yahoo's own: Open, High, Low, Close, Adj Close and Volume. Yahoo adjusts
    Close for the splits it knows when it is pulled, and Adj Close for dividends too. An
    ex-date's bar also has ``Dividends`` or ``Stock Splits`` (:data:`YAHOO_ACTIONS`), which
    :mod:`open_familyoffice.actions` reads. A field with no value, or an event field of 0, is
    left out of its bar.

    Args:
        symbol: Yahoo's symbol, such as "SPY".
        horizon: The bars' horizon: one of YAHOO_INTERVALS.
        last: The time of the series' last known value, or None.

    Returns:
        The bars.
    """
    import yfinance  # here, so that only the tick needs it loaded

    start = _start(last)
    history = {"start": start} if start else {
        "period": YAHOO_HOURLY_HISTORY if horizon == "hourly" else "max"}  # fmt: skip
    frame = yfinance.Ticker(symbol).history(
        interval=YAHOO_INTERVALS[horizon], auto_adjust=False, actions=True, **history
    )
    return [Bar(_utc(stamp), {str(k): float(v) for k, v in row.items() if _kept(str(k), v)})
            for stamp, row in frame.iterrows()]  # fmt: skip


def _kept(name: str, value: float) -> bool:
    """Whether a Yahoo field goes into its bar: not NaN, and not an event field of 0.

    Args:
        name: The field's name.
        value: Its value.

    Returns:
        True to keep it.
    """
    return not math.isnan(value) and not (name in YAHOO_ACTIONS and value == 0)


def fred(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a FRED series through its API. FRED gives each series at its own frequency.

    Args:
        symbol: FRED's series id, such as "DGS10".
        horizon: Unused: FRED sets the frequency.
        last: The time of the series' last known value, or None.

    Returns:
        The bars, each with one field, "value". FRED marks a missing value ".", which is
        left out.

    Raises:
        FetchSkipped: FRED_API_KEY isn't set.
    """
    del horizon  # FRED gives each series at its own frequency
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise FetchSkipped("no key: set FRED_API_KEY")
    query = {"series_id": symbol, "api_key": key, "file_type": "json"}
    if start := _start(last):
        query["observation_start"] = start
    url = f"{FRED_URL}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        observations = json.load(response)["observations"]
    return [Bar(f"{o['date']}T00:00:00+00:00", {"value": float(o["value"])})
            for o in observations if o["value"] != "."]  # fmt: skip


Fetcher = Callable[[str, str, str | None], list[Bar]]
"""A fetcher: ``(symbol, horizon, last pull or None)`` to the series' bars (:data:`FETCHERS`)."""

FETCHERS: dict[str, Fetcher] = {
    "yahoo-finance": yahoo,
    "fred": fred,
}
