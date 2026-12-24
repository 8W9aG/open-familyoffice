"""A run's capacity: the capital at which square-root impact takes its whole edge (#1382).

Under the square-root law (:mod:`impact`), a fill's impact as a share of its price grows with
the square root of its size. Scale every fill of a run by k. Then each fill's impact cost, as a
share of the wealth, grows by √k. The other costs stay the same share. Take a capital C, with
the same fills scaled to it. Then the run's net mean return a period is μ(C)::

    μ(C) = μ − Y × D × √(C / C₀).

Here μ is the run's net mean return over bills, and C₀ is its capital. D is the mean impact
cost a period at Y = 1, as a share of the wealth, on the run's own fills. μ(C) is 0 at C*::

    C* = C₀ × (μ / (Y × D))².

The Sharpe ratio is 0 at the same capital. The strategy's decisions don't run again, so the
scaled fills ignore the harness's volume cap (``fills.capped``).

Isichenko's capacity (``docs/literature/quantitative-portfolio-management.md``) is the
capital of the most pnl, not of zero pnl. Under the square-root law it is C*/2.25.
"""

from __future__ import annotations

import operator
import statistics
from collections import defaultdict
from datetime import UTC, date, datetime, time
from typing import TYPE_CHECKING

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.fees.impact import Impact

if TYPE_CHECKING:  # the harness imports the phases that import this module
    from open_familyoffice.evaluation.harness import Market, Run

YS = (1.0, 0.5, 2.0)  # the constants of the square-root law that the report gives capacity at


def drag(run: Run, m: Market, capital: float) -> float:
    """The mean impact cost a period at Y = 1, as a share of the wealth, on the run's fills.

    Each fill pays :class:`impact.Impact`'s share of its price. A fill holds its day only. So
    its wealth is the run's wealth at the start of the first period on the fill's day. A fill
    on the end bar's day, when no period starts on that day, uses the run's last wealth.
    The position left at the run's end pays the impact to close it, at the last close, against
    the last wealth. The harness marks it at the close with no cost, which flatters a position
    that moves the price (``docs/literature/price-impact-handbook.md``).

    Args:
        run: The run, with its fills and returns.
        m: The market it ran on, with its closes and volumes.
        capital: The run's starting capital.

    Returns:
        The sum of each fill's impact cost over its wealth, over the run's periods. 0 when no
        fill pays impact.
    """
    wealth, starts = capital, dict[date, float]()
    for i, r in enumerate(run.returns):
        starts.setdefault(m.times[i].date(), wealth)
        wealth *= 1 + r
    end = m.times[len(run.returns)]
    # A fill on the end bar's day, when no period starts on that day, uses the last wealth.
    starts.setdefault(end.date(), wealth)
    charged, total, held = Impact(m, y=1.0), 0.0, defaultdict[str, float](float)
    for trade in run.trades:
        size = abs(trade.quantity)
        at = datetime.combine(trade.day, time(), UTC)  # pragma: no mutate, equivalent: date read
        total += charged.share(trade.asset, at, size) * trade.price * size / starts[trade.day]
        held[trade.asset] += trade.quantity  # pragma: no mutate, equivalent: only abs is read
    for asset, units in held.items():
        price = m.closes.get(asset, {}).get(end)
        if price is not None and wealth > 0:  # a ruined run has nothing left to close
            total += charged.share(asset, end, abs(units)) * price * abs(units) / wealth
    return total / len(run.returns)


def report(run: Run, m: Market, capital: float) -> dict[str, Estimate]:
    """The run's capacity at each Y in :data:`YS`, in currency: a report with no pass level.

    Args:
        run: The run.
        m: Its market.
        capital: The run's starting capital, C₀.

    Returns:
        ``Y=<y>: capacity`` for each Y: C₀ × (μ / (Y × D))², or 0 when μ isn't above 0.
        Empty when the run has no periods or no fill pays impact.
    """
    if not run.returns or not (d := drag(run, m, capital)):
        return {}
    bills = run.bills or [0.0] * len(run.returns)  # over bills, as the capital efficiency is
    mu = statistics.fmean(map(operator.sub, run.returns, bills))
    return {f"Y={y:g}: capacity": Estimate(capital * (max(mu, 0.0) / (y * d)) ** 2)
            for y in YS}  # fmt: skip
