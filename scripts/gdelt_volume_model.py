"""Does a ticker's GDELT mention count predict its next-day volatility and volume? (#1987).

Antweiler and Frank (2004) found that message-board posts predicted volatility and volume,
in sample. #1987 asks the same of GDELT's news mentions, scored out of sample. This module
holds the pure steps, fixed on #1987's plan before any count was read against a price.
``scripts/gdelt_volume_study.py`` reads the data and runs them.

- :func:`windows`: each trading day's news window, from the close before to its own close.
- :func:`overnight_windows`: each overnight news window, from the close of t to the open of t+1.
- :func:`daily_counts`: a ticker's mentions in each window, per 96 served batches, or None
  when GDELT served too few of the window's batches.
- :func:`abnormal`: the log of the count over its own trailing mean.
- :func:`parkinson`: the range estimator of a day's variance.
- :func:`har`: the HAR features of a series at each day: the day, the week and the month.
- :func:`walk_forward`: refit a pooled OLS model each block, on the rows before the block.
- :func:`qlike`, :func:`daily_means`, :func:`one_sided`, :func:`holm`, :func:`clark_west_adjusted`:
  the scoring.
- :func:`terciles`: the exploratory split by each day's terciles of the trailing count.
"""

from __future__ import annotations

import bisect
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

import numpy as np

NEW_YORK = ZoneInfo("America/New_York")
OPEN = time(9, 30)  # an overnight news window ends at this time in New York on the next day
CLOSE = time(16)  # a news window ends at this time in New York on its trading day
BATCH = timedelta(minutes=15)  # GDELT's time between batches
PER_DAY = 96  # GDELT's batches in 24 hours: a count is per this many served batches
COVERED = 0.9  # the share of a window's batches that GDELT must serve, or its count is missing
WINDOW = 60  # the trading days of a count's trailing mean (docs/emotions.md's window)
LEAST = 40  # the days of that window that must have a count
FLOOR = 1.0  # the trailing mean count a day must reach for the ticker-day to be tested
WEEK, MONTH = 5, 22  # the HAR's weekly and monthly spans, in trading days
STEP = 21  # the trading days between two refits of the walk-forward
ALPHA = 0.05  # the family-wise level of Holm's correction


def windows(days: Sequence[date]) -> list[tuple[datetime, datetime]]:
    """Each trading day's news window, from the close of the day before to its own close.

    The close is 16:00 in New York, so a night and a weekend fall in the next trading day.
    The first day has no day before it, so it has no window.

    Args:
        days: The trading days, oldest first.

    Returns:
        One (start, end) pair for each day from the second, as UTC-aware times. A batch is in
        the window when start < its time <= end.
    """
    closes = [datetime.combine(d, CLOSE, NEW_YORK) for d in days]
    return list(zip(closes, closes[1:], strict=False))


def overnight_windows(days: Sequence[date]) -> list[tuple[datetime, datetime]]:
    """Each overnight news window, from the close of day t to the open of day t+1 (#2076).

    The close is 16:00 and the open is 09:30 in New York. Weekends and holidays fall in the
    overnight window before the next trading day. The last day has no day after it, so there
    is one window per consecutive pair of trading days.

    Args:
        days: The trading days, oldest first.

    Returns:
        One (start, end) pair for each consecutive pair of days, as timezone-aware times.
        Element ``i`` runs from ``days[i]`` at 16:00 to ``days[i + 1]`` at 09:30, and is
        known before ``days[i + 1]`` opens.
    """
    closes = [datetime.combine(d, CLOSE, NEW_YORK) for d in days[:-1]]
    opens = [datetime.combine(d, OPEN, NEW_YORK) for d in days[1:]]
    return list(zip(closes, opens, strict=True))


def daily_counts(
    windows: Sequence[tuple[datetime, datetime]],
    served: Sequence[float],
    mentions: Sequence[tuple[float, float]],
) -> list[float | None]:
    """A ticker's mentions in each window, per :data:`PER_DAY` batches that GDELT served.

    GDELT failed to serve some batches (404s). A batch that the ``_all`` series lacks is
    missing, not a batch with no news. So the count is scaled by the batches served, which
    also puts a weekend's window on the scale of one day's. A window with fewer than
    :data:`COVERED` of its batches served has no count.

    Args:
        windows: The news windows, as :func:`windows` gives them.
        served: The POSIX time of each batch that GDELT served, sorted.
        mentions: The ticker's (POSIX time, mentions) bars, sorted by time.

    Returns:
        Each window's count, or None.
    """
    times = [t for t, _ in mentions]
    total = np.concatenate(([0.0], np.cumsum([m for _, m in mentions])))
    out: list[float | None] = []
    for start, end in windows:
        lo, hi = start.timestamp(), end.timestamp()
        got = bisect.bisect_right(served, hi) - bisect.bisect_right(served, lo)
        expected = (hi - lo) / BATCH.total_seconds()
        if got < COVERED * expected:
            out.append(None)
            continue
        n = total[bisect.bisect_right(times, hi)] - total[bisect.bisect_right(times, lo)]
        out.append(PER_DAY * float(n) / got)
    return out


