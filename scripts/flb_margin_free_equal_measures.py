"""The measures of the paper on a portfolio of three betting rules (#3172).

Each function reads returns that the recorded backtest holds. These are the portfolio's
return on each date, the bill rate's, and each sleeve's return alone on the same dates. No
function here reads a file or a store. ``scripts/flb_margin_free_equal_study.py``
reads the record and calls them.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime

from open_familyoffice.evaluation.stats import metrics
from open_familyoffice.site import labels

DAYS_A_YEAR = 365.25  # the span's days to years, as the record's "a year" reads them
Z = statistics.NormalDist()


def span_years(times: Sequence[datetime]) -> float:
    """The span of a calendar, in years.

    Args:
        times: The calendar's dates, in order.

    Returns:
        The days from the first date to the last, over 365.25.

    Raises:
        ValueError: The calendar has fewer than 2 dates.
    """
    if len(times) < 2:
        raise ValueError("a span needs at least 2 dates")
    return (times[-1] - times[0]).days / DAYS_A_YEAR


def summarise(returns: Sequence[float], bills: Sequence[float],
              times: Sequence[datetime]) -> dict[str, float]:  # fmt: skip
    """The record's summary of a series: the harness's own :func:`labels.summary`.

    Args:
        returns: Each date's return.
        bills: Each date's bill return.
        times: The dates.

    Returns:
        The total, the return a year, the volatility, the Sharpe and Sortino ratios over the
        bills, and the maximum drawdown.
    """
    return labels.summary(returns, span_years(times), bills)


def excess(returns: Sequence[float], bills: Sequence[float]) -> list[float]:
    """Each date's return less the bill rate's.

    Args:
        returns: Each date's return.
        bills: Each date's bill return, on the same dates.

    Returns:
        The excess returns.
    """
    return [r - b for r, b in zip(returns, bills, strict=True)]


def mix(sleeves: Mapping[str, Sequence[float]], weights: Mapping[str, float]) -> list[float]:
    """The return of fixed weights on the sleeves, set again on each date.

    The recorded portfolio sets its weights each quarter and lets them drift between. Fixed
    weights on each date are a close description of it, and need no rebalance calendar.

    Args:
        sleeves: Each sleeve's returns, on one calendar.
        weights: Each sleeve's weight. The weights need not sum to 1.

    Returns:
        Each date's weighted return.
    """
    names = list(weights)
    return [sum(weights[n] * sleeves[n][i] for n in names)
            for i in range(len(sleeves[names[0]]))]  # fmt: skip


def correlation(a: Sequence[float], b: Sequence[float]) -> float:
    """The Pearson correlation of two series.

    Args:
        a: The first series.
        b: The second, on the same dates.

    Returns:
        The correlation.
    """
    return statistics.correlation(list(a), list(b))


def risk_shares(sleeves: Mapping[str, Sequence[float]],
                weights: Mapping[str, float]) -> dict[str, float]:  # fmt: skip
    """Each sleeve's share of the variance of a fixed-weight mix.

    The share of sleeve i is w_i · cov(x_i, x_p) / var(x_p), where x_p is the mix. The
    shares sum to 1.

    Args:
        sleeves: Each sleeve's excess returns, on one calendar.
        weights: Each sleeve's weight.

    Returns:
        Each sleeve's share of the risk.
    """
    p = mix(sleeves, weights)
    var = statistics.pvariance(p)
    mean_p = statistics.fmean(p)
    out = {}
    for n, w in weights.items():
        x = sleeves[n]
        mean_x = statistics.fmean(x)
        cov = statistics.fmean([(a - mean_x) * (b - mean_p) for a, b in zip(x, p, strict=True)])
        out[n] = w * cov / var
    return out


def tangency(sleeves: Mapping[str, Sequence[float]]) -> dict[str, float]:
    """The weights, summing to 1, that give the highest Sharpe ratio of a mix in hindsight.

    They are Σ⁻¹μ over its sum, where Σ is the excess returns' covariance and μ their mean.

    Args:
        sleeves: Each sleeve's excess returns, on one calendar.

    Returns:
        Each sleeve's weight.
    """
    import numpy as np

    names = list(sleeves)
    x = np.array([sleeves[n] for n in names], dtype=float)
    raw = np.linalg.solve(np.cov(x), x.mean(axis=1))
    return {n: float(w) for n, w in zip(names, raw / raw.sum(), strict=True)}


def bound(sharpes: Sequence[float]) -> float:
    """The Sharpe ratio of the best mix of uncorrelated sleeves: the root of the sum of squares.

    Args:
        sharpes: Each sleeve's Sharpe ratio.

    Returns:
        √(Σ Sᵢ²).
    """
    return math.sqrt(sum(s * s for s in sharpes))


def deflated(selected: Sequence[float], trials: Sequence[Sequence[float]]) -> float:
    """The selected trial's deflated Sharpe ratio, as the verdict computes it.

    With one trial it is the PSR against 0. Otherwise it is the DSR at the trials' number,
    with the variance of their per-period Sharpe ratios.

    Args:
        selected: The selected trial's excess returns.
        trials: Every trial's excess returns, the selected one included.

    Returns:
        The probability that the true Sharpe ratio is above the best of the trials by luck.
    """
    if len(trials) < 2:
        return metrics.psr(selected)
    ratios = [statistics.fmean(t) / statistics.stdev(t) for t in trials]
    return metrics.dsr(selected, len(trials), statistics.variance(ratios))


def years_needed(sharpe: float, alpha: float = 0.05, power: float = 0.8) -> float:
    """The years a fixed-length paper trade needs, from the ``paper-trading-length`` paper.

    Args:
        sharpe: The planned live Sharpe ratio a year.
        alpha: The one-sided level.
        power: The power.

    Returns:
        ((z_α + z_β) / S)², in years.

    Raises:
        ValueError: The Sharpe ratio is not above 0.
    """
    if sharpe <= 0:
        raise ValueError("a paper trade needs a planned Sharpe ratio above 0")
    return ((Z.inv_cdf(1 - alpha) + Z.inv_cdf(power)) / sharpe) ** 2


def by_year(returns: Sequence[float], times: Sequence[datetime]) -> dict[int, float]:
    """The compounded return of each calendar year.

    Args:
        returns: Each date's return.
        times: The dates.

    Returns:
        Each year's return.
    """
    out: dict[int, float] = {}
    for r, t in zip(returns, times, strict=True):
        out[t.year] = (1 + out.get(t.year, 0.0)) * (1 + r) - 1
    return out


def wealth(returns: Sequence[float]) -> list[float]:
    """The wealth from 1 after each date.

    Args:
        returns: Each date's return.

    Returns:
        The wealth after each date.
    """
    out, w = [], 1.0
    for r in returns:
        w *= 1 + r
        out.append(w)
    return out
