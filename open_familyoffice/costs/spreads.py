"""A stock's effective spread, estimated from its daily high, low and close (#255).

The cost model (#9) takes a fill's spread from the data's quotes, and daily stock data has
none. So this module estimates the spread with Abdi and Ranaldo's (2017) "CHL" estimator. The
source is their working paper (Swiss Institute of Banking and Finance, WP 2016/04, April 2017).

Let c be the close log-price and η the mid-range, the mean of the high and low log-prices.
Then each pair of days gives ŝₜ = √max{4(cₜ − ηₜ)(cₜ − ηₜ₊₁), 0} (their Eq. 11). The estimate
is proportional to the price. So the quoted spread that :meth:`CostModel.charge` takes is the
mid times the estimate.

The estimate can't find a spread that is small next to the bar's volatility (#1175). Eq. 11
sets each negative product to 0. So a random walk with no spread gives a two-day estimate of
about 0.2 to 0.4 times the bar's standard deviation. On the hourly bars of GLD, SLV, USO
and EURUSD, the estimate is at or below that level. Daily bars don't help: on Yahoo's daily
FX bars, the estimate is about twice that level. So a liquid ticker takes its quoted spread
from the registry (``quotes.py``).

Each month's estimate is lagged by a month before a strategy can use it (:func:`lagged`). A
stock with no estimate takes its nearest neighbour's (:func:`fill`), as Novy-Marx and Velikov
(2016) do.

Examples:
    A fill of 10 shares at a mid of USD 100, with an estimate of 0.4%. The fee is USD 1, and
    half the spread is USD 2.

    >>> from open_familyoffice.costs.costs import VENUES
    >>> round(VENUES["ibkr-us-stocks"].charge(100.0, 10, spread=100.0 * 0.004), 2)
    3.0
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from itertools import pairwise

from open_familyoffice.store.store import Bar

FIELDS = ("High", "Low", "Close")  # the bar fields the estimate reads, named as Yahoo names them
CORRECTIONS = ("two-day", "monthly")  # the paper's Eq. 11 and Eq. 10
MIN_PAIRS = 10  # this repo's choice: a month with fewer two-day pairs gets no estimate


def two_day(close: float, eta: float, eta_next: float) -> float:
    """One two-day estimate: √max{4(cₜ − ηₜ)(cₜ − ηₜ₊₁), 0}.

    Args:
        close: cₜ, the day's close log-price.
        eta: ηₜ, the day's mid-range of log-prices.
        eta_next: ηₜ₊₁, the next day's mid-range.

    Returns:
        The proportional spread. A negative product gives 0.

    Examples:
        >>> round(two_day(0.01, 0.0, 0.0), 6)
        0.02
    """
    return math.sqrt(max(4 * (close - eta) * (close - eta_next), 0.0))


def _day(bar: Bar) -> tuple[float, float] | None:
    """A bar's close log-price and mid-range, or None if a price is missing or not positive.

    Args:
        bar: One day's bar, with ``High``, ``Low`` and ``Close``.

    Returns:
        (c, η), or None.
    """
    prices = [bar.values.get(f, 0.0) for f in FIELDS]
    if min(prices) <= 0:
        return None
    high, low, close = (math.log(p) for p in prices)
    return close, (high + low) / 2


def monthly(
    bars: Sequence[Bar], correction: str = "two-day", min_pairs: int = MIN_PAIRS
) -> dict[str, float]:
    """Each calendar month's spread estimate, from daily bars in time order.

    Only pairs of consecutive bars in the same month count, so a month never reads the next
    month's prices. Pass split-adjusted prices: a split inside a month makes a false pair.

    Args:
        bars: Daily bars, in time order. A bar with a missing or non-positive price breaks
            the pairs on each side of it.
        correction: "two-day" averages the pairs' ŝₜ (Eq. 11). "monthly" takes the root
            of the mean product (Eq. 10). The paper finds that "two-day" tracks TAQ better.
        min_pairs: The fewest pairs a month needs for an estimate, at least 1.

    Returns:
        Each month ("YYYY-MM") that has enough pairs, and its estimate.

    Raises:
        ValueError: ``correction`` is unknown, or ``min_pairs`` is below 1.
    """
    if correction not in CORRECTIONS:
        raise ValueError(f"correction {correction!r} is not one of {CORRECTIONS}")
    if min_pairs < 1:
        raise ValueError(f"min_pairs {min_pairs} is below 1")
    # Each month's products 4(cₜ − ηₜ)(cₜ − ηₜ₊₁), from consecutive bars in that month.
    products: dict[str, list[float]] = {}
    days = [(bar.time[:7], _day(bar)) for bar in bars]
    for (month, today), (next_month, tomorrow) in pairwise(days):
        if month == next_month and today and tomorrow:
            close, eta = today
            products.setdefault(month, []).append(4 * (close - eta) * (close - tomorrow[1]))
    estimates = {}
    for month, values in products.items():
        if len(values) < min_pairs:
            continue
        if correction == "monthly":
            estimates[month] = math.sqrt(max(statistics.fmean(values), 0.0))
        else:
            estimates[month] = statistics.fmean(math.sqrt(max(v, 0.0)) for v in values)
    return estimates


def _next(month: str) -> str:
    """The calendar month after ``month``.

    Args:
        month: "YYYY-MM".

    Returns:
        The next month, as "YYYY-MM".
    """
    year, number = (int(part) for part in month.split("-"))
    return f"{year + number // 12:04d}-{number % 12 + 1:02d}"


def lagged(estimates: Mapping[str, float]) -> dict[str, float]:
    """The estimates moved one month later, so that each month uses only the last month's.

    Args:
        estimates: Each month ("YYYY-MM") and its estimate.

    Returns:
        Each month after an estimated month, and that estimate.

    Examples:
        >>> lagged({"2024-12": 0.01, "2025-01": 0.02})
        {'2025-01': 0.01, '2025-02': 0.02}
    """
    return {_next(month): value for month, value in estimates.items()}


def _ranks(values: Mapping[str, float]) -> dict[str, float]:
    """Each key's rank by value, from 0 (lowest) to 1 (highest), ties averaged.

    Args:
        values: Each stock and its value, at least 2.

    Returns:
        Each stock's rank.
    """
    order = sorted(values.values())
    top = len(order) - 1
    return {k: (order.index(v) + top - order[::-1].index(v)) / 2 / top for k, v in values.items()}


def fill(
    spreads: Mapping[str, float | None], size: Mapping[str, float], ivol: Mapping[str, float]
) -> dict[str, float]:
    """One month's spreads, with each missing one taken from its nearest neighbour.

    The nearest neighbour has an estimate and the smallest distance in (size rank, idiosyncratic
    volatility rank), with ranks over every stock that month. A tie goes to the first symbol in
    alphabetical order.

    Args:
        spreads: Each stock's estimate, or None where it has none.
        size: Each stock's market value.
        ivol: Each stock's idiosyncratic volatility.

    Returns:
        Every stock's spread.

    Raises:
        ValueError: There are fewer than 2 stocks, a stock lacks a size or a volatility,
            or no stock has an estimate.
    """
    if len(spreads) < 2:
        raise ValueError(f"{len(spreads)} stock(s): a fill needs at least 2")
    if set(size) != set(spreads) or set(ivol) != set(spreads):
        raise ValueError("every stock needs a size and an idiosyncratic volatility")
    known = sorted(k for k, v in spreads.items() if v is not None)
    if not known:
        raise ValueError("no stock has an estimate to fill from")
    by_size, by_ivol = _ranks(size), _ranks(ivol)

    def distance(a: str, b: str) -> float:
        """The distance between two stocks' rank pairs.

        Args:
            a: One stock.
            b: The other stock.

        Returns:
            The Euclidean distance in (size rank, volatility rank).
        """
        return math.hypot(by_size[a] - by_size[b], by_ivol[a] - by_ivol[b])

    filled = {}
    for stock, value in spreads.items():
        if value is None:
            nearest = min(known, key=lambda other: distance(stock, other))
            value = spreads[nearest]
        filled[stock] = float(value)  # type: ignore[arg-type]
    return filled
