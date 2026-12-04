"""The pure measures of the paper on the strategy ``vwehx-lending-standards`` (#1855).

``scripts/lending_experiments.py`` runs the harness and gives these functions its daily
returns. The rule decides once a quarter: it holds the fund for the whole quarter or holds
bills. A segment is the days from one decision to the next, and a state is True when the
rule holds the fund in the segment. Each function reads plain lists, so the tests can check
it on small series. The yearly measures come from ``scripts/cryptovol_model.py``.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from itertools import pairwise
from typing import Any

import cryptovol_model as cm

Segment = tuple[int, int]  # the first day of a segment, and one past its last day


def segments(times: Sequence[str], decided: Sequence[str]) -> list[Segment]:
    """The days that each decision holds.

    A decision at the close of one day sets the weights of the periods that end after it.

    Args:
        times: The end of each period, as ISO 8601 times, in order.
        decided: The day of each decision, as "YYYY-MM-DD", in order.

    Returns:
        For each decision, its first period's index and one past its last period's index.
        A decision on or after the last day holds no period, so it is left out.
    """
    starts = []
    for day in decided:
        first = next((i for i, t in enumerate(times) if t[:10] > day), None)
        if first is not None:
            starts.append(first)
    return list(zip(starts, [*starts[1:], len(times)], strict=True))


def timed(asset: Sequence[float], bills: Sequence[float], segs: Sequence[Segment],
          states: Sequence[bool]) -> list[float]:  # fmt: skip
    """The daily returns of the fund in each segment whose state is True, else of bills.

    This is the rule before costs. A day before the first segment earns bills.

    Args:
        asset: The fund's daily returns.
        bills: The bills' daily returns on the same days.
        segs: The segments (:func:`segments`).
        states: Whether each segment holds the fund.

    Returns:
        The daily returns.
    """
    out = list(bills)
    for (start, stop), held in zip(segs, states, strict=True):
        if held:
            out[start:stop] = asset[start:stop]
    return out


def excess_sharpe(returns: Sequence[float], bills: Sequence[float], ann: float) -> float:
    """The yearly Sharpe ratio of the returns over the bills, as ``cryptovol_model.risk`` gives.

    Args:
        returns: The daily returns.
        bills: The bills' daily returns on the same days.
        ann: The periods in a year.

    Returns:
        The ratio.
    """
    return cm.risk(returns, bills, dd_se=False, ann=ann)["excess_sharpe"]


def shift_null(asset: Sequence[float], bills: Sequence[float], segs: Sequence[Segment],
               states: Sequence[bool], ann: float) -> list[float]:  # fmt: skip
    """The Sharpe ratio of each circular shift of the states, other than no shift.

    A shift keeps the share of quarters in the fund. It also keeps the length of each run
    of quarters. But it puts each run at the wrong time.

    Args:
        asset: The fund's daily returns.
        bills: The bills' daily returns on the same days.
        segs: The segments.
        states: The rule's states.
        ann: The periods in a year.

    Returns:
        One ratio for each shift from 1 to the number of segments less 1.
    """
    n = len(states)
    return [excess_sharpe(timed(asset, bills, segs, [*states[k:], *states[:k]]), bills, ann)
            for k in range(1, n)]  # fmt: skip


def permutation_null(asset: Sequence[float], bills: Sequence[float], segs: Sequence[Segment],
                     states: Sequence[bool], ann: float, *, reps: int,
                     seed: int) -> list[float]:  # fmt: skip
    """The Sharpe ratios of random orders of the states.

    A random order keeps the share of quarters in the fund, but not the runs of quarters.

    Args:
        asset: The fund's daily returns.
        bills: The bills' daily returns on the same days.
        segs: The segments.
        states: The rule's states.
        ann: The periods in a year.
        reps: The number of random orders.
        seed: The seed of the random orders.

    Returns:
        One ratio for each order.
    """
    rng, order, out = random.Random(seed), list(states), []
    for _ in range(reps):
        rng.shuffle(order)
        out.append(excess_sharpe(timed(asset, bills, segs, order), bills, ann))
    return out


def null_summary(value: float, null: Sequence[float]) -> dict[str, float]:
    """Where a value falls in a null distribution.

    Args:
        value: The rule's value.
        null: The null's values.

    Returns:
        The null's size, mean, 5th, 50th and 95th percentiles, and the p-value: the share
        of the null at or above the value.
    """
    ordered = sorted(null)
    q = statistics.quantiles(ordered, n=20, method="inclusive")
    return {
        "size": len(ordered),
        "mean": statistics.fmean(ordered),
        "p05": q[0],
        "p50": statistics.median(ordered),
        "p95": q[-1],
        "p_value": sum(1 for x in ordered if x >= value) / len(ordered),
    }


def segment_rows(times: Sequence[str], asset: Sequence[float], bills: Sequence[float],
                 segs: Sequence[Segment],
                 states: Sequence[bool]) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each segment: its first day, its state, and the fund's return over bills.

    Args:
        times: The end of each period.
        asset: The fund's daily returns.
        bills: The bills' daily returns on the same days.
        segs: The segments.
        states: The rule's states.

    Returns:
        The rows. ``excess`` is the fund's compound return less the bills' compound return.
    """
    rows = []
    for (start, stop), held in zip(segs, states, strict=True):
        fund = math.prod(1 + r for r in asset[start:stop]) - 1
        bill = math.prod(1 + r for r in bills[start:stop]) - 1
        rows.append({"start": times[start][:10], "held": held, "fund": fund, "bills": bill,
                     "excess": fund - bill})  # fmt: skip
    return rows


