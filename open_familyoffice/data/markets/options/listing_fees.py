"""The fee to borrow a newly listed share, from the prices of its options (#4865).

A trader who sells a share short pays a fee to borrow it. When a share is dear to borrow, its puts
are dear against its calls. The reason is that a buyer of puts earns from a fall and pays no fee.
So put-call parity gives the fee. The options imply a forward price that grows more slowly than
the riskless rate. The difference is the fee and the dividends. A new stock pays a dividend
rarely, so the whole difference counts as the fee.

Each stock has one bar, on its last session before day :data:`DAY` from its listing. The listing
is the first day of its daily prices. The bar holds the fee, and that day.
"""

from __future__ import annotations

import json
import math
import os
import time
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from functools import partial
from statistics import median
from typing import Any
from zoneinfo import ZoneInfo

from open_familyoffice.data.markets import web
from open_familyoffice.data.markets.options import underlying
from open_familyoffice.store.store import Bar

DATASET = "alpha-vantage-listing-fees"
DELAY = timedelta(days=1)  # a chain is public a day after its session
FEE, LISTED = "fee", "listed"  # the fields: the yearly fee, and the listing day in seconds
DAY = 100  # the bar is the last session before this day from the listing
TERM = 100  # the expiry nearest to this many days is read
TERMS = (30, 200)  # the days to an expiry, the fewest and the most
STRIKES, FEWEST = 4, 2  # how many strikes are read, the nearest to the close, and the fewest
GAP = 0.85  # seconds between requests, for the plan of 75 a minute
NEW_YORK = ZoneInfo("America/New_York")  # a bar starts at its midnight, as a price bar does

Get = Callable[[str], bytes]


def parity(chain: Sequence[Mapping[str, Any]], day: date) -> tuple[int, dict[float, float]]:
    """The call's price less the put's at each strike of one expiry.

    Args:
        chain: The contracts of one session, as Alpha Vantage gives them.
        day: The session.

    Returns:
        The days to the expiry nearest to :data:`TERM`, and the difference at each strike where
        both sides have a bid. The prices are the middles of the quotes. With no expiry within
        :data:`TERMS`, the days are 0 and there are no strikes.
    """
    left = {row["expiration"]: (date.fromisoformat(row["expiration"]) - day).days for row in chain}
    terms = [days for days in left.values() if TERMS[0] <= days <= TERMS[1]]
    if not terms:
        return 0, {}
    term = min(terms, key=lambda days: (abs(days - TERM), days))
    sides: dict[str, dict[float, float]] = {"call": {}, "put": {}}
    for row in chain:
        bid, ask = float(row["bid"]), float(row["ask"])
        if left[row["expiration"]] == term and 0 < bid < ask:
            sides[row["type"]][float(row["strike"])] = (bid + ask) / 2
    calls, puts = sides["call"], sides["put"]
    return term, {strike: calls[strike] - puts[strike] for strike in calls.keys() & puts.keys()}


def implied(
    chain: Sequence[Mapping[str, Any]], day: date, close: float, rate: float
) -> float | None:
    """The yearly fee to borrow that a chain shows.

    Args:
        chain: The contracts of one session (:func:`parity`).
        day: The session.
        close: The stock's close that day, as it traded.
        rate: The riskless rate, compounded continuously.

    Returns:
        The median over the strikes nearest to the close. None with fewer than :data:`FEWEST`.
        It is a little below 0 when the quotes are wide.
    """
    term, gaps = parity(chain, day)
    near = sorted(gaps, key=lambda strike: (abs(strike - close), strike))[:STRIKES]
    if len(near) < FEWEST:
        return None
    years = term / 365
    forwards = [strike + gaps[strike] * math.exp(rate * years) for strike in near]
    return median(rate - math.log(max(f, 0.01) / close) / years for f in forwards)


def session(days: Sequence[date]) -> date | None:
    """The session whose chain gives the fee.

    Args:
        days: The stock's sessions, oldest first.

    Returns:
        The last session before day :data:`DAY` from the first. None while that day is ahead.

    Examples:
        >>> session([date(2024, 1, 1), date(2024, 4, 9), date(2024, 4, 10)])
        datetime.date(2024, 4, 9)
        >>> session([date(2024, 1, 1), date(2024, 4, 9)]) is None
        True
    """
    due = days[0] + timedelta(days=DAY)
    return max(day for day in days if day < due) if days[-1] >= due else None


def _read(url: str) -> bytes:  # pragma: no cover (network)
    """Read one page after a pause.

    Args:
        url: The page's address.

    Returns:
        Its bytes.
    """
    time.sleep(GAP)
    with urllib.request.urlopen(url, timeout=60) as response:  # noqa: S310 (a fixed https URL)
        return web.read(response, DATASET)


def _rows(get: Get, key: str, name: str, query: dict[str, str]) -> Any:
    """The rows of one reply.

    Args:
        get: Reads one address.
        key: The key at Alpha Vantage.
        name: The reply's field that holds the rows.
        query: The query, without the key.

    Returns:
        The rows.

    Raises:
        FetchSkipped: The reply has no rows. The message gives the reply's note.
    """
    from open_familyoffice.data.markets.fetchers import ALPHA_VANTAGE_URL, FetchSkipped

    reply = json.loads(
        get(f"{ALPHA_VANTAGE_URL}?{urllib.parse.urlencode(query | {'apikey': key})}")
    )
    if not reply.get(name):
        raise FetchSkipped(f"no {query['function']}: {web.note(reply)}")
    return reply[name]


def fetch(symbol: str, horizon: str, last: str | None, *, get: Get = _read) -> list[Bar]:
    """Pull the fee that a new stock's options show.

    Args:
        symbol: The stock's symbol at Alpha Vantage.
        horizon: Unused: a stock has one bar.
        last: The time of its bar, when the store has it. Then there is nothing to pull.
        get: Reads one address.

    Returns:
        The one bar. It is empty before day :data:`DAY`, and for a stock whose chain has too few
        quotes.

    Raises:
        FetchSkipped: ``ALPHA_VANTAGE_API_KEY`` isn't set, or a reply has no rows. The message
            gives the reply's note.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped

    del horizon
    if last is not None:
        return []
    key = os.environ.get("ALPHA_VANTAGE_API_KEY")
    if not key:
        raise FetchSkipped("no key: set ALPHA_VANTAGE_API_KEY")
    rows = partial(_rows, get, key)

    prices = rows("Time Series (Daily)", {"function": "TIME_SERIES_DAILY_ADJUSTED",
                                          "symbol": symbol, "outputsize": "full"})  # fmt: skip
    listed = date.fromisoformat(min(prices))
    day = session([date.fromisoformat(d) for d in sorted(prices)])
    if day is None:
        return []
    yields = rows("data", {"function": "TREASURY_YIELD", "interval": "daily",
                           "maturity": "3month"})  # fmt: skip
    stock = underlying.parse(prices, yields)
    chain = rows("data", {"function": "HISTORICAL_OPTIONS", "symbol": symbol,
                          "date": day.isoformat()})  # fmt: skip
    fee = implied(chain, day, stock.closes[day], stock.rate(day) or 0.0)
    if fee is None:
        return []
    start = datetime.combine(listed, datetime.min.time(), UTC).timestamp()
    at = datetime.combine(day, datetime.min.time(), NEW_YORK).astimezone(UTC)
    return [Bar(at.isoformat(), {FEE: round(fee, 6), LISTED: start})]
