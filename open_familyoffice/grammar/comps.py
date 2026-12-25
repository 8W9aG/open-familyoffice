"""The ``comps`` operator: a ticker's value less that of its nearest peers (#2533).

``comps`` compares each ticker with its ``k`` comps: the other tickers most like it by the
``by`` values, such as ratios from its filings. The pool is the tickers where ``among`` holds
and ``of`` has a value. Each ``by`` value is standardised over the pool (:func:`standardised`).
The comps are the ``k`` nearest others (:func:`nearest`). The value
is the ticker's ``of`` less the mean ``of`` of its comps. So with ``of`` a log multiple, a
ticker below zero is cheap against its comps.

The study of #1976 (``scripts/comps_study.py``) uses :func:`standardised` and :func:`nearest`
too, so the rule and the study choose the same comps.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from typing import Any

from open_familyoffice.rules.interpreter_context import Context, Node, Short

CLIP = 3.0  # a standardised value is clipped to this many standard deviations
Read = Callable[[Node, Context, int], float]


def check_params(args: Mapping[str, Any], parameters: Mapping[str, Any], where: str) -> None:
    """Check the count of comps that a ``comps`` node names.

    Args:
        args: Its fields.
        parameters: The strategy's parameters.
        where: The node's place in the rule, for the error.

    Raises:
        SpecError: ``k`` is not a whole number of at least 1.
    """
    from open_familyoffice.rules.spec import SpecError

    k = float(parameters[args["k"]])
    if not (k.is_integer() and k >= 1):
        raise SpecError(f"{where}.comps.k: a whole number, at least 1")


def standardised(rows: Sequence[Sequence[float | None]], clip: float = CLIP) -> list[list[float]]:
    """Each column as z-scores across the rows, clipped, with a missing value at zero.

    Args:
        rows: One row a firm, one column a value. None is missing.
        clip: The bound of each z-score.

    Returns:
        The z-scores. A column with fewer than two values, or no spread, is all zero.

    Examples:
        >>> standardised([[1.0, None], [3.0, 5.0]])
        [[-1.0, 0.0], [1.0, 0.0]]
    """
    out = [[0.0] * len(r) for r in rows]
    for j in range(len(rows[0]) if rows else 0):
        column = [r[j] for r in rows]
        got = [v for v in column if v is not None]
        if len(got) < 2 or statistics.pstdev(got) == 0:
            continue
        mu, sd = statistics.fmean(got), statistics.pstdev(got)
        for i, v in enumerate(column):
            if v is not None:
                out[i][j] = max(-clip, min(clip, (v - mu) / sd))
    return out


def nearest(z: Sequence[Sequence[float]], i: int, among: Sequence[int], k: int) -> list[int]:
    """The ``k`` rows of ``among`` nearest row ``i`` by Euclidean distance, ``i`` left out.

    Args:
        z: The standardised rows.
        i: The target's row.
        among: The rows that may be comps.
        k: How many.

    Returns:
        The comps' rows, nearest first; ties go to the lower row.

    Examples:
        >>> nearest([[0.0], [2.0], [1.0], [-1.0]], 0, range(4), 2)
        [2, 3]
    """
    others = [j for j in among if j != i]
    return sorted(others, key=lambda j: (math.dist(z[i], z[j]), j))[:k]


def _optional(n: Node, ctx: Context, back: int, read: Read) -> float | None:
    """A node's value, or None when it has none or it isn't finite.

    Args:
        n: The node.
        ctx: The reading.
        back: The offset.
        read: The interpreter's ``value``.

    Returns:
        The value, or None.
    """
    try:
        got = read(n, ctx, back)
    except Short:
        return None
    return got if math.isfinite(got) else None


def gaps(args: Mapping[str, Any], ctx: Context, back: int, read: Read) -> dict[str, float]:
    """Each pooled ticker's ``of`` less the mean ``of`` of its ``k`` nearest comps.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset.
        read: The interpreter's ``value``.

    Returns:
        The gap of each ticker in the pool. It is empty when the pool has ``k`` or fewer
        tickers.
    """
    pool: list[str] = []
    ys: list[float] = []
    rows: list[list[float | None]] = []
    # A ticker with no of value can't be a comp, but a missing by value is only one ratio less.
    for ticker in ctx.tickers:
        mine = replace(ctx, ticker=ticker)
        if "among" in args and not _optional(args["among"], mine, back, read):
            continue
        y = _optional(args["of"], mine, back, read)
        if y is None:
            continue
        pool.append(ticker)
        ys.append(y)
        rows.append([_optional(x, mine, back, read) for x in args["by"]])
    k = int(ctx.number(args["k"]))
    if len(pool) <= k:  # each ticker needs k others
        return {}
    z = standardised(rows)
    among = range(len(pool))
    return {
        t: ys[i] - statistics.fmean(ys[j] for j in nearest(z, i, among, k))
        for i, t in enumerate(pool)
    }


def read(args: Mapping[str, Any], ctx: Context, back: int, value: Read) -> float:
    """The ticker's ``of`` less the mean ``of`` of its comps, ``back`` bars before the last.

    The cross-section is worked out once for each reading and offset, for all the tickers.

    Args:
        args: The operator's fields.
        ctx: The reading.
        back: The offset.
        value: The interpreter's ``value``.

    Returns:
        The gap.

    Raises:
        Short: The ticker is not in the pool, or the pool has ``k`` or fewer tickers.
    """
    key = ("comps", str(id(args)), str(back))
    found = ctx.arrays.get(key)  # pragma: no mutate, equivalent: a miss works it out again
    if found is None:
        found = ctx.arrays[key] = gaps(args, ctx, back, value)
    if ctx.ticker not in found:
        raise Short
    return float(found[ctx.ticker])
