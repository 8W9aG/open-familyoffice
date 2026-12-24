"""Dividends credited on their pay date, not their ex-date (#432).

The holder on the ex-date is entitled to a dividend, but its cash comes on the pay date,
about a month later. Alpha Vantage gives the days between them (``fetchers.PAY_LAG``) for
about 2020 on. So the harness keeps such a dividend as a receivable from its ex-date. That
is a share of wealth that earns nothing, and it joins the cash on its pay date. A dividend whose pay
date isn't known is paid, and reinvested, on its ex-date as before.
"""

from __future__ import annotations

import bisect
from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from typing import Any

from open_familyoffice.costs.dividend_tax import Dividend
from open_familyoffice.data.markets.fetchers import PAY_LAG

DATASET = "alpha-vantage"  # the dataset whose dividends give the pay lags
Receivable = tuple[datetime, float]  # its pay time, and its share of wealth


def lags(lines: Sequence[Mapping[str, Any]], end: datetime) -> dict[date, float]:
    """Each ex-date's days to its pay date, as stored by ``end``.

    Args:
        lines: The stored lines of a ticker's Alpha Vantage dividends.
        end: The run's end. A line seen after it isn't used.

    Returns:
        The lags by ex-date. A later line for the same ex-date wins.
    """
    found: dict[date, float] = {}
    for line in lines:
        seen = datetime.fromisoformat(line["seen_at"])
        if PAY_LAG in line["values"] and seen <= end:
            found[datetime.fromisoformat(line["time"]).date()] = float(line["values"][PAY_LAG])
    return found


def deferred(dividends: Mapping[datetime, float], known: Mapping[date, float], start: datetime,
             end: datetime) -> list[tuple[datetime, float]]:  # fmt: skip
    """The dividends that went ex in a period and have a known pay date.

    Args:
        dividends: A ticker's dividends a unit, by the time they went ex.
        known: Its pay lags, by ex-date (:func:`lags`).
        start: The period's start.
        end: The period's end.

    Returns:
        Each one's pay time and amount a unit.
    """
    return [(x + timedelta(days=known[x.date()]), d) for x, d in dividends.items()
            if start < x <= end and x.date() in known]  # fmt: skip


Dividends = dict[str, dict[datetime, float]]  # each ticker's dividends a unit, by ex-date


def by_bar(
    dividends: Mapping[str, Mapping[datetime, float]], times: Sequence[datetime]
) -> dict[datetime, Dividends]:
    """Group each ticker's dividends by the end time of the bar they fall in (#998).

    A dividend at ``ex`` belongs to the bar ``(times[i - 1], times[i]]`` when
    ``times[i - 1] < ex <= times[i]``. Indexing once avoids rescanning all dividends on
    every bar.

    Args:
        dividends: Each ticker's dividends a unit, by ex-date.
        times: The market's times, in ascending order.

    Returns:
        For each bar end time with at least one dividend, each ticker's dividends in that bar.
    """
    grouped: dict[datetime, Dividends] = {}
    for ticker, ds in dividends.items():
        for ex, amount in ds.items():
            # bisect_left gives the first bar end >= ex; i > 0 ensures ex > times[i - 1].
            i = bisect.bisect_left(times, ex)
            if 0 < i < len(times):
                grouped.setdefault(times[i], {}).setdefault(ticker, {})[ex] = amount
    return grouped


def on_ex_date(dividends: Mapping[str, Mapping[datetime, float]],
               known: Mapping[str, Mapping[date, float]]) -> Dividends:  # fmt: skip
    """The dividends with no known pay date, which are still paid on their ex-date.

    Args:
        dividends: Each ticker's dividends a unit, by the time they went ex.
        known: Each ticker's pay lags, by ex-date.

    Returns:
        The same dividends, less those with a known pay lag.
    """
    return {t: {x: d for x, d in ds.items() if x.date() not in known.get(t, {})}
            for t, ds in dividends.items()}  # fmt: skip


def settle(owed: list[Receivable], growth: float, end: datetime) -> list[Receivable]:
    """The receivables still owed after a period: each shrinks as a share of grown wealth.

    Args:
        owed: The receivables at the period's start, and those that arose in it.
        growth: The period's growth of wealth, as 1 + its return before fees.
        end: The period's end. A receivable due by then has joined the cash.

    Returns:
        The receivables owed at the period's end.
    """
    return [(pay, share / growth) for pay, share in owed if pay > end]


def received(dividends: Mapping[str, Mapping[datetime, float]],
             closes: Mapping[str, Mapping[datetime, float]],
             known: Mapping[str, Mapping[date, float]], sources: Mapping[str, str],
             held: Mapping[str, float], wealth: float, start: datetime,
             end: datetime) -> list[Dividend]:  # fmt: skip
    """The dividends that the long positions of a period receive, for the tax (#432).

    Args:
        dividends: Each ticker's dividends a unit, net of the tax withheld, by ex-date.
        closes: Each ticker's closes, by time.
        known: Each ticker's pay lags, by ex-date.
        sources: The country each ticker's dividends come from.
        held: Each ticker's weight over the period. Only a positive weight is long.
        wealth: The wealth the weights are shares of, at the period's start.
        start: The period's start.
        end: The period's end.

    Returns:
        One for each dividend that went ex in the period, at its pay day where known, else
        at its ex-date, with the cash it brings in.
    """
    found = []
    for t, w in held.items():
        for x, d in dividends.get(t, {}).items():
            if w > 0 and start < x <= end:
                lag = known.get(t, {}).get(x.date())
                day = (x + timedelta(days=lag)).date() if lag is not None else x.date()
                found.append(Dividend(t, day, w * wealth * d / closes[t][start],
                                      sources.get(t, "")))  # fmt: skip
    return found
