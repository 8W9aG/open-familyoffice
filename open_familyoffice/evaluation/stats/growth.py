"""A strategy's mean return and its time-average growth rate, each with its error (#451).

One account that compounds earns the time average, not the average across accounts
(``docs/literature/skin-in-the-game.md``). Its growth rate is the mean log return, the mean of
log(1 + r) a period. Kelly sizing maximises it too (``docs/literature/kelly-criterion.md``).
The arithmetic mean is above it by the volatility drag, about σ²/2 a period. A series that
alternates +50% and −40% has a mean of +5% a period, but it loses about 5.3% a period.

Each error is the Newey–West standard error of a mean, √(LRV / n)
(:func:`metrics.long_run_variance`), so it allows for dependent returns.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats.metrics import long_run_variance


def _mean(values: Sequence[float], lags: int, name: str) -> Estimate:
    """A mean, with its Newey–West standard error.

    Args:
        values: The series, in time order, at least 2.
        lags: The Newey–West lags, from 0 to n − 1.
        name: What the mean is, for the error message.

    Returns:
        The mean and its error.

    Raises:
        ValueError: There are fewer than 2 values, or ``lags`` is out of range.
    """
    n = len(values)
    if n < 2:
        raise ValueError(f"{n} return(s): the {name}'s error needs at least 2")
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    error = math.sqrt(max(long_run_variance(values, lags), 0.0) / n)
    return Estimate(math.fsum(values) / n, error)


def mean_return(values: Sequence[float], lags: int) -> Estimate:
    """The arithmetic mean return a period, with its Newey–West error.

    Args:
        values: The returns, at least 2.
        lags: The Newey–West lags, from 0 to n − 1.

    Returns:
        The mean and its error.

    Examples:
        >>> round(mean_return([0.5, -0.4], 0).value, 4)
        0.05
    """
    return _mean(values, lags, "mean return")


def growth_rate(values: Sequence[float], lags: int) -> Estimate:
    """The time-average growth rate: the mean of log(1 + r) a period, with its error.

    Args:
        values: The returns, at least 2.
        lags: The Newey–West lags, from 0 to n − 1.

    Returns:
        The mean log return and its error.

    Raises:
        ValueError: A return is at or below −100%. That is ruin, whose log has no value.

    Examples:
        >>> round(growth_rate([0.5, -0.4], 0).value, 4)
        -0.0527
    """
    ruined = [r for r in values if r <= -1]
    if ruined:
        raise ValueError(f"a return of {ruined[0]:.0%} is ruin: its log has no value")
    return _mean([math.log1p(r) for r in values], lags, "growth rate")
