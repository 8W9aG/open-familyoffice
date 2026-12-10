"""The pure measures of the paper on ``crypto-vol-managed-variance`` (#2501).

``scripts/cryptovol_variance_experiments.py`` runs the harness and gives these functions its
quarters. Each function reads plain lists, so the tests can check it on small series.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

import cryptovol_model as cm


def slope(xs: Sequence[float], ys: Sequence[float]) -> dict[str, float]:
    """The least-squares line of ``ys`` on ``xs``, with the slope's classical standard error.

    Args:
        xs: The regressor, with at least two different values.
        ys: The response, as long, with at least three values.

    Returns:
        The intercept, the slope, the slope's standard error and its t-statistic.

    Raises:
        ValueError: The series differ in length, have fewer than three values, or ``xs`` is
            constant.
    """
    n = len(xs)
    if n != len(ys) or n < 3:
        raise ValueError("slope needs two series of the same length, of at least 3 values")
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = math.fsum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        raise ValueError("slope needs a regressor that is not constant")
    b = math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    a = my - b * mx
    sse = math.fsum((y - a - b * x) ** 2 for x, y in zip(xs, ys, strict=True))
    se = math.sqrt(sse / (n - 2) / sxx)
    return {"intercept": a, "slope": b, "se": se, "t": b / se if se > 0 else math.nan}


def rebalanced(exposure: Sequence[float]) -> list[float]:
    """Each day's exposure after that day's rebalance: the exposure held over the next day.

    The harness rebalances at the close of a quarter's first day. So the book that a run holds
    over that day is still the last quarter's, and the new book shows from the next day.

    Args:
        exposure: The gross exposure held over each day.

    Returns:
        The exposure of the next day, and the last day's own exposure for the last day.
    """
    return [*exposure[1:], *exposure[-1:]]


def merge_exposure(rows: Sequence[Mapping[str, Any]],
                   other: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:  # fmt: skip
    """The rule's quarter rows, each with the other run's exposure as ``parent_exposure``.

    Args:
        rows: The rule's rows (``cryptovol_model.quarter_rows``).
        other: The other run's rows, for the same quarters.

    Returns:
        The rows, each with the key ``parent_exposure`` added.

    Raises:
        ValueError: The two lists do not hold the same quarters in the same order.
    """
    if [r["quarter"] for r in rows] != [r["quarter"] for r in other]:
        raise ValueError("the two runs' rows hold other quarters")
    return [{**r, "parent_exposure": o["exposure"]} for r, o in zip(rows, other, strict=True)]


def summed_variance(rows: Sequence[Mapping[str, Any]], key: str) -> float:
    """The summed yearly variance of a run over the quarters.

    A quarter's variance in the run is (its exposure × the book's realised volatility)².

    Args:
        rows: The quarters.
        key: The exposure's key, ``exposure`` or ``parent_exposure``.

    Returns:
        The sum over the quarters.
    """
    return math.fsum((r[key] * r["next_vol"]) ** 2 for r in rows)


def thirds(rows: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """The quarters in thirds by trailing volatility, with the two scales' exposure and risk.

    Args:
        rows: The quarters (:func:`merge_exposure`).

    Returns:
        For each third, low to high: the fields of ``cryptovol_model.tertiles``, then the mean
        exposure of the parent, the return per unit of realised volatility, and each run's
        share of its summed quarterly variance.
    """
    order = sorted(rows, key=lambda r: r["prior_vol"])
    base = cm.tertiles(order)
    total = {k: summed_variance(order, k) for k in ("exposure", "parent_exposure")}
    out, at = [], 0
    for t in base:
        group = order[at : at + t["quarters"]]
        at += t["quarters"]
        out.append({
            **t,
            "parent_exposure": statistics.fmean(r["parent_exposure"] for r in group),
            "pay": t["next_return"] / t["next_vol"],
            "risk_share": summed_variance(group, "exposure") / total["exposure"],
            "parent_risk_share": (summed_variance(group, "parent_exposure")
                                  / total["parent_exposure"]),
        })  # fmt: skip
    return out


def at_volatility(points: Sequence[Mapping[str, float]], vol: float, key: str) -> float:
    """A measure of a sweep at a realised volatility, by straight lines between the points.

    Args:
        points: The sweep's runs, each with ``volatility`` and ``key``, in any order.
        vol: The realised volatility to read at. It must lie within the points' range.
        key: The measure to read, such as ``excess_sharpe`` or ``max_dd``.

    Returns:
        The measure, read on the line between the two points on either side of ``vol``.

    Raises:
        ValueError: ``vol`` is outside the points' range of volatility.
    """
    pts = sorted(points, key=lambda p: p["volatility"])
    if not pts or not pts[0]["volatility"] <= vol <= pts[-1]["volatility"]:
        raise ValueError(f"{vol:.4f} is outside the sweep's volatility")
    for lo, hi in zip(pts, pts[1:], strict=False):
        if lo["volatility"] <= vol <= hi["volatility"]:
            span = hi["volatility"] - lo["volatility"]
            w = (vol - lo["volatility"]) / span if span > 0 else 0.0
            return lo[key] + w * (hi[key] - lo[key])
    return pts[0][key]  # one point only, at exactly ``vol``
