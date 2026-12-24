"""The size and the spread of a climb's search, which deflate its pool's verdict (#3485).

A climb scores hundreds of candidate pools on one history, and keeps the best. So the best
Sharpe ratio is high by luck alone. The deflated Sharpe ratio corrects for that, from the
number of trials and the variance of their Sharpe ratios (``metrics.dsr``). The rule is S7 in
``docs/soundness.md`` §6: a climbed pool counts every trial of its climb.

The ledger with those trials stays on one machine. So the pool's spec states the two numbers
(:mod:`pooling.pool_spec`), and its evaluation reads them there.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # the portfolio's spec reads neither
    from open_familyoffice.evaluation.verdict import Case
    from open_familyoffice.pooling.pool_spec import PoolSpec

YEAR = 365.25 * 86400  # the seconds of a year, to count a calendar's periods a year


@dataclass(frozen=True)
class Search:
    """Every candidate pool that a climb scored.

    Attributes:
        trials: The number of candidate pools.
        mean: The mean of their Sharpe ratios, a year.
        variance: The variance of their Sharpe ratios, a year.
    """

    trials: int
    mean: float
    variance: float


def found(sharpes: Sequence[float], per_year: float) -> Search:
    """The search, from each candidate pool's Sharpe ratio.

    Args:
        sharpes: Each candidate pool's Sharpe ratio, per calendar day.
        per_year: The calendar's days a year.

    Returns:
        The search, in figures a year. Fewer than two trials have no variance.
    """
    yearly = [s * math.sqrt(per_year) for s in sharpes]
    return Search(len(yearly), statistics.fmean(yearly) if yearly else 0.0,
                  statistics.variance(yearly) if len(yearly) > 1 else 0.0)  # fmt: skip


def joined(parts: Iterable[Search]) -> Search:
    """One search from several, such as the climbs at each cap on capital use.

    Args:
        parts: The searches.

    Returns:
        The search over all of their trials. Its variance is that of the joined trials.
    """
    kept = [p for p in parts if p.trials]
    n = sum(p.trials for p in kept)
    if not n:
        return Search(0, 0.0, 0.0)
    mean = sum(p.trials * p.mean for p in kept) / n
    squares = sum((p.trials - 1) * p.variance + p.trials * (p.mean - mean) ** 2 for p in kept)
    return Search(n, mean, squares / (n - 1) if n > 1 else 0.0)


def per_period(variance: float, times: Sequence[str]) -> float:
    """A variance of Sharpe ratios a year, on a calendar's own periods.

    Args:
        variance: The variance of the Sharpe ratios a year.
        times: The calendar's times, ISO 8601, in order.

    Returns:
        The variance of the Sharpe ratios per period. A Sharpe ratio a year is the one per
        period times the square root of the periods a year, so the variance divides by them.
    """
    ends = [datetime.fromisoformat(t) for t in (times[0], times[-1])]
    span = (ends[1] - ends[0]).total_seconds() / YEAR
    return variance * span / (len(times) - 1) if span > 0 else variance


def deflated(case: Case, spec: PoolSpec | None, times: Sequence[str]) -> Case:
    """The portfolio's case, which counts the search that found its pool.

    Args:
        case: The case, with the portfolio's returns as its one row.
        spec: The portfolio's ``pool`` block, or None.
        times: The portfolio's calendar.

    Returns:
        The case with the search's trials and their variance per period. It is the same case
        for a portfolio that states no search.
    """
    if spec is None or spec.trials < 2:
        return case
    return replace(case, trials=spec.trials, variance=per_period(spec.variance, times))