def trailing_mean(values: Sequence[float | None], window: int = WINDOW,
                  least: int = LEAST) -> list[float | None]:  # fmt: skip
    """The mean of each day's previous ``window`` values that are not None.

    Args:
        values: The series, oldest first, with None where it has no value.
        window: The days before each day that the mean reads.
        least: The values of those days that must not be None.

    Returns:
        Each day's trailing mean, or None when it has fewer than ``least`` values.
    """
    out: list[float | None] = []
    for i in range(len(values)):
        kept = [v for v in values[max(0, i - window) : i] if v is not None]
        out.append(sum(kept) / len(kept) if len(kept) >= least else None)
    return out


def abnormal(counts: Sequence[float | None], floor: float = FLOOR) -> list[float | None]:
    """Each day's abnormal count: ln(1 + count) less ln(1 + its trailing mean).

    A thin ticker's count is mostly 0, and its ratio is noise. So a day is tested only when
    the ticker's trailing mean reaches ``floor`` mentions a day, read point-in-time.

    Args:
        counts: The daily counts, as :func:`daily_counts` gives them.
        floor: The trailing mean that a day must reach.

    Returns:
        Each day's abnormal count, or None.
    """
    means = trailing_mean(counts)
    return [None if c is None or m is None or m < floor else math.log1p(c) - math.log1p(m)
            for c, m in zip(counts, means, strict=True)]  # fmt: skip


def parkinson(high: float, low: float) -> float | None:
    """Parkinson's range estimator of a day's variance: (ln H − ln L)² / (4 ln 2).

    Args:
        high: The day's high.
        low: The day's low.

    Returns:
        The variance, or None when the range is not positive.
    """
    if not (high > low > 0):
        return None
    return math.log(high / low) ** 2 / (4 * math.log(2))


def har(values: Sequence[float | None]) -> list[tuple[float, float, float] | None]:
    """The HAR features at each day: its value, the mean of the week and that of the month.

    The week is the day and the four before it, and the month the day and the 21 before it
    (Corsi, 2009). A day whose month has a None has no features.

    Args:
        values: The series, oldest first.

    Returns:
        Each day's (day, week, month), or None.
    """
    out: list[tuple[float, float, float] | None] = []
    for i in range(len(values)):
        month = values[i - MONTH + 1 : i + 1] if i >= MONTH - 1 else []
        if len(month) < MONTH or any(v is None for v in month):
            out.append(None)
            continue
        kept = [float(v) for v in month if v is not None]
        out.append((kept[-1], sum(kept[-WEEK:]) / WEEK, sum(kept) / MONTH))
    return out


@dataclass(frozen=True)
class Fit:
    """One refit of the walk-forward: when its block starts, and what the fit found."""

    start: int  # the index of the block's first day
    rows: int  # the rows the fit read
    coefficients: tuple[float, ...]  # the intercept, then each feature's
    variance: float  # the residuals' variance


def walk_forward(
    days: Sequence[int], features: np.ndarray, target: np.ndarray, first: int,
    step: int = STEP,
) -> tuple[np.ndarray, list[Fit]]:  # fmt: skip
    """Pooled OLS forecasts of each row on or after ``first``, refit every ``step`` days.

    Each block of ``step`` days is forecast by a fit on every row whose day is before the
    block, an expanding window. So no forecast reads its own day or a later one.

    Args:
        days: Each row's day index, from which its target is forecast.
        features: The rows' features, one row each, with no intercept column.
        target: The rows' targets.
        first: The day index of the first block.
        step: The days in a block.

    Returns:
        Each row's forecast (NaN before ``first``), and each block's fit.

    Raises:
        ValueError: A block's fit has fewer rows than features plus one.
    """
    day = np.asarray(days)
    design = np.column_stack([np.ones(len(target)), features])
    forecast = np.full(len(target), np.nan)
    fits: list[Fit] = []
    last = int(day.max()) if len(day) else first - 1
    for start in range(first, last + 1, step):
        train, block = day < start, (day >= start) & (day < start + step)
        if not block.any():
            continue
        if train.sum() <= design.shape[1]:
            raise ValueError(f"the block from day {start} has {train.sum()} rows to fit")
        beta, *_ = np.linalg.lstsq(design[train], target[train], rcond=None)
        residuals = target[train] - design[train] @ beta
        forecast[block] = design[block] @ beta
        fits.append(Fit(start, int(train.sum()), tuple(float(b) for b in beta),
                        float(residuals.var())))  # fmt: skip
    return forecast, fits


