"""Buy the side of Kalshi's GDP markets that the Atlanta Fed's GDPNow nowcast favours.

Each Kalshi GDP market asks one question. Is the BEA's advance estimate of one quarter's real
GDP growth above a threshold? The threshold is in the id: 3.5 in ``KXGDP-25JUL30-T3.5``, and
−0.6 in ``GDP-23OCT26-TN0.6``. The quarter is the one before the market's closing quarter.
At each decision, the rule reads the latest GDPNow nowcast of that quarter, as known then
(``params["signals"]``, from the spec's ``datasets``). It reads each open market that closes
within ``days_to_close`` days. When the nowcast is ``margin`` points or more above the
threshold, the side is yes. When it is ``margin`` points or more below, the side is no. The
rule buys that side when its last traded price is from ``low`` to ``high``. Each order spends
``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and holds
it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Source

SIGNAL = Source("fred", "GDPNOW")  # the nowcast, as the spec's datasets names it
STRIKE = "-T"  # what comes before the threshold in a market's id
NEGATIVE = "N"  # what comes before a negative threshold, as in TN0.6
DAYS_TO_CLOSE = 90  # the markets that the rule reads: those that close within this many days
MARGIN = 1.0  # the least distance, in percentage points, from the nowcast to the threshold
LOW, HIGH = 0.10, 0.85  # the band of the side's price in which the rule buys it
STAKE = 0.03  # the share of the bankroll for each market


def threshold(market: str) -> float | None:
    """The threshold of a GDP market's id.

    Args:
        market: The market's id, such as ``KXGDP-25JUL30-T3.5`` or ``GDP-23OCT26-TN0.6``.

    Returns:
        The threshold in percent, or None when the id has no numeric threshold.
    """
    _, sep, level = market.rpartition(STRIKE)
    if not sep:
        return None
    sign = -1.0 if level.startswith(NEGATIVE) else 1.0
    try:
        return sign * float(level.removeprefix(NEGATIVE))
    except ValueError:
        return None


def quarter_of(closes: datetime) -> str:
    """The first day of the quarter that a GDP market resolves on, as FRED dates it.

    Args:
        closes: When the market closes, at the advance estimate's release.

    Returns:
        The first day of the quarter before the one in which the market closes, as
        ``YYYY-MM-DD``.
    """
    before = closes.year * 4 + (closes.month - 1) // 3 - 1  # quarters since year 0, from 0
    return f"{before // 4}-{3 * (before % 4) + 1:02d}-01"


def nowcasts(bars: Sequence[Bar]) -> dict[str, float]:
    """The latest nowcast of each quarter.

    Args:
        bars: GDPNow's bars as known at the decision, one for each quarter.

    Returns:
        Each quarter's first day, as ``YYYY-MM-DD``, and its nowcast in percent.
    """
    return {b.time[:10]: b.values["value"] for b in bars}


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
        params: ``days_to_close``, ``margin``, ``low``, ``high`` and ``stake``, with the
            nowcast's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the nowcast is not given.
    """
    known = nowcasts(params.get(SIGNALS, {}).get(SIGNAL, ()))
    horizon = timedelta(days=float(params.get("days_to_close", DAYS_TO_CLOSE)))
    margin = float(params.get("margin", MARGIN))
    low, high = float(params.get("low", LOW)), float(params.get("high", HIGH))
    stake = float(params.get("stake", STAKE))
    orders = []
    for c in open_:
        level, nowcast = threshold(c.market), known.get(quarter_of(c.closes))
        if not c.trades or level is None or nowcast is None or c.closes - at > horizon:
            continue
        if nowcast - level >= margin:
            side = YES
        elif level - nowcast >= margin:
            side = NO
        else:
            continue
        if low <= c.trades[-1].side_price(side) <= high:
            orders.append(Order(c.market, side, stake))
    return orders, state
