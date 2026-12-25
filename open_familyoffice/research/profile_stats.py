"""Core statistical helpers for a ticker's quantitative profile (#1706)."""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from datetime import datetime
from itertools import pairwise

import numpy as np

from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.stats import metrics, tails
from open_familyoffice.research.profile_types import (
    Autocorr,
    BucketStat,
    DrawdownStats,
    GapStats,
)

AUTOCORR_LAGS = (1, 5, 21)  # daily, weekly and monthly autocorrelation lags
MIN_GAP_DAYS = 7.0  # minimum calendar gap flagged on daily series
GAP_FACTOR = 3.0  # multiple of median bar spacing that flags a gap on slower series
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def gaps(bar_times: Sequence[datetime]) -> GapStats:
    """Compute bar spacing and gap counts from ordered bar timestamps.

    Args:
        bar_times: Bar timestamps in ascending time order.

    Returns:
        :class:`GapStats` describing spacing and flagged gaps.
    """
    if len(bar_times) < 2:
        return GapStats(None, MIN_GAP_DAYS, 0, None, None, None)
    spacings = [((b - a).total_seconds() / 86_400, a, b) for a, b in pairwise(bar_times)]
    days = [d for d, _, _ in spacings]
    med = statistics.median(days)
    threshold = max(MIN_GAP_DAYS, GAP_FACTOR * med)
    count = sum(d > threshold for d in days)
    longest, start, end = max(spacings, key=lambda item: item[0])
    return GapStats(med, threshold, count, longest, f"{start:%Y-%m-%d}", f"{end:%Y-%m-%d}")


def drawdown_returns(bar_times: Sequence[datetime], returns: Sequence[float]) -> DrawdownStats:
    """Largest fractional drawdown from compounded returns and its recovery duration.

    Args:
        bar_times: Bar timestamps (one more than ``returns``).
        returns: Period total returns.

    Returns:
        :class:`DrawdownStats` for the worst peak-to-trough fall.
    """
    wealth = peak = 1.0
    peak_time = worst_peak = worst_trough = bar_times[0]
    worst_dd, worst_peak_val, worst_idx = 0.0, 1.0, 0
    path = [(bar_times[0], 1.0)]
    for i, (t, r) in enumerate(
        zip(bar_times[1:], returns, strict=True), 1
    ):  # pragma: no mutate, equivalent: same length
        wealth *= 1.0 + r
        path.append((t, wealth))
        if wealth > peak:
            peak, peak_time = wealth, t
        dd = 1.0 - wealth / peak
        if dd > worst_dd:
            worst_dd, worst_peak, worst_trough, worst_peak_val, worst_idx = (
                dd,
                peak_time,
                t,
                peak,
                i,
            )
    rec = next(
        ((t - worst_trough).days for t, w in path[worst_idx + 1 :] if w >= worst_peak_val),
        None,
    )
    return DrawdownStats(worst_dd, f"{worst_peak:%Y-%m-%d}", f"{worst_trough:%Y-%m-%d}", rec)


def drawdown_levels(bar_times: Sequence[datetime], levels: Sequence[float]) -> DrawdownStats:
    """Largest peak-to-trough fall in raw level units (for untradable series).

    Args:
        bar_times: Bar timestamps.
        levels: Observation levels matching ``bar_times``.

    Returns:
        :class:`DrawdownStats` with ``max_loss`` in level units.
    """
    peak = levels[0]
    peak_time = worst_peak = worst_trough = bar_times[0]
    worst_drop, worst_peak_val, worst_idx = 0.0, peak, 0
    # Track the running high watermark and largest fall in raw level units.
    for i, (t, v) in enumerate(zip(bar_times, levels, strict=True)):
        if v > peak:
            peak, peak_time = v, t
        drop = peak - v
        if drop > worst_drop:
            worst_drop, worst_peak, worst_trough, worst_peak_val, worst_idx = (
                drop,
                peak_time,
                t,
                peak,
                i,
            )
    rec = next(
        (
            (t - worst_trough).days
            for t, v in zip(bar_times[worst_idx + 1 :], levels[worst_idx + 1 :], strict=True)
            if v >= worst_peak_val
        ),
        None,
    )
    return DrawdownStats(worst_drop, f"{worst_peak:%Y-%m-%d}", f"{worst_trough:%Y-%m-%d}", rec)


