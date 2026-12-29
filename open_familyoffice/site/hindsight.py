"""The past-only figure by which a portfolio with fixed pool sizes ranks (#4439).

A shared pool's ``sizes`` are set by hand from each member's whole record. So the backtest
knows the future volatility of its members, and its Sharpe ratio is too high. A pool with ``risks``
sizes each member from past returns only. The two Sharpe ratios don't compare.

So a portfolio with sizes ranks by the Sharpe ratio of its **past-only revision**
(:func:`past_only`). The revision has the same strategies and gates, and its pool has ``risks``.
It also measures risk as the fixed sizes do, by the volatility of daily returns. A pool with
``risk_days`` changes the measure too, so it is another portfolio and not this one without
hindsight. The maintainer chose that on 2026-12-29 (#4819).
The portfolio's own figure still shows, with a label. With no revision it has no figure to rank
by, so it comes last in its verdict's tier. The maintainer chose this on 2026-12-27.

The live portfolio may have such sizes. They are fixed before each day that it trades, so its
paper record has no hindsight.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any


def sized(unit: Any) -> bool:
    """Whether a unit is a portfolio whose shared pool has fixed sizes.

    Args:
        unit: The strategy or the portfolio.

    Returns:
        True when it has.
    """
    pool = getattr(unit, "pool", None)
    return pool is not None and bool(pool.sizes)


def _revises(unit: Any, other: Any) -> bool:
    """Whether ``other`` is the past-only revision of ``unit``.

    Args:
        unit: A portfolio with sizes.
        other: Another unit of the ranking.

    Returns:
        True when ``other`` has no fixed size, has risks from daily returns, and has the same
        strategies and gates.
    """
    pool = getattr(other, "pool", None)
    return (pool is not None and not pool.sizes and bool(pool.risks)
            and pool.risk_days is None and pool.gates == unit.pool.gates
            and {h.strategy for h in other.holdings} == {h.strategy for h in unit.holdings}
            )  # fmt: skip


def past_only(rows: Sequence[Any]) -> Mapping[str, Any]:
    """The row of the past-only revision of each portfolio with fixed sizes.

    Args:
        rows: The ranking's rows, each with a ``unit`` and a ``sharpe``.

    Returns:
        By the id of each portfolio with sizes: its revision's row, or None when no revision has
        a Sharpe ratio. With more than one revision, the one with the lowest Sharpe ratio, so
        that a second try can't raise the rank.
    """
    out = {}
    for r in rows:
        if sized(r.unit):
            found = [o for o in rows if o.sharpe is not None and _revises(r.unit, o.unit)]
            out[r.unit.id] = min(found, key=lambda o: (o.sharpe, o.unit.id), default=None)
    return out
