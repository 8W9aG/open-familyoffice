"""The volatility and the skewness of a window's one-bar changes, for the rule grammar.

The interpreter's ``volatility`` and ``skewness`` operators read a window of levels and call
:func:`moment` on them (#2029).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from scipy.stats import skew

from open_familyoffice.interpreter_context import Short

LEAST = {"volatility": 2, "skewness": 3}  # the smallest window that each operator reads


def moment(op: str, levels: Sequence[float]) -> float:
    """The ``op`` of the one-bar changes of ``levels``.

    ``volatility`` is the standard deviation of the changes, with the count less 1 as the
    divisor. ``skewness`` is their third central moment over the cube of their standard
    deviation, both with the count as the divisor: the moment coefficient of skewness.

    Args:
        op: ``volatility`` or ``skewness``.
        levels: The window's levels, oldest first: one more than the changes.

    Returns:
        The moment.

    Raises:
        Short: There are fewer changes than :data:`LEAST` gives, a level before the last is 0,
            or a skewness's changes are all the same.
    """
    arr = np.asarray(levels)
    if len(arr) - 1 < LEAST[op] or bool(np.any(arr[:-1] == 0.0)):
        raise Short
    # Each change less 1 is the ratio of the levels. A shift by 1 moves neither moment.
    changes = arr[1:] / arr[:-1]
    if op == "volatility":
        return float(np.std(changes, ddof=1))
    if float(np.ptp(changes)) == 0.0:  # no spread, so no skewness
        raise Short
    return float(skew(changes))
