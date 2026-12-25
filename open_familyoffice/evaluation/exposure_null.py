"""Exposure-matched and ticker-weight-shifted permutation nulls (#1535, #4158, #4251, #4282).

Splits the null helpers out of :mod:`exposure_benchmark` to keep both modules compact.
The null shuffles the active blocks among the idle periods. A unit with few idle periods has
few such placements, and then the percentile is close to 0, 0.5 or 1 whatever its timing. So
below :data:`MIN_PLACEMENTS` the null circularly shifts gross exposure against the benchmark
(#4251). Those shifts almost tie when that exposure is almost constant while the unit holds
something. Then the null shifts per-ticker weights against per-ticker excess returns instead
(#4158, #4282). A unit that holds a short always gets that null, because gross exposure drops
the sign and the choice of ticker, which hold its timing (#4282).
"""

from __future__ import annotations

import math
import random
from collections import Counter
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
MIN_PLACEMENTS = REPS  # a placement null needs as many placements as it has draws (#4251)
# The spread of a book (:func:`_moved`) from which a shift tests its timing (#4282). A shifted
# null's standard deviation is about this spread times the standard error of the benchmark's mean. So
# below 10% the null is ten times narrower than the noise in that mean, and its percentile says
# whether the unit beat the mean, not whether its timing was good.
MIN_MOVED = 0.1
# The three nulls of :func:`method`: what each one moves.
PLACEMENTS, EXPOSURE, WEIGHTS = "placements", "exposure", "weights"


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


def _few_placements(blocks: Sequence[np.ndarray], n: int) -> bool:
    """Whether ``blocks`` have too few distinct placements in ``n`` periods for a null (#4251).

    Blocks keep one idle period or more between them. So ``a`` blocks take ``a`` of the
    ``idle + 1`` gaps, in each order that differs.

    Args:
        blocks: The active blocks, at least one.
        n: Number of periods.

    Returns:
        True below :data:`MIN_PLACEMENTS`, or below ``n`` in a shorter run. A circular shift
        has only ``n`` values, so there the placements are the finer null. Always True for a
        single placement.
    """
    n_idle = n - sum(len(blk) for blk in blocks)
    same = Counter(blk.tobytes() for blk in blocks)
    orders = math.factorial(len(blocks)) // math.prod(map(math.factorial, same.values()))
    return math.comb(n_idle + 1, len(blocks)) * orders < max(2, min(MIN_PLACEMENTS, n))


def _moved(weights: np.ndarray) -> float:
    """How far a book's weights spread around their own means, as a share of the book (#4282).

    One column gives its relative standard deviation. With many tickers, each period's
    distances are summed before they are squared. So the share doesn't shrink with the number
    of tickers, as the standard deviation of each weight does. A rule that moves the book in a
    few periods only counts more than it would in a mean distance.

    Args:
        weights: The weights, one row for each period in the market and one column for each
            ticker. Or one column of gross exposures.

    Returns:
        The root mean square over the periods of the summed distance of each weight from its
        ticker's mean, over the mean gross exposure.

    Examples:
        >>> _moved(np.array([[1.0], [1.0]]))
        0.0
        >>> _moved(np.array([[1.0, 0.0], [0.0, 1.0]]))
        1.0
    """
    gaps = np.abs(weights - weights.mean(axis=0)).sum(axis=1)
    return float(np.sqrt((gaps**2).mean()) / np.abs(weights).sum(axis=1).mean())


def method(exposures: Sequence[float], weights: Sequence[Mapping[str, float]] = ()) -> str | None:
    """Which null :func:`exposure_null` draws for these exposures (#4251, #4282).

    Args:
        exposures: Per-period gross exposures.
        weights: Per-period signed weights by ticker, or empty when unknown.

    Returns:
        :data:`WEIGHTS` when the unit ever holds a short. Otherwise :data:`PLACEMENTS` when
        the active blocks have enough distinct placements. Otherwise :data:`WEIGHTS` when
        the gross exposure spreads less than :data:`MIN_MOVED` while in the market, or
        :data:`EXPOSURE` when it spreads more. None when the strategy never enters the market.
    """
    blocks = _active_blocks(exposures)
    if not blocks:
        return None
    if any(w < -TOLERANCE for held in weights for w in held.values()):
        return WEIGHTS
    if not _few_placements(blocks, len(exposures)):
        return PLACEMENTS
    return WEIGHTS if _moved(np.concatenate(blocks)[:, None]) < MIN_MOVED else EXPOSURE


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


