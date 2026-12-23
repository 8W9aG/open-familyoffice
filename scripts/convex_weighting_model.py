"""The rules, the runs and the measures of the study of portfolio weightings (#3784).

``scripts/convex_weighting_study.py`` reads the records and calls these pure functions.
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from pathlib import Path

import numpy as np

from open_familyoffice import portfolio_weights as pw
from open_familyoffice.sizing.convex import cost_aware_weights

WINDOW = 252  # the days of returns that a rule reads
COST = 0.001  # the main cost
AVERSION = 5.0  # the risk aversion of the convex rules
SPREAD = 21  # the days over which a convex rule spreads a trade's cost
CAP = 1.5  # the capped rule's most weight, as a multiple of an equal share
BUFFER = 0.25  # the buffered rule's band, the registry's usual ``buffer``
IDLE = 1e-6  # a daily return over bills below this is the rounding of the record
YEAR = 365.25

# The returns before a rebalance and the weights held now, to the new weights.
Rule = Callable[[np.ndarray, np.ndarray], np.ndarray]
Fit = Callable[[np.ndarray], np.ndarray]  # the returns before a rebalance, to a result


@dataclass(frozen=True)
class Book:
    """One portfolio's strategies, a row a day.

    Attributes:
        id: The portfolio's id.
        days: The days, as ``YYYY-MM-DD``.
        excess: Each strategy's return over bills, of shape ``(days, strategies)``.
    """

    id: str
    days: tuple[str, ...]
    excess: np.ndarray


def by_day(times: Sequence[str], returns: Mapping[str, Sequence[float]],
           bills: Sequence[float]) -> tuple[tuple[str, ...], np.ndarray]:  # fmt: skip
    """Each strategy's return over bills on each day, from the periods of a record.

    Args:
        times: The time of each period, in order.
        returns: Each strategy's returns, one a period.
        bills: The bill return of each period.

    Returns:
        The days, and the returns over bills, one column a strategy.
    """
    days = [t[:10] for t in times]
    firsts = [0] + [i for i in range(1, len(days)) if days[i] != days[i - 1]]
    gross = 1.0 + np.column_stack([*returns.values(), bills])
    grown = np.multiply.reduceat(gross, firsts, axis=0)
    excess = grown[:, :-1] - grown[:, -1:]
    excess[np.abs(excess) < IDLE] = 0.0
    return tuple(days[i] for i in firsts), excess


def read_books(folder: Path) -> list[Book]:
    """The portfolios with two or more strategies, one for each set of strategies.

    Args:
        folder: The folder of the records.

    Returns:
        The books, by id. Of the portfolios that hold the same strategies, it keeps the first.
    """
    found: dict[frozenset[str], Book] = {}
    for path in sorted(folder.glob("*.json")):
        record = json.loads(path.read_text())
        members = record.get("members", {})
        if "portfolio" not in record or len(members) < 2 or frozenset(members) in found:
            continue
        times = [row[0] for row in record["series"]]
        found[frozenset(members)] = Book(path.stem, *by_day(times, members, record["bills"]))
    return list(found.values())


def equal(past: np.ndarray, _held: np.ndarray) -> np.ndarray:
    """The same weight for each strategy.

    Args:
        past: The returns before the rebalance.
        _held: Unused.

    Returns:
        The weights.
    """
    return np.full(past.shape[1], 1.0 / past.shape[1])


def plain(fit: Fit) -> Rule:
    """A rule of the registry, which reads only the past returns.

    Args:
        fit: The rule.

    Returns:
        The rule, for this study.
    """
    return lambda past, _held: fit(past)


def once(fit: Fit) -> Fit:
    """A function of a window of returns that computes each window once, and keeps the result.

    Many runs of a book read the same covariances and the registry's minimum-variance weights.

    Args:
        fit: The function.

    Returns:
        The same function, with a memory.
    """
    known: dict[bytes, np.ndarray] = {}

    def solve(past: np.ndarray) -> np.ndarray:
        """The function's result on one window.

        Args:
            past: The returns before the rebalance.

        Returns:
            The result.
        """
        key = hashlib.sha256(past.tobytes()).digest()
        if key not in known:
            known[key] = fit(past)
        return known[key]

    return solve


def buffered(past: np.ndarray, held: np.ndarray, *,
             fit: Fit) -> np.ndarray:  # fmt: skip
    """Shrunk minimum variance, which keeps the held weights that are near their targets.

    Args:
        past: The returns before the rebalance.
        held: The weights held now.
        fit: The registry's minimum-variance rule.

    Returns:
        The weights. The book moves to the targets when any is outside its band.
    """
    target = fit(past)
    near = np.all(np.abs(held - target) <= BUFFER * target)
    return held if near else target


def shrunk_means(past: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """Each strategy's mean return, shrunk as Jorion (1986) does.

    The target is the mean return of the minimum-variance portfolio.

    Args:
        past: The returns before the rebalance.
        cov: Their shrunk covariance matrix.

    Returns:
        The shrunk means, a day.
    """
    t, k = past.shape
    mean = past.mean(axis=0)
    inverse = np.linalg.pinv(cov)
    ones = np.ones(k)
    target = float(ones @ inverse @ mean / (ones @ inverse @ ones))
    gap = mean - target
    share = (k + 2) / (k + 2 + t * float(gap @ inverse @ gap))
    out: np.ndarray = share * target + (1.0 - share) * mean
    return out


def convex(past: np.ndarray, held: np.ndarray, *, cost: float, spread_of: Fit,
           views: bool = False, cap: float | None = None) -> np.ndarray:  # fmt: skip
    """The cost-aware convex rule on the shrunk covariance.

    Args:
        past: The returns before the rebalance.
        held: The weights held now. Zeros mean a book with no weights yet, whose first
            weights are free.
        cost: The cost of a trade in the objective, as a share of the money moved.
        spread_of: The shrunk covariance of a window (``portfolio_weights.ledoit_wolf_cc``).
        views: Whether the objective reads the shrunk means.
        cap: The most weight, as a multiple of an equal share, or None for no cap.

    Returns:
        The weights.
    """
    k = past.shape[1]
    cov = spread_of(past)
    mean = shrunk_means(past, cov) if views else None
    charge = np.full(k, cost / SPREAD if held.any() else 0.0)
    upper = 1.0 if cap is None else min(1.0, cap / k)
    return cost_aware_weights(AVERSION * cov, held, charge, mean=mean, upper=upper)


def rules(cost: float, fit: Fit, spread_of: Fit) -> dict[str, Rule]:
    """The rules at one cost of a trade.

    Args:
        cost: The cost, as a share of the money moved.
        fit: The registry's minimum-variance rule.
        spread_of: The shrunk covariance of a window.

    Returns:
        The rules, by name.
    """
    ours = partial(convex, spread_of=spread_of)
    return {
        "equal": equal,
        "inverse_volatility": plain(pw.inverse_volatility_weights),
        "hrp": plain(pw.hrp_weights),
        "shrunk_min_variance": plain(fit),
        "min_variance_buffer": partial(buffered, fit=fit),
        "min_variance_exact": partial(ours, cost=0.0),
        "min_variance_cost": partial(ours, cost=cost),
        "min_variance_cost_cap": partial(ours, cost=cost, cap=CAP),
        "mean_variance_cost": partial(ours, cost=cost, views=True),
    }


@dataclass(frozen=True)
class Run:
    """One rule's run on one book.

    Attributes:
        gross: The book's return over bills on each day, before the costs of its trades.
        traded: The sum of the absolute changes of weight on each day.
    """

    gross: np.ndarray
    traded: np.ndarray


def moving(excess: np.ndarray) -> np.ndarray:
    """Whether each strategy's returns vary in the window before each day.

    Args:
        excess: The returns over bills.

    Returns:
        The flags, of the shape of ``excess``. They are False before the first full window.
    """
    changed = np.zeros(excess.shape, int)
    changed[1:] = np.cumsum(excess[1:] != excess[:-1], axis=0)
    out = np.zeros(excess.shape, bool)
    # The window of day d is the rows d - WINDOW to d - 1, so its changes start a row later.
    out[WINDOW:] = changed[WINDOW - 1 : -1] > changed[:-WINDOW]
    return out


def first_day(active: np.ndarray) -> int | None:
    """The first day with a full window in which two or more strategies were active.

    Args:
        active: Whether each strategy's returns vary in each window (:func:`moving`).

    Returns:
        The day's row, or None when there is none.
    """
    ready = np.flatnonzero(active.sum(axis=1) >= 2)
    return int(ready[0]) if len(ready) else None


def follow(excess: np.ndarray, moves: np.ndarray, due: np.ndarray, start: int,
           rule: Rule) -> Run:  # fmt: skip
    """Run one rule from ``start``, with weights that drift between the rebalances.

    A strategy with no spread in the window gets 0, as in the registry's windowed rules. The
    equal rule is the exception: it holds every strategy, as the registry's does.

    Args:
        excess: The returns over bills.
        moves: Whether each strategy's returns vary in each window (:func:`moving`).
        due: Whether each day has a rebalance.
        start: The first day of the run.
        rule: The rule.

    Returns:
        The run. The first weights are not a trade.
    """
    days, k = excess.shape
    held, gross, traded = np.zeros(k), np.zeros(days - start), np.zeros(days - start)
    for i, day in enumerate(range(start, days)):
        if due[day] or not i:
            past = excess[day - WINDOW : day]
            active = np.full(k, True) if rule is equal else moves[day]
            target = np.zeros(k)
            if active.any():
                target[active] = rule(past[:, active], held[active])
            else:
                target[:] = 1.0 / k
            traded[i] = float(np.abs(target - held).sum()) if i else 0.0
            held = target
        gross[i] = float(held @ excess[day])
        held = held * (1.0 + excess[day]) / (1.0 + gross[i])
    return Run(gross, traded)


def measured(path: Run, cost: float, years: float) -> dict[str, float]:
    """The measures of a run, after the costs of its trades.

    Args:
        path: The run.
        cost: The cost of a trade, as a share of the money moved.
        years: The length of the run in years.

    Returns:
        The Sharpe ratio over bills, the volatility, the turnover and the cost, each a year,
        and the maximum drawdown of the returns over bills.
    """
    net = path.gross - cost * path.traded
    a_year = len(net) / years
    wealth = np.cumprod(1.0 + net)
    peak = np.maximum.accumulate(np.maximum(wealth, 1.0))
    turnover = float(path.traded.sum()) / years
    return {"sharpe": float(net.mean() / net.std() * math.sqrt(a_year)),
            "volatility": float(net.std() * math.sqrt(a_year)),
            "drawdown": float((1.0 - wealth / peak).max()),
            "turnover": turnover, "cost": cost * turnover}  # fmt: skip


def slack(excess: np.ndarray, moves: np.ndarray, start: int, fit: Fit,
          spread_of: Fit) -> dict[str, float]:  # fmt: skip
    """How far the registry's minimum-variance solver stops above the least variance.

    Args:
        excess: The returns over bills.
        moves: Whether each strategy's returns vary in each window (:func:`moving`).
        start: The first day.
        fit: The registry's minimum-variance rule.
        spread_of: The shrunk covariance of a window.

    Returns:
        The largest excess of variance, as a share of the least, and the share of the
        days where it is above 1%. It reads every fifth day.
    """
    found = []
    for day in range(start, len(excess), 5):
        past = excess[day - WINDOW : day][:, moves[day]]
        if past.shape[1] < 2:
            continue
        cov = spread_of(past)
        ours = fit(past)
        best = cost_aware_weights(cov, ours, np.zeros(len(cov)))
        found.append(float(ours @ cov @ ours / (best @ cov @ best)) - 1.0)
    return {"largest": max(found, default=0.0),
            "above_1pct": sum(f > 0.01 for f in found) / max(len(found), 1)}  # fmt: skip
