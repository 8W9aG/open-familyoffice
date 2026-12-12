"""The pure measures of the paper on the strategy ``vwehx-curve-inversion-exit`` (#2570).

``scripts/curve_exit_experiments.py`` runs the harness and gives these functions its daily
returns. The rule decides once a quarter, as in ``scripts/lending_model.py``, whose segments,
timed returns and nulls this paper uses too. An exit is a run of consecutive quarters in which
the rule holds bills. Each function reads plain lists, so the tests can check it on small
series.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from lending_model import Segment


def exits(states: Sequence[bool]) -> list[tuple[int, int]]:
    """The runs of consecutive segments in which the rule holds bills.

    Args:
        states: Whether each segment holds the fund.

    Returns:
        For each run, the index of its first segment and one past its last segment.
    """
    out, start = [], None
    for i, held in enumerate(states):
        if not held and start is None:
            start = i
        elif held and start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, len(states)))
    return out


def exit_rows(times: Sequence[str], asset: Sequence[float], bills: Sequence[float],
              segs: Sequence[Segment], states: Sequence[bool]) -> list[dict[str, Any]]:  # fmt: skip
    """One row for each exit: its days, and the fund's and the bills' returns over it.

    In an exit the rule earns the bills, and the fund held earns the fund. ``gain`` is the
    bills' growth over the fund's growth, less 1. It is what the exit adds to the rule's
    wealth against the fund held, before costs.

    Args:
        times: The end of each period.
        asset: The fund's daily returns.
        bills: The bills' daily returns on the same days.
        segs: The segments (``lending_model.segments``).
        states: Whether each segment holds the fund.

    Returns:
        The rows, in order. ``first`` and ``last`` are the exit's first and last days, and
        ``quarters`` its number of segments.
    """
    rows = []
    for a, b in exits(states):
        start, stop = segs[a][0], segs[b - 1][1]
        fund = math.prod(1 + r for r in asset[start:stop]) - 1
        bill = math.prod(1 + r for r in bills[start:stop]) - 1
        rows.append({"first": times[start][:10], "last": times[stop - 1][:10],
                     "quarters": b - a, "fund": fund, "bills": bill,
                     "gain": (1 + bill) / (1 + fund) - 1})  # fmt: skip
    return rows


def held_through(states: Sequence[bool], span: tuple[int, int]) -> list[bool]:
    """The states with one exit filled in: the rule holds the fund through it.

    Args:
        states: Whether each segment holds the fund.
        span: The exit's first segment and one past its last (:func:`exits`).

    Returns:
        The new states.
    """
    return [held or span[0] <= i < span[1] for i, held in enumerate(states)]


def sign_p(wins: int, n: int) -> float:
    """The one-sided p-value of a sign test: the chance of ``wins`` or more of ``n`` at 1/2.

    Args:
        wins: The number of exits that gained.
        n: The number of exits.

    Returns:
        The p-value.
    """
    return math.fsum(math.comb(n, k) for k in range(wins, n + 1)) / 2**n


def trigger(days: Sequence[str], values: Sequence[float], before: str,
            window: int) -> dict[str, Any] | None:  # fmt: skip
    """The values at or below zero in the last ``window`` values before a day.

    This finds the inverted days that made the rule leave the fund. It reads the values by
    their own dates, not by when they were known, so it describes an exit and decides none.

    Args:
        days: The days of the spread, as "YYYY-MM-DD", in order.
        values: The spread on each day.
        before: The exit's first day. Values on or after it are left out.
        window: The number of values that the rule reads.

    Returns:
        The first and the last day at or below zero, their number and the lowest value; or
        None when no value is at or below zero.
    """
    last = sum(1 for d in days if d < before)
    picked = [(d, v) for d, v in zip(days[last - window : last], values[last - window : last],
                                      strict=True) if v <= 0]  # fmt: skip
    if not picked:
        return None
    return {"first": picked[0][0], "last": picked[-1][0], "days": len(picked),
            "lowest": min(v for _, v in picked)}  # fmt: skip


def thin(days: Sequence[str], values: Sequence[float], every: int) -> list[list[Any]]:
    """Every ``every``-th value of a series, and its last value, for a figure.

    Args:
        days: The days, in order.
        values: One value for each day.
        every: Keep one value in this many.

    Returns:
        [day, value] pairs.
    """
    keep = [*range(0, len(days), every)]
    if keep and keep[-1] != len(days) - 1:
        keep.append(len(days) - 1)
    return [[days[i], values[i]] for i in keep]
