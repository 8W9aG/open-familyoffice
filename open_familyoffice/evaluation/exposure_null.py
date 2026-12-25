"""Exposure-matched and ticker-weight-shifted permutation nulls (#1535, #4158).

Splits the null helpers out of :mod:`exposure_benchmark` to keep both modules compact.
When gross exposure varies over time, the null shuffles active blocks or circularly shifts
gross exposure against the benchmark. When gross exposure is constant and positive, every
exposure shift ties, so the null shifts per-ticker weights against per-ticker excess returns
instead (#4158).
"""

from __future__ import annotations

import math
import random
from collections.abc import Mapping, Sequence
from itertools import pairwise
from typing import TYPE_CHECKING

import numpy as np

from open_familyoffice.costs import futures
from open_familyoffice.costs.cash import TOLERANCE
from open_familyoffice.data.markets import paydates

if TYPE_CHECKING:  # the harness imports stress, which imports exposure_benchmark
    from open_familyoffice.evaluation.harness import Market

REPS = 1000  # random exposure-matched paths drawn for the null (#1535)


def _active_blocks(exposures: Sequence[float]) -> list[np.ndarray]:
    """Split ``exposures`` into contiguous positive-exposure runs (#1535).

    Args:
        exposures: Per-period gross exposures.

    Returns:
        List of 1-D numpy arrays, one per maximal contiguous active block.
    """
    blocks: list[np.ndarray] = []
    start: int | None = None
    for i, g in enumerate(exposures):
        if g > 0 and start is None:
            start = i
        elif g <= 0 and start is not None:
            blocks.append(np.asarray(exposures[start:i]))
            start = None
    if start is not None:
        blocks.append(np.asarray(exposures[start:]))
    return blocks


def _validate_series(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float],
) -> tuple[float, ...]:
    """Validate matching lengths across series and return per-period bill returns.

    Args:
        returns: Strategy period returns.
        benchmark: Benchmark period returns.
        exposures: Per-period gross exposures.
        bills: Per-period bill returns, or empty for zero.

    Returns:
        Bill returns matching ``returns``, defaulting to zeros when ``bills`` is empty.

    Raises:
        ValueError: Any non-empty series has a different length from ``returns``.
    """
    n = len(returns)
    if len(benchmark) != n or len(exposures) != n:
        raise ValueError(
            f"series lengths differ: returns={n}, benchmark={len(benchmark)}, "
            f"exposures={len(exposures)}"
        )
    if bills and len(bills) != n:
        raise ValueError(f"bills length {len(bills)} differs from returns length {n}")
    return tuple(bills) if bills else (0.0,) * n


def _null_stats(obs: float, nulls: Sequence[float]) -> tuple[float, float]:
    """Empirical percentile and exact one-sided permutation p-value of ``obs`` in ``nulls``.

    Uses :data:`TOLERANCE` so float rounding ties count as ties rather than strict wins.

    Args:
        obs: Observed strategy statistic.
        nulls: Non-empty sequence of null draw statistics.

    Returns:
        ``(percentile, p_value)``, with half credit on ties for the percentile.
    """
    reps = len(nulls)
    less = sum(v < obs - TOLERANCE for v in nulls)
    ties = sum(abs(v - obs) <= TOLERANCE for v in nulls)
    ge = reps - less
    return (less + 0.5 * ties) / reps, (1 + ge) / (reps + 1)


def _is_constant(exposures: Sequence[float]) -> bool:
    """Whether ``exposures`` stays within :data:`TOLERANCE` of one level across all periods.

    Args:
        exposures: Non-empty per-period gross exposures.

    Returns:
        True when the largest and smallest exposures differ by at most :data:`TOLERANCE`.
    """
    return max(exposures) - min(exposures) <= TOLERANCE


def _weight_null(
    obs: float,
    n: int,
    weights: Sequence[Mapping[str, float]],
    ticker_excess_map: Mapping[str, Sequence[float]] | None,
    reps: int,
    rng: random.Random,
) -> tuple[float, float] | None:
    """Circular-shift null over per-ticker weights for constant-exposure strategies (#4158).

    Returns None when weights or ticker excess returns are missing, no held ticker matches
    ``ticker_excess_map``, or weights stay constant.

    Args:
        obs: Strategy mean excess return over bills.
        n: Number of periods.
        weights: Per-period signed weights by ticker.
        ticker_excess_map: Per-ticker period excess returns over bills, or None.
        reps: Number of circular shifts to sample.
        rng: Random number generator.

    Returns:
        ``(percentile, p_value)``, or None when the weight-shift null does not apply.

    Raises:
        ValueError: ``weights`` or any held ticker's excess series has length different from ``n``.
    """
    if not weights or not ticker_excess_map:
        return None
    if len(weights) != n:
        raise ValueError(f"weights length {len(weights)} differs from returns length {n}")
    tickers = sorted({t for h in weights for t, w in h.items() if w} & ticker_excess_map.keys())
    if not tickers:
        return None
    for t in tickers:
        if len(ticker_excess_map[t]) != n:
            raise ValueError(
                f"ticker_excess[{t!r}] length {len(ticker_excess_map[t])} differs from "
                f"returns length {n}"
            )
    w_mat = np.array([[h.get(t, 0.0) for t in tickers] for h in weights])
    if not np.any(np.ptp(w_mat, axis=0) > TOLERANCE):
        return None
    rx_mat = np.column_stack([ticker_excess_map[t] for t in tickers])
    # Circular cross-correlation gives sum_i W[i] * RX[(i - s) mod n] for every shift s.
    corr = np.fft.irfft(
        np.sum(np.fft.rfft(w_mat, axis=0) * np.conj(np.fft.rfft(rx_mat, axis=0)), axis=1),
        n=n,
    )
    nulls = [float(corr[rng.randrange(n)]) / n for _ in range(reps)]
    return _null_stats(obs, nulls)


