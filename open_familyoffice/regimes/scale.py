"""A rule's ``scale``: each held ticker's share, multiplied by a node's value (#1532).

The value is clipped to [0, 1], so a scale can only shrink the book, and the gross stays
within the rule's. So ``scale: calm(markov)`` holds less as the market's calmest condition
grows less likely (:mod:`open_familyoffice.regimes.reads`). A factor below :data:`HELD` holds
nothing, because the filtered probability is often below 1e-100. Such a position is a number
too small to trade, and the stress tests' correlations read its returns as constant.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping
from dataclasses import replace

from open_familyoffice.rules.interpreter_context import Context, Node, Short

HELD = 1e-6  # the smallest factor that holds a ticker


def scaled(node: Node | None, shares: Mapping[str, float], ctx: Context,
           read: Callable[[Node, Context], float]) -> dict[str, float]:  # fmt: skip
    """Each share multiplied by ``node`` read at its ticker, clipped to at most 1.

    Args:
        node: The rule's ``scale``, or None when it has none.
        shares: Each ticker's share, from the sizing.
        ctx: The reading.
        read: The interpreter's ``value``, which reads a node.

    Returns:
        The scaled shares, or ``shares`` with no scale. A ticker isn't held when its scale has
        no value, isn't finite, or is below :data:`HELD`.
    """
    if node is None:
        return dict(shares)
    out = {}
    for ticker, share in shares.items():
        try:
            factor = read(node, replace(ctx, ticker=ticker))
        except Short:
            continue
        if math.isfinite(factor) and factor >= HELD:
            out[ticker] = share * min(1.0, factor)
    return out
