"""Follow the last week's GDPNow revision in Kalshi's GDP markets in their final week.

Draw-1210123039. :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast` read the level of the
Atlanta Fed's GDPNow nowcast against each market's threshold. This rule reads only the change
in the nowcast of the market's quarter over ``lookback`` days. It reads only the markets that
close within ``days_to_close`` days, the last week before the advance estimate. After a rise
of ``revision`` points or more, the side is yes. After a fall of ``revision`` points or more,
the side is no. The rule buys that side when its last traded price is from ``low`` to
``high``. Each order spends ``stake`` of the bankroll.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.

The replay gives only the latest nowcast of each quarter. So at each decision the rule notes
that nowcast in its state, and it reads the nowcast of ``lookback`` days earlier from there.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (
    SIGNAL,
    nowcasts,
    quarter_of,
    threshold,  # on several lines before #2162
)

DAYS_TO_CLOSE = 7  # the markets that the rule reads: those that close within this many days
LOOKBACK = 7  # the days over which the rule reads the nowcast's change
REVISION = 0.3  # the least change in the nowcast, in percentage points
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.05  # the share of the bankroll for each market

# The state: for each quarter, as YYYY-MM-DD, the nowcasts noted, as (decision, nowcast).
History = dict[str, list[tuple[datetime, float]]]


def noted(history: History, quarter: str, at: datetime) -> float | None:
    """The latest nowcast of a quarter that the rule noted at or before a time.

    Args:
        history: The nowcasts noted at each decision, by quarter.
        quarter: The quarter's first day, as ``YYYY-MM-DD``.
        at: The latest time to read.

    Returns:
        The nowcast in percent, or None when the rule noted none by ``at``.
    """
    before = [value for when, value in history.get(quarter, ()) if when <= at]
    return before[-1] if before else None


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: History | None = None,
) -> tuple[list[Order], History]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``days_to_close``, ``lookback``, ``revision``, ``low``, ``high`` and
            ``stake``, with the nowcast's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: The nowcasts noted at the earlier decisions, or None at the first decision.

    Returns:
        ``(orders, state)``. The state adds the latest nowcast of each quarter known at ``at``.
    """
    history: History = state if state is not None else {}
    known = nowcasts(params.get(SIGNALS, {}).get(SIGNAL, ()))
    for quarter, value in known.items():
        history.setdefault(quarter, []).append((at, value))
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    revision = float(params.get("revision", REVISION))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        quarter = quarter_of(c.closes)
        now, before = known.get(quarter), noted(history, quarter, at - lookback)
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        if now is None or before is None:
            continue
        # Round so that a change of exactly the revision, such as 2.3 - 2.0, counts.
        change = round(now - before, 6)
        if change >= revision:
            side = YES
        elif -change >= revision:
            side = NO
        else:
            continue
        if low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, history
