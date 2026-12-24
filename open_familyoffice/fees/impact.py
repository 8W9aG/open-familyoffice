"""Price impact: the square-root law on each day's order against the day's volume (#699).

A fill's impact, as a share of its price, comes from the square-root law
(``docs/literature/price-impact-handbook.md``, #497, #498)::

    impact = Y × σ × √(Q / V)

Q is the day's whole order in the ticker, in the units that its volume counts. V is the mean
daily volume and σ the standard deviation of the daily returns, over the :data:`VOLUME_DAYS`
days before the fill's day. So the model reads no bar of the fill's own day.

The law charges the day's whole order, so :class:`Impact` adds each fill of a day to the
order before it. A fill that takes the day's order from Q₀ to Q₁ pays the cost of Q₁ less the
cost of Q₀. Then an order split across a day's bars pays what one fill of the same size pays.

Each day is charged alone. The model has no memory of the days before, so it undercharges a
strategy that trades the same way for several days: Bucci et al. (2018) find that impact
decays over about 50 days (#498).

A ticker with no volume before the fill's day, or fewer than 3 closes, pays no impact.
:attr:`Impact.missing` counts those fills.
"""

from __future__ import annotations

import math
import statistics
from bisect import bisect_left
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import TYPE_CHECKING

from open_familyoffice.evaluation.stats.stress import VOLUME_DAYS

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.evaluation.harness import Market

# The harness's Y, from protocol version 15 (#3492). Tóth et al. find Y "of order unity" (#497).
# Webster's magnitudes fit 0.5 to 1 (#498). It is one trial of Y: no other value was run (#7).
Y = 0.5


def daily(series: Mapping[datetime, float], *, last: bool) -> tuple[list[date], list[float]]:
    """A ticker's bars as one value a day, in order of day.

    Args:
        series: The values by bar time.
        last: True for the day's last value, such as a close. False for the day's sum,
            such as a volume.

    Returns:
        The days, and each day's value.

    Examples:
        >>> from datetime import UTC, datetime
        >>> bars = {datetime(2024, 1, 2, h, tzinfo=UTC): float(h) for h in (14, 15)}
        >>> daily(bars, last=True), daily(bars, last=False)
        (([datetime.date(2024, 1, 2)], [15.0]), ([datetime.date(2024, 1, 2)], [29.0]))
    """
    days: dict[date, float] = {}
    for at in sorted(series):
        value = series[at]
        days[at.date()] = value if last else days.get(at.date(), 0.0) + value
    return list(days), list(days.values())


@dataclass
class Impact:
    """The impact of each fill in one run, with the day's order so far in each ticker.

    Attributes:
        m: The market, with each ticker's closes, volumes and multiplier.
        y: The constant Y of the square-root law. At 0, no fill pays impact.
        missing: The fills that paid no impact because their ticker had no volume or too few
            closes before the fill's day. With a Y of 0, no fill is counted.
        ordered: Each ticker's order so far on each day, in the units its volume counts.
    """

    m: Market
    y: float = Y
    missing: int = 0
    ordered: dict[tuple[str, date], float] = field(default_factory=dict)
    _days: dict[str, tuple[list[date], list[float], list[date], list[float]]] = field(
        default_factory=dict, repr=False
    )

    def trailing(self, ticker: str, day: date) -> tuple[float, float] | None:
        """The ticker's mean daily volume and daily volatility before a day.

        Args:
            ticker: The ticker.
            day: The fill's day. No bar of it or after it is read.

        Returns:
            The mean daily volume and the standard deviation of the daily returns, over the
            last :data:`VOLUME_DAYS` days before ``day``. None when the volume isn't above 0
            or fewer than 3 closes are known.
        """
        if ticker not in self._days:
            reported = self.m.reported.get(ticker)  # before it, a 0 means no report (#2646)
            bars = {t: v for t, v in self.m.volumes.get(ticker, {}).items()
                    if reported is not None and t >= reported}  # fmt: skip
            self._days[ticker] = (*daily(bars, last=False),
                                  *daily(self.m.closes.get(ticker, {}), last=True))  # fmt: skip
        vdays, volumes, cdays, closes = self._days[ticker]
        v = bisect_left(vdays, day)
        c = bisect_left(cdays, day)
        window = closes[max(0, c - VOLUME_DAYS - 1) : c]
        # Each day's close over the day before. The ratios' stdev is the returns' stdev.
        ratios = [b / a for a, b in zip(window, window[1:], strict=False) if a > 0]
        if not v or len(ratios) < 2:
            return None
        volume = statistics.fmean(volumes[max(0, v - VOLUME_DAYS) : v])
        return (volume, statistics.stdev(ratios)) if volume > 0 else None

    def quote(self, ticker: str, at: datetime, quantity: float) -> float | None:
        """One fill's impact as a share of its price, without adding the fill to the order.

        Args:
            ticker: The ticker.
            at: The fill's time.
            quantity: The units filled, in points for a future.

        Returns:
            Y × σ × (Q₁^1.5 − Q₀^1.5) / (q × √V), with q the fill in the units its volume
            counts, Q₀ the day's order before it and Q₁ = Q₀ + q. For the day's first fill,
            this is Y × σ × √(q / V). It is 0 at Y of 0 and for a quantity of 0. It is None
            for a ticker with no volume or too few closes before the day.
        """
        if not self.y or quantity <= 0:
            return 0.0
        known = self.trailing(ticker, at.date())
        if known is None:
            return None
        volume, sigma = known
        q = quantity / self.m.multipliers.get(ticker, 1.0)  # a future's volume is contracts
        before = self.ordered.get((ticker, at.date()), 0.0)
        after = before + q
        return float(self.y * sigma * (after**1.5 - before**1.5) / (q * math.sqrt(volume)))

    def share(self, ticker: str, at: datetime, quantity: float) -> float:
        """One fill's impact as a share of its price, and the fill added to the day's order.

        Args:
            ticker: The ticker.
            at: The fill's time.
            quantity: The units filled, in points for a future.

        Returns:
            The :meth:`quote`, or 0 where it is None. Then :attr:`missing` counts the fill.

        Examples:
            >>> from datetime import UTC, datetime, timedelta
            >>> from open_familyoffice.evaluation.harness import Market
            >>> days = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=d) for d in range(4)]
            >>> closes = {"A": dict(zip(days, (100.0, 101.0, 100.0, 102.0)))}
            >>> m = Market(days, closes, {}, {}, volumes={"A": dict.fromkeys(days, 1000.0)})
            >>> round(Impact(m, y=1.0).share("A", days[3], 10.0), 6)
            0.001407
        """
        got = self.quote(ticker, at, quantity)
        if got is None:
            self.missing += 1
            return 0.0
        if got:  # a fill that pays nothing would add nothing to a later fill's cost
            self.add(ticker, at.date(), quantity)
        return got

    def add(self, ticker: str, day: date, quantity: float) -> None:
        """Add a fill to the ticker's order on a day, with no charge.

        Args:
            ticker: The ticker.
            day: The fill's day.
            quantity: The units filled, in points for a future. A sell counts as its size.
        """
        q = abs(quantity) / self.m.multipliers.get(ticker, 1.0)  # a future's volume is contracts
        self.ordered[ticker, day] = self.ordered.get((ticker, day), 0.0) + q
