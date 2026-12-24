"""Buy a Kalshi Fed, CPI or payrolls side at its five-day low, only between releases.

A revision of :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_dip_buy` (draw-1203192611).
That rule bought a side at its five-day low in a market's last ``days_to_close`` days, and
its lows were often news. This rule is the same, but it doesn't read a market that closes
within ``min_days`` days. The news on a release comes mostly in the week before it.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as parent

MIN_DAYS = 7  # don't buy in a market's last week, when the news on its release arrives


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one hour.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_hourly_dip_buy.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the parent rule's orders for the contracts that close
        ``min_days`` days or more after ``at``.
    """
    near = timedelta(days=float(params.get("min_days", MIN_DAYS)))
    return parent.step(at, [c for c in open_ if c.closes - at >= near], params, state)
