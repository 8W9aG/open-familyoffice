"""A price index from homes that sold more than once (#1714).

A home that sold twice gives a real return between two dates. The index is the path of prices
that fits all of them best, in the way of Case and Shiller (1987):

1. Fit the log return of each pair with one level for each month.
2. Fit the squared errors with a constant and the months between the sales. Homes drift apart
   over time, so a long pair says less about the market.
3. Fit the levels again, with each pair weighted by the inverse of that variance.

The levels are means of logs. So the index is the path of the typical home, not of the mean of
all homes, which a few large gains pull up.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from open_familyoffice.property.taxes import Floats, Months


@dataclass(frozen=True)
class Index:
    """A repeat-sales index.

    Attributes:
        levels: The level of each month, 1 in the first one.
        fixed: The variance of a home's log return that doesn't depend on the time held.
        drift: The variance that each month held adds.
        pairs: How many pairs it uses.
    """

    levels: Floats
    fixed: float
    drift: float
    pairs: int


def _solve(between: Floats, pull: Floats) -> Floats:
    """Solve the repeat-sales normal equations, anchored at 0 in month 0.

    Args:
        between: Weighted pair counts between ``(bought, sold)`` months.
        pull: Weighted net log-return pull for each month.

    Returns:
        The log levels, 0 in the first month.
    """
    links = between + between.T
    normal = np.diag(links.sum(axis=1)) - links
    return np.concatenate([[0.0], np.linalg.solve(normal[1:, 1:], pull[1:])])


def _fit(bought: Months, sold: Months, returns: Floats, weights: Floats, months: int) -> Floats:
    """The log level of each month that fits the pairs best.

    Args:
        bought: The month of each first sale.
        sold: The month of each second sale, later than the first.
        returns: The log return of each pair.
        weights: The weight of each pair.
        months: How many months.

    Returns:
        The levels, 0 in the first month.
    """
    between = np.asarray(
        np.bincount(bought * months + sold, weights, months * months),
        dtype=np.float64,  # pragma: no mutate, equivalent: bincount with float weights is float64
    ).reshape(months, months)
    pull = np.asarray(
        np.bincount(sold, weights * returns, months)
        - np.bincount(bought, weights * returns, months),
        dtype=np.float64,  # pragma: no mutate, equivalent: bincount with float weights is float64
    )
    return _solve(between, pull)


def build(bought: Months, sold: Months, returns: Floats, months: int) -> Index:
    """Fit the index.

    Args:
        bought: The month of each first sale, from 0.
        sold: The month of each second sale, later than the first.
        returns: The log return of each pair.
        months: How many months the index has.

    Returns:
        The index.

    Raises:
        ValueError: No pair has a sale in one of the months.
    """
    seen = np.bincount(bought, minlength=months) + np.bincount(sold, minlength=months)
    if not seen.all():
        raise ValueError(f"no home of a pair was sold in month {int(np.argmin(seen))}")
    held = (sold - bought).astype(np.float64)
    first = _fit(bought, sold, returns, np.ones_like(returns), months)
    errors = (returns - first[sold] + first[bought]) ** 2
    drift, fixed = np.polyfit(held, errors, 1)
    drift = max(float(drift), 0.0)
    fixed = max(float(np.mean(errors) - drift * held.mean()), 1e-6)
    levels = _fit(bought, sold, returns, 1 / (fixed + drift * held), months)
    return Index(np.exp(levels), fixed, drift, len(returns))


def _from_stats(counts: Floats, sum_r: Floats, sum_r2: Floats) -> Floats:
    """Fit Case-Shiller index levels from pair-month totals.

    Args:
        counts: Pair counts for each ``(bought, sold)`` month pair.
        sum_r: Sum of log returns for each ``(bought, sold)`` month pair.
        sum_r2: Sum of squared log returns for each ``(bought, sold)`` month pair.

    Returns:
        The index levels, 1 in the first month.
    """
    months = counts.shape[0]
    first = _solve(counts, sum_r.sum(axis=0) - sum_r.sum(axis=1))
    diff = first[None, :] - first[:, None]
    sse = sum_r2 - 2.0 * diff * sum_r + counts * (diff**2)
    idx = np.arange(months, dtype=np.float64)
    held = idx[None, :] - idx[:, None]
    total = float(counts.sum())
    mean_h = float((counts * held).sum()) / total
    mean_e = float(sse.sum()) / total
    centered = held - mean_h
    var_h = float((counts * (centered**2)).sum())
    drift = max(float((sse * centered).sum()) / var_h, 0.0) if var_h > 0.0 else 0.0
    fixed = max(mean_e - drift * mean_h, 1e-6)
    weights = 1.0 / (fixed + drift * np.maximum(held, 0.0))
    weighted_r = sum_r * weights
    levels = _solve(counts * weights, weighted_r.sum(axis=0) - weighted_r.sum(axis=1))
    return np.exp(levels)


def vintages(bought: Months, sold: Months, returns: Floats, cutoffs: Months) -> Floats:
    """Fit the index at each cutoff month using only pairs sold by that month.

    Aggregates pairs into ``(bought, sold)`` month totals once, then slices the prefix
    submatrix at each cutoff. The result matches :func:`build` on ``sold <= cutoff``.

    Args:
        bought: The month of each first sale, from 0.
        sold: The month of each second sale, later than the first.
        returns: The log return of each pair.
        cutoffs: The last sale month included in each fit.

    Returns:
        Array of shape ``(len(cutoffs), max(cutoffs) + 1)`` with each row's index levels
        from month 0 through its cutoff, and ``nan`` for later months or any cutoff where a
        month has no pair sale.
    """
    if not len(cutoffs):
        return np.empty((0, 0), dtype=np.float64)
    # Bin pairs once by (bought, sold) so each cutoff reuses its prefix submatrix.
    size = int(cutoffs.max()) + 1
    keep = sold < size
    b, s, r = bought[keep], sold[keep], returns[keep]
    flat = b * size + s
    counts = np.asarray(
        np.bincount(flat, minlength=size * size),
        dtype=np.float64,  # pragma: no mutate, equivalent: promoted to float64 in arithmetic
    ).reshape(size, size)
    sum_r = np.asarray(
        np.bincount(flat, weights=r, minlength=size * size),
        dtype=np.float64,  # pragma: no mutate, equivalent: bincount with float weights is float64
    ).reshape(size, size)
    sum_r2 = np.asarray(
        np.bincount(flat, weights=r * r, minlength=size * size),
        dtype=np.float64,  # pragma: no mutate, equivalent: bincount with float weights is float64
    ).reshape(size, size)
    out = np.full((len(cutoffs), size), np.nan)
    for row, cutoff in enumerate(cutoffs):
        months = int(cutoff) + 1
        c_sub = counts[:months, :months]
        if c_sub.any():
            try:
                out[row, :months] = _from_stats(
                    c_sub, sum_r[:months, :months], sum_r2[:months, :months]
                )
            except np.linalg.LinAlgError:
                continue
    return out
