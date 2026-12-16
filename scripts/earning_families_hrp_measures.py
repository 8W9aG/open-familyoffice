"""The measures of the paper on ``futures-monthly-earning-families-hrp`` (#3206).

The generic measures are in ``flb_margin_free_equal_measures``, from the paper on
``football-flb-margin-free-equal``. They give a summary, excess returns, fixed mixes, risk
shares, the best mix in hindsight, the deflated Sharpe ratio and a paper trade's length. This
module adds the measures that only a mix under hierarchical risk parity (HRP) needs. No
function here reads a file or a store. ``scripts/earning_families_hrp_study.py`` reads
the record and calls them.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime

import numpy as np

from open_familyoffice import portfolio_weights

IDLE = 1e-12  # a sleeve whose return is within this of the bill rate's holds no position


def in_market(sleeve: Sequence[float], bills: Sequence[float]) -> list[bool]:
    """Whether a sleeve held a position on each date.

    A sleeve that holds no position earns the bill rate, so a return that differs from
    the bill rate's shows a position.

    Args:
        sleeve: The sleeve's returns.
        bills: The bill returns, on the same dates.

    Returns:
        True on each date where the return differs from the bill rate's.
    """
    return [abs(r - b) > IDLE for r, b in zip(sleeve, bills, strict=True)]


def month_starts(times: Sequence[datetime]) -> list[int]:
    """The index of each month's first date in a calendar.

    Args:
        times: The dates, in order.

    Returns:
        The indices, the first date's included.
    """
    return [i for i, t in enumerate(times)
            if i == 0 or (t.year, t.month) != (times[i - 1].year, times[i - 1].month)]  # fmt: skip


def static_weights(rule: str, sleeves: Mapping[str, Sequence[float]]) -> dict[str, float]:
    """One weighting rule's weights, fitted once on the whole of each sleeve's returns.

    Args:
        rule: ``"hrp"`` or ``"inverse volatility"``.
        sleeves: Each sleeve's returns, on one calendar.

    Returns:
        Each sleeve's weight. The weights sum to 1.

    Raises:
        ValueError: The rule is not known.
    """
    fits = {"hrp": portfolio_weights.hrp_weights,
            "inverse volatility": portfolio_weights.inverse_volatility_weights}  # fmt: skip
    if rule not in fits:
        raise ValueError(f"no weighting rule {rule!r}")
    names = list(sleeves)
    w = fits[rule](np.column_stack([np.asarray(sleeves[n], dtype=float) for n in names]))
    return {n: float(x) for n, x in zip(names, w, strict=True)}


def hrp_path(sleeves: Mapping[str, Sequence[float]], bills: Sequence[float],
             times: Sequence[datetime], window: int) -> dict[str, list[float]]:  # fmt: skip
    """HRP's weights on each date, set again at each month's first date.

    At each month's first date, the rule takes each sleeve that held a position on the
    date before. It fits HRP on the last ``window`` returns of those sleeves. A sleeve that held
    none, or whose returns in the window don't vary, gets 0. The weights then stay until
    the next month. With no such sleeve, every weight is 0, and the book holds bills.

    The harness fits HRP on each sleeve's current book, applied to the past prices of its
    contracts. This rule fits it on the sleeves' own past returns. So it approximates the
    recorded weights, and does not repeat them.

    Args:
        sleeves: Each sleeve's returns, on one calendar.
        bills: The bill returns, on the same dates.
        times: The dates.
        window: The returns in each fit.

    Returns:
        Each sleeve's weight on each date.
    """
    names = list(sleeves)
    held = {n: in_market(sleeves[n], bills) for n in names}
    path = {n: [0.0] * len(times) for n in names}
    starts = [*month_starts(times), len(times)]
    for at, end in zip(starts, starts[1:], strict=False):
        if at < window:
            continue
        cols = {n: np.asarray(sleeves[n][at - window:at], dtype=float) for n in names
                if held[n][at - 1]}  # fmt: skip
        active = [n for n, c in cols.items() if float(np.std(c)) > 0.0]
        if not active:
            continue
        w = portfolio_weights.hrp_weights(np.column_stack([cols[n] for n in active]))
        for n, x in zip(active, w, strict=True):
            path[n][at:end] = [float(x)] * (end - at)
    return path


def applied(sleeves: Mapping[str, Sequence[float]], path: Mapping[str, Sequence[float]],
            bills: Sequence[float]) -> list[float]:  # fmt: skip
    """The return of a weight path on the sleeves, with the rest of the capital in bills.

    Args:
        sleeves: Each sleeve's returns, on one calendar.
        path: Each sleeve's weight on each date.
        bills: The bill returns, on the same dates.

    Returns:
        Each date's return.
    """
    out = []
    for i, b in enumerate(bills):
        used = sum(path[n][i] for n in sleeves)
        out.append(sum(path[n][i] * sleeves[n][i] for n in sleeves) + (1 - used) * b)
    return out


def mean_weights(path: Mapping[str, Sequence[float]], start: int = 0) -> dict[str, float]:
    """Each sleeve's mean weight over a path, from one date.

    Args:
        path: Each sleeve's weight on each date.
        start: The index of the first date counted.

    Returns:
        Each sleeve's mean weight.

    Raises:
        ValueError: No date is counted.
    """
    out = {}
    for n, ws in path.items():
        tail = ws[start:]
        if not tail:
            raise ValueError("no date to count")
        out[n] = sum(tail) / len(tail)
    return out
