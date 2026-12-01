"""Line up daily bars from different markets by trading date (#846).

Yahoo stamps each market's daily bar at the midnight of its own zone. New York's is 04:00 or
05:00 UTC. London's FX is 23:00 or 00:00, and a coin's is 00:00. So SPY, EURUSD and BTC-USD
never have a bar at the same second.
:func:`by_day` puts each bar on its trading date instead. The harness's market
(:func:`harness.market`) calls it.

Point-in-time holds. The time of a date is the latest of the tickers' stamps for it. So no
ticker's bar is read before its own stamp. Hourly bars keep their exact times, because an
hour's bars line up to the second already.
"""

from __future__ import annotations

import statistics
from collections.abc import Mapping
from datetime import date, datetime, timedelta
from itertools import pairwise

# A ticker's bars are daily or coarser when their median gap is at least this long.
DAILY = timedelta(hours=20)
# A stamp plus this falls on its trading date: 05:00, the 23:00 before, and 00:00 alike.
SHIFT = timedelta(hours=12)


def daily(times: list[datetime]) -> bool:
    """Whether a ticker's bars are daily or coarser.

    Args:
        times: The bars' times, in order.

    Returns:
        True when the median gap between bars is at least :data:`DAILY`. One bar is not.
    """
    gaps = [(b - a).total_seconds() for a, b in pairwise(times)]
    return bool(gaps) and statistics.median(gaps) >= DAILY.total_seconds()


def trading_date(time: datetime) -> date:
    """The trading date of a daily bar from its stamp.

    Args:
        time: The bar's stamp, in UTC.

    Returns:
        The date of the stamp plus :data:`SHIFT`.
    """
    return (time + SHIFT).date()


def by_day(
    closes: Mapping[str, Mapping[datetime, float]],
) -> dict[str, dict[datetime, float]]:
    """Each ticker's closes on shared times, by trading date when every ticker is daily.

    Args:
        closes: Each ticker's closes, by the bar's stamp.

    Returns:
        The closes unchanged when any ticker has bars finer than daily. Otherwise each
        ticker's closes on its own trading dates, each at the latest stamp that any ticker has
        for that date (#854). A ticker with two stamps on one date keeps the later.
    """
    stamps = {t: sorted(c) for t, c in closes.items()}
    # Ignore tickers with no bars so one missing pull can't turn off alignment (#1096).
    non_empty = [s for s in stamps.values() if s]
    if not non_empty or not all(daily(s) for s in non_empty):
        return {t: dict(c) for t, c in closes.items()}
    on = {t: {trading_date(s): s for s in times} for t, times in stamps.items()}
    at: dict[date, datetime] = {}
    for days in on.values():
        for d, stamp in days.items():
            at[d] = max(at.get(d, stamp), stamp)
    return {t: {at[d]: closes[t][s] for d, s in on[t].items()} for t in closes}


Closes = dict[str, dict[datetime, float]]  # each ticker's closes, by time


def carry(closes: Mapping[str, Mapping[datetime, float]]) -> tuple[list[datetime], Closes]:
    """The times of every ticker, and each ticker's closes carried over the gaps in its span.

    A ticker's span runs from its first close to its last. Within it, a time with no close
    gets the ticker's last close, so it earns nothing that day. A weekend when a coin trades is
    such a time. Outside its span a ticker has no close, so it can't be held then (#854).

    Args:
        closes: Each ticker's closes, by time.

    Returns:
        Every time that any ticker has a close, in order, and each ticker's closes.
    """
    times = sorted(set().union(*(set(c) for c in closes.values())))
    out: Closes = {}
    for ticker, own in closes.items():
        carried: dict[datetime, float] = {}
        if own:
            first, last = min(own), max(own)
            price = own[first]  # pragma: no mutate, equivalent: the span starts at this close
            for time in (s for s in times if first <= s <= last):
                price = own.get(time, price)  # a gap keeps the last close
                carried[time] = price
        out[ticker] = carried
    return times, out
