"""Follow a month's large price move in Kalshi's GDP and Fed markets, one to three months out.

A new trial in the ``kalshi-momentum`` family (draw-1204073825). The news about a quarter's
GDP and the next FOMC decision arrives in steps over months. Ottaviani and Sørensen (2015)
show that a binary market's price underreacts to each step. The rule is the ``step`` of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum`, given only the markets that close
``min_days_to_close`` days or more later. That rule then keeps the markets that close at most
``days_to_close`` days later, and buys the side that a move over ``lookback`` days favours.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.trading import kalshi_momentum

DEFAULTS = {
    "min_days_to_close": 30,  # buy only before a market's last month
    "days_to_close": 100,  # and at most about a quarter before its close
    "lookback": 28,  # the days over which the move is read
    "fresh": 3,  # the oldest last trade, in days, that is read as the price now
}


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days_to_close``, and the parameters of
            :func:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum.step`. A missing one takes its
            value from :data:`DEFAULTS`, then from that module.
        state: Passed on to that ``step``.

    Returns:
        ``(orders, state)``.
    """  # noqa: E501  (a moved module's name, #2158)
    merged = {**DEFAULTS, **params}
    nearest = timedelta(days=float(merged["min_days_to_close"]))
    far = [c for c in open_ if c.closes - at >= nearest]
    return kalshi_momentum.step(at, far, merged, state)
