"""A stock's daily bars from Alpha Vantage, delisted ones included, in Yahoo's fields (#970).

Yahoo drops a delisted symbol. Alpha Vantage keeps its history, so ``spinco-prices-av`` reads
it for each spun-off company that Yahoo drops (``spincos.DELISTED``).
"""

from __future__ import annotations

import json
import math
import os
import urllib.parse
import urllib.request
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from open_familyoffice import web
from open_familyoffice.store import Bar

NEW_YORK = ZoneInfo("America/New_York")  # Yahoo's daily bars start at its midnight
# Alpha Vantage's daily fields, by Yahoo's name for each (#970)
AV_FIELDS = {"Open": "1. open", "High": "2. high", "Low": "3. low", "Close": "4. close",
             "Adj Close": "5. adjusted close", "Volume": "6. volume"}  # fmt: skip
AV_DIVIDEND, AV_SPLIT = "7. dividend amount", "8. split coefficient"


def alpha_vantage_prices(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a stock's daily bars from Alpha Vantage, delisted ones included (#970).

    Alpha Vantage keeps a delisted symbol's history, which Yahoo drops.

    Args:
        symbol: The ticker, such as "BXLT".
        horizon: Unused: the bars are daily.
        last: Unused: each pull reads the whole history, and the store keeps what is new.

    Returns:
        The bars in Yahoo's fields (:func:`price_bars`).

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or the reply has no series. The message
            gives the reply's note.
    """
    from open_familyoffice.fetchers import ALPHA_VANTAGE_URL, FetchSkipped  # fetchers imports this

    del horizon, last  # one request reads the whole daily history
    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    query = {"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": symbol, "outputsize": "full",
             "apikey": key}  # fmt: skip
    url = f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query)}"
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        reply = json.loads(web.read(response, "alpha-vantage"))
    days = reply.get("Time Series (Daily)")
    if not days:
        raise FetchSkipped(f"no series: {' '.join(str(v) for v in reply.values())[:200]}")
    return price_bars(days)


def price_bars(days: dict[str, dict[str, str]]) -> list[Bar]:
    """Alpha Vantage's daily rows as Yahoo's bars, each at midnight in New York.

    Yahoo adjusts Open, High, Low and Close for every split it knows, and Volume the other
    way. So these are adjusted for each split after the bar. Adj Close is Alpha Vantage's,
    adjusted for dividends too. A dividend or a split is on its ex-date's bar, under
    Yahoo's names (:data:`YAHOO_ACTIONS`).

    Args:
        days: The reply's rows, by date (YYYY-MM-DD).

    Returns:
        The bars, in time order. A row with a value that isn't finite is left out.
    """
    bars, later = [], 1.0  # later: the product of the splits after the bar
    for day in sorted(days, reverse=True):
        row = {k: float(v) for k, v in days[day].items()}
        if not all(math.isfinite(v) for v in row.values()):
            continue
        values = {name: row[field] for name, field in AV_FIELDS.items()}
        for name in ("Open", "High", "Low", "Close"):
            values[name] /= later
        values["Volume"] *= later
        if row[AV_DIVIDEND]:
            values["Dividends"] = row[AV_DIVIDEND] / later
        if row[AV_SPLIT] != 1:
            values["Stock Splits"] = row[AV_SPLIT]
            later *= row[AV_SPLIT]
        midnight = datetime.combine(date.fromisoformat(day), datetime.min.time(), NEW_YORK)
        bars.append(Bar(midnight.astimezone(UTC).isoformat(), values))
    return bars[::-1]
