"""Buy the side of Kalshi's GDP markets that industrial production favours, when GDPNow agrees.

Draw-1217174554. A revision of ``kalshi-gdp-industrial-production``, in its family. It chooses
the markets and sides with that unit's ``step`` and the spec's parameters. Then it reads the
Atlanta Fed's GDPNow nowcast of each market's quarter, as known at the decision. It keeps an
order only when the nowcast agrees with the side (:func:`agrees`). The nowcast agrees with yes
when it is ``margin`` points or more above the market's threshold. It agrees with no when it is
``margin`` points or more below it. :mod:`open_familyoffice.betting.event_replay` fills each order as a
taker and holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_industrial_production import (
    step as output_step,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import SIGNAL as NOWCAST
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (
    nowcasts,
    quarter_of,
    threshold,
)

MARGIN = 0.0  # the least distance, in percentage points, of the nowcast past the threshold


def agrees(side: str, level: float | None, nowcast: float | None, margin: float) -> bool:
    """Whether the nowcast is on the side's side of the threshold.

    Args:
        side: The side that the order buys, yes or no.
        level: The market's threshold, in percent, or None when its id has none.
        nowcast: The nowcast of the market's quarter, in percent, or None when none is known.
        margin: The least distance, in percentage points, of the nowcast past the threshold.

    Returns:
        True when the nowcast is ``margin`` or more above the threshold for yes, or ``margin``
        or more below it for no. False when the threshold or the nowcast is not known.
    """
    if level is None or nowcast is None:
        return False
    return (nowcast - level if side == YES else level - nowcast) >= margin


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
        params: ``days_to_close``, ``move``, ``low``, ``high``, ``stake`` and ``margin``,
            with the bars of industrial production and of GDPNow in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. These are the orders of the earlier unit that the nowcast agrees
        with.
    """
    orders, state = output_step(at, open_, params, state)
    known = nowcasts(params.get(SIGNALS, {}).get(NOWCAST, ()))
    margin = float(params.get("margin", MARGIN))
    by_market = {c.market: c for c in open_}
    kept = []
    for o in orders:
        c = by_market[o.market]
        if agrees(o.side, threshold(c.market), known.get(quarter_of(c.closes)), margin):
            kept.append(o)
    return kept, state
