"""Rank correlations of strategies' metrics with their later results, by resampling (#4412).

``scripts/metric_trial_study.py`` runs these over the checks of the paper
``papers/metrics-after-publication``. Each metric is turned so that the side that investors
usually prefer is high. Whole groups of strategies are resampled, because strategies on one
market aren't independent. StepM controls the family-wise error over the seven metrics.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.stats import rankdata

from open_familyoffice.evaluation.stats.selection import stepm

SEED = 4412  # the issue's number, fixed before any result was read
REPS = 4999  # bootstrap samples for each interval and each StepM
ALPHA = 0.05  # the family-wise error, and one less the intervals' coverage
SCREEN = 0.5  # Huang's screen: the least Sharpe ratio before the date
LEAST = 5  # the fewest strategies of a market that a rank inside it is taken from
# Each metric, with +1 when its usually preferred side is high and −1 when it is low.
METRICS = {"sharpe": 1, "sortino": 1, "drawdown": -1, "time_in_market": 1,
           "holding_days": 1, "turnover": -1, "cost_drag": -1}  # fmt: skip
OUTCOMES = {"sharpe": 1, "drawdown": -1}  # after the date, turned so that high is good

Line = dict[str, Any]
# How strategies are grouped for the resampling. The first is the main one.
GROUPINGS: dict[str, Callable[[Mapping[str, Any]], str]] = {
    "market and horizon": lambda u: f"{u['market']} {u['horizon']}",
    "family": lambda u: str(u["family"]),
    "market": lambda u: str(u["market"]),
}
MAIN = "market and horizon"


@dataclass(frozen=True)
class Table:
    """The strategies as arrays, one row a strategy.

    Attributes:
        x: Each metric, turned so that the preferred side is high. NaN where missing.
        y: Each outcome, turned so that high is good.
        passed: Whether the strategy passes the screen.
        market: Each strategy's market, as a number.
        group: Each strategy's group for the resampling, as a number from 0.
    """

    x: np.ndarray
    y: np.ndarray
    passed: np.ndarray
    market: np.ndarray
    group: np.ndarray

    def take(self, rows: np.ndarray) -> Table:
        """The table of some rows, which can repeat.

        Args:
            rows: The rows' indexes, or a mask.

        Returns:
            Their table.
        """
        return Table(self.x[rows], self.y[rows], self.passed[rows], self.market[rows],
                     self.group[rows])  # fmt: skip


def table(units: Sequence[Line], grouping: str = MAIN, screen: str = "sharpe") -> Table:
    """The strategies' lines as arrays.

    Args:
        units: The lines.
        grouping: One of ``GROUPINGS``.
        screen: "sharpe" to screen on the ratio over the bills, or "raw_sharpe" on the
            record's own ratio, with no bills taken off.

    Returns:
        The table.
    """
    x = [[np.nan if u["metrics"][m] is None else sign * u["metrics"][m]
          for m, sign in METRICS.items()] for u in units]  # fmt: skip
    y = [[sign * u["after"][o] for o, sign in OUTCOMES.items()] for u in units]
    ratio = [u["metrics"]["sharpe"] if screen == "sharpe" else u[screen] for u in units]
    codes = [np.unique([name(u) for u in units], return_inverse=True)[1]
             for name in (GROUPINGS["market"], GROUPINGS[grouping])]  # fmt: skip
    return Table(np.array(x, float), np.array(y, float), np.array(ratio) >= SCREEN, *codes)


def scores(values: np.ndarray) -> np.ndarray:
    """The ranks of each column, with ties shared, scaled to mean 0 and variance 1.

    Args:
        values: One row a strategy.

    Returns:
        The scaled ranks. The mean product of two columns is Spearman's correlation. A
        column that doesn't vary is NaN.
    """
    ranks = rankdata(values, axis=0)
    spread = ranks.std(axis=0)
    scaled: np.ndarray = (ranks - ranks.mean(axis=0)) / np.where(spread == 0, np.nan, spread)
    return scaled


def products(t: Table, metric: int, within: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Each strategy's product of a metric's scaled rank with each outcome's.

    Args:
        t: The table.
        metric: The metric's column.
        within: Whether to rank inside each market. A market with under ``LEAST`` strategies,
            or with a metric or an outcome that doesn't vary, is then left out.

    Returns:
        The rows that have the metric, and their products, one column an outcome.
    """
    rows = np.flatnonzero(~np.isnan(t.x[:, metric]))
    pools = [rows]
    if within:
        market = t.market[rows]
        pools = [rows[market == m] for m in np.unique(market)]
        pools = [p for p in pools if len(p) >= LEAST]
    found = [(p, scores(t.x[p, metric][:, None]) * scores(t.y[p])) for p in pools]
    if within:
        found = [(p, z) for p, z in found if not np.isnan(z).any()]
    if not found:
        return rows[:0], np.empty((0, t.y.shape[1]))
    return np.concatenate([p for p, _ in found]), np.concatenate([z for _, z in found])


def correlations(t: Table, within: bool = False) -> np.ndarray:
    """Spearman's correlation of each metric with each outcome.

    Args:
        t: The table.
        within: Whether to rank inside each market (:func:`products`).

    Returns:
        One row a metric and one column an outcome. NaN where a side doesn't vary.
    """
    out = np.full((t.x.shape[1], t.y.shape[1]), np.nan)
    for k in range(len(out)):
        rows, z = products(t, k, within)
        if len(rows):
            out[k] = z.mean(axis=0)
    return out


