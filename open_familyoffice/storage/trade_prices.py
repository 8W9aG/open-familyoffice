"""A Form 4 trade's price, corrected when the filing states it in the wrong unit (#4145).

Some filers lose the decimal point. A sale at $554.101 is then filed at $554,101, and its value
is 1,000 times too large. Others give the trade's total as its price. :func:`corrected` compares
a price with the stock's close on the trade date, which was public before the filing:

- A price that is near the close times a power of ten (:data:`SLIPS`) is divided by it.
- A price that is near the close times the trade's shares is divided by the shares.
- Any other price stays as filed, because it can be right. Berkshire's class A trades at 1,500
  times its class B. A trade in preferred stock always stays (:data:`PREFERRED`).

The shares never change. A price that is too low stays too: it can't inflate a sum, and most
are of another security.

:func:`closes` reads the closes from the store, which has the price series of each ticker that a
strategy reads. Stored closes are divided by each split up to their pull, so it undoes the splits
after the trade date (:mod:`open_familyoffice.data.markets.actions`).
"""

from __future__ import annotations

import bisect
import functools
import math
import re
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from pathlib import Path

from open_familyoffice.storage.insider_trades import Filing, Trade

SLIPS = (10.0, 100.0, 1_000.0, 10_000.0)  # how many times too large a lost decimal point makes it
NEAR = 1.2  # a price this many times the close, or less, either way, is near it
BLOCK = 100.0  # the fewest shares of a trade whose price can be its total
PREFERRED = re.compile(r"prefer|cumul", re.IGNORECASE)  # titles of stock with its own price
PRICES = ("yahoo-finance", "alpha-vantage-prices", "spinco-prices", "spinco-prices-av")
INSIDERS = "sec-insiders"  # the source that gives a ticker's CIK
STALE = timedelta(days=7)  # how old the last close before a trade can be
CLOSE, SPLIT = "Close", "Stock Splits"

Closes = Callable[[str], Sequence[float]]  # a day -> the close of each of the issuer's stocks


def unknown(day: str) -> Sequence[float]:
    """No close on any day, for a caller with no store: every price then stays as filed.

    Args:
        day: The day.

    Returns:
        Nothing.
    """
    del day
    return ()


def _near(price: float, close: float) -> bool:
    """Whether a price is within :data:`NEAR` times a close.

    Args:
        price: The price, above 0.
        close: The close, above 0.

    Returns:
        True when it is.
    """
    return close / NEAR <= price <= close * NEAR


def corrected(trade: Trade, closes: Closes) -> Trade:
    """A trade with its price in dollars a share.

    Args:
        trade: The trade as filed.
        closes: The issuer's closes.

    Returns:
        The trade itself, or a copy with its price corrected.

    Examples:
        >>> sale = Trade("S", "2023-08-28", 37160.0, 554101.0, None, True, "Common Stock")
        >>> corrected(sale, lambda day: [554.32]).price
        554.101
    """
    if PREFERRED.search(trade.title):
        return trade
    found = closes(trade.day)
    units = (1.0, *SLIPS, *([trade.shares] if trade.shares >= BLOCK else []))
    for unit in units:
        if any(_near(trade.price / unit, close) for close in found):
            return trade._replace(price=trade.price / unit)
    return trade


def in_dollars(filings: Sequence[Filing], closes: Closes) -> list[Filing]:
    """Filings with the price of each trade corrected.

    Args:
        filings: The issuer's filings.
        closes: The issuer's closes.

    Returns:
        The filings, in their order.
    """
    return [f._replace(trades=tuple(corrected(t, closes) for t in f.trades)) for f in filings]


@functools.cache
def _sources() -> dict[str, list[tuple[str, str]]]:
    """The price series of each issuer in the registry, read once in each process.

    Returns:
        Each CIK's series, as (dataset, symbol). A CIK of two share classes has both.
    """
    from open_familyoffice import units
    from open_familyoffice.storage.symbol_windows import split

    out: dict[str, list[tuple[str, str]]] = {}
    for ticker in units.load().tickers.values():
        prices = [(s.dataset, s.symbol) for s in ticker.sources if s.dataset in PRICES]
        for source in ticker.sources:
            if source.dataset == INSIDERS:
                out.setdefault(split(source.symbol)[0], []).extend(prices)
    return out


def as_traded(lines: Sequence[dict[str, object]]) -> tuple[list[str], list[float]]:
    """A price series' closes as they traded, before any later split.

    Args:
        lines: The series' lines in the store, in the order written.

    Returns:
        The days, in order, and the close of each.
    """
    latest: dict[str, tuple[str, dict[str, float]]] = {}
    for line in lines:
        latest[str(line["time"])[:10]] = (str(line["seen_at"])[:10], line["values"])  # type: ignore[assignment]
    splits = [(day, values[SPLIT]) for day, (_, values) in latest.items() if values.get(SPLIT)]
    days = sorted(day for day, (_, values) in latest.items() if values.get(CLOSE, 0.0) > 0)
    closes = [latest[day][1][CLOSE]
              * math.prod(ratio for ex, ratio in splits if day < ex <= latest[day][0])
              for day in days]  # fmt: skip
    return days, closes


def closes(root: Path | None, cik: str) -> Closes:
    """An issuer's closes from the price series that the store holds.

    Args:
        root: The store's root, or None when the caller has no store.
        cik: The issuer's CIK.

    Returns:
        For a day, the last close of each of its stocks up to :data:`STALE` before. A stock
        with no such close is left out.
    """
    if root is None:
        return unknown
    from open_familyoffice.store.store import Store
    from open_familyoffice.units import Source

    store = Store(root)
    held = [as_traded(store.raw_records(Source(*s))) for s in _sources().get(cik, [])]

    def on(day: str) -> list[float]:
        """The closes for a day.

        Args:
            day: The day, YYYY-MM-DD, or "" when the filing gives none.

        Returns:
            The closes.
        """
        try:
            traded = date.fromisoformat(day)
            if traded.isoformat() != day:  # such as "20230828", which sorts wrongly as text
                return []
            first = (traded - STALE).isoformat()
        except (ValueError, OverflowError):  # no date, or a typo such as the year 0
            return []
        found = []
        for days, prices in held:
            i = bisect.bisect_right(days, day) - 1
            if i >= 0 and days[i] >= first:
                found.append(prices[i])
        return found

    return on
