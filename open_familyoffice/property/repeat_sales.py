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
    between = np.bincount(bought * months + sold, weights, months * months).reshape(months, months)
    pull = (np.bincount(sold, weights * returns, months)
            - np.bincount(bought, weights * returns, months))  # fmt: skip
    links = between + between.T
    normal = np.diag(links.sum(axis=1)) - links
    return np.concatenate([[0.0], np.linalg.solve(normal[1:, 1:], pull[1:])])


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
