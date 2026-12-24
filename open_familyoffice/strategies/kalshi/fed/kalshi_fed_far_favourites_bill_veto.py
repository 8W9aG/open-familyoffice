"""Buy the favourite of Kalshi's Fed markets one to four months out, unless bill yields oppose it.

Draw-1218051937. A revision of ``kalshi-fed-long-dated-favourites``, in the
``kalshi-fed-far-favourites`` family. It chooses the markets and sides with that family's
``step`` and the spec's parameters. Then it reads the 3-month Treasury bill yield (FRED's
DTB3), as known at the decision (``params["signals"]``, from the spec's ``datasets``). It reads
the yield's change over ``lookback`` days, and the side that the change favours, as
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead` does. It removes each order whose side
is the opposite of that side (:func:`vetoed`). It keeps only orders for a market with a
threshold in its id, because only there does yes mean a higher rate.
:mod:`open_familyoffice.betting.event_replay` fills each order as a taker and holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import (
    LOOKBACK,
    MOVE,
    SIGNAL,
    change,
    side_of,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step as favourites
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold


def vetoed(side: str, favoured: str | None) -> bool:
    """Whether the bill yield's move is against the side of an order.

    Args:
        side: The side that the order buys, yes or no.
        favoured: The side that the yield's move favours, or None when the move is small or
            unknown.

    Returns:
        True when the move favours the other side. False when it favours this side or none.
    """
    return favoured is not None and favoured != side


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day: the family's favourites that the bill yield's move doesn't oppose.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days_to_close``, ``days_to_close``, ``low``, ``high``, ``stake``,
            ``lookback`` and ``move``, with the bill yield's bars in ``params["signals"]``,
            by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. These are the family's orders for markets with a threshold, less
        those that the yield's move opposes.
    """
    orders, state = favourites(at, open_, params, state)
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    favoured = side_of(change(bars, float(params.get("lookback", LOOKBACK))),
                       float(params.get("move", MOVE)))  # fmt: skip
    kept = [o for o in orders if threshold(o.market) is not None and not vetoed(o.side, favoured)]
    return kept, state
