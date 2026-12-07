"""Pure measures for the paper on the strategy ``pre-fomc-drift-hourly`` (#2054).

``scripts/fomc_hourly_experiments.py`` runs the harness on hourly SPY bars and passes plain
lists to these functions, so unit tests can check every measure on small synthetic series.
"""

from __future__ import annotations

import math
import random
import statistics
from collections.abc import Sequence
from datetime import datetime
from typing import Any

# One-sided 5% test with 80% power: (z_0.05 + z_0.20)^2 = (1.6449 + 0.8416)^2 = 6.1827.
Z_TEST = 1.6449
Z_POWER = 0.8416
FIXED_NUMERATOR = (Z_TEST + Z_POWER) ** 2
WINDOW_HOURS = ("15:30", "09:30", "10:30", "11:30", "12:30")


def windows_from_mask(mask: Sequence[bool]) -> list[tuple[int, int]]:
    """Return contiguous ``True`` spans ``(start, stop)`` from a bar-level holding mask.

    Args:
        mask: Whether the strategy holds SPY on each hourly bar.

    Returns:
        Half-open index pairs ``(start, stop)`` for each held window, in order.
    """
    out: list[tuple[int, int]] = []
    i, n = 0, len(mask)
    while i < n:
        if mask[i]:
            j = i
            while j < n and mask[j]:
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def window_excess(
    returns: Sequence[float],
    bills: Sequence[float],
    start: int,
    stop: int,
    *,
    include_exit: bool = True,
) -> float:
    """Compounded excess return over bills across one held window.

    Args:
        returns: Bar-level strategy returns.
        bills: Bar-level bill returns on the same bars.
        start: First held bar index.
        stop: One past the last held bar index.
        include_exit: When True, also include bar ``stop`` where the exit cost is booked.

    Returns:
        Compounded return of the window less compounded bill return over the same bars.
    """
    end = min(stop + 1, len(returns)) if include_exit else stop
    r_tot = math.prod(1.0 + returns[k] for k in range(start, end)) - 1.0
    b_tot = math.prod(1.0 + bills[k] for k in range(start, end)) - 1.0
    return r_tot - b_tot


def series_stats(values: Sequence[float]) -> dict[str, float]:
    """Summary statistics for a list of window or bar excess returns.

    Args:
        values: Excess returns, one per window or bar.

    Returns:
        Count, mean, sample standard deviation, one-sample t-statistic against zero,
        hit rate (share strictly positive), and sum.
    """
    n = len(values)
    if n == 0:
        return {"count": 0, "mean": 0.0, "sd": 0.0, "t": 0.0, "hit_rate": 0.0, "sum": 0.0}
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if n > 1 else 0.0
    t_stat = mean / (sd / math.sqrt(n)) if sd > 0 else 0.0
    return {
        "count": n,
        "mean": mean,
        "sd": sd,
        "t": t_stat,
        "hit_rate": sum(x > 0 for x in values) / n,
        "sum": math.fsum(values),
    }


def candidate_windows(
    ny_times: Sequence[datetime],
    spy_returns: Sequence[float],
    bills: Sequence[float],
) -> list[dict[str, Any]]:
    """Every complete 5-bar trading window (15:30 eve through 12:30 next day) on the grid.

    Args:
        ny_times: New York local timestamps for each hourly bar.
        spy_returns: Gross hourly SPY total returns on the same bars.
        bills: Hourly bill returns on the same bars.

    Returns:
        One dict per complete trading day with ``date``, ``start`` index, compounded
        5-bar ``excess``, and part excess returns ``eve``, ``night`` and ``morning``.
    """
    hhmm = [t.strftime("%H:%M") for t in ny_times]
    out: list[dict[str, Any]] = []
    for k in range(1, len(ny_times) - 3):
        if tuple(hhmm[k - 1 : k + 4]) != WINDOW_HOURS:
            continue
        if ny_times[k].date() != ny_times[k + 3].date():
            continue
        out.append(
            {
                "date": ny_times[k].strftime("%Y-%m-%d"),
                "start": k - 1,
                "excess": window_excess(spy_returns, bills, k - 1, k + 4, include_exit=False),
                "eve": spy_returns[k - 1] - bills[k - 1],
                "night": spy_returns[k] - bills[k],
                "morning": window_excess(spy_returns, bills, k + 1, k + 4, include_exit=False),
            }
        )
    return out


def random_placebo(values: Sequence[float], n: int, *, reps: int, seed: int) -> list[float]:
    """Mean window excess over ``reps`` random draws of ``n`` non-FOMC windows.

    Args:
        values: Gross excess returns of non-FOMC 5-bar windows.
        n: Number of windows to draw without replacement per replicate.
        reps: Number of replicates.
        seed: Random seed.

    Returns:
        Mean excess return for each replicate.
    """
    rng = random.Random(seed)
    pool = list(values)
    return [statistics.fmean(rng.sample(pool, n)) for _ in range(reps)]


def shift_placebo(
    values: Sequence[float],
    indices: Sequence[int],
    *,
    shifts: Sequence[int],
) -> list[float]:
    """Mean window excess when FOMC window positions shift circularly by ``shifts`` trading days.

    Args:
        values: Gross excess returns of all complete 5-bar windows in chronological order.
        indices: Positions of FOMC windows in ``values``.
        shifts: Day offsets to shift ``indices`` by, wrapping modulo ``len(values)``.

    Returns:
        Mean excess return for each shift.
    """
    m = len(values)
    return [statistics.fmean(values[(i + k) % m] for i in indices) for k in shifts]


def null_summary(value: float, null: Sequence[float]) -> dict[str, float]:
    """Where an observed statistic falls inside a placebo null distribution.

    Args:
        value: Observed FOMC statistic.
        null: Replicate values from the placebo null.

    Returns:
        Null size, mean, 5th/50th/95th percentiles, and one-sided upper p-value.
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


def paper_trade_length(sharpe: float, *, events_per_year: float = 8.0) -> dict[str, float | None]:
    """Fixed paper-trade length for a one-sided 5% test with 80% power.

    Uses ``T = 6.18 / S^2`` years from the ``paper-trading-length`` paper, expressed in
    both calendar years and FOMC windows.

    Args:
        sharpe: Planned live annual Sharpe ratio over bills.
        events_per_year: Scheduled FOMC statements per year.

    Returns:
        ``years`` and ``windows``, or ``None`` for both when ``sharpe <= 0``.
    """
    if sharpe <= 0:
        return {"years": None, "windows": None}
    years = FIXED_NUMERATOR / (sharpe * sharpe)
    return {"years": years, "windows": years * events_per_year}


def breakeven_spread(gross_mean: float, fee_cost: float) -> float:
    """Round-trip bid-ask spread at which a window's net excess return reaches zero.

    Args:
        gross_mean: Mean gross excess return per window before spread and fees.
        fee_cost: Mean fixed commission per round trip as a fraction of notional.

    Returns:
        Breakeven full round-trip spread, floored at zero.
    """
    return max(0.0, gross_mean - fee_cost)
