"""Empirical Bayes shrinkage of many noisy estimates toward their pooled mean (#3787).

Each unit, such as a stock, a team or a bucket of bets, has an estimate with a known sampling
variance. The units' true values are taken as normal around a common mean. The spread of the
true values is estimated from the data by Paule and Mandel's (1982) moment equation. Then each
estimate moves toward the mean, and a noisier one moves further.

A caller stays causal when it passes estimates that read only the past.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

STEPS = 60  # the bisection's halvings: the error is below 1e-18 of the first bracket


@dataclass(frozen=True)
class Pool:
    """The units after shrinkage.

    Attributes:
        mean: The pooled mean, or the one that the caller gave.
        spread: The variance of the units' true values around the mean.
        shrunk: Each unit's shrunk estimate.
        weights: The weight, from 0 to 1, that each unit's own estimate keeps.
        variances: Each shrunk estimate's variance, given the mean and the spread.
    """

    mean: float
    spread: float
    shrunk: np.ndarray
    weights: np.ndarray
    variances: np.ndarray


def _fit(x: np.ndarray, v: np.ndarray, mean: float | None, spread: float) -> tuple[float, float]:
    """The pooled mean at a spread, and the weighted sum of squares around it.

    Args:
        x: The estimates.
        v: Their variances.
        mean: The known mean, or None to pool.
        spread: The variance of the true values.

    Returns:
        The mean and the sum.
    """
    w = 1 / (v + spread)
    centre = float(w @ x / w.sum()) if mean is None else mean
    return centre, float(w @ (x - centre) ** 2)


def shrink(estimates: Sequence[float] | np.ndarray, variances: Sequence[float] | np.ndarray,
           mean: float | None = None) -> Pool:  # fmt: skip
    """Shrink each estimate toward the pooled mean, by its inverse variance.

    Args:
        estimates: One estimate for each unit.
        variances: Each estimate's sampling variance, above 0.
        mean: The units' common mean, when it is known. None estimates it.

    Returns:
        The shrunk estimates.

    Raises:
        ValueError: The inputs differ in length, a variance isn't positive and finite, or there
            are too few units: at least 2, or 1 with a known mean.
    """
    x, v = np.asarray(estimates), np.asarray(variances)
    if len(x) != len(v):
        raise ValueError(f"{len(x)} estimates and {len(v)} variances")
    free = len(x) - (mean is None)
    if free < 1:
        raise ValueError(f"{len(x)} unit(s): too few to shrink")
    if not (np.isfinite(v).all() and (v > 0).all()):
        raise ValueError("each variance must be positive and finite")
    low, high = 0.0, 0.0
    if _fit(x, v, mean, 0.0)[1] > free:
        # The sum falls as the spread rises. At this one it is at most ``free``.
        total = float(((x - (x.mean() if mean is None else mean)) ** 2).sum())
        high = total / free  # pragma: no mutate, equivalent: a wider bracket has the same root
    for _ in range(STEPS):
        middle = (low + high) / 2
        # pragma: no mutate, equivalent: at an exact tie, either end may move to the root
        if _fit(x, v, mean, middle)[1] > free:  # pragma: no mutate
            low = middle
        else:
            high = middle
    centre = _fit(x, v, mean, high)[0]
    weights = high / (high + v)
    return Pool(centre, high, centre + weights * (x - centre), weights, weights * v)


def rates(successes: Sequence[float], trials: Sequence[float]) -> Pool:
    """Shrink each unit's success rate toward the pooled rate.

    A rate's sampling variance is taken at the pooled rate p, as p(1 − p)/n. So a unit with no
    success, or with only successes, still has a variance above 0.

    Args:
        successes: Each unit's successes.
        trials: Each unit's trials, above 0.

    Returns:
        The shrunk rates. When every trial agrees, each rate is the pooled one.

    Raises:
        ValueError: The inputs differ in length, a unit has no trials or more successes than
            trials, or there are fewer than 2 units.
    """
    s, n = np.asarray(successes), np.asarray(trials)
    if len(s) != len(n):
        raise ValueError(f"{len(s)} successes and {len(n)} trials")
    if (n <= 0).any() or (s < 0).any() or (s > n).any():
        raise ValueError("each unit needs trials, and from 0 to that many successes")
    if len(s) < 2:
        raise ValueError(f"{len(s)} unit(s): too few to shrink")
    pooled = float(s.sum() / n.sum())
    if pooled in (0.0, 1.0):
        zero = np.zeros(len(s))
        return Pool(pooled, 0.0, np.full(len(s), pooled), zero, zero)
    return shrink(s / n, pooled * (1 - pooled) / n)
