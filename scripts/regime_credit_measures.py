"""The measures of the paper on credit in the regime model (#4608): pure functions.

``scripts/regime_credit_study.py`` reads the data and calls these. Its plan, on #4608, fixed
each setting before any return was read.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import numpy as np

Array = np.ndarray

YEAR = 252  # trading days a year
BLOCK = 21  # the days of one forecast: a month
WARM = 36  # the blocks before the first forecast: three years
LAGS = 3  # the lags of the forecast test's variance
MONTHS = 12  # the months in one block of the bootstrap
DRAWS = 5000  # bootstrap draws
SEED = 4608


def par_returns(yields: Array, years: float = 5.0) -> Array:
    """The daily return of a par bond at a constant maturity, from its yield.

    A day earns the carry of the yield before it. It loses the modified duration of a par bond
    that pays twice a year, times the change of the yield.

    Args:
        yields: The daily yields, in percent.
        years: The maturity.

    Returns:
        One return per day, 0 for the first.
    """
    y = np.asarray(yields, dtype=float) / 100
    before = y[:-1]
    safe = np.where(np.abs(before) < 1e-9, 1e-9, before)
    duration = (1 - (1 + safe / 2) ** (-2 * years)) / safe
    return np.concatenate([[0.0], before / YEAR - duration * np.diff(y)])


def trailing(returns: Array, window: int) -> Array:
    """The compound return of the last ``window`` periods, in percent.

    Args:
        returns: The returns.
        window: The periods.

    Returns:
        One value per period, NaN before the window is full.
    """
    logs = np.concatenate([[0.0], np.cumsum(np.log1p(returns))])
    out = np.full(len(returns), np.nan)
    out[window - 1 :] = np.expm1(logs[window:] - logs[:-window]) * 100
    return out


def by_state(histories: Sequence[Array], y: Array, warm: int = WARM) -> Array:
    """Each block's forecast: the past mean outcome of each condition, weighted by probability.

    A condition's mean has one more block at the mean of all past blocks. So a condition that
    has not come yet forecasts that mean.

    Args:
        histories: For each block, the probability of each condition at the start of each block
            up to it, all from the model in force then. So a condition is the same one in all.
        y: Each block's outcome.
        warm: The blocks before the first forecast.

    Returns:
        One forecast per block, NaN before ``warm``.
    """
    out = np.full(len(y), np.nan)
    for t in range(warm, len(y)):
        p, past = histories[t][:t], y[:t]
        out[t] = histories[t][t] @ ((p.T @ past + past.mean()) / (p.sum(axis=0) + 1))
    return out


def regressed(x: Array, y: Array, warm: int = WARM, log: bool = False) -> Array:
    """Each block's forecast from a least-squares regression on the past blocks.

    Args:
        x: Each block's inputs at its start, one row per block.
        y: Each block's outcome.
        warm: The blocks before the first forecast.
        log: Whether to regress the log of ``y``. The forecast then adds half the variance of
            the residuals, so that it is of the mean.

    Returns:
        One forecast per block, NaN before ``warm``.
    """
    a = np.column_stack([np.ones(len(y)), x])
    target = np.log(y) if log else np.asarray(y, dtype=float)
    out = np.full(len(y), np.nan)
    for t in range(warm, len(y)):
        beta = np.linalg.lstsq(a[:t], target[:t], rcond=None)[0]
        out[t] = a[t] @ beta
        if log:
            spread = (target[:t] - a[:t] @ beta).var(ddof=a.shape[1])
            out[t] = math.exp(out[t] + spread / 2)
    return out


def qlike(y: Array, forecast: Array) -> Array:
    """The QLIKE loss of a variance forecast, 0 when it is exact.

    Args:
        y: The realised variances.
        forecast: The forecasts.

    Returns:
        One loss per block.
    """
    ratio = np.asarray(y) / np.asarray(forecast)
    out: Array = ratio - np.log(ratio) - 1
    return out


def loss_test(base: Array, new: Array, lags: int = LAGS) -> tuple[float, float]:
    """The Diebold-Mariano test that ``new`` has the lower loss.

    Args:
        base: The control's losses.
        new: The other model's.
        lags: The lags of the Newey-West variance.

    Returns:
        The t-statistic, positive when ``new`` is better, and its one-sided normal p-value.
    """
    d = np.asarray(base) - np.asarray(new)
    n, e = len(d), d - d.mean()
    var = e @ e / n
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * (e[lag:] @ e[:-lag]) / n
    if var <= 0:
        return math.nan, math.nan
    t = float(d.mean() / math.sqrt(var / n))
    return t, 0.5 * math.erfc(t / math.sqrt(2))


def rank_p(stat: float, placebos: Sequence[float]) -> float:
    """The share of the placebos that do as well as the real factor, counting it as one.

    Args:
        stat: The real factor's figure, where more is better.
        placebos: Each placebo's.

    Returns:
        The one-sided p-value.
    """
    return (1 + sum(p >= stat for p in placebos)) / (1 + len(placebos))


def monthly(times: Sequence[str], returns: Array, bills: Array,
            months: Mapping[str, int]) -> Array:  # fmt: skip
    """The compound return of each month less that of the bills.

    Args:
        times: Each period's end, as an ISO time.
        returns: Each period's return.
        bills: Each period's bill return.
        months: The place of each month, such as ``2008-10``, in the result.

    Returns:
        One excess return per month of ``months``, NaN in a month with no period.
    """
    place = np.array([months.get(t[:7], -1) for t in times])
    keep = place >= 0
    size = len(months)
    seen = np.bincount(place[keep], minlength=size) > 0
    r, b = (np.expm1(np.bincount(place[keep], np.log1p(np.asarray(v)[keep]), size))
            for v in (returns, bills))  # fmt: skip
    return np.where(seen, r - b, np.nan)


def sharpes(excess: Array) -> Array:
    """The annual Sharpe ratio of monthly excess returns, along the last axis, without NaNs.

    Args:
        excess: Monthly excess returns, with NaN where a strategy has none.

    Returns:
        The ratios. A strategy that never leaves the bills has a ratio of 0.
    """
    ok = np.isfinite(excess)
    x = np.where(ok, excess, 0.0)
    n = ok.sum(axis=-1)
    mean = x.sum(axis=-1) / n
    sd = np.sqrt((np.where(ok, excess - mean[..., None], 0.0) ** 2).sum(axis=-1) / (n - 1))
    out: Array = np.where(sd > 1e-9, mean / np.where(sd > 1e-9, sd, 1.0), 0.0) * math.sqrt(12)
    return out


def drawdown(returns: Array) -> float:
    """The largest fall from a peak of wealth, as a negative share.

    Args:
        returns: Each period's return.

    Returns:
        The drawdown.
    """
    wealth = np.concatenate([[1.0], np.cumprod(1 + np.asarray(returns))])
    return float((wealth / np.maximum.accumulate(wealth) - 1).min())


def resampled(n: int, size: int = MONTHS, draws: int = DRAWS, seed: int = SEED) -> Array:
    """The months of each bootstrap draw: circular blocks of the calendar.

    Args:
        n: The months.
        size: The months in a block.
        draws: The draws.
        seed: The random seed.

    Returns:
        One row of ``n`` months per draw.
    """
    starts = np.random.default_rng(seed).integers(0, n, size=(draws, -(-n // size)))
    index: Array = ((starts[:, :, None] + np.arange(size)) % n).reshape(draws, -1)[:, :n]
    return index


def gap_test(a: Array, b: Array, index: Array) -> dict[str, float]:
    """The mean over strategies of the Sharpe ratio of ``a`` less that of ``b``.

    Each draw takes the same months for all strategies, because their returns move together.

    Args:
        a: One variant's monthly excess returns, one row per strategy.
        b: The other's.
        index: The draws of :func:`resampled`.

    Returns:
        The gap, its bootstrap standard error, its 90% interval, and the one-sided p-value that
        it is 0 or less.
    """
    gap = float((sharpes(a) - sharpes(b)).mean())
    drawn = np.array([(sharpes(a[:, i]) - sharpes(b[:, i])).mean() for i in index])
    low, high = np.quantile(drawn, [0.05, 0.95])
    return {"gap": gap, "se": float(drawn.std(ddof=1)), "low": float(low), "high": float(high),
            "p": float((1 + (drawn <= 0).sum()) / (1 + len(drawn)))}  # fmt: skip


def detectable(se: float, alpha_z: float = 1.96, power_z: float = 0.8416) -> float:
    """The smallest true gap that a one-sided 2.5% test finds with a power of 80%.

    Args:
        se: The gap's standard error.
        alpha_z: The test's critical value.
        power_z: The normal quantile of the power.

    Returns:
        The gap.
    """
    return (alpha_z + power_z) * se
