"""Buy the side of Kalshi's GDP markets that lending standards favour, when GDPNow agrees.

Draw-0101050649. A revision of ``kalshi-gdp-lending-standards``, in its family. It chooses the
markets and sides with that unit's ``step`` and the spec's parameters. Then it reads the
Atlanta Fed's GDPNow nowcast of each market's quarter, as known at the decision. It keeps an
order only when the nowcast agrees with the order's side
(:func:`kalshi_gdp_industrial_production_nowcast_agree.agrees`). That is, the nowcast is
``margin`` points or more past the market's threshold, on that side.
:mod:`open_familyoffice.betting.event_replay` fills each order as a taker. It holds each
contract to its payout.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi.gdp.kalshi_gdp_industrial_production_nowcast_agree import (
    MARGIN,
    agrees,
)
from open_familyoffice.strategies.kalshi.kalshi_gdp_lending_standards import step as survey_step
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import SIGNAL as NOWCAST
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (
    nowcasts,
    quarter_of,
    threshold,
)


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
            with the bars of the survey and of GDPNow in ``params["signals"]``.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. These are the parent's orders that the nowcast agrees with.
    """
    orders, state = survey_step(at, open_, params, state)
    known = nowcasts(params.get(SIGNALS, {}).get(NOWCAST, ()))
    margin = float(params.get("margin", MARGIN))
    quarters = {c.market: quarter_of(c.closes) for c in open_}
    return [
        o for o in orders
        if agrees(o.side, threshold(o.market), known.get(quarters[o.market]), margin)
    ], state  # fmt: skip