def three(t: Table, within: bool = False) -> np.ndarray:
    """The correlations over every strategy, inside the screen, and the second less the first.

    Args:
        t: The table.
        within: Whether to rank inside each market.

    Returns:
        The three, stacked in that order.
    """
    every, inside = correlations(t, within), correlations(t.take(t.passed), within)
    return np.stack([every, inside, inside - every])


def intervals(t: Table, within: bool = False, reps: int = REPS) -> np.ndarray:
    """The 95% percentile intervals of :func:`three` when whole groups are resampled.

    Each sample draws as many groups as there are, with replacement, and ranks again.

    Args:
        t: The table.
        within: Whether to rank inside each market.
        reps: The number of samples.

    Returns:
        The lower ends, then the upper ends.
    """
    members = [np.flatnonzero(t.group == g) for g in range(t.group.max() + 1)]
    rng = np.random.default_rng(SEED)
    draws = np.stack([
        three(t.take(np.concatenate([members[g] for g in rng.integers(len(members),
                                                                     size=len(members))])), within)
        for _ in range(reps)])  # fmt: skip
    ends: np.ndarray = np.nanquantile(draws, [ALPHA / 2, 1 - ALPHA / 2], axis=0)
    return ends


def shares(t: Table, outcome: int) -> np.ndarray:
    """Each group's share of each metric's correlation, so that a row's mean is the correlation.

    Args:
        t: The table.
        outcome: The outcome's column.

    Returns:
        One row a metric and one column a group that has a strategy.
    """
    groups, place = np.unique(t.group, return_inverse=True)
    out = []
    for k in range(t.x.shape[1]):
        rows, z = products(t, k)
        sums = np.bincount(place[rows], weights=z[:, outcome], minlength=len(groups))
        out.append(sums * len(groups) / len(rows))
    return np.array(out)


def adjusted(rows: np.ndarray, reps: int = REPS) -> list[float]:
    """The least family-wise error at which StepM finds each row's mean isn't 0, to 0.001.

    StepM tests one side. So it gets each row and its negative, as one family of hypotheses.

    Args:
        rows: One row a metric and one column a group.
        reps: The number of bootstrap samples.

    Returns:
        One adjusted p-value a row, or 1.0 when StepM rejects at no level under 1.
    """
    both = np.vstack([rows, -rows]).tolist()
    # A two-sided test: a metric counts when its row or its negative beats a benchmark of 0.
    zero = [0.0] * rows.shape[1]
    found = [1.0] * len(rows)

    def search(low: int, high: int, left: set[int]) -> None:
        """Bisect the levels, in thousandths, for the rows whose least level is between two.

        Args:
            low: A level that rejects none of ``left``.
            high: A level that rejects all of ``left``.
            left: The rows.
        """
        if not left or high - low == 1:
            for k in left:
                found[k] = high / 1000
            return
        middle = (low + high) // 2
        early = rejected(middle) & left
        search(low, middle, early)
        search(middle, high, left - early)

    def rejected(level: int) -> set[int]:
        """The rows that StepM rejects at a level, on either side.

        Args:
            level: The family-wise error, in thousandths.

        Returns:
            The rows.
        """
        hits = stepm(both, zero, level / 1000, 1, 0, reps=reps, seed=SEED)
        return {k % len(rows) for k in hits}

    search(0, 999, rejected(999))
    return found


def cell(units: Sequence[Line], check: str, grouping: str = MAIN, within: bool = False,
         screen: str = "sharpe", reps: int = REPS) -> list[Line]:  # fmt: skip
    """Every correlation of one check, with its interval and its adjusted p-value.

    Args:
        units: The strategies' lines.
        check: The check's name, for the results.
        grouping: One of ``GROUPINGS``.
        within: Whether to rank inside each market. Then there is no adjusted p-value.
        screen: The ratio to screen on (:func:`table`).
        reps: The number of bootstrap samples.

    Returns:
        One line for each pool, outcome and metric. The pool is "all", "screen" or
        "difference".
    """
    t = table(units, grouping, screen)
    point, (low, high) = three(t, within), intervals(t, within, reps)
    pools = {"all": t, "screen": t.take(t.passed)}
    lines = []
    for i, pool in enumerate(("all", "screen", "difference")):
        for j, outcome in enumerate(OUTCOMES):
            tested = pool in pools and not within
            p = adjusted(shares(pools[pool], j), reps) if tested else None
            for k, metric in enumerate(METRICS):
                lines.append({"experiment": "correlation", "check": check, "grouping": grouping,
                              "pool": pool, "outcome": outcome, "metric": metric,
                              "rho": float(point[i, k, j]), "low": float(low[i, k, j]),
                              "high": float(high[i, k, j]),
                              "p_adjusted": p[k] if p else None,
                              "units": int((~np.isnan(pools.get(pool, t).x[:, k])).sum()),
                              "groups": len(np.unique(pools.get(pool, t).group))})  # fmt: skip
    return lines


def group_part(values: np.ndarray, group: np.ndarray) -> float:
    """The share of a variable's variance that its groups share (the intraclass correlation).

    Args:
        values: One value a strategy.
        group: Each strategy's group, as a number from 0.

    Returns:
        The one-way analysis of variance's estimate, from 0 to 1.
    """
    counts = np.bincount(group)
    counts, n = counts[counts > 0], len(values)
    _, place = np.unique(group, return_inverse=True)
    means = np.bincount(place, weights=values) / counts
    between = float(np.sum(counts * (means - values.mean()) ** 2)) / (len(counts) - 1)
    inside = float(np.sum((values - means[place]) ** 2)) / (n - len(counts))
    size = (n - float(np.sum(counts**2)) / n) / (len(counts) - 1)
    spread = max((between - inside) / size, 0.0)
    return spread / (spread + inside)
