"""The pure measures of the paper on ``crypto-vol-managed-variance-30d`` (#2544).

The paper asks whether a month's trailing variance forecasts a quarter's risk better than
90 days' variance. ``scripts/cryptovol_window_experiments.py`` runs the harness and gives
these functions the book's daily returns. Each function reads plain lists, so the tests can
check it on small series.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Sequence
from typing import Any

import cryptovol_model as cm
import cryptovol_variance_model as vm


def month_starts(times: Sequence[str]) -> list[int]:
    """The index of the first day of each calendar month in the days.

    Args:
        times: The days' ISO 8601 times, in order.

    Returns:
        The indices, in order. The first day is always one.
    """
    return [i for i, t in enumerate(times) if i == 0 or t[:7] != times[i - 1][:7]]


def forecast_rows(book: Sequence[float], starts: Sequence[int], windows: Sequence[int],
                  ahead: int) -> list[dict[str, Any]]:  # fmt: skip
    """At each start, the book's trailing volatility over each window and its next volatility.

    Args:
        book: The book's daily returns.
        starts: The indices at which a forecast is made.
        windows: The trailing windows, in days.
        ahead: The days after the start whose realised volatility is forecast.

    Returns:
        A row for each start that has every trailing window and ``ahead`` days after it. A row
        holds the start, the trailing volatility by window, and the next volatility. All are
        yearly.
    """
    rows = []
    for s in starts:
        if s < max(windows) or s + ahead > len(book):
            continue
        prior = {w: cm.trailing_vol(book, s, w) for w in windows}
        nxt = statistics.stdev(book[s : s + ahead]) * math.sqrt(cm.ANN)
        rows.append({"start": s, "prior": prior, "next": nxt})
    return rows


def forecast_score(prior: Sequence[float], nxt: Sequence[float]) -> dict[str, float]:
    """How well a trailing volatility forecasts the next one.

    Args:
        prior: The forecasts: each trailing volatility, above zero.
        nxt: The volatilities that followed, above zero, as long.

    Returns:
        The count, the rank correlation, the slope and the R² of the line of the log of the
        next volatility on the log of the forecast, and the mean absolute log error of the
        forecast taken as it is.

    Raises:
        ValueError: The series differ in length or have fewer than three values.
    """
    if len(prior) != len(nxt) or len(prior) < 3:
        raise ValueError("forecast_score needs two series of the same length, of at least 3")
    lx, ly = [math.log(x) for x in prior], [math.log(y) for y in nxt]
    fit = vm.slope(lx, ly)
    my = statistics.fmean(ly)
    sst = math.fsum((y - my) ** 2 for y in ly)
    sse = math.fsum((y - fit["intercept"] - fit["slope"] * x) ** 2
                    for x, y in zip(lx, ly, strict=True))  # fmt: skip
    return {
        "n": len(prior),
        "rank": cm.rank_correlation(prior, nxt),
        "slope": fit["slope"],
        "slope_se": fit["se"],
        "r2": 1.0 - sse / sst if sst > 0 else math.nan,
        "mae_log": statistics.fmean(abs(y - x) for x, y in zip(lx, ly, strict=True)),
    }


def scale_changes(exposure: Sequence[float]) -> dict[str, float]:
    """How much a quarterly scale moves from one quarter to the next.

    Args:
        exposure: The exposure set at each quarter's rebalance, in order, at least two.

    Returns:
        The mean absolute change, and the share of quarters whose exposure changes by more
        than 25 percentage points.

    Raises:
        ValueError: Fewer than two quarters.
    """
    if len(exposure) < 2:
        raise ValueError("scale_changes needs at least two quarters")
    steps = [abs(b - a) for a, b in zip(exposure, exposure[1:], strict=False)]
    return {"mean_change": statistics.fmean(steps),
            "large_share": sum(1 for s in steps if s > 0.25) / len(steps)}  # fmt: skip
