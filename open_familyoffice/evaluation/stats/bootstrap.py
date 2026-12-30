"""The block bootstraps that the metrics and the tests share (#8, #11).

Each function draws the indices of one bootstrap sample of ``n`` periods. So paired
series, such as a strategy's and its benchmark's returns, are resampled together.

- :func:`circular` joins blocks of a fixed length, wrapping round at the end.
- :func:`stationary` joins blocks of random length, geometric with mean 1/q (Politis &
  Romano 1994), which Hansen's SPA test uses.
- :func:`alternative_paths` resamples circular blocks in vectorized NumPy to report drawdown
  and ruin over alternative histories (#445).
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from open_familyoffice.bootstrap_blocks import circular_batch as circular_batch  # its old home

BLOCK = 5  # default circular block length, matching StepM (verdict.Case.block)
REPS = 1000  # default alternative paths drawn for drawdown and ruin
RUIN = 0.5  # default drawdown fraction counted as ruin (50% of peak capital)
MAX_POINTS = 500  # maximum thinned period points kept for a fan chart (#1350)
HIST_BINS = 25  # default bin count for the max-drawdown histogram (#1350)
SHOWN_PATHS = 150  # the most paths kept whole for the path chart (#4992)
SHOWN_STEPS = 40  # the most steps of each kept path
CHUNK = 200  # paths evaluated per batch so peak memory stays bounded on long series


@dataclass(frozen=True)
class MonteCarlo:
    """Paired circular-block-bootstrap wealth bands and max-drawdown summary (#1350).

    Holds thinned x-axis indices (``xs``), wealth bands (``p05`` to ``p95``), and
    the paired benchmark median (``bench_p50``). Also stores realised wealth
    (``actual``), summary numbers, and histogram bins (``dd_edges``, ``dd_counts``).
    ``paths`` holds some of the wealth paths (#4992), each at the points of ``xs`` whose
    positions ``steps`` gives.
    """

    xs: tuple[int, ...]
    p05: tuple[float, ...]
    p25: tuple[float, ...]
    p50: tuple[float, ...]
    p75: tuple[float, ...]
    p95: tuple[float, ...]
    bench_p50: tuple[float, ...]
    actual: tuple[float, ...]
    actual_final: float
    actual_drawdown: float
    final_percentile: float
    drawdown_percentile: float
    below_start: float
    below_benchmark: float
    median_drawdown: float
    worst_drawdown: float
    ruin: float
    ruin_level: float
    dd_edges: tuple[float, ...]
    dd_counts: tuple[int, ...]
    reps: int
    block: int
    seed: int
    steps: tuple[int, ...]
    paths: tuple[tuple[float, ...], ...]


@dataclass(frozen=True)
class Paths:
    """Drawdown and ruin over circular-block-bootstrapped return paths (#445).

    Attributes:
        median_drawdown: Median maximum drawdown over the bootstrapped paths.
        worst_drawdown: 95th-percentile (5% worst) maximum drawdown over the paths.
        below_start: Share of paths that end below starting wealth.
        ruin: Share of paths whose maximum drawdown exceeds ``ruin_level``.
        ruin_level: The drawdown fraction counted as ruin, in (0, 1).
    """

    median_drawdown: float
    worst_drawdown: float
    below_start: float
    ruin: float
    ruin_level: float


def circular(n: int, block: int, rng: random.Random) -> list[int]:
    """The indices of one circular block bootstrap sample of ``n`` periods.

    Args:
        n: The number of periods, at least 1.
        block: The block length, from 1 to n.
        rng: The random source.

    Returns:
        ``n`` indices. Within a block they are consecutive, modulo n.

    Raises:
        ValueError: ``n`` is below 1, or ``block`` is not between 1 and n.
    """
    message = f"n {n} and block {block}: need n ≥ 1 and 1 ≤ block ≤ n"
    if n < 1:
        raise ValueError(message)
    if not 1 <= block <= n:
        raise ValueError(message)
    idx: list[int] = []
    while len(idx) < n:
        start = rng.randrange(n)
        idx.extend((start + k) % n for k in range(block))
    return idx[:n]


def stationary(n: int, q: float, rng: random.Random) -> list[int]:
    """The indices of one stationary bootstrap sample of ``n`` periods.

    Each next index follows the last one, modulo n, with probability 1 − q, and is drawn
    afresh with probability q. So blocks are geometric with mean length 1/q.

    Args:
        n: The number of periods, at least 1.
        q: The chance of a new block, in (0, 1].
        rng: The random source.

    Returns:
        ``n`` indices.

    Raises:
        ValueError: ``n`` is below 1, or ``q`` is not in (0, 1].
    """
    if n < 1 or not 0 < q <= 1:
        raise ValueError(f"n {n} and q {q}: need n ≥ 1 and 0 < q ≤ 1")
    randrange, rand = rng.randrange, rng.random
    cur = randrange(n)
    idx = [cur] * n
    # Walk forward with wraparound unless a new geometric block starts with probability q.
    for i in range(1, n):
        if rand() < q:
            cur = randrange(n)
        else:
            cur += 1
            if cur == n:
                cur = 0
        idx[i] = cur
    return idx


def alternative_paths(
    values: Sequence[float],
    *,
    block: int | None = None,
    reps: int = REPS,
    seed: int = 0,
    ruin: float = RUIN,
) -> Paths:
    """Drawdown and ruin across circular-block-bootstrapped return paths (#445).

    Uses the circular block scheme of :func:`circular` with StepM's default block length
    (:data:`BLOCK`). Vectorized NumPy evaluates :data:`CHUNK` paths at a time.

    Args:
        values: Period returns, at least 2.
        block: Circular block length, from 1 to ``len(values)``. Defaults to
            ``min(BLOCK, len(values))``.
        reps: Number of bootstrapped paths, at least 2.
        seed: Random seed for reproducibility.
        ruin: Maximum drawdown fraction counted as ruin, in (0, 1).

    Returns:
        Summary drawdown and ruin statistics across the bootstrapped paths.

    Raises:
        ValueError: ``len(values) < 2``, ``block`` is outside ``[1, len(values)]``,
            ``reps < 2``, or ``ruin`` is outside ``(0, 1)``.
    """
    n = len(values)
    used = min(BLOCK, n) if block is None else block
    if n < 2 or not 1 <= used <= n or reps < 2:
        raise ValueError(
            f"n {n}, block {used} and reps {reps}: need n ≥ 2, 1 ≤ block ≤ n, reps ≥ 2"
        )
    if not 0 < ruin < 1:
        raise ValueError(f"ruin {ruin} is not in (0, 1)")
    arr = np.asarray(values)
    blocks = math.ceil(n / used)
    # Draw block starts uniformly with wraparound modulo n, matching circular(). Draw them all
    # first, so the batch size never alters the paths.
    starts = np.random.default_rng(seed).integers(n, size=(reps, blocks, 1))
    offsets = np.arange(used)
    drawdowns, final = np.empty(reps), np.empty(reps)
    # All the paths at once took about 6 GiB on 147,000 hourly periods (#3568).
    for first in range(0, reps, CHUNK):
        batch = slice(first, first + CHUNK)
        drawn = starts[batch]
        idx = ((drawn + offsets) % n).reshape(len(drawn), blocks * used)[:, :n]
        wealth = np.cumprod(1.0 + arr[idx], axis=1)
        peak = np.maximum(1.0, np.maximum.accumulate(wealth, axis=1))
        drawdowns[batch] = np.max(1.0 - wealth / peak, axis=1)
        final[batch] = wealth[:, -1]
    return Paths(
        median_drawdown=float(np.quantile(drawdowns, 0.5)),
        worst_drawdown=float(np.quantile(drawdowns, 0.95)),
        below_start=float(np.mean(final < 1.0)),
        ruin=float(np.mean(drawdowns > ruin)),
        ruin_level=ruin,
    )


def _bandwidth(acf: np.ndarray, kn: int, thresh: float) -> int:
    """Find the Politis-White lag cutoff M from sample autocorrelations.

    Args:
        acf: Sample autocorrelations starting at lag 0.
        kn: Number of consecutive insignificant lags needed to stop.
        thresh: Significance threshold for ``|acf[k]|``.

    Returns:
        Bandwidth ``M`` in ``[0, len(acf) - 1]``. Zero means no lag is significant.
    """
    above = np.abs(acf[1:]) >= thresh
    m_max = len(above)
    m_hat = 0
    if m_max >= kn:
        # Stop at the first lag followed by kn insignificant autocorrelations.
        for lag in range(m_max - kn + 1):
            if not np.any(above[lag : lag + kn]):
                m_hat = lag
                break
        else:
            idx = np.flatnonzero(above)
            m_hat = int(idx[-1]) + 1
    else:
        idx = np.flatnonzero(above)
        m_hat = int(idx[-1]) + 1 if len(idx) else 0
    return min(2 * m_hat, m_max)


def politis_white_block(values: Sequence[float]) -> int:
    """Automatic circular-block length by Politis and White (2004) and Patton et al. (2009).

    Estimates the flat-top spectral bandwidth through FFT autocovariances and applies the
    circular block bootstrap variance constant ``D_CB = (4/3) g(0)^2``.

    Args:
        values: Period return series.

    Returns:
        Integer block length in ``[1, max(1, len(values))]``. Returns ``1`` for
        zero-variance or very short series.
    """
    x = np.asarray(values, dtype=np.float64)
    n = len(x)
    if n < 3 or float(np.max(x)) == float(np.min(x)):
        return 1
    centered = x - float(np.mean(x))
    kn = max(5, math.ceil(math.sqrt(math.log10(n))))
    m_max = min(n - 1, math.ceil(math.sqrt(n)) + kn)
    # Zero-padded FFT yields exact sample autocovariances in O(n log n) time.
    size = 1 << (2 * n - 1).bit_length()
    fx = np.fft.rfft(centered, n=size)
    acov = np.fft.irfft(fx * np.conj(fx))[: m_max + 1] / n
    band = _bandwidth(acov / acov[0], kn, 2.0 * math.sqrt(math.log10(n) / n))
    if band == 0:
        return 1
    ks = np.arange(1, band + 1, dtype=np.float64)
    u = ks / band
    weights = np.where(u <= 0.5, 1.0, 2.0 * (1.0 - u))
    rk = acov[1 : band + 1]
    big_g = 2.0 * float(np.sum(weights * ks * rk))
    g0 = float(acov[0]) + 2.0 * float(np.sum(weights * rk))
    if g0 <= 0.0 or big_g == 0.0:
        return 1
    d_cb = (4.0 / 3.0) * (g0 * g0)
    opt = math.cbrt(2.0 * big_g * big_g / d_cb * n)
    cap = max(1, min(n, math.ceil(min(3.0 * math.sqrt(n), n / 3.0))))
    return max(1, min(cap, round(opt)))


def _percentile(sample: np.ndarray, value: float) -> float:
    """Mid-rank percentile (0 to 100) of ``value`` within ``sample``.

    Args:
        sample: Resampled scalar values across paths.
        value: Realised value to rank against ``sample``.

    Returns:
        Percentile rank in ``[0.0, 100.0]``.
    """
    return 100.0 * float(np.mean(sample < value) + 0.5 * np.mean(sample == value))


def _dd_histogram(drawdowns: np.ndarray, bins: int) -> tuple[tuple[float, ...], tuple[int, ...]]:
    """Build histogram edges and counts for resampled maximum drawdowns.

    Args:
        drawdowns: Maximum drawdown for each resampled path.
        bins: Number of bins when ``drawdowns`` has positive spread.

    Returns:
        ``(edges, counts)`` tuples. A zero-drawdown distribution collapses to one bin.
    """
    hi = float(np.max(drawdowns))
    if hi <= 0.0:
        return (0.0, 0.01), (len(drawdowns),)
    counts, edges = np.histogram(drawdowns, bins=bins, range=(0.0, hi))
    return tuple(float(e) for e in edges), tuple(int(c) for c in counts)


def _sample_batches(
    ret: np.ndarray,
    ben: np.ndarray,
    cols: np.ndarray,
    block: int,
    reps: int,
    seed: int,
    chunk: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evaluate paired circular-block paths in fixed-size batches to cap memory.

    Args:
        ret: Strategy period returns as a 1-D float64 array.
        ben: Benchmark period returns aligned with ``ret``.
        cols: Thinned period column indices to keep for the wealth fan chart.
        block: Circular block length.
        reps: Total number of paths to draw.
        seed: Random seed for block start indices.
        chunk: Maximum number of paths evaluated at once.

    Returns:
        ``(sampled, bench_sampled, final_w, bench_final, max_dds)`` arrays.
    """
    n, m = len(ret), len(cols)
    blocks = math.ceil(n / block)
    # Draw all starts upfront so chunk size never alters the resampled paths.
    starts = np.random.default_rng(seed).integers(0, n, size=(reps, blocks), dtype=np.int32)
    offsets = np.arange(block, dtype=np.int32)
    sampled = np.empty((reps, m), dtype=np.float64)
    bench_sampled = np.empty((reps, m), dtype=np.float64)
    final_w = np.empty(reps, dtype=np.float64)
    bench_final = np.empty(reps, dtype=np.float64)
    max_dds = np.empty(reps, dtype=np.float64)
    for start in range(0, reps, chunk):
        stop = min(start + chunk, reps)
        idx = ((starts[start:stop, :, None] + offsets) % n).reshape(stop - start, blocks * block)[
            :, :n
        ]
        wealth = np.cumprod(1.0 + ret[idx], axis=1)
        sampled[start:stop] = wealth[:, cols]
        final_w[start:stop] = wealth[:, -1]
        peak = np.maximum(1.0, np.maximum.accumulate(wealth, axis=1))
        max_dds[start:stop] = np.max(1.0 - wealth / peak, axis=1)
        b_wealth = np.cumprod(1.0 + ben[idx], axis=1)
        bench_sampled[start:stop] = b_wealth[:, cols]
        bench_final[start:stop] = b_wealth[:, -1]
    return sampled, bench_sampled, final_w, bench_final, max_dds


def _validate_mc(
    n: int,
    bench_len: int,
    block: int,
    reps: int,
    ruin: float,
    max_points: int,
    bins: int,
    chunk: int,
) -> None:
    """Validate arguments to :func:`monte_carlo`.

    Args:
        n: Length of the return series.
        bench_len: Length of the benchmark series.
        block: Circular block length.
        reps: Number of resampled paths.
        ruin: Ruin drawdown threshold.
        max_points: Maximum sampled chart points.
        bins: Histogram bin count.
        chunk: Batch size of paths.

    Raises:
        ValueError: Any argument is out of range or lengths disagree.
    """
    if bench_len != n:
        raise ValueError(f"returns ({n}) and benchmark ({bench_len}) differ in length")
    if n < 2 or not 1 <= block <= n or reps < 2:
        raise ValueError(
            f"n {n}, block {block} and reps {reps}: need n ≥ 2, 1 ≤ block ≤ n, reps ≥ 2"
        )
    if not 0 < ruin < 1:
        raise ValueError(f"ruin {ruin} is not in (0, 1)")
    if max_points < 2 or bins < 1 or chunk < 1:
        raise ValueError(
            f"max_points {max_points}, bins {bins}, chunk {chunk}: invalid chart settings"
        )


def _banded(row: np.ndarray) -> tuple[float, ...]:
    """Prepend starting wealth ``1.0`` to a 1-D quantile row.

    Args:
        row: Quantile values across thinned period columns.

    Returns:
        Tuple starting at ``1.0`` followed by each float in ``row``.
    """
    return (1.0, *(float(v) for v in row))


def _shown(
    sampled: np.ndarray, final_w: np.ndarray
) -> tuple[tuple[int, ...], tuple[tuple[float, ...], ...]]:
    """Choose the paths and the steps that the path chart draws (#4992).

    The paths sit at evenly spaced ranks of final wealth. So the share of them that ends below
    any level is close to the share of all the paths.

    Args:
        sampled: Each path's wealth at the thinned columns, one row a path.
        final_w: Each path's final wealth.

    Returns:
        The steps, as positions in ``MonteCarlo.xs``, and each path's wealth there, from 1.
        The wealth has six significant digits, which keeps the disk cache small.
    """
    reps, points = sampled.shape
    count = min(reps, SHOWN_PATHS)
    ranks = (2 * np.arange(count) + 1) * reps // (2 * count)
    rows = np.argsort(final_w, kind="stable")[ranks]
    steps = np.unique(np.linspace(0, points, min(points, SHOWN_STEPS) + 1, dtype=np.intp))
    kept = sampled[np.ix_(rows, steps[1:] - 1)]
    paths = tuple((1.0, *(float(f"{v:.6g}") for v in row)) for row in kept)
    return tuple(int(s) for s in steps), paths


def monte_carlo(
    returns: Sequence[float],
    benchmark: Sequence[float],
    *,
    block: int | None = None,
    reps: int = REPS,
    seed: int = 0,
    ruin: float = RUIN,
    max_points: int = MAX_POINTS,
    bins: int = HIST_BINS,
    chunk: int = CHUNK,
) -> MonteCarlo:
    """Paired circular-block-bootstrap wealth bands and max-drawdown summary (#1350).

    Resamples ``returns`` and ``benchmark`` with the same circular blocks so pairs stay
    together. When ``block`` is None, :func:`politis_white_block` selects it from
    ``returns``.

    Args:
        returns: Strategy period returns, at least 2.
        benchmark: Benchmark period returns on the same periods.
        block: Circular block length in ``[1, len(returns)]``, or None for Politis-White.
        reps: Number of bootstrapped paths, at least 2.
        seed: Random seed for reproducibility.
        ruin: Maximum drawdown fraction counted as ruin, in ``(0, 1)``.
        max_points: Maximum period points kept for the fan chart, at least 2.
        bins: Bin count for the max-drawdown histogram, at least 1.
        chunk: Batch size of paths evaluated together, at least 1.

    Returns:
        Quantile wealth bands, benchmark median, histogram bins, summary statistics, and
        the paths that the path chart draws.
    """
    n = len(returns)
    used = politis_white_block(returns) if block is None else block
    _validate_mc(n, len(benchmark), used, reps, ruin, max_points, bins, chunk)
    ret, ben = np.asarray(returns, dtype=np.float64), np.asarray(benchmark, dtype=np.float64)
    # Thin long series to at most max_points evenly spaced columns, always ending at n - 1.
    cols = (
        np.arange(n, dtype=np.intp)
        if n <= max_points
        else np.unique(np.linspace(0, n - 1, max_points, dtype=np.intp))
    )
    sampled, b_sampled, final_w, b_final, max_dds = _sample_batches(
        ret, ben, cols, used, reps, seed, chunk
    )
    q = np.quantile(sampled, (0.05, 0.25, 0.5, 0.75, 0.95), axis=0)
    real_w = np.cumprod(1.0 + ret)
    real_peak = np.maximum(1.0, np.maximum.accumulate(real_w))
    actual_dd, actual_final = float(np.max(1.0 - real_w / real_peak)), float(real_w[-1])
    edges, counts = _dd_histogram(max_dds, bins)
    p05, p25, p50, p75, p95 = (_banded(row) for row in q)
    return MonteCarlo(
        (0, *(int(c) + 1 for c in cols)), p05, p25, p50, p75, p95,
        _banded(np.quantile(b_sampled, 0.5, axis=0)), _banded(real_w[cols]),
        actual_final, actual_dd, _percentile(final_w, actual_final),
        _percentile(max_dds, actual_dd), float(np.mean(final_w < 1.0)),
        float(np.mean(final_w < b_final)), float(np.quantile(max_dds, 0.5)),
        float(np.quantile(max_dds, 0.95)), float(np.mean(max_dds > ruin)),
        ruin, edges, counts, reps, used, seed, *_shown(sampled, final_w),
    )  # fmt: skip
