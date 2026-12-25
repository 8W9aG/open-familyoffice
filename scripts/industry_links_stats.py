"""The statistics of the study of supplier and customer industries (#3887).

``scripts/industry_links_study.py`` uses them. They read arrays, and no file.
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence

import numpy as np

from open_familyoffice.evaluation.stats.bootstrap import circular_batch

YEAR = 12  # the months in a year
BLOCK, DRAWS, SEED = 6, 10_000, 3887
POWER = 2.8  # an effect of 2.8 standard errors is found 80% of the time at the 5% level


def newey_west(
    design: np.ndarray, values: np.ndarray, lags: int = BLOCK
) -> tuple[np.ndarray, np.ndarray]:
    """Regress with standard errors that allow for autocorrelation.

    Args:
        design: One row per month.
        values: The dependent variable.
        lags: The lags of the Newey–West estimator.

    Returns:
        The coefficients and their t-statistics.
    """
    inverse = np.linalg.inv(design.T @ design)
    beta = inverse @ design.T @ values
    score = design * (values - design @ beta)[:, None]
    meat = score.T @ score
    for lag in range(1, lags + 1):
        cross = score[lag:].T @ score[:-lag]
        meat += (1 - lag / (lags + 1)) * (cross + cross.T)
    return beta, beta / np.sqrt(np.diag(inverse @ meat @ inverse))


def two_sided(t: float) -> float:
    """The two-sided p-value of a t-statistic, by the normal distribution.

    Args:
        t: The statistic.

    Returns:
        The p-value.
    """
    return math.erfc(abs(t) / math.sqrt(2))


def holm(p: Sequence[float]) -> list[float]:
    """Adjust p-values for their number by Holm's method.

    Args:
        p: The p-values.

    Returns:
        The adjusted p-values, in the same order.
    """
    out, worst = [0.0] * len(p), 0.0
    for rank, i in enumerate(sorted(range(len(p)), key=p.__getitem__)):
        worst = max(worst, min(1.0, (len(p) - rank) * p[i]))
        out[i] = worst
    return out


def resampled(values: np.ndarray, seed: int = SEED) -> np.ndarray:
    """The yearly means of circular block bootstrap samples.

    Args:
        values: The monthly returns.
        seed: The random seed.

    Returns:
        :data:`DRAWS` means.
    """
    rows = circular_batch(len(values), BLOCK, DRAWS, random.Random(seed))
    return values[rows].mean(axis=1) * YEAR


def measured(spread: np.ndarray, traded: np.ndarray, factors: np.ndarray) -> dict[str, float]:
    """What the study reports of one strategy in one span.

    Args:
        spread: Its monthly returns.
        traded: The units that it traded each month.
        factors: The factors' returns.

    Returns:
        The yearly mean with its interval, the yearly volatility, the Sharpe ratio, the
        t-statistic and p-value, the alpha over the factors, the units traded a year, and the
        cost for each unit traded at which the mean is zero.
    """
    ones = np.ones((len(spread), 1))
    # The mean is a regression on a constant, so its t-statistic allows for autocorrelation too.
    _, t = newey_west(ones, spread)
    alpha, alpha_t = newey_west(np.hstack([ones, factors]), spread)
    low, high = np.quantile(resampled(spread), [0.025, 0.975])
    mean, risk = spread.mean() * YEAR, spread.std(ddof=1) * math.sqrt(YEAR)
    return {
        "months": len(spread),
        "mean": mean,
        "low": low,
        "high": high,
        "risk": risk,
        "sharpe": mean / risk,
        "t": t[0],
        "p": two_sided(t[0]),
        "detectable": abs(POWER * mean / t[0]),
        "alpha": alpha[0] * YEAR,
        "alpha_t": alpha_t[0],
        "traded": traded.mean() * YEAR,
        "break_even": spread.mean() / traded.mean(),
    }


def slopes(signal: Mapping[str, np.ndarray], returns: np.ndarray, use: Sequence[str]) -> np.ndarray:
    """Regress each month's returns on last month's signals, across the industries.

    Args:
        signal: The signals.
        returns: The industries' returns.
        use: The signals to include together.

    Returns:
        For each month after the first, the slope of each signal. Each signal has mean 0 and
        standard deviation 1 in each month, so a slope is a return for one deviation.
    """
    out = []
    for t in range(len(returns) - 1):
        x = np.column_stack([signal[name][t] for name in use])
        there = np.isfinite(x).all(axis=1) & np.isfinite(returns[t + 1])
        x = x[there]
        x = (x - x.mean(axis=0)) / x.std(axis=0)
        design = np.column_stack([np.ones(len(x)), x])
        out.append(np.linalg.lstsq(design, returns[t + 1][there], rcond=None)[0][1:])
    return np.array(out)


def unexplained(signal: np.ndarray, own: np.ndarray) -> np.ndarray:
    """The part of each month's signal that the industries' own returns do not explain.

    Args:
        signal: The signals.
        own: The industries' own returns.

    Returns:
        The residuals of a regression across the industries in each month.
    """
    out = np.full(signal.shape, np.nan)
    for t in range(len(signal)):
        there = np.isfinite(signal[t]) & np.isfinite(own[t])
        design = np.column_stack([np.ones(there.sum()), own[t][there]])
        beta = np.linalg.lstsq(design, signal[t][there], rcond=None)[0]
        out[t, there] = signal[t][there] - design @ beta
    return out
