"""A stock's or a fund's dividends from Alpha Vantage's ``DIVIDENDS`` (#274).

Moved out of :mod:`fetchers` (#3333), which re-exports each name, so the file keeps under its
line limit.
"""

from __future__ import annotations

import json
import math
import os
import urllib.parse
import urllib.request
from datetime import date

from open_familyoffice.data.markets import web
from open_familyoffice.store.store import KNOWN, Bar

DIVIDEND, PAY_LAG = "Dividend", "Pay lag"  # an Alpha Vantage dividend's fields (#274)


def alpha_vantage(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a stock's or a fund's dividends from Alpha Vantage's ``DIVIDENDS`` (#274).

    Args:
        symbol: The ticker, such as "AAPL".
        horizon: Unused: a dividend has no horizon.
        last: The time of the series' last known value, or None.

    Returns:
        The dividends from a week before ``last``, or all of them (:func:`dividend_bars`).

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or the reply has no data, such as
            when the day's limit of requests is used up. The message gives the reply's note.
    """
    from open_familyoffice.data.markets.fetchers import (  # fetchers imports this module
        ALPHA_VANTAGE_URL,
        FetchSkipped,
        _start,
    )

    del horizon  # a dividend has no horizon
    if not (key := os.environ.get("ALPHA_VANTAGE_API_KEY")):
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    query = {"function": "DIVIDENDS", "symbol": symbol, "apikey": key}
    url = f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        reply = json.loads(web.read(response, "alpha-vantage"))
    if "data" not in reply:
        raise FetchSkipped(f"no data: {' '.join(str(v) for v in reply.values())[:200]}")
    return dividend_bars(reply["data"], _start(last))


def dividend_bars(rows: list[dict[str, str]], start: str | None) -> list[Bar]:
    """Alpha Vantage's dividends as bars, each at its ex-date.

    Each bar has :data:`DIVIDEND`, the amount per share. When the reply gives the pay date,
    the bar has :data:`PAY_LAG`, the days from the ex-date to the pay date. When it gives the
    declaration date, the bar has :data:`KNOWN`, the start of the next day. Before about 2020
    the reply gives these dates as "None".

    Args:
        rows: The reply's ``data``.
        start: The first ex-date (YYYY-MM-DD) to keep, or None for all.

    Returns:
        The bars, in time order.
    """
    from open_familyoffice.data.markets.fetchers import fred_known  # fetchers imports this module

    bars = []
    for row in rows:
        ex = row["ex_dividend_date"]
        if start is not None and ex < start:
            continue
        amount = float(row["amount"])
        if not math.isfinite(amount):
            continue
        values = {DIVIDEND: amount}
        if row.get("payment_date", "None") != "None":
            lag = date.fromisoformat(row["payment_date"]) - date.fromisoformat(ex)
            values[PAY_LAG] = float(lag.days)
        if row.get("declaration_date", "None") != "None":
            values[KNOWN] = fred_known(row["declaration_date"])
        bars.append(Bar(f"{ex}T00:00:00+00:00", values))
    return sorted(bars, key=lambda b: b.time)