def split_by_state(rows: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """The fund's excess return in the quarters that the rule holds it, and in the others.

    Args:
        rows: The segments' rows (:func:`segment_rows`).

    Returns:
        For each state: the number of quarters, the mean and the standard deviation of the
        excess, and the share of quarters above bills. Then Welch's t-statistic of the
        difference of the means, in less the out.
    """
    out: dict[str, Any] = {}
    for name, held in (("in", True), ("out", False)):
        xs = [r["excess"] for r in rows if r["held"] is held]
        out[name] = {"quarters": len(xs), "mean": statistics.fmean(xs),
                     "sd": statistics.stdev(xs),
                     "hit_rate": sum(x > 0 for x in xs) / len(xs)}  # fmt: skip
    a, b = out["in"], out["out"]
    se = math.sqrt(a["sd"] ** 2 / a["quarters"] + b["sd"] ** 2 / b["quarters"])
    out["welch_t"] = (a["mean"] - b["mean"]) / se
    return out


def outside(times: Sequence[str], values: Sequence[float], start: str, end: str) -> list[float]:
    """The values of the days that are not from ``start`` to ``end``.

    Args:
        times: The days' times.
        values: One value for each day.
        start: The first day left out, as "YYYY-MM-DD".
        end: The last day left out, as "YYYY-MM-DD".

    Returns:
        The values of the other days, in order.
    """
    return [v for t, v in zip(times, values, strict=True) if not start <= t[:10] <= end]


def inside(times: Sequence[str], values: Sequence[float], start: str, end: str) -> list[float]:
    """The values of the days from ``start`` to ``end``, inclusive.

    Args:
        times: The days' times.
        values: One value for each day.
        start: The first day, as "YYYY-MM-DD".
        end: The last day, as "YYYY-MM-DD".

    Returns:
        The values of those days, in order.
    """
    return [v for t, v in zip(times, values, strict=True) if start <= t[:10] <= end]


def blocks(values: Sequence[float], days: int) -> list[float]:
    """The compound returns of the whole blocks of ``days`` days, in order.

    A last block with fewer days is left out.

    Args:
        values: The daily returns.
        days: The days in a block.

    Returns:
        One return for each whole block.
    """
    whole = len(values) - len(values) % days
    return [math.prod(1 + r for r in values[i : i + days]) - 1 for i in range(0, whole, days)]


def autocorrelation(values: Sequence[float]) -> float:
    """The first-order autocorrelation of a series, about its mean.

    Stale prices, such as a fund's net asset value in a falling market, make it positive.

    Args:
        values: The series.

    Returns:
        The correlation of each value with the value before it.
    """
    mean = statistics.fmean(values)
    dev = [v - mean for v in values]
    return math.fsum(a * b for a, b in pairwise(dev)) / math.fsum(d * d for d in dev)
