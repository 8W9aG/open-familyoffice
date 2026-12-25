"""The pure measures of the paper on the strategy ``crypto-mayer-multiple`` (#2011).

``scripts/mayer_multiple_study.py`` runs the harness and gives these functions its closes and
daily returns. Each function reads plain lists, so the tests can check it on small series.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import studentised_gap

from open_familyoffice.evaluation.stats.bootstrap import circular_batch

ANN = 365.0  # crypto trades every day, so a year has 365 daily periods


def multiple(closes: Sequence[float], window: int) -> float | None:
    """The last close over the mean of the last ``window`` closes: the Mayer multiple.

    Args:
        closes: The closes known at the decision, oldest first.
        window: The closes that the mean spans.

    Returns:
        The multiple, or None when fewer than ``window`` closes are known.
    """
    if len(closes) < window:
        return None
    return closes[-1] / statistics.fmean(closes[-window:])


def quarter_starts(times: Sequence[str]) -> list[tuple[str, int, int]]:
    """The calendar quarters of the days, each with its first and one-past-last index.

    Args:
        times: The days' ISO 8601 times, in order.

    Returns:
        ("YYYYQn", start, stop) for each quarter, in order.
    """
    out: list[tuple[str, int, int]] = []
    for i, t in enumerate(times):
        label = f"{t[:4]}Q{(int(t[5:7]) - 1) // 3 + 1}"
        if out and out[-1][0] == label:
            out[-1] = (label, out[-1][1], i + 1)
        else:
            out.append((label, i, i + 1))
    return out


def compound(returns: Sequence[float]) -> float:
    """The compound return of the daily returns.

    Args:
        returns: The daily returns.

    Returns:
        The product of 1 + r, less 1.
    """
    return math.prod(1.0 + r for r in returns) - 1.0


def quarter_rows(
    times: Sequence[str],
    closes: Mapping[str, Mapping[str, float]],
    runs: Mapping[str, Sequence[float]],
    window: int,
    cap: float,
) -> list[dict[str, Any]]:
    """One row for each quarter: each coin's multiple at its start, and each run's return.

    Period ``i`` runs from ``times[i]`` to ``times[i + 1]``, and the weights that it holds
    are set at ``times[i]``. A quarter's periods are those that start in it. Its multiple
    reads each close up to and including its first time, as the harness's feed shows them.
    These include the closes from before the run's first time.

    Args:
        times: The run's times, as ISO 8601 strings: one more than each run's returns.
        closes: Each coin's close at each time that it has one, with the same ISO 8601 form
            as ``times``, so that the strings sort in time order.
        runs: Each run's return over each period.
        window: The rule's window, in days.
        cap: The rule's cap.

    Returns:
        A row a quarter. ``multiple`` holds each coin's multiple, or None when the coin has
        fewer than ``window`` closes. ``out`` lists the coins whose multiple is at the cap
        or above. ``coin`` holds each coin's return over the quarter, or None when it has
        no close at the quarter's first or last time.
    """
    rows = []
    for label, start, stop in quarter_starts(times[:-1]):
        mult: dict[str, float | None] = {}
        coin: dict[str, float | None] = {}
        for ticker, by_time in closes.items():
            known = [v for t, v in sorted(by_time.items()) if t <= times[start]]
            mult[ticker] = multiple(known, window)
            first, last = by_time.get(times[start]), by_time.get(times[stop])
            coin[ticker] = None if first is None or last is None else last / first - 1.0
        rows.append({
            "quarter": label,
            "start": times[start][:10],
            "periods": stop - start,
            "multiple": mult,
            "out": sorted(t for t, v in mult.items() if v is not None and v >= cap),
            "coin": coin,
            "runs": {k: compound(v[start:stop]) for k, v in runs.items()},
        })  # fmt: skip
    return rows


def log_gap(a: Sequence[float], b: Sequence[float], start: int = 0, stop: int | None = None
            ) -> float:  # fmt: skip
    """The log growth of ``a`` less that of ``b`` over the days ``start`` to ``stop``.

    Log growth adds over spans, so the gaps of disjoint spans sum to the whole gap.

    Args:
        a: The first run's daily returns.
        b: The second run's daily returns, on the same days.
        start: The first day's index.
        stop: One past the last day's index, or None for the end.

    Returns:
        The sum of log(1 + a) − log(1 + b).
    """
    end = len(a) if stop is None else stop
    return math.fsum(math.log1p(x) - math.log1p(y) for x, y in zip(a[start:end], b[start:end],
                                                                     strict=True))  # fmt: skip


def attribution(runs: Mapping[str, Sequence[float]], chain: Sequence[str]) -> list[dict[str, Any]]:
    """The log-growth gap between each pair of neighbours in ``chain``.

    The gaps telescope: they sum to the gap between the chain's first and last runs.

    Args:
        runs: Each run's daily returns, on the same days.
        chain: The runs' names, from the rule to the benchmark.

    Returns:
        One row a step, with its gap and its gap as a ratio of wealth.
    """
    out = []
    for a, b in zip(chain[:-1], chain[1:], strict=True):
        gap = log_gap(runs[a], runs[b])
        out.append({"from": a, "to": b, "log_gap": gap, "wealth_ratio": math.exp(gap)})
    return out


def annual_sharpe(values: Sequence[float] | np.ndarray, ann: float = ANN) -> float:
    """The yearly Sharpe ratio of excess returns.

    Args:
        values: The daily returns over bills.
        ann: The periods in a year.

    Returns:
        The daily mean over the daily standard deviation, times the root of ``ann``.
    """
    arr = np.asarray(values, dtype=float)
    return float(arr.mean() / arr.std(ddof=1) * math.sqrt(ann))


def sharpe_gap(
    a: Sequence[float],
    b: Sequence[float],
    *,
    block: int,
    replicates: int,
    seed: int,
    ann: float = ANN,
) -> dict[str, float]:
    """A circular-block-bootstrap interval on the Sharpe ratio of ``a`` less that of ``b``.

    Both series take the same rows in each replicate, so the days stay paired.

    Args:
        a: The first run's daily returns over bills.
        b: The second run's daily returns over bills, on the same days.
        block: The block's length, in days.
        replicates: How many replicates to draw.
        seed: The seed of the draws.
        ann: The periods in a year.

    Returns:
        The gap, its 2.5% and 97.5% points, the share of replicates at or below 0, and the
        two-sided p-value of Ledoit and Wolf's studentised test in the same blocks (#4022).
    """
    xa, xb = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    # One set of rows serves both series, so each replicate keeps the days paired.
    rows = circular_batch(len(xa), block, replicates, random.Random(seed))
    scale = math.sqrt(ann)

    def ratios(values: np.ndarray) -> np.ndarray:
        """The yearly Sharpe ratio of each replicate.

        Args:
            values: The daily returns over bills.
        """
        sample = values[rows]
        return sample.mean(axis=1) / sample.std(axis=1, ddof=1) * scale

    diff = ratios(xa) - ratios(xb)
    return {
        "gap": annual_sharpe(xa, ann) - annual_sharpe(xb, ann),
        "low": float(np.quantile(diff, 0.025)),
        "high": float(np.quantile(diff, 0.975)),
        "at or below zero": float((diff <= 0).mean()),
        "p_studentised": studentised_gap.p_value(xa, xb, block),
    }


def gate(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """How often the cap could act, and how often it did, over the quarters.

    Args:
        rows: The quarters, from :func:`quarter_rows`.

    Returns:
        For each coin, the quarter starts with a multiple, those at the cap or above, and
        the highest multiple at a start with its quarter.
    """
    out: dict[str, Any] = {}
    for ticker in rows[0]["multiple"] if rows else ():
        read = [(r["multiple"][ticker], r["quarter"]) for r in rows
                if r["multiple"][ticker] is not None]  # fmt: skip
        out[ticker] = {
            "read": len(read),
            "closed": [r["quarter"] for r in rows if ticker in r["out"]],
            "highest": max(read)[0] if read else None,
            "highest quarter": max(read)[1] if read else None,
        }
    return {"quarters": len(rows), "coins": out}
