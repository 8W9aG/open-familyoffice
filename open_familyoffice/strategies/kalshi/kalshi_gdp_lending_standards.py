"""Buy the side of Kalshi's GDP markets that the last change in lending standards favours.

Each Kalshi GDP market asks one question. Is the BEA's advance estimate of one quarter's real
GDP growth above a threshold? The threshold is in the market's id
(:func:`kalshi_gdp_nowcast.threshold`). The signal is FRED's ``DRTSCILM``, from the Senior Loan
Officer Opinion Survey. It is the net percentage of banks that tightened their standards for
business loans. The rule reads it as known at the decision (``params["signals"]``). The survey
comes out once a quarter. The rule reads the newest survey's value less the value of the
survey before it. Lown and Morgan (2006) find that shocks to these standards go with changes in
real output. So after a rise of ``move`` points or more, the side is no. After a fall of
``move`` points or more, the side is yes (:func:`kalshi_gdp_credit_spread.side_of`). The rule
buys that side of each open GDP market that closes within ``days_to_close`` days. The side's
last traded price must be from ``low`` to ``high``. Each order spends ``stake`` of the
bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_credit_spread import side_of
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import nowcasts, threshold
from open_familyoffice.units import Source

SIGNAL = Source("fred", "DRTSCILM")  # the survey, as the spec's datasets names it
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
MOVE = 10.0  # the least change between two surveys, in net percentage points
LOW, HIGH = 0.15, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def change(bars: Sequence[Bar] | None) -> float | None:
    """The newest survey's value less the value of the survey before it.

    Args:
        bars: The survey's bars as known at the decision, or None. A later bar of the same
            survey date replaces an earlier one, as a revision does.

    Returns:
        The change in net percentage points. None when fewer than two surveys are known.
    """
    surveys = nowcasts(bars or ())
    if len(surveys) < 2:
        return None
    older, newest = sorted(surveys)[-2:]
    return surveys[newest] - surveys[older]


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
        params: ``days_to_close``, ``move``, ``low``, ``high`` and ``stake``, with the
            survey's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the change is unknown or less than ``move``.
    """
    side = side_of(change(params.get(SIGNALS, {}).get(SIGNAL)), float(params.get("move", MOVE)))
    if side is None:
        return [], state
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        if not c.trades or threshold(c.market) is None or c.closes - at > horizon:
            continue
        if low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