def _weight_null(
    obs: float,
    exposures: Sequence[float],
    weights: Sequence[Mapping[str, float]],
    ticker_excess_map: Mapping[str, Sequence[float]] | None,
    reps: int,
    rng: random.Random,
) -> tuple[float, float] | None:
    """Circular-shift null over per-ticker weights (#4158, #4282).

    Returns None when weights or ticker excess returns are missing, or no held ticker matches
    ``ticker_excess_map``. Also None when the book spreads less than :data:`MIN_MOVED` while
    the strategy holds something, and its idle periods give too few distinct placements.

    Args:
        obs: Strategy mean excess return over bills.
        exposures: Per-period gross exposures.
        weights: Per-period signed weights by ticker.
        ticker_excess_map: Per-ticker period excess returns over bills, or None.
        reps: Number of circular shifts to sample.
        rng: Random number generator.

    Returns:
        ``(percentile, p_value)``, or None when the weight-shift null does not apply.

    Raises:
        ValueError: ``weights`` or any held ticker's excess series has length different from
            ``exposures``.
    """
    n = len(exposures)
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
    held = w_mat[np.any(w_mat != 0, axis=1)]
    # A few idle periods aren't a change of weights (#4251). Many are: they test the entries.
    if _moved(held) < MIN_MOVED and _few_placements(_active_blocks(exposures), n):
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
    """Block-shuffled exposure-matched null for asset strategies (#1535, #4158, #4251).

    Holds ``benchmark`` on random calendar periods. Keeps the exact in-market count, every
    active run length, and each active period's gross exposure. Idle periods earn the bill
    rate. With too few distinct placements, circularly shifts the exposures against
    ``benchmark`` instead (#4251). When the exposure is also almost constant while in the
    market, or the unit holds a short, shifts ``weights`` against ``ticker_excess``. Returns
    None there when weights are absent or almost constant (#4158, #4282).

    Args:
        returns: Strategy period returns.
        benchmark: Asset or benchmark period returns on the same times.
        exposures: Strategy gross exposure in each period.
        bills: Per-period bill returns, or empty for zero.
        reps: Number of random paths to draw, at least 1.
        seed: Random seed for reproducibility.
        weights: Optional per-period signed weights by ticker, for the weight shift.
        ticker_excess: Optional per-ticker period excess returns over bills, for the weight
            shift.

    Returns:
        ``(percentile, p_value)`` of the strategy's mean excess return over bills in the null
        distribution, or None when the strategy never enters the market or the null does not apply.

    Raises:
        ValueError: ``reps`` is under 1 or series lengths differ.
    """
    if reps < 1:
        raise ValueError(f"reps must be at least 1: {reps}")
    bill_arr = _validate_series(returns, benchmark, exposures, bills)
    drawn = method(exposures, weights)
    if drawn is None:
        return None
    blocks = _active_blocks(exposures)
    n = len(returns)
    # Lengths are validated above, so strict is equivalent.
    rpairs = zip(returns, bill_arr, strict=True)  # pragma: no mutate
    bpairs = zip(benchmark, bill_arr, strict=True)  # pragma: no mutate
    obs = math.fsum(r - b for r, b in rpairs) / n
    bx = np.asarray([m - b for m, b in bpairs])
    n_idle = n - sum(len(blk) for blk in blocks)
    rng = random.Random(seed)
    if drawn == WEIGHTS:
        return _weight_null(obs, exposures, weights, ticker_excess, reps, rng)
    if drawn == EXPOSURE:
        # Almost always in the market with varying exposure: test sizing by circular shifts.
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
