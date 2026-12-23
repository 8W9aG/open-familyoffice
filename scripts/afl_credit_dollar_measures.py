"""The measures of the paper on ``sports-weekly-afl-credit-dollar-hrp`` (#3997).

The generic measures are in ``flb_margin_free_equal_measures``, such as a summary and the
deflated Sharpe ratio. This module replays the portfolio's weekly weights from the sleeves'
recorded returns. It also finds the spells in which a rule gives a sleeve no weight. No
function here reads a file or a store.
``scripts/afl_credit_dollar_study.py`` reads the record and calls them.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

import numpy as np

from open_familyoffice import portfolio_weights
from open_familyoffice.schedule import due

# The record keeps 7 decimals. A sleeve in bills can then differ from them by a rounding error,
# and by a day's change in the bill rate. A smaller gap than this counts as no position.
IDLE = 2e-5
MONTHS = 12  # a year's months, for a monthly Sharpe ratio

# A weighting at one rebalance: from the row's index to each sleeve's weight.
Rule = Callable[[int], dict[str, float]]


@dataclass(frozen=True)
class Replay:
    """A replay of a weighting on recorded sleeves, before the cost of moving money.

    Attributes:
        returns: The book's return on each date.
        path: Each sleeve's weight at the start of each date, with the drift.
        rebalances: The index of each date on which the weights were set.
    """

    returns: list[float]
    path: dict[str, list[float]]
    rebalances: list[int]


def own_dates(returns: Sequence[float], times: Sequence[datetime],
              hours: Collection[int] = ()) -> list[bool]:  # fmt: skip
    """The dates of the calendar that are a sleeve's own.

    The harness gives a sleeve a return of exactly 0 on a date that is not its own. A fund
    can also have an unchanged price on its own date, so its closing hours tell the two apart.

    Args:
        returns: The sleeve's recorded returns.
        times: The calendar.
        hours: The UTC hours at which only this sleeve closes, or none.

    Returns:
        True on each of the sleeve's own dates.
    """
    return [r != 0.0 or t.hour in hours for r, t in zip(returns, times, strict=True)]


def own_excess(returns: Sequence[float], bills: Sequence[float],
               own: Sequence[bool]) -> list[float]:  # fmt: skip
    """A sleeve's excess returns, as the harness gives them to the weighting rule.

    A sleeve's return on its own date covers the dates since its last one. So the bill
    return that is taken from it covers them too.

    Args:
        returns: The sleeve's recorded returns.
        bills: The bill return of each date.
        own: The sleeve's own dates, from :func:`own_dates`.

    Returns:
        The excess returns: 0 on a date that is not the sleeve's own, and on a date with
        no position.
    """
    out, grown = [], 1.0
    for r, b, mine in zip(returns, bills, own, strict=True):
        grown *= 1 + b
        gap = r - (grown - 1) if mine else 0.0
        out.append(gap if abs(gap) > IDLE else 0.0)
        if mine:
            grown = 1.0
    return out


def windowed(rule: str, excess: Mapping[str, Sequence[float]], window: int) -> Rule:
    """The harness's own windowed weighting, on the sleeves' past excess returns.

    Args:
        rule: A windowed rule of ``portfolio_weights``, such as ``"hrp"``.
        excess: Each sleeve's excess returns, from :func:`own_excess`.
        window: The returns in each fit.

    Returns:
        The weighting. It gives equal weights until the window has filled.
    """
    equal = {n: 1 / len(excess) for n in excess}
    return lambda i: portfolio_weights.from_returns(
        rule, equal, {n: x[:i] for n, x in excess.items()}, window)  # fmt: skip


def inverse_variance(excess: Mapping[str, Sequence[float]], window: int) -> Rule:
    """Inverse-variance weights on the same windows as :func:`windowed`, with no clustering.

    Args:
        excess: Each sleeve's excess returns, from :func:`own_excess`.
        window: The returns in each fit.

    Returns:
        The weighting, with the harness's fallbacks: equal weights until the window has
        filled or when no sleeve varies, and 0 for one sleeve that doesn't vary.
    """
    equal = {n: 1 / len(excess) for n in excess}

    def rule(i: int) -> dict[str, float]:
        """The weights at one rebalance.

        Args:
            i: The row's index.

        Returns:
            Each sleeve's weight.
        """
        if i < window:
            return equal
        var = {n: float(np.var(x[i - window : i])) for n, x in excess.items()}
        inv = {n: 1 / v if v > 0 else 0.0 for n, v in var.items()}
        total = sum(inv.values())
        return {n: v / total for n, v in inv.items()} if total > 0 else equal

    return rule


def at_work(excess: Mapping[str, Sequence[float]], working: Mapping[str, Sequence[bool]],
            rates: Mapping[str, float], *, last: int, least: int) -> Rule:  # fmt: skip
    """Inverse-variance weights that read a sleeve only on the dates it held a position.

    This is a diagnostic of the paper, not a rule of the harness. A sleeve's variance is that of
    its last ``last`` excess returns with a position, times such dates in a year of work. So a
    sleeve that waits in bills keeps its place, and its share stays in bills with it. A sleeve with
    fewer than ``least`` such returns has no weight yet.

    Args:
        excess: Each sleeve's excess returns, from :func:`own_excess`.
        working: True on each sleeve's own dates with a position, even if the price didn't move.
        rates: Each sleeve's dates with a position in a year of work.
        last: The most returns that a variance reads.
        least: The fewest returns that a sleeve needs before it gets a weight.

    Returns:
        The weighting. It gives equal weights until one sleeve has enough returns.
    """
    equal = {n: 1 / len(excess) for n in excess}
    held = {n: [i for i, w in enumerate(ws) if w] for n, ws in working.items()}

    def rule(i: int) -> dict[str, float]:
        """The weights at one rebalance.

        Args:
            i: The row's index.

        Returns:
            Each sleeve's weight.
        """
        inv = {}
        for n, xs in excess.items():
            past = held[n][: int(np.searchsorted(held[n], i))][-last:]
            inv[n] = (1 / (statistics.pvariance([xs[k] for k in past]) * rates[n])
                      if len(past) >= least else 0.0)  # fmt: skip
        total = sum(inv.values())
        return {n: v / total for n, v in inv.items()} if total > 0 else equal

    return rule


def replay(sleeves: Mapping[str, Sequence[float]], times: Sequence[datetime], rule: Rule,
           horizon: str = "weekly") -> Replay:  # fmt: skip
    """Run a weighting on the sleeves as the harness does, with no cost of moving money.

    Args:
        sleeves: Each sleeve's recorded returns.
        times: The calendar.
        rule: The weighting. It reads only rows before the index that it gets.
        horizon: How often the weights are set.

    Returns:
        The replay. Between rebalances, the sleeves drift.
    """
    names = list(sleeves)
    path: dict[str, list[float]] = {n: [] for n in names}
    returns, rebalances = [], []
    values, last = dict.fromkeys(names, 1 / len(names)), None
    for i, t in enumerate(times):
        if due(last, horizon, t):
            total = sum(values.values())
            values, last = {n: total * w for n, w in rule(i).items()}, t
            rebalances.append(i)
        total = sum(values.values())
        for n in names:
            path[n].append(values[n] / total)
        values = {n: v * (1 + sleeves[n][i]) for n, v in values.items()}
        returns.append(sum(values.values()) / total - 1)
    return Replay(returns, path, rebalances)


def zero_spells(path: Sequence[float], rebalances: Sequence[int], start: int) -> list[list[int]]:
    """The runs of rebalances at which a sleeve got no weight.

    Args:
        path: The sleeve's weight at the start of each date.
        rebalances: The index of each rebalance.
        start: The first index to read, such as the first full window.

    Returns:
        ``[first date's index, the index after the last date, rebalances]`` of each run.
    """
    out: list[list[int]] = []
    ends = [*rebalances[1:], len(path)]
    before = False
    for at, end in zip(rebalances, ends, strict=True):
        zero = at >= start and path[at] == 0.0
        if zero and before:
            out[-1][1], out[-1][2] = end, out[-1][2] + 1
        elif zero:
            out.append([at, end, 1])
        before = zero
    return out


def parts(path: Mapping[str, Sequence[float]], sleeves: Mapping[str, Sequence[float]],
          bills: Sequence[float], keep: Sequence[int]) -> dict[str, float]:  # fmt: skip
    """Each sleeve's sum of weight times return over the bills, on some of the dates.

    Args:
        path: Each sleeve's weight at the start of each date.
        sleeves: Each sleeve's returns.
        bills: The bill returns.
        keep: The indices of the dates to sum.

    Returns:
        Each sleeve's part of the book's summed excess return.
    """
    return {n: sum(path[n][i] * (x[i] - bills[i]) for i in keep) for n, x in sleeves.items()}


def monthly(returns: Sequence[float], times: Sequence[datetime]) -> list[float]:
    """The compounded return of each calendar month.

    Args:
        returns: Each date's return.
        times: The dates.

    Returns:
        The months' returns, in order.
    """
    out: dict[tuple[int, int], float] = {}
    for r, t in zip(returns, times, strict=True):
        key = (t.year, t.month)
        out[key] = (1 + out.get(key, 0.0)) * (1 + r) - 1
    return list(out.values())


def monthly_sharpe(returns: Sequence[float], bills: Sequence[float],
                   times: Sequence[datetime]) -> float:  # fmt: skip
    """The Sharpe ratio over the bills on monthly returns, a year.

    Args:
        returns: Each date's return.
        bills: Each date's bill return.
        times: The dates.

    Returns:
        The mean monthly excess return over its standard deviation, times √12.
    """
    x = [r - b for r, b in zip(monthly(returns, times), monthly(bills, times), strict=True)]
    return statistics.fmean(x) / statistics.stdev(x) * math.sqrt(MONTHS)
