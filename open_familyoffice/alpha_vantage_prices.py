"""A stock's daily bars from Alpha Vantage, delisted ones included, in Yahoo's fields (#970).

Yahoo drops a delisted symbol. Alpha Vantage keeps its history, so ``spinco-prices-av`` reads
it for each spun-off company that Yahoo drops (``spincos.DELISTED``). The
``alpha-vantage-prices`` dataset reads it for the S&P 100's departed members (#1352).

A symbol can name a window of dates, as ``SYMBOL@FROM..TO`` (:func:`window`). Alpha Vantage
gives a reused symbol's history for its last company only, and some series have a bad bar.
A window keeps only the bars of one company, or the bars before a bad one.

A company that fails often goes on trading over the counter under a new symbol, such as
BBBYQ for Bed Bath & Beyond. Alpha Vantage then keeps the company's whole history under that
symbol only. :data:`OTC` maps the listed symbol to that symbol, so the failure stays in the
data (#1352).
"""

from __future__ import annotations

import json
import math
import os
import re
import time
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
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# The pause before each request, in seconds. The smallest premium plan allows 75 requests a
# minute, and a burst faster than that is refused even under the limit (#1352).
GAP = 1.0
WINDOW, SPAN = "@", ".."  # SYMBOL@FROM..TO: the bars from FROM to TO, both dates included
# A failed company's listed symbol, to the over-the-counter symbol under which Alpha Vantage
# keeps its whole history (#1352). Each was checked on 2026-12-03: its series starts by 2010,
# or by the company's listing, and goes on to its last trade. SIVB keeps its own symbol, so it
# isn't here. MNK is Mallinckrodt as spun off from Covidien in 2013, not the later company.
OTC = {"BBBY": "BBBYQ", "FRC": "FRCB", "MNK": "MNKKQ", "RAD": "RADCQ", "SHLD": "SHLDQ",
       "WIN": "WINMQ"}  # fmt: skip


def alpha_vantage_prices(symbol: str, horizon: str, last: str | None) -> list[Bar]:
    """Pull a stock's daily bars from Alpha Vantage, delisted ones included (#970).

    Alpha Vantage keeps a delisted symbol's history, which Yahoo drops. A failed company's
    symbol reads its over-the-counter symbol's series (:data:`OTC`).

    Args:
        symbol: The ticker, such as "BXLT", or a ticker with a window, such as
            "DD@..2017-08-31" (:func:`window`).
        horizon: Unused: the bars are daily.
        last: Unused: each pull reads the whole history, and the store keeps what is new.

    Returns:
        The bars in Yahoo's fields (:func:`price_bars`).

    Raises:
        FetchSkipped: ALPHA_VANTAGE_API_KEY isn't set, or the reply has no series. The message
            gives the reply's note. A window that isn't two dates gets :func:`window`'s
            ValueError.
    """
    from open_familyoffice.fetchers import ALPHA_VANTAGE_URL, FetchSkipped  # fetchers imports this

    del horizon, last  # one request reads the whole daily history
    symbol, start, end = window(symbol)
    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    query = {"function": "TIME_SERIES_DAILY_ADJUSTED", "symbol": OTC.get(symbol, symbol),
             "outputsize": "full", "apikey": key}  # fmt: skip
    url = f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query)}"
    time.sleep(GAP)
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        reply = json.loads(web.read(response, "alpha-vantage"))
    days = reply.get("Time Series (Daily)")
    if not days:
        raise FetchSkipped(f"no series: {' '.join(str(v) for v in reply.values())[:200]}")
    return price_bars({d: row for d, row in days.items() if start <= d <= end})


def window(symbol: str) -> tuple[str, str, str]:
    """A symbol, and the first and last dates of its window.

    Args:
        symbol: ``SYMBOL``, or ``SYMBOL@FROM..TO``. FROM and TO are dates, YYYY-MM-DD, and
            either can be empty for no limit on that side.

    Returns:
        The symbol, the first date and the last date. With no limit, the first date is ""
        and the last is "9999-12-31", so that every YYYY-MM-DD date is in between.

    Raises:
        ValueError: The window isn't FROM..TO, or a side isn't a date.

    Examples:
        >>> window("CELG")
        ('CELG', '', '9999-12-31')
        >>> window("DD@2019-06-03..")
        ('DD', '2019-06-03', '9999-12-31')
        >>> window("HSH@..2012-06-27")
        ('HSH', '', '2012-06-27')
    """
    name, at, span = symbol.partition(WINDOW)
    if not at:
        return name, "", "9999-12-31"
    first, dots, last = span.partition(SPAN)
    if not dots:
        raise ValueError(f"{symbol!r}: the window is not FROM..TO")
    for side in (first, last):
        if side and not _is_date(side):
            raise ValueError(f"{symbol!r}: {side!r} is not a date, YYYY-MM-DD")
    return name, first, last or "9999-12-31"


def _is_date(text: str) -> bool:
    """Whether a text is a day that exists, written YYYY-MM-DD.

    Args:
        text: The text.

    Returns:
        True for a date such as "2019-06-03". False for "2019-6-3", "20190603" or "2019-02-30".
    """
    if not DATE.fullmatch(text):
        return False
    try:
        date.fromisoformat(text)
    except ValueError:
        return False
    return True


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
