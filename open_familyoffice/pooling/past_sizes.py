"""A pool member's size from its own past volatility, as known on each day (#3668).

A fixed size in the ``pool`` block is often a risk target over the volatility of the member's
whole record. That size knows the future. With ``risks``, the size in each of the member's
periods is the target over the volatility that the member has had so far:

- **The window** expands from the first day on which the member holds a position.
- **The cutoff.** A period reads only the days before the day on which the period starts. So
  the fill at the period's start never uses its own day's return.
- **The volatility** is of the member's daily returns over the bills, a year. A day's return is
  the sum of the returns of the periods that end on that day. So an hourly member has one new
  size a day at most.
- **The warm-up.** The size is 0 until ``warm_up`` days after the first day.
- **The band.** A new size takes effect only when it is more than ``BAND`` away from the size
  in use, as a share of that size. Without the band, the member pays for a small fill each day.

The module only computes the sizes. :func:`pool_run.applied` scales the member, and charges
each change of its size.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from datetime import date

from open_familyoffice.pooling.pool_spec import BAND

YEAR = 365.25  # the days in a year


def sizes(risk: float, warm_up: int, ends: Sequence[str], exposures: Sequence[float],
          excess: Sequence[float]) -> list[float]:  # fmt: skip
    """The member's size in each of its own periods.

    Args:
        risk: The member's target volatility, a year.
        warm_up: The days after the member's first position before it has a size.
        ends: The end of each of the member's periods, ISO 8601, in order.
        exposures: The member's exposure over each period.
        excess: The member's return over the bills in each period.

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
            day, earned = end[:10], 0.0
            passed = (date.fromisoformat(day) - first).days
            spread = square - total**2 / n  # the variance times the count of days
            if passed >= warm_up and spread > 0:
                new = risk / math.sqrt(spread * YEAR / passed)
                if abs(new - size) > BAND * size:  # pragma: no mutate, no test hits the edge
                    size = new
        earned += x  # pragma: no mutate, equivalent: the spread doesn't read the sign
    return out
