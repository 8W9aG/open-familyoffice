"""Buy the favourite of Kalshi's Fed markets far out, unless bill yields oppose it within reach.

Draw-1220140146. A revision of ``kalshi-fed-far-favourites-bill-veto``, in the
``kalshi-fed-far-favourites`` family. It chooses the markets and sides with that family's
``step`` and the spec's parameters. It reads the side that the 3-month bill yield's move
favours, as the parent does. It vetoes an order against that side only when the market is in
reach (:func:`in_reach`). Count the meetings up to and including the market's own. The market
is in reach when its threshold is within ``reach`` points a meeting of the federal funds rate.
The funds rate is FRED's ``DGS3MO`` less ``T3MFF``, as :mod:`kalshi_fed_hike_follow` reads it.
When the funds rate is unknown, every market is in reach, so the rule is the parent's.
:mod:`open_familyoffice.betting.event_replay` fills each order as a taker and holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import date, datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_far_favourites_bill_veto import vetoed
from open_familyoffice.strategies.kalshi.fed.kalshi_fed_hike_follow import (
    SPREAD,
    YIELD,
    funds_rate,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_bill_lead import (
    LOOKBACK,
    MOVE,
    SIGNAL,
    change,
    side_of,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_fed_far_favourites import step as favourites
from open_familyoffice.strategies.kalshi.trading.kalshi_ladder_arbitrage import threshold

REACH = 0.25  # the Fed's usual step at one meeting, in percentage points


def meetings(open_: Sequence[Contract], at: datetime) -> list[date]:
    """The meetings ahead: the UTC close days of the open markets with a threshold.

    Args:
        open_: The open contracts.
        at: The time of the decision.

    Returns:
        The distinct close days after ``at``, earliest first.
    """
    days = {c.closes.date() for c in open_ if threshold(c.market) is not None and c.closes > at}
    return sorted(days)


def in_reach(level: float, rate: float | None, ahead: int, reach: float) -> bool:
    """Whether the Fed can move the rate past a threshold by the market's meeting.

    Args:
        level: The market's threshold, in percent.
        rate: The federal funds rate, in percent, or None when it is unknown.
        ahead: The meetings up to and including the market's own.
        reach: The most that the rate moves at one meeting, in points.

    Returns:
        True when the threshold is within ``reach`` times ``ahead`` of the rate, or when the
        rate is unknown.
    """
    return rate is None or abs(level - rate) <= reach * ahead


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: Any = None,
) -> tuple[list[Order], Any]:
    """The orders for one day: the family's favourites, less those vetoed within reach.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: ``min_days_to_close``, ``days_to_close``, ``low``, ``high``, ``stake``,
            ``lookback``, ``move`` and ``reach``, with the bars of :data:`SIGNAL`,
            :data:`YIELD` and :data:`SPREAD` in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. These are the family's orders for markets with a threshold, less
        those that the yield's move opposes in a market in reach.
    """
    orders, state = favourites(at, open_, params, state)
    signals = params.get(SIGNALS, {})
    favoured = side_of(change(signals.get(SIGNAL), float(params.get("lookback", LOOKBACK))),
                       float(params.get("move", MOVE)))  # fmt: skip
    rates = funds_rate(signals.get(YIELD), signals.get(SPREAD))
    rate = rates[max(rates)] if rates else None
    reach = float(params.get("reach", REACH))
    days = meetings(open_, at)
    closes = {c.market: c.closes.date() for c in open_}
    kept = []
    for o in orders:
        level = threshold(o.market)
        if level is None:
            continue
        ahead = days.index(closes[o.market]) + 1
        if in_reach(level, rate, ahead, reach) and vetoed(o.side, favoured):
            continue
        kept.append(o)
    return kept, state