def ticker_excess(
    m: Market, held: Sequence[Mapping[str, float]], bills: Sequence[float]
) -> dict[str, list[float]]:
    """Per-ticker period excess returns over bills matching :func:`harness.simulate` (#4158).

    Funded assets subtract the period bill return. Futures and currency pairs post no capital,
    so they do not subtract bills; currency pairs add their period carry.

    Args:
        m: The market.
        held: Per-period weights held by the run.
        bills: Per-period bill returns, or empty for zero.

    Returns:
        Mapping from each held ticker present in ``m.closes`` to its period excess returns.
    """
    n = len(held)
    tickers = sorted({t for h in held for t, w in h.items() if w} & m.closes.keys())
    if not tickers or len(m.times) != n + 1:
        return {}
    bill_arr = tuple(bills) if bills else (0.0,) * n
    ex_divs = paydates.by_bar(m.dividends, m.times)
    out = {t: [0.0] * n for t in tickers}
    for i, (start, end) in enumerate(pairwise(m.times)):
        bar_divs = ex_divs.get(end, {})
        bill = bill_arr[i]
        for t in tickers:
            closes = m.closes[t]
            c0 = closes.get(start)
            if c0 is not None and c0 > 0 and end in closes:
                move = (futures.period_close(m, t, end) + sum(bar_divs.get(t, {}).values())) / c0
                carry = m.carry.get(t, {}).get(end, 0.0)
                funded = t not in m.carry and t not in m.multipliers
                out[t][i] = (move - 1.0) + carry - (bill if funded else 0.0)
    return out


def exposure_null(
    returns: Sequence[float],
    benchmark: Sequence[float],
    exposures: Sequence[float],
    bills: Sequence[float] = (),
    *,
    reps: int = REPS,
    seed: int = 0,
    weights: Sequence[Mapping[str, float]] = (),
    ticker_excess: Mapping[str, Sequence[float]] | None = None,
) -> tuple[float, float] | None:
    """Block-shuffled exposure-matched null for asset strategies (#1535, #4158).

    Holds ``benchmark`` on random calendar periods. Keeps the exact in-market count, every
    active run length, and each active period's gross exposure. Idle periods earn the bill
    rate. When gross exposure is constant and positive, circularly shifts ``weights`` against
    ``ticker_excess`` instead, or returns None when weights are absent or constant (#4158).

    Args:
        returns: Strategy period returns.
        benchmark: Asset or benchmark period returns on the same times.
        exposures: Strategy gross exposure in each period.
        bills: Per-period bill returns, or empty for zero.
        reps: Number of random paths to draw, at least 1.
        seed: Random seed for reproducibility.
        weights: Optional per-period signed weights by ticker for constant-exposure runs.
        ticker_excess: Optional per-ticker period excess returns over bills for constant-exposure
            runs.

    Returns:
        ``(percentile, p_value)`` of the strategy's mean excess return over bills in the null
        distribution, or None when the strategy never enters the market or the null does not apply.

    Raises:
        ValueError: ``reps`` is under 1 or series lengths differ.
    """
    if reps < 1:
        raise ValueError(f"reps must be at least 1: {reps}")
    bill_arr = _validate_series(returns, benchmark, exposures, bills)
    blocks = _active_blocks(exposures)
    if not blocks:
        return None
    n = len(returns)
    # Lengths are validated above, so strict is equivalent.
    rpairs = zip(returns, bill_arr, strict=True)  # pragma: no mutate
    bpairs = zip(benchmark, bill_arr, strict=True)  # pragma: no mutate
    obs = math.fsum(r - b for r, b in rpairs) / n
    bx = np.asarray([m - b for m, b in bpairs])
    n_idle = n - sum(len(blk) for blk in blocks)
    rng = random.Random(seed)
    if n_idle == 0:
        if _is_constant(exposures):
            return _weight_null(obs, n, weights, ticker_excess, reps, rng)
        # Always in the market with varying exposure: test sizing timing by circular shifts.
        exp_arr = np.asarray(exposures)
        nulls = [float(np.dot(exp_arr, np.roll(bx, rng.randrange(n)))) / n for _ in range(reps)]
        return _null_stats(obs, nulls)
    # Stars-and-bars placement keeps non-adjacent active blocks and exact run lengths.
    a = len(blocks)
    free = n_idle - (a - 1)
    order = list(blocks)
    nulls = []
    for _ in range(reps):
        rng.shuffle(order)
        cuts = sorted(rng.sample(range(free + a), a))
        total = 0.0
        used = 0
        for cut, blk in zip(cuts, order, strict=True):  # pragma: no mutate, equivalent: same len
            pos = cut + used
            size = len(blk)
            total += float(np.dot(blk, bx[pos : pos + size]))
            used += size
        nulls.append(total / n)
    return _null_stats(obs, nulls)
