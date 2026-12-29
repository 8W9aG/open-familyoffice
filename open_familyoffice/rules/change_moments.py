"""Summary statistics of a window's one-bar changes, for the rule grammar.

The interpreter's ``volatility``, ``downside``, ``skewness`` and ``efficiency`` operators read
a window of levels and call :func:`moment` on them (#2029, #1302, #4907).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.stats import skew

from open_familyoffice.rules.interpreter_context import Short

# The smallest window that each moment reads.
LEAST = {"volatility": 2, "downside": 1, "skewness": 3}
OPS = (*LEAST, "efficiency")  # every windowed operator that reads window + 1 levels


def _efficiency(arr: np.ndarray) -> float:
    """Kaufman's efficiency ratio of ``arr``: net move over the path's length (#1302).

    Args:
        arr: The window's levels, oldest first.

    Returns:
        The ratio, in ``[0, 1]``.

    Raises:
        Short: The sum of absolute one-bar moves is 0.
    """
    path = float(np.sum(np.abs(np.diff(arr))))
    if path == 0.0:
        raise Short
    return float(abs(arr[-1] - arr[0]) / path)


def moment(op: str, levels: Sequence[float]) -> float:
    """The ``op`` of the one-bar changes of ``levels``.

    ``volatility`` is the standard deviation of the changes, with the count less 1 as the
    divisor. ``downside`` is their downside deviation at a reference of 0. It is the root
    of the mean, over all the changes, of each fall's square. A rise counts as 0. ``skewness`` is
    their third central moment over the cube of their standard deviation, both with the count
    as the divisor. ``efficiency`` is Kaufman's efficiency ratio: the net change over the sum
    of absolute one-bar changes (#1302).

    Args:
        op: ``volatility``, ``downside``, ``skewness`` or ``efficiency``.
        levels: The window's levels, oldest first: one more than the changes.

    Returns:
        The value.

    Raises:
        Short: There are too few changes, a level before the last is 0 (for every ``op`` but
            ``efficiency``), there is no spread (``skewness``), or the path length is 0.
    """
    arr = np.asarray(levels)
    if op == "efficiency":
        return _efficiency(arr)
    if len(arr) - 1 < LEAST[op] or bool(np.any(arr[:-1] == 0.0)):
        raise Short
    # Each change less 1 is the ratio of the levels. A shift by 1 moves neither moment.
    changes = arr[1:] / arr[:-1]
    if op == "volatility":
        return float(np.std(changes, ddof=1))
    if op == "downside":  # the divisor counts the rises too, as metrics.sortino does
        return float(np.sqrt(np.mean(np.minimum(changes - 1.0, 0.0) ** 2)))
    if float(np.ptp(changes)) == 0.0:  # no spread, so no skewness
        raise Short
    return float(skew(changes))