def terciles(days: Sequence[int], trailing: np.ndarray, base: np.ndarray,
             augmented: np.ndarray) -> dict[str, dict[str, float]]:  # fmt: skip
    """Each model's mean loss in each tercile of the trailing count.

    The rows of a day are ranked by that day's trailing counts. So a ticker's tercile is read
    point-in-time.

    Args:
        days: Each row's day index.
        trailing: Each row's trailing mean count.
        base: Each row's baseline loss.
        augmented: Each row's augmented loss.

    Returns:
        For "low", "middle" and "high": the rows and each model's mean loss.
    """
    by_day: dict[int, list[int]] = {}
    for j, d in enumerate(days):
        by_day.setdefault(int(d), []).append(j)
    rank = np.full(len(days), -1)
    for rows in by_day.values():
        for k, j in enumerate(sorted(rows, key=lambda j: trailing[j])):
            rank[j] = min(2, 3 * k // len(rows))
    out = {}
    for k, name in enumerate(("low", "middle", "high")):
        pick = rank == k
        out[name] = {"rows": int(pick.sum()), "base": float(base[pick].mean()),
                     "augmented": float(augmented[pick].mean())}  # fmt: skip
    return out


def qlike(realised: np.ndarray, forecast: np.ndarray) -> np.ndarray:
    """Patton's (2011) QLIKE loss of a variance forecast: RV/F − ln(RV/F) − 1.

    Args:
        realised: The realised variances.
        forecast: The forecast variances.

    Returns:
        Each loss, 0 for a perfect forecast.
    """
    ratio = realised / forecast
    return ratio - np.log(ratio) - 1


def daily_means(days: Sequence[int], losses: np.ndarray) -> tuple[list[int], list[float]]:
    """The mean loss over the tickers of each day, so that each day is one observation.

    Args:
        days: Each row's day index.
        losses: Each row's loss.

    Returns:
        The days, sorted, and each day's mean loss.
    """
    sums: dict[int, list[float]] = {}
    for d, x in zip(days, losses, strict=True):
        sums.setdefault(int(d), []).append(float(x))
    ordered = sorted(sums)
    return ordered, [sum(sums[d]) / len(sums[d]) for d in ordered]


def one_sided(statistic: float) -> float:
    """The one-sided p-value that a mean difference of losses is below 0, from its z-score.

    Args:
        statistic: The Diebold–Mariano statistic of the augmented model's loss less the
            baseline's.

    Returns:
        The p-value, small when the augmented model's loss is lower.
    """
    return 0.5 * math.erfc(-statistic / math.sqrt(2))


def holm(p_values: Mapping[str, float], alpha: float = ALPHA) -> dict[str, bool]:
    """Holm's step-down correction: which tests reject at a family-wise level ``alpha``.

    Args:
        p_values: Each test's p-value.
        alpha: The family-wise level.

    Returns:
        Whether each test rejects.
    """
    ordered = sorted(p_values, key=lambda k: p_values[k])
    out = dict.fromkeys(p_values, False)
    for rank, name in enumerate(ordered):
        if p_values[name] > alpha / (len(ordered) - rank):
            break
        out[name] = True
    return out


def clark_west_adjusted(
    target: np.ndarray, base_forecast: np.ndarray, aug_forecast: np.ndarray
) -> np.ndarray:
    """Clark and West's (2007) adjusted MSE loss difference for nested models.

    Returns ``(y - aug)^2 - (y - base)^2 - (base - aug)^2`` (the negated Eq. 2.1 series), so
    that negative values favour the augmented model, matching :func:`scoring.compare` and
    :func:`one_sided`. Only valid for squared-error losses (Clark & West, 2007, Footnote 2).

    Args:
        target: The realised outcomes.
        base_forecast: The parsimonious baseline's forecasts.
        aug_forecast: The nested augmented model's forecasts.

    Returns:
        Each row's adjusted loss difference (augmented minus baseline, less the noise term).
    """
    return (
        (target - aug_forecast) ** 2
        - (target - base_forecast) ** 2
        - (base_forecast - aug_forecast) ** 2
    )
