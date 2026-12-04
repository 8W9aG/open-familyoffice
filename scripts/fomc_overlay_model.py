"""The pure measures of the paper on the strategy ``pre-fomc-drift-overlay`` (#1856).

``scripts/fomc_overlay_experiments.py`` runs the harness and gives these functions its daily
returns. The rule holds SPY at a weight of 1 on every day. On each FOMC eve it also holds a
second unit of the S&P 500, IVV, with borrowed cash. So the rule's return on a day is the
return of SPY at 1, plus the extra unit's return over its financing on an eve. A mask marks
the eves: it is True on the days that hold the extra unit. Each function reads plain lists,
so the tests can check it on small series.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from datetime import date
from typing import Any


def overlay(base: Sequence[float], extra: Sequence[float], mask: Sequence[bool]) -> list[float]:
    """The base's daily returns, plus the extra unit's on the days that the mask marks.

    Args:
        base: The daily returns of SPY at a weight of 1.
        extra: The extra unit's daily return over its financing, on the same days.
        mask: Whether the book holds the extra unit on each day.

    Returns:
        The book's daily returns.
    """
    return [b + (e if m else 0.0) for b, e, m in zip(base, extra, mask, strict=True)]


def excess_sharpe(returns: Sequence[float], bills: Sequence[float], ann: float) -> float:
    """The yearly Sharpe ratio of the returns over the bills.

    Args:
        returns: The daily returns.
        bills: The bills' daily returns on the same days.
        ann: The periods in a year.

    Returns:
        The mean daily excess over its sample standard deviation, times the root of ``ann``.
    """
    ex = [r - b for r, b in zip(returns, bills, strict=True)]
    return statistics.fmean(ex) / statistics.stdev(ex) * math.sqrt(ann)


def rotate(mask: Sequence[bool], k: int) -> list[bool]:
    """The mask moved ``k`` days later, with the days at the end moved to the start.

    Args:
        mask: The mask.
        k: The days to move it by.

    Returns:
        The moved mask. Each marked day moves by ``k``, so the count and the gaps stay.
    """
    k %= len(mask)
    return [*mask[-k:], *mask[:-k]] if k else list(mask)


class Book:
    """SPY at 1 over bills, with an extra unit on some days: its Sharpe ratio, fast.

    Adding the extra unit on a set of days changes the sum and the sum of squares of the
    daily excess returns on those days only. So a placebo's ratio costs one pass over its
    days, not over every day.

    Attributes:
        n: The days.
        total: The sum of the base's daily excess returns over bills.
        squares: The sum of their squares.
        extra: The extra unit's daily return over its financing.
        cross: On each day, the change in the sum of squares when the extra unit is added.
        ann: The periods in a year.
    """

    def __init__(self, base: Sequence[float], extra: Sequence[float], bills: Sequence[float],
                 ann: float) -> None:  # fmt: skip
        """Precompute the sums.

        Args:
            base: The daily returns of SPY at a weight of 1.
            extra: The extra unit's daily return over its financing.
            bills: The bills' daily returns.
            ann: The periods in a year.
        """
        ex = [b - r for b, r in zip(base, bills, strict=True)]
        self.n, self.ann = len(ex), ann
        self.total, self.squares = math.fsum(ex), math.fsum(x * x for x in ex)
        self.extra = list(extra)
        self.cross = [2 * x * e + e * e for x, e in zip(ex, extra, strict=True)]

    def sharpe(self, days: Sequence[int]) -> float:
        """The yearly Sharpe ratio over bills with the extra unit on the given days.

        Args:
            days: The indices of the days that hold the extra unit, each once.

        Returns:
            The ratio, as :func:`excess_sharpe` gives it for :func:`overlay`'s returns.
        """
        mean = (self.total + math.fsum(self.extra[i] for i in days)) / self.n
        ss = self.squares + math.fsum(self.cross[i] for i in days)
        return mean / math.sqrt((ss - self.n * mean * mean) / (self.n - 1)) * math.sqrt(self.ann)


def shift_null(book: Book, mask: Sequence[bool], *, shifts: Sequence[int]) -> list[float]:
    """The book's Sharpe ratio with the eves moved by each shift, as :func:`rotate` moves them.

    A shift keeps the number of extra days and the gaps between them, but puts each one
    on a day that is not an eve.

    Args:
        book: The book.
        mask: The eves.
        shifts: The days to move the eves by.

    Returns:
        One ratio for each shift.
    """
    marked = [i for i, m in enumerate(mask) if m]
    return [book.sharpe([(i + k) % book.n for i in marked]) for k in shifts]


def random_null(book: Book, mask: Sequence[bool], *, reps: int, seed: int) -> list[float]:
    """The book's Sharpe ratio with the extra unit on random days that are not eves.

    Each draw takes as many days as there are eves, with no day twice.

    Args:
        book: The book.
        mask: The eves.
        reps: The number of draws.
        seed: The seed of the draws.

    Returns:
        One ratio for each draw.
    """
    rng = random.Random(seed)
    others = [i for i, m in enumerate(mask) if not m]
    n = sum(mask)
    return [book.sharpe(rng.sample(others, n)) for _ in range(reps)]


def null_summary(value: float, null: Sequence[float]) -> dict[str, float]:
    """Where a value falls in a null distribution.

    Args:
        value: The rule's value.
        null: The null's values.

    Returns:
        The null's size, mean, 5th, 50th and 95th percentiles, and the p-value: the share
        of the null at or above the value.
    """
    ordered = sorted(null)
    q = statistics.quantiles(ordered, n=20, method="inclusive")
    return {
        "size": len(ordered),
        "mean": statistics.fmean(ordered),
        "p05": q[0],
        "p50": statistics.median(ordered),
        "p95": q[-1],
        "p_value": sum(1 for x in ordered if x >= value) / len(ordered),
    }


def day_stats(returns: Sequence[float], mask: Sequence[bool]) -> dict[str, Any]:
    """The mean return on the marked days and on the others, with Welch's t-statistic.

    Args:
        returns: The daily returns.
        mask: The marked days.

    Returns:
        For the marked days ("eves") and the others: the count, the mean, the standard
        deviation and the share above zero. Then the t-statistic of the difference of the
        means, and that of the eves' mean against zero.
    """
    out: dict[str, Any] = {}
    for name, flag in (("eves", True), ("others", False)):
        xs = [r for r, m in zip(returns, mask, strict=True) if m is flag]
        out[name] = {"days": len(xs), "mean": statistics.fmean(xs), "sd": statistics.stdev(xs),
                     "hit_rate": sum(x > 0 for x in xs) / len(xs)}  # fmt: skip
    a, b = out["eves"], out["others"]
    out["welch_t"] = (a["mean"] - b["mean"]) / math.sqrt(a["sd"] ** 2 / a["days"]
                                                         + b["sd"] ** 2 / b["days"])  # fmt: skip
    out["t"] = a["mean"] / (a["sd"] / math.sqrt(a["days"]))
    return out


def inside(times: Sequence[str], values: Sequence[Any], start: str, end: str) -> list[Any]:
    """The values of the days from ``start`` to ``end``, inclusive.

    Args:
        times: The days' times, as ISO 8601.
        values: One value for each day.
        start: The first day, as "YYYY-MM-DD".
        end: The last day, as "YYYY-MM-DD".

    Returns:
        The values of those days, in order.
    """
    return [v for t, v in zip(times, values, strict=True) if start <= t[:10] <= end]


def a_year(returns: Sequence[float], ann: float) -> float:
    """The summed daily returns, as a yearly rate: their mean times ``ann``.

    Args:
        returns: The daily returns, such as the gap between two runs.
        ann: The periods in a year.

    Returns:
        The rate. A gap between two runs adds up this way, where wealth would compound.
    """
    return statistics.fmean(returns) * ann if returns else 0.0


def extra_returns(times: Sequence[str], unit: Sequence[float], bills: Sequence[float],
                  spread: float, days_in_year: float) -> list[float]:  # fmt: skip
    """The extra unit's daily return over the cost of the cash that buys it.

    The borrowed cash pays the bill rate plus the venue's margin spread, which accrues on
    each calendar day of the period, as the harness charges it.

    Args:
        times: The end of each period, as ISO 8601 times.
        unit: The extra unit's daily returns.
        bills: The bills' daily returns on the same days.
        spread: The yearly margin spread over the bill rate.
        days_in_year: The days in a year of the margin's accrual, such as 360.

    Returns:
        One return for each day. The first day has no day before it, so it accrues one day.
    """
    out = []
    for i, (u, b) in enumerate(zip(unit, bills, strict=True)):
        days = (
            (date.fromisoformat(times[i][:10]) - date.fromisoformat(times[i - 1][:10])).days
            if i
            else 1
        )
        out.append(u - b - spread * days / days_in_year)
    return out