def corr(xs: Sequence[float], ys: Sequence[float]) -> float | None:
    """Sample Pearson correlation between equal-length sequences.

    Args:
        xs: First series.
        ys: Second series, same length as ``xs``.

    Returns:
        Correlation in ``[-1, 1]``, or None if fewer than 2 items or either series is constant.
    """
    if len(xs) < 2:
        return None
    ax, ay = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    dx, dy = ax - ax.mean(), ay - ay.mean()
    denom = float(math.sqrt(float(np.dot(dx, dx)) * float(np.dot(dy, dy))))
    return None if denom == 0.0 else float(np.dot(dx, dy)) / denom


def autocorr(values: Sequence[float]) -> tuple[Autocorr, ...]:
    """Autocorrelations of raw and absolute values at :data:`AUTOCORR_LAGS`.

    Args:
        values: Period returns or changes.

    Returns:
        One :class:`Autocorr` per lag supported by the sample length.
    """
    n = len(values)
    if n < 3:
        return ()
    se = 1.0 / math.sqrt(n)
    abs_vals = [abs(v) for v in values]
    out = []
    for lag in AUTOCORR_LAGS:
        if n > lag + 1:
            out.append(
                Autocorr(lag, corr(values[:-lag], values[lag:]),
                         corr(abs_vals[:-lag], abs_vals[lag:]), se)
            )  # fmt: skip
    return tuple(out)


def buckets(
    obs_times: Sequence[datetime], values: Sequence[float]
) -> tuple[tuple[BucketStat, ...], tuple[BucketStat, ...]]:
    """Mean and standard error grouped by day of week and month of year.

    Args:
        obs_times: Observation end timestamps.
        values: Period returns or changes.

    Returns:
        ``(by_weekday, by_month)`` tuples, skipping empty buckets.
    """
    by_day: dict[int, list[float]] = {}
    by_mon: dict[int, list[float]] = {}
    for t, v in zip(obs_times, values, strict=True):
        by_day.setdefault(t.weekday(), []).append(v)
        by_mon.setdefault(t.month, []).append(v)
    wd = tuple(
        BucketStat(WEEKDAYS[k], len(vs), statistics.fmean(vs),
                   statistics.stdev(vs) / math.sqrt(len(vs)) if len(vs) > 1 else None)
        for k in sorted(by_day) for vs in (by_day[k],)
    )  # fmt: skip
    mo = tuple(
        BucketStat(MONTHS[k - 1], len(vs), statistics.fmean(vs),
                   statistics.stdev(vs) / math.sqrt(len(vs)) if len(vs) > 1 else None)
        for k in sorted(by_mon) for vs in (by_mon[k],)
    )  # fmt: skip
    return wd, mo


def distribution(
    values: Sequence[float],
) -> tuple[float | None, float | None, Estimate | None, Estimate | None]:
    """Skewness, raw kurtosis and Hill tail exponents for ``values``.

    Args:
        values: Period returns or changes.

    Returns:
        ``(skew, kurtosis, tail_lower, tail_upper)``.
    """
    if len(values) < 2 or statistics.stdev(values) == 0.0:
        return None, None, None, None
    skew, kurt = metrics.moments(values)
    n = len(values)
    if max(tails.TAIL_MIN_K, round(tails.TAIL_SHARE * n)) >= n:
        return skew, kurt, None, None
    ti = tails.tail_index(values)
    return skew, kurt, ti.lower, ti.upper
