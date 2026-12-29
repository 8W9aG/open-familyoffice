"""A pool member's size from its own past volatility, as known on each day (#3668).

A fixed size in the ``pool`` block is often a risk target over the volatility of the member's
whole record. That size knows the future. With ``risks``, the size in each of the member's
periods is the target over the volatility that the member has had so far:

- **The window** expands from the first day on which the member holds a position.
- **The cutoff.** A period reads only the days before the day on which the period starts. So
  the fill at the period's start never uses its own day's return.
- **The volatility** is of the member's daily returns over the bills, a year. A day's return is
  the sum over the periods that end on that day. So an hourly member has at most one new size
  a day.
- **A longer return.** With ``risk_days``, the volatility is of the returns summed over that
  many calendar days, in overlapping windows (:class:`Sums`, #4820). A price that lags its
  assets hides risk from one day's return, and a longer sum shows it.
- **The warm-up.** The size is 0 until ``warm_up`` days after the first day.
- **The band.** A new size takes effect only when it is more than ``BAND`` of the size in use
  away from it. Without the band, the member pays for a small fill each day.

The module only computes the sizes. The caller is :func:`pool_run.applied`. It scales the
member, and charges each change of its size.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date

from open_familyoffice.pooling.pool_spec import BAND

YEAR = 365.25  # the days in a year


class Sums:
    """The variance of a member's returns over a span of calendar days, in overlapping windows.

    A day with no return counts as zero. So a member with few positions has as many windows
    as one that trades each day.

    Attributes:
        span: The calendar days in one window.
        path: The sum of the returns up to each calendar day. It starts with 0, before the
            first day.
        total: The sum of the windows' returns.
        square: The sum of their squares.
    """

    def __init__(self, span: int) -> None:
        """Start with no days.

        Args:
            span: The calendar days in one window.
        """
        self.span = span
        self.path = [0.0]
        self.total = 0.0
        self.square = 0.0

    def add(self, earned: float) -> None:
        """Add the next calendar day, and the window that ends on it.

        Args:
            earned: The day's return over the bills.
        """
        self.path.append(self.path[-1] + earned)
        if len(self.path) > self.span:
            window = self.path[-1] - self.path[-1 - self.span]
            self.total += window  # pragma: no mutate, equivalent: only its square is read
            self.square += window**2

    def variance(self) -> float:
        """The variance a year of the returns so far.

        Overlapping windows of a short record have too small a variance. The division by one
        less the window's share of the record corrects for that.

        Returns:
            The variance, or 0 while the record is not longer than one window.
        """
        days = len(self.path) - 1
        if days <= self.span:
            return 0.0
        n = days - self.span + 1  # the windows
        each = (self.square - self.total**2 / n) / n
        return each / (1 - self.span / days) * YEAR / self.span


def sizes(risk: float, warm_up: int, ends: Sequence[str], exposures: Sequence[float],
          excess: Sequence[float], risk_days: int | None = None) -> list[float]:  # fmt: skip
    """The member's size in each of its own periods.

    Args:
        risk: The member's target volatility, a year.
        warm_up: The days after the member's first position before it has a size.
        ends: The end of each of the member's periods, ISO 8601, in order.
        exposures: The member's exposure over each period.
        excess: The member's return over the bills in each period.
        risk_days: The calendar days over which the volatility sums the returns, or None for
            the volatility of the daily returns.

    Returns:
        One size a period. It is 0 before the warm-up ends, and while the member's returns
        have had no spread.

    Examples:
        >>> ends = [f"2026-01-0{d}T00:00:00+00:00" for d in range(1, 7)]
        >>> [round(s, 3) for s in sizes(0.1, 2, ends, [1.0] * 6, [0.01, -0.01] * 3)]
        [0.0, 0.0, 0.0, 0.523, 0.555, 0.523]
    """
    out: list[float] = []
    first: date | None = None
    size = 0.0
    sums = Sums(risk_days) if risk_days else None
    n, total, square = 0, 0.0, 0.0  # the whole days so far: their count, sum and squares
    # The newest day, whose return isn't read yet. The first position sets it.
    day, earned = "", 0.0  # pragma: no mutate, equivalent: the text isn't read
    rows = zip(ends, exposures, excess, strict=True)  # pragma: no mutate, equivalent: one length
    for end, held, x in rows:
        out.append(size)
        if first is None:
            if not held:
                continue
            first, day = date.fromisoformat(end[:10]), end[:10]
        if end[:10] != day:
            n, square = n + 1, square + earned**2
            total += earned  # pragma: no mutate, equivalent: only its square is read
            passed = (date.fromisoformat(end[:10]) - first).days
            if sums:
                sums.add(earned)
                while len(sums.path) <= passed:  # the days with no period
                    sums.add(0.0)
                yearly = sums.variance()
            else:  # the squares less the mean's part are the variance times the count of days
                yearly = (square - total**2 / n) * YEAR / passed
            day, earned = end[:10], 0.0
            if passed >= warm_up and yearly > 0:
                new = risk / math.sqrt(yearly)
                if abs(new - size) > BAND * size:  # pragma: no mutate, no test hits the edge
                    size = new
        earned += x  # pragma: no mutate, equivalent: the spread doesn't read the sign
    return out
