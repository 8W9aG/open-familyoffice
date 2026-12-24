"""The pure measures of the paper on graph edges between a portfolio's holdings (#2458).

``scripts/edge_diversity_study.py`` reads the backdated builds and the series, and gives these
functions plain lists and arrays. So the tests can check each one on small inputs.

An edge links two tickers in three builds of the dependency graph. Do they then move together
more than their earlier correlation says? Does a weighting that raises the correlation of
such pairs make a book more diverse?
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from typing import Any

import numpy as np

from open_familyoffice.graph.graph import Edge
from open_familyoffice.portfolio_weights import (
    hrp_from_covariance,
    ledoit_wolf_cc,
    long_only_min_variance,
)

Key = tuple[str, str, str]  # an edge's source, target and method
Pair = frozenset[str]  # two tickers, in no order
CAP = 0.99  # the highest correlation that an adjustment can give a pair
DECILES = 10  # the bins of the earlier correlation that the permutation keeps


def keys(edges: Iterable[Edge], members: set[str]) -> set[Key]:
    """The usable edges of one build between two of the given members.

    Args:
        edges: The build's edges.
        members: The member keys that count, such as the tradable tickers.

    Returns:
        Each usable edge's source, target and method.
    """
    return {(e.source, e.target, e.method) for e in edges
            if e.usable and e.source in members and e.target in members}  # fmt: skip


def persistent(builds: Sequence[set[Key]]) -> set[Key]:
    """The edges that are usable in each build, as the rule of #967 reads persistence.

    Args:
        builds: Each build's usable edges (:func:`keys`), at least one.

    Returns:
        The edges in every build.

    Raises:
        ValueError: No build is given.
    """
    if not builds:
        raise ValueError("persistence needs at least one build")
    return set.intersection(*builds)


def pairs(found: Iterable[Key], method: str | None = None) -> dict[Pair, int]:
    """The pairs of tickers that the edges link, with the number of directions linked.

    Args:
        found: The edges.
        method: Only this method's edges, or None for every method.

    Returns:
        For each linked pair, 1 when one ticker leads the other, and 2 when each leads.
    """
    ways: dict[Pair, set[str]] = {}
    for source, target, m in found:
        if method in (None, m) and source != target:
            ways.setdefault(frozenset((source, target)), set()).add(source)
    return {p: len(s) for p, s in ways.items()}


def correlation(x: Sequence[float | None], y: Sequence[float | None],
                least: int) -> float | None:  # fmt: skip
    """The correlation of two series on the dates where both have a value.

    Args:
        x: One series.
        y: The other, on the same dates.
        least: The fewest shared dates to give a value.

    Returns:
        The Pearson correlation, or None with too few dates or no spread.
    """
    both = [(a, b) for a, b in zip(x, y, strict=True) if a is not None and b is not None]
    if len(both) < least:
        return None
    a, b = np.array([p[0] for p in both]), np.array([p[1] for p in both])
    if a.std() == 0 or b.std() == 0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def deciles(values: Sequence[float], bins: int = DECILES) -> list[int]:
    """The bin of each value, by rank, from 0 to ``bins`` - 1.

    Args:
        values: The values.
        bins: The number of bins.

    Returns:
        Each value's bin, in the order of ``values``.
    """
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0] * len(values)
    for rank, i in enumerate(order):
        out[i] = rank * bins // len(values)
    return out


def binned_gap(after: np.ndarray, linked: np.ndarray, bins: np.ndarray) -> float:
    """The mean of ``after`` for linked pairs less that of unlinked pairs in the same bin.

    Each bin's gap is weighted by its linked pairs, so the gap compares like with like on
    the earlier correlation. A bin with no linked or no unlinked pair is left out.

    Args:
        after: Each pair's value after the builds.
        linked: Whether each pair is linked, as booleans.
        bins: Each pair's bin of the earlier correlation (:func:`deciles`), as integers.

    Returns:
        The weighted gap, or NaN when no bin has both kinds of pair.
    """
    size = int(bins.max()) + 1
    n_in = np.bincount(bins, weights=linked, minlength=size)
    n_out = np.bincount(bins, weights=~linked, minlength=size)
    s_in = np.bincount(bins, weights=after * linked, minlength=size)
    s_out = np.bincount(bins, weights=after * ~linked, minlength=size)
    both = (n_in > 0) & (n_out > 0)
    if not both.any():
        return math.nan
    gaps = s_in[both] / n_in[both] - s_out[both] / n_out[both]
    return float((gaps * n_in[both]).sum() / n_in[both].sum())


def permutation(after: Sequence[float], linked: Sequence[bool], bins: Sequence[int],
                draws: int, seed: int) -> dict[str, float]:  # fmt: skip
    """The binned gap, and how often a shuffle of the links within bins reaches it.

    Args:
        after: Each pair's value after the builds.
        linked: Whether each pair is linked.
        bins: Each pair's bin of the earlier correlation.
        draws: The number of shuffles.
        seed: Their seed.

    Returns:
        The gap, the shuffles' mean and 95th percentile, and the one-sided p-value, which
        counts the observed gap as one draw.
    """
    y, flags, b = np.asarray(after, float), np.asarray(linked, bool), np.asarray(bins, int)
    gap = binned_gap(y, flags, b)
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(b == g) for g in np.unique(b)]
    null = np.empty(draws)
    shuffled = flags.copy()
    for k in range(draws):
        for members in groups:
            shuffled[members] = rng.permutation(flags[members])
        null[k] = binned_gap(y, shuffled, b)
    above = int((null >= gap).sum())
    return {"gap": gap, "null_mean": float(null.mean()),
            "null_95": float(np.quantile(null, 0.95)), "p": (above + 1) / (draws + 1)}  # fmt: skip


def ols(y: Sequence[float], columns: Mapping[str, Sequence[float]]) -> dict[str, Any]:
    """A least-squares fit of ``y`` on the columns and a constant, with plain errors.

    Args:
        y: The outcome.
        columns: Each regressor by name.

    Returns:
        Each coefficient and its standard error by name, the constant, and the count.
    """
    names = list(columns)
    x = np.column_stack([np.ones(len(y)), *(np.asarray(columns[n], float) for n in names)])
    beta, *_ = np.linalg.lstsq(x, np.asarray(y, float), rcond=None)
    resid = np.asarray(y, float) - x @ beta
    sigma2 = float(resid @ resid) / (len(y) - x.shape[1])
    se = np.sqrt(np.diag(sigma2 * np.linalg.inv(x.T @ x)))
    return {"n": len(y), "const": float(beta[0]),
            **{n: float(b) for n, b in zip(names, beta[1:], strict=True)},
            **{f"{n}_se": float(s) for n, s in zip(names, se[1:], strict=True)}}  # fmt: skip


def nearest_psd(cov: np.ndarray) -> np.ndarray:
    """The matrix with its negative eigenvalues set to a small positive floor.

    Args:
        cov: A symmetric matrix.

    Returns:
        A positive definite matrix near it.
    """
    sym = 0.5 * (cov + cov.T)
    values, vectors = np.linalg.eigh(sym)
    floor = 1e-10 * max(float(np.max(np.abs(values))), 1e-300)
    out: np.ndarray = vectors @ np.diag(np.maximum(values, floor)) @ vectors.T
    return out


def raised(cov: np.ndarray, linked: np.ndarray, delta: float) -> np.ndarray:
    """The covariance with the correlation of each linked pair raised by ``delta``.

    Args:
        cov: The covariance matrix.
        linked: A boolean matrix, True where a pair shares a persistent edge.
        delta: The rise in correlation; a pair's correlation stays at most :data:`CAP`.

    Returns:
        The adjusted covariance, made positive definite (:func:`nearest_psd`).
    """
    sd = np.sqrt(np.diag(cov))
    corr = cov / np.outer(sd, sd)
    up = np.where(linked, np.minimum(corr + delta, CAP), corr)
    np.fill_diagonal(up, 1.0)
    return nearest_psd(up * np.outer(sd, sd))


def lead(returns: np.ndarray) -> np.ndarray:
    """One lag of cross-covariance, at Bartlett's weight of a half: 0.5 (G1 + G1').

    This is the data's own allowance for one ticker leading another by a day, which needs no
    graph. Added to a covariance, it gives the first term of Newey and West's estimator.

    Args:
        returns: The returns, one row a day and one column a ticker.

    Returns:
        The symmetric matrix to add to a covariance.
    """
    x = returns - returns.mean(axis=0)
    gamma1 = x[1:].T @ x[:-1] / (x.shape[0] - 1)
    out: np.ndarray = 0.5 * (gamma1 + gamma1.T)
    return out


def lagged(returns: np.ndarray) -> np.ndarray:
    """The sample covariance with :func:`lead` added. It is positive semi-definite.

    Args:
        returns: The returns, one row a day and one column a ticker.

    Returns:
        The covariance matrix.
    """
    return np.cov(returns, rowvar=False, ddof=1) + lead(returns)


Weigher = Callable[[np.ndarray], np.ndarray]  # a trailing window of returns to weights


def weighers(linked: np.ndarray, delta: float) -> dict[str, Weigher]:
    """The six weightings that the basket test compares.

    Args:
        linked: The basket's linked pairs, as in :func:`raised`.
        delta: The rise in correlation for a linked pair.

    Returns:
        HRP and shrunk minimum variance, each plain, with the edges, and with one lag. Each
        variant changes only its own base's covariance, so a paired difference isolates it.
    """
    return {
        "hrp": lambda r: hrp_from_covariance(np.cov(r, rowvar=False, ddof=1)),
        "hrp_edges": lambda r: hrp_from_covariance(
            raised(np.cov(r, rowvar=False, ddof=1), linked, delta)
        ),
        "hrp_lag": lambda r: hrp_from_covariance(nearest_psd(lagged(r))),
        "minvar": lambda r: long_only_min_variance(ledoit_wolf_cc(r)),
        "minvar_edges": lambda r: long_only_min_variance(raised(ledoit_wolf_cc(r), linked, delta)),
        "minvar_lag": lambda r: long_only_min_variance(nearest_psd(ledoit_wolf_cc(r) + lead(r))),
    }


def book(returns: np.ndarray, starts: Sequence[int], window: int,
         weigh: Weigher) -> tuple[np.ndarray, float]:  # fmt: skip
    """A book's daily simple returns from its first rebalance, and its mean turnover.

    At each start, the book takes the weights that ``weigh`` gives on the ``window`` days
    before it, and holds them to the next start. The returns are log returns, so the book's
    day is the weighted sum of each ticker's simple return.

    Args:
        returns: Daily log returns, one row a day and one column a ticker, with no gaps.
        starts: The rows where the book rebalances, in order, each at least ``window``.
        window: The trailing rows that a weighting reads.
        weigh: The weighting.

    Returns:
        The book's simple return on each day from the first start, and its mean turnover
        at a rebalance after the first.
    """
    simple = np.expm1(returns)
    out, turns, before = [], [], None
    for i, start in enumerate(starts):
        stop = starts[i + 1] if i + 1 < len(starts) else len(returns)
        w = weigh(returns[start - window : start])
        if before is not None:
            turns.append(float(np.abs(w - before).sum()))
        out.append(simple[start:stop] @ w)
        before = w
    return np.concatenate(out), float(np.mean(turns)) if turns else 0.0


def measures(daily: np.ndarray, weeks: Sequence[int]) -> dict[str, float]:
    """A book's volatility over weeks and days, its yearly return and its maximum drawdown.

    Args:
        daily: The book's simple return on each weekday.
        weeks: Each day's week, as a number that rises with time.

    Returns:
        The yearly volatility of weekly and of daily returns, the yearly return, and the
        largest fall from a peak.
    """
    logs = np.log1p(daily)
    by_week: dict[int, float] = {}
    for w, r in zip(weeks, logs, strict=True):
        by_week[w] = by_week.get(w, 0.0) + float(r)
    weekly = np.array(list(by_week.values()))
    wealth = np.exp(np.cumsum(logs))
    peak = np.maximum.accumulate(np.concatenate([[1.0], wealth]))[1:]
    return {"vol_weekly": float(weekly.std(ddof=1) * math.sqrt(52)),
            "vol_daily": float(logs.std(ddof=1) * math.sqrt(261)),
            "a_year": float(math.exp(logs.mean() * 261) - 1),
            "max_dd": float(np.max(1 - wealth / peak))}  # fmt: skip


def paired(diffs: Sequence[float]) -> dict[str, float]:
    """The mean, median and t-statistic of paired differences, and the share below zero.

    Args:
        diffs: Each basket's difference.

    Returns:
        The summary. The t-statistic treats the baskets as independent, which they are not,
        since they share tickers.
    """
    d = np.asarray(diffs, float)
    sd = float(d.std(ddof=1)) if len(d) > 1 else math.nan
    return {"n": len(d), "mean": float(d.mean()), "median": float(np.median(d)),
            "t": float(d.mean() / (sd / math.sqrt(len(d)))) if sd and sd > 0 else math.nan,
            "below": float(np.mean(d < 0))}  # fmt: skip
