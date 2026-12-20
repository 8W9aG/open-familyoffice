"""Buy no on the Fed threshold in doubt after a stock sell-off that the 2-year yield joins.

Draw-1220161939. It revises :mod:`kalshi_fed_stock_selloff`. That rule bought no after
every fall in SPY, and it lost on the falls that came from inflation news. At each
decision, this rule reads SPY's daily closes from Yahoo Finance. It also reads the 2-year
Treasury yield (FRED's DGS2). It reads each as known then, from ``params["signals"]``. It
buys only when two conditions are true. SPY's log change over ``lookback`` days is at or
below ``-move``. The yield's change over the same days is at or below ``-yield_move``
points. A falling 2-year yield shows that the bond market expects a lower rate, so the fall
is about growth and not inflation. Then the rule buys no, the side of a lower rate, on
each near meeting's threshold in doubt, as :func:`kalshi_fed_stock_selloff.step` does.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_stock_selloff as selloff
from open_familyoffice.strategies.kalshi_fed_bill_lead import change
from open_familyoffice.units import Source

YIELD = Source("fred", "DGS2")  # the 2-year Treasury yield, as the spec's datasets names it
YIELD_MOVE = 0.15  # the least fall of the yield, in percentage points


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: The parameters of :func:`kalshi_fed_stock_selloff.step` and ``yield_move``,
            with SPY's bars and the yield's bars in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``: the orders of :func:`kalshi_fed_stock_selloff.step` when the
        yield's change is known and at or below ``-yield_move``. Else no orders.
    """
    moved = change(params.get(SIGNALS, {}).get(YIELD),
                   float(params.get("lookback", selloff.LOOKBACK)))  # fmt: skip
    if moved is None or moved > -float(params.get("yield_move", YIELD_MOVE)):
        return [], state
    return selloff.step(at, open_, params, state)
