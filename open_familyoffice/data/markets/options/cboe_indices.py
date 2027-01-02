"""Cboe's options strategy benchmark indices and its VVIX, from its daily price files (#3925).

Each index is the value of a fixed rule that trades listed options. BXM, for example, holds the
S&P 500 and sells a one-month call on it each month. Cboe publishes one CSV for each index, with a
``DATE`` column and the index's close. It posts a day's row at about 22:30 UTC on that day.

VVIX is no strategy. It is the volatility of the VIX that the prices of VIX options imply, in
percent a year. Strategies read it as a signal, so its ticker is untradable.

Cboe's terms allow a copy for personal use only, and forbid publishing the values. So the
dataset is ``publish: derived``: the values stay private on the Modal Volume. The maintainer
chose this in #3925.

Some early rows can't be traded, and a pull leaves them out (:data:`FIRST`, :data:`FALSE`).
"""

from __future__ import annotations

import csv
import io
import math
import urllib.request
from collections.abc import Callable
from datetime import UTC, date, datetime

from open_familyoffice.data.markets import web
from open_familyoffice.store.store import Bar

DATASET = "cboe-indices"  # the dataset's id in the registry
# cdn.cboe.com redirects here, and a pull refuses a redirect to another host (web.py).
URL = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{symbol}_History.csv"
MAX = 5 * 1024 * 1024  # the most bytes that a file may have: the longest has 230 KB in 2026
# The first true daily row of a series with bad rows before it. PUT has 7 rows from 1991 to 2004,
# then one each day. CLL falls 19.8% on its day here and stays there, while BXM moves 0.2%. Its
# put bounds its loss. So the rows before are on another basis. VVIX has 150 rows in 2006, with
# gaps of weeks and values that can't be true, such as 15.71 on 2006-03-15. Then it has one each day.
FIRST = {"PUT": date(2007, 1, 3), "CLL": date(2009, 10, 16), "VVIX": date(2007, 1, 3)}
# Rows that are false. CLL falls 5.4% on this day, where the S&P 500 falls 0.8%. It gains 12.4%
# on the next, where the S&P 500 gains 4.6%. A collar moves less than the stocks that it holds.
FALSE = {"CLL": frozenset({date(2020, 2, 28)})}


def bars(text: str, symbol: str) -> list[Bar]:
    """One index's file, as daily bars.

    Args:
        text: The CSV: a header of ``DATE`` and the symbol, then a row for each day, dated
            "MM/DD/YYYY".
        symbol: The index, such as "BXM".

    Returns:
        The bars, one for each day from the series' first true one (:data:`FIRST`), at 00:00 UTC
        of its date, each with the field "Close". A row in :data:`FALSE` is left out.

    Raises:
        ValueError: The header isn't the symbol's, or a value isn't a finite number above 0.
    """
    rows = csv.reader(io.StringIO(text))
    header = next(rows, [])
    if header != ["DATE", symbol]:
        raise ValueError(f"{symbol}: the header is {header}, not DATE and {symbol}")
    first, false = FIRST.get(symbol, date.min), FALSE.get(symbol, frozenset())
    out = []
    for stamp, value in rows:
        day = datetime.strptime(stamp, "%m/%d/%Y").replace(tzinfo=UTC)
        close = float(value)
        if not math.isfinite(close) or close <= 0:
            raise ValueError(f"{symbol}: the close of {stamp} is {value}")
        if day.date() >= first and day.date() not in false:
            out.append(Bar(day.isoformat(), {"Close": close}))
    return out


def read(url: str) -> bytes:
    """A file of Cboe's, asked for with the project's generic User-Agent.

    Args:
        url: The file's URL.

    Returns:
        Its bytes, at most :data:`MAX`.
    """
    headers = {"User-Agent": web.AGENT}  # pragma: no mutate, equivalent: urllib normalises case
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (a fixed https URL)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, url, MAX)


def fetch(symbol: str, horizon: str, last: str | None,
          get: Callable[[str], bytes] = read) -> list[Bar]:  # fmt: skip
    """Pull one index's daily closes.

    Args:
        symbol: The index, such as "BXM".
        horizon: Unused: the files are daily.
        last: Unused: every pull reads the whole file, and the store keeps what is new.
        get: Reads a URL, for the tests.

    Returns:
        The bars (:func:`bars`).
    """
    del horizon, last  # the files are daily, and every pull reads the whole history
    data = get(URL.format(symbol=symbol))
    text = data.decode("utf-8-sig")  # pragma: no mutate, equivalent: a codec's case is ignored
    return bars(text, symbol)
