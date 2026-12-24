"""A return forecast against the prevailing historical mean (#551).

Welch and Goyal (2008, ``docs/literature/welch-goyal-equity-premium.md``) show that most
predictors of the equity premium fail to beat the **prevailing mean**. That is the mean return
up to each date, used as the forecast for the next. So a forecast is judged against that mean,
never against zero (#493, ``docs/literature/virtue-of-complexity.md``). It is judged on
returns as they are, not standardised.

- :func:`oos_r2` is Campbell and Thompson's (2008) out-of-sample R².
- :func:`cumulative_gain` is Welch and Goyal's running difference of squared errors, which
  shows when a forecast helped.
- :func:`clark_west` tests a forecast that nests the prevailing mean. Diebold and Mariano's
  test (``scoring.compare``) with normal critical values doesn't hold for nested models
  (McCracken). Clark and West (2007) adjust the loss difference so that it does.

Each predictor, horizon, sample start and restriction tried is a trial, and counts in the
ledger (#7).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import NormalDist

from open_familyoffice.evaluation.stats.metrics import long_run_variance

Z = NormalDist()  # the standard normal, for Clark and West's one-sided test


def prevailing_mean(returns: Sequence[float], first: int) -> list[float]:
    """The prevailing-mean forecast of each return from index ``first``, from the ones before.

    Args:
        returns: The returns, in time order.
        first: The first index forecast, at least 1, so each forecast has a past.

    Returns:
        One forecast for each return from ``first`` on: the mean of all the returns before it.

    Raises:
        ValueError: ``first`` is below 1, or not below the number of returns.

    Examples:
        >>> prevailing_mean([1.0, 3.0, 5.0, 7.0], 1)
        [1.0, 2.0, 3.0]
    """
    if not 1 <= first < len(returns):
        raise ValueError(f"first {first} is not in [1, {len(returns)})")
    out, total = [], math.fsum(returns[:first])
    for t in range(first, len(returns)):
        out.append(total / t)
        total += returns[t]
    return out


def _checked(*series: Sequence[float]) -> int:
    """The common length of the series, at least 2.

    Args:
        *series: The actual returns, the forecasts and the baseline, on the same times.

    Returns:
        The length.

    Raises:
        ValueError: The series differ in length, or have fewer than 2 values.
    """
    lengths = {len(s) for s in series}
    if len(lengths) != 1:
        raise ValueError(f"lengths {sorted(lengths)}: use the same times for each series")
    (n,) = lengths
    if n < 2:
        raise ValueError(f"{n} value(s): at least 2 are needed")
    return n


def oos_r2(actual: Sequence[float], forecast: Sequence[float],
           baseline: Sequence[float]) -> float:  # fmt: skip
    """Campbell and Thompson's out-of-sample R²: 1 − Σ(r − r̂)² / Σ(r − r̄)².

    Args:
        actual: The returns r.
        forecast: The forecasts r̂, made before each return.
        baseline: The prevailing-mean forecasts r̄ (:func:`prevailing_mean`).

    Returns:
        Above 0 when the forecast's squared errors are smaller than the prevailing mean's.

    Raises:
        ValueError: The series differ in length, have fewer than 2 values, or the
            baseline's errors are all 0.

    Examples:
        >>> round(oos_r2([1.0, 2.0], [1.0, 2.0], [0.0, 0.0]), 3)
        1.0
    """
    _checked(actual, forecast, baseline)
    zipped = zip(actual, forecast, baseline, strict=True)  # pragma: no mutate, equivalent: checked
    lined = list(zipped)
    base = math.fsum((r - b) ** 2 for r, _, b in lined)
    if base == 0:
        raise ValueError("the prevailing mean has no error: R² has no value")
    mine = math.fsum((r - f) ** 2 for r, f, _ in lined)
    return 1 - mine / base


def cumulative_gain(actual: Sequence[float], forecast: Sequence[float],
                    baseline: Sequence[float]) -> list[float]:  # fmt: skip
    """Welch and Goyal's running Σ[(r − r̄)² − (r − r̂)²]: it rises while the forecast helps.

    Args:
        actual: The returns r.
        forecast: The forecasts r̂.
        baseline: The prevailing-mean forecasts r̄.

    Returns:
        The running sum at each time.

    Examples:
        >>> cumulative_gain([1.0, 1.0], [1.0, 0.0], [0.0, 1.0])
        [1.0, 0.0]
    """
    _checked(actual, forecast, baseline)
    out, total = [], 0.0
    lined = zip(actual, forecast, baseline, strict=True)  # pragma: no mutate, equivalent: checked
    for r, f, b in lined:
        total += (r - b) ** 2 - (r - f) ** 2
        out.append(total)
    return out


@dataclass(frozen=True)
class Test:
    """Clark and West's test of a forecast against the prevailing mean.

    Attributes:
        mean: The mean adjusted loss difference. Above 0 favours the forecast.
        se: Its Newey–West standard error.
        statistic: mean / se.
        p: The one-sided p-value that the forecast is no better than the prevailing mean.
    """

    mean: float
    se: float
    statistic: float
    p: float


def clark_west(actual: Sequence[float], forecast: Sequence[float],
               baseline: Sequence[float], lags: int = 0) -> Test:  # fmt: skip
    """Clark and West's (2007) test of a forecast that nests the prevailing mean.

    Each time's adjusted loss difference is f = (r − r̄)² − [(r − r̂)² − (r̄ − r̂)²]. The last
    term removes the noise that estimating the larger model adds, which biases a plain
    difference of squared errors against it. The mean of f is tested one-sided against 0.

    Args:
        actual: The returns r.
        forecast: The forecasts r̂, from the larger model.
        baseline: The prevailing-mean forecasts r̄.
        lags: The Newey–West lags, 0 for one-step forecasts, from 0 to n − 1.

    Returns:
        The test.

    Raises:
        ValueError: The series differ in length or have fewer than 2 values, ``lags`` is out
            of range, or the adjusted differences have no variance.
    """
    n = _checked(actual, forecast, baseline)
    if not 0 <= lags < n:
        raise ValueError(f"lags {lags} is not in [0, {n})")
    lined = zip(actual, forecast, baseline, strict=True)  # pragma: no mutate, equivalent: checked
    f = [(r - b) ** 2 - ((r - h) ** 2 - (b - h) ** 2) for r, h, b in lined]
    variance = long_run_variance(f, lags)
    if variance <= 0:
        raise ValueError("the adjusted differences have no variance: the test has no value")
    mean = math.fsum(f) / n
    se = math.sqrt(variance / n)
    statistic = mean / se
    return Test(mean, se, statistic, 1 - Z.cdf(statistic))
