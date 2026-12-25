"""Bet on one Kalshi payrolls market a month when initial and continuing claims agree.

This revises :mod:`kalshi_payrolls_claims` (draw-1210085944). At each decision, the rule reads
initial claims (FRED's ``ICSA``) and continuing claims (``CCSA``), as known then, from
``params["signals"]``. It reads only the weeks up to the market's survey week. It waits
until both series know that week's own value. For each series, it compares
the mean of the last ``weeks`` values with the mean of the ``weeks`` before them. When both
fell by ``move`` or more, the side is yes. When both rose by ``move`` or more, the side is
no. Else the report gets no order. The rule keeps the report's markets that close within
``days_to_close`` days, whose side last traded from ``low`` to ``high``. Of those, it buys
only the one whose side's price is nearest 50c. The order spends ``stake`` of the bankroll
as a taker. The part that is not filled stays in force until the market closes. The rule
orders each report once.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.kalshi_payrolls_claims import (
    DAYS_TO_CLOSE,
    HIGH,
    LOW,
    MOVE,
    STAKE,
    WEEKS,
    claims_change,
    survey_week,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_cpi_gasoline_momentum import reference_month
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import side_of
from open_familyoffice.units import Source

INITIAL = Source("fred", "ICSA")  # weekly initial claims, as the spec's datasets names it
CONTINUING = Source("fred", "CCSA")  # weekly continuing claims, as the spec's datasets names it
MIDDLE = 0.5  # the price of the market nearest to which the rule buys


def agreed(changes: Sequence[float | None], move: float) -> str | None:
    """The side that all the claims' changes favour together.

    Args:
        changes: The change of each series' mean, or None when it is unknown.
        move: The least change that counts.

    Returns:
        Yes when every change is a fall of ``move`` or more, no when every change is a rise
        of ``move`` or more, else None. More claims mean fewer jobs, so the sign is turned.
    """
    sides = {side_of(None if c is None else -c, move) for c in changes}
    return sides.pop() if len(sides) == 1 else None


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
        params: ``days_to_close``, ``weeks``, ``move``, ``low``, ``high`` and ``stake``, with
            the claims' bars in ``params["signals"]``, by :data:`INITIAL` and
            :data:`CONTINUING`.
        state: The survey months already ordered, or None at the start.

    Returns:
        ``(orders, state)``, with at most one order for each survey month.
    """
    done: frozenset[tuple[int, int]] = state or frozenset()
    signals = params.get(SIGNALS, {})
    series: list[Sequence[Bar]] = [signals.get(INITIAL, []), signals.get(CONTINUING, [])]
    window = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    weeks, move = int(params.get("weeks", WEEKS)), float(params.get("move", MOVE))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    found: dict[tuple[int, int], list[tuple[tuple[float, str], Order]]] = {}
    for c in open_:
        month = reference_month(c.market)
        if not c.trades or month is None or month in done or c.closes - at > window:
            continue
        week = survey_week(month)
        chosen = agreed([claims_change(bars, week, weeks) for bars in series], move)
        if chosen is None:
            continue
        price = c.trades[-1].side_price(chosen)
        if not low <= price <= high:
            continue
        # The markets of one report win or lose together, so the report gets one bet only:
        # the market nearest 50c, with the market's id to break a tie.
        rank = (abs(price - MIDDLE), c.market)
        found.setdefault(month, []).append((rank, Order(c.market, chosen, stake, until=c.closes)))
    orders = [min(ranked, key=lambda r: r[0])[1] for ranked in found.values()]
    return orders, done | found.keys()
