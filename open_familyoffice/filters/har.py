"""A causal forecast of variance from its past day, week and month (#3787).

Corsi (2009) calls it the heterogeneous autoregressive (HAR) model. It regresses the next day's
volatility on that of the last day, week and month. The review is
``docs/literature/corsi-har-rv.md``. Here the model runs on the log of the variance, which keeps each
forecast above 0.

- :func:`har`: the three features at each day.
- :func:`walk_forward`: refit a pooled OLS model each block, on the rows before the block.
- :func:`variance`: the next day's variance forecast for one series.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

WEEK, MONTH = 5, 22  # the HAR's weekly and monthly spans, in trading days
STEP = 21  # the trading days between two refits of the walk-forward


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


def _fit(start: int, features: np.ndarray, target: np.ndarray) -> Fit:
    """OLS on an intercept and the features.

    Args:
        start: The index of the first day that the fit forecasts.
        features: The rows' features, one row each, with no intercept column.
        target: The rows' targets.

    Returns:
        The fit.

    Raises:
        ValueError: There are no more rows than coefficients.
    """
    design = np.column_stack([np.ones(len(target)), features])
    if len(target) <= design.shape[1]:
        raise ValueError(f"the block from day {start} has {len(target)} rows to fit")
    beta, *_ = np.linalg.lstsq(design, target, rcond=None)
    residuals = target - design @ beta
    return Fit(start, len(target), tuple(float(b) for b in beta), float(residuals.var()))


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

    A block whose fit has no more rows than coefficients raises ValueError (:func:`_fit`).
    """
    day = np.asarray(days)
    forecast = np.full(len(target), np.nan)
    fits: list[Fit] = []
    last = int(day.max()) if len(day) else first - 1
    for start in range(first, last + 1, step):
        train, block = day < start, (day >= start) & (day < start + step)
        if not block.any():
            continue
        fit = _fit(start, features[train], target[train])
        forecast[block] = fit.coefficients[0] + features[block] @ fit.coefficients[1:]
        fits.append(fit)
    return forecast, fits


def variance(values: Sequence[float | None], first: int, step: int = STEP) -> list[float | None]:
    """Each day's forecast of the next day's variance, by a HAR model of its log.

    The forecast is exp(f + s²/2), where f forecasts the log and s² is the variance of the fit's
    residuals. That is the mean of a log-normal variance.

    Args:
        values: Each day's variance, such as Parkinson's, oldest first. None, or a value that
            isn't positive, is a day with no variance.
        first: The first day to forecast from.
        step: The days between two refits.

    Returns:
        For each day, the forecast of the day after it, from the values up to that day. It is
        None before ``first`` and on a day with a gap in its month.
    """
    logs = [math.log(v) if v is not None and v > 0 else None for v in values]
    features = har(logs)
    out: list[float | None] = [None] * len(logs)
    for start in range(first, len(logs), step):
        # Day i's target is day i + 1, so the last row that this fit may read is start - 1.
        rows = [(f, y) for f, y in zip(features[:start], logs[1 : start + 1], strict=True)
                if f is not None and y is not None]  # fmt: skip
        fit = _fit(start, np.array([f for f, _ in rows]).reshape(-1, 3),
                   np.array([y for _, y in rows]))  # fmt: skip
        constant, *slopes = fit.coefficients
        for i in range(start, min(start + step, len(logs))):
            if (f := features[i]) is not None:
                level = constant + sum(b * v for b, v in zip(slopes, f, strict=True))
                out[i] = math.exp(level + fit.variance / 2)
    return out
