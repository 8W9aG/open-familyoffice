"""The regime study's measures (#1532): Sharpe ratios, drawdowns and their tests."""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

import numpy as np

DRAWS = 2000  # bootstrap draws, over strategies and over a strategy's periods
SEED = 1532


def sharpe(returns: Sequence[float], bills: Sequence[float], per_year: float) -> float:
    """The annual Sharpe ratio over bills.

    Args:
        returns: Each period's net return.
        bills: Each period's bill return.
        per_year: Periods a year.

    Returns:
        The ratio, or NaN with fewer than 2 periods or no spread.
    """
    excess = [r - b for r, b in zip(returns, bills, strict=True)]
    if len(excess) < 2:
        return math.nan
    sd = statistics.stdev(excess)
    return statistics.fmean(excess) / sd * math.sqrt(per_year) if sd > 0 else math.nan


def drawdown(returns: Sequence[float]) -> float:
    """The largest fall from a peak of wealth, as a negative share.

    Args:
        returns: Each period's net return.

    Returns:
        The drawdown, 0 when wealth never falls.
    """
    wealth, peak, worst = 1.0, 1.0, 0.0
    for r in returns:
        wealth *= 1 + r
        peak = max(peak, wealth)
        worst = min(worst, wealth / peak - 1)
    return worst


def common(records: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, list[float]]]:
    """Each variant's returns and bills on the periods that every variant has.

    Args:
        records: Each variant's record, with ``series`` and ``bills``.

    Returns:
        Each variant's ``times``, ``returns`` and ``bills`` on the shared periods, in order.
    """
    rows = {}
    for name, rec in records.items():
        bills = rec.get("bills") or [0.0] * len(rec["series"])
        rows[name] = {row[0]: (float(row[1]), float(b))
                      for row, b in zip(rec["series"], bills, strict=True)}  # fmt: skip
    shared = sorted(set.intersection(*(set(r) for r in rows.values()))) if rows else []
    return {name: {"times": shared, "returns": [r[t][0] for t in shared],
                   "bills": [r[t][1] for t in shared]} for name, r in rows.items()}  # fmt: skip


def per_year(times: Sequence[str]) -> float:
    """Periods a year, from the span of the times.

    Args:
        times: ISO times, oldest first, at least 2.

    Returns:
        The count of periods over the years they span.
    """
    span = (datetime.fromisoformat(times[-1]) - datetime.fromisoformat(times[0])).days / 365.25
    return (len(times) - 1) / span if span > 0 else math.nan


def by_decade(times: Sequence[str], a: Sequence[float], b: Sequence[float],
              bills: Sequence[float], rate: float) -> dict[str, float]:  # fmt: skip
    """Sharpe of ``a`` less Sharpe of ``b`` in each calendar decade.

    Args:
        times: The shared times.
        a: One variant's returns.
        b: The other's.
        bills: The bills.
        rate: Periods a year.

    Returns:
        The difference by decade, such as ``2010s``, for each decade with 2 or more periods.
    """
    out = {}
    for decade in sorted({t[:3] for t in times}):
        idx = [i for i, t in enumerate(times) if t[:3] == decade]
        pick = lambda xs, idx=idx: [xs[i] for i in idx]  # noqa: E731
        diff = sharpe(pick(a), pick(bills), rate) - sharpe(pick(b), pick(bills), rate)
        if math.isfinite(diff):
            out[f"{decade}0s"] = diff
    return out


def interval(values: Sequence[float], draws: int = DRAWS, seed: int = SEED) -> tuple[float, float]:
    """A 90% bootstrap interval of the mean, resampling the values.

    Args:
        values: One value per strategy.
        draws: The resamples.
        seed: The random seed.

    Returns:
        The 5th and 95th percentiles of the resampled means.
    """
    rng = random.Random(seed)
    means = sorted(statistics.fmean(rng.choices(values, k=len(values))) for _ in range(draws))
    return means[int(0.05 * draws)], means[int(0.95 * draws) - 1]


def _sharpes(excess: np.ndarray, per_year: float) -> np.ndarray:
    """The annual Sharpe ratio of each row of excess returns.

    Args:
        excess: One row of excess returns per draw.
        per_year: Periods a year.

    Returns:
        Each row's ratio, NaN where the row has no spread.
    """
    sd = excess.std(axis=1, ddof=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sd > 0, excess.mean(axis=1) / sd * math.sqrt(per_year), np.nan)


def paired_p(a: Sequence[float], b: Sequence[float], bills: Sequence[float], rate: float,
             draws: int = DRAWS, seed: int = SEED) -> float:  # fmt: skip
    """The one-sided p-value that ``a``'s Sharpe ratio is no higher than ``b``'s.

    The test is a moving-block bootstrap of the paired periods, in blocks of n^(1/3) periods.
    So it keeps each series' autocorrelation, and the correlation of the two series.

    Args:
        a: One variant's returns.
        b: The other's, on the same periods.
        bills: The bills.
        rate: Periods a year.
        draws: The resamples.
        seed: The random seed.

    Returns:
        The share of draws whose difference is 0 or less, or NaN with fewer than 3 periods.
    """
    n = len(a)
    if n < 3:
        return math.nan
    size = max(1, round(n ** (1 / 3)))
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n - size + 1, size=(draws, -(-n // size)))
    index = (starts[:, :, None] + np.arange(size)).reshape(draws, -1)[:, :n]
    xa, xb = np.asarray(a) - np.asarray(bills), np.asarray(b) - np.asarray(bills)
    diff = _sharpes(xa[index], rate) - _sharpes(xb[index], rate)
    return float(np.mean(~(diff > 0)))
