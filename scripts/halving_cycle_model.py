"""The pure measures of the paper on the strategy ``btc-halving-cycle`` (#2960).

``scripts/halving_cycle_study.py`` runs the harness and gives these functions the rule's
decision times, the halvings and the runs' monthly returns. Each function reads plain lists,
so the tests can check it on small series.
"""

from __future__ import annotations

import statistics
from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import Any

MONTH_DAYS = 365.25 / 12  # the mean length of a month, in days
HOURS_PER_MONTH = 13152 / 18  # the spec's 18 months are 13,152 hours, so a month is 730.67


def in_window(times: Sequence[str], halvings: Sequence[str], hours: float) -> list[bool]:
    """For each time, whether a halving happened in the last ``hours``.

    A halving at the time itself counts. A halving exactly ``hours`` before does not.

    Args:
        times: The decisions' ISO times.
        halvings: The halvings' ISO times.
        hours: The window, in hours.

    Returns:
        One flag for each time.
    """
    hs = [datetime.fromisoformat(h) for h in halvings]
    span = timedelta(hours=hours)
    out = []
    for t in times:
        now = datetime.fromisoformat(t)
        out.append(any(h <= now < h + span for h in hs))
    return out


def last_halving(time: str, halvings: Sequence[str]) -> str | None:
    """The latest halving at or before a time.

    Args:
        time: The ISO time.
        halvings: The halvings' ISO times.

    Returns:
        The halving's ISO time, or None when every halving is later.
    """
    now = datetime.fromisoformat(time)
    past = [h for h in halvings if datetime.fromisoformat(h) <= now]
    return max(past, key=datetime.fromisoformat) if past else None


def months_since(time: str, halvings: Sequence[str]) -> int | None:
    """The whole months from the latest halving to a time.

    Args:
        time: The ISO time.
        halvings: The halvings' ISO times.

    Returns:
        The months, rounded down, or None when no halving is at or before the time.
    """
    last = last_halving(time, halvings)
    if last is None:
        return None
    days = (datetime.fromisoformat(time) - datetime.fromisoformat(last)).total_seconds() / 86400
    return int(days // MONTH_DAYS)


def profile(months: Sequence[int], returns: Sequence[float], width: int) -> list[dict[str, Any]]:
    """The mean return in each bin of months since the halving.

    Args:
        months: Each month's count of months since the latest halving.
        returns: Each month's return, in the same order.
        width: The bin's width, in months.

    Returns:
        One row a bin that holds a month, in order: its first month, its count of months,
        and their mean and median return.
    """
    bins: dict[int, list[float]] = {}
    for m, r in zip(months, returns, strict=True):
        bins.setdefault(m // width * width, []).append(r)
    return [{"from": k, "to": k + width - 1, "months": len(v), "mean": statistics.fmean(v),
             "median": statistics.median(v)} for k, v in sorted(bins.items())]  # fmt: skip


def window_sizes(flags: Sequence[bool]) -> list[float]:
    """The rule's size at each decision: the whole book in the window, else nothing.

    Args:
        flags: For each decision, whether it is in the window.

    Returns:
        1.0 for each decision in the window, else 0.0.
    """
    return [1.0 if f else 0.0 for f in flags]
