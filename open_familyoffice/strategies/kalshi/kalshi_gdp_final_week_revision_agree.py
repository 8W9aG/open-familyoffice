"""Follow the last week's GDPNow revision only where the nowcast is past the threshold.

Draw-1214085602, a revision of
:mod:`open_familyoffice.strategies.kalshi.kalshi_gdp_final_week_revision`. That rule chooses
the side from the change in the nowcast over ``lookback`` days. This rule keeps an order only
when the latest nowcast is at least ``margin`` points past the market's threshold on that
side. For yes, the nowcast must be above the threshold. For no, it must be below it. Each
order that it keeps rests on the book until the market closes.
:mod:`open_familyoffice.betting.event_replay` fills it as a taker, and stops it at the advance
estimate's release.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, YES, Contract, Order
from open_familyoffice.strategies.kalshi import kalshi_gdp_final_week_revision as revision
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import (
    SIGNAL,
    nowcasts,
    quarter_of,
    threshold,  # on several lines before #2162
)

MARGIN = 0.5  # the least distance of the nowcast past the threshold, in percentage points


def agrees(side: str, nowcast: float, level: float, margin: float) -> bool:
    """Whether the nowcast is at least ``margin`` past the threshold on the side's side.

    Args:
        side: :data:`YES` or :data:`NO`.
        nowcast: The latest nowcast of the market's quarter, in percent.
        level: The market's threshold, in percent.
        margin: The least distance, in percentage points.

    Returns:
        For yes, True when ``nowcast - level >= margin``. For no, True when
        ``level - nowcast >= margin``.
    """
    # Round so that a distance of exactly the margin, such as 2.5 - 2.0, counts.
    past = round(nowcast - level if side == YES else level - nowcast, 6)
    return past >= margin


def step(
    at: datetime,
    open_: Sequence[Contract],
    params: Mapping[str, Any],
    state: revision.History | None = None,
) -> tuple[list[Order], revision.History]:
    """The orders for one day.

    Args:
        at: The time of the decision, in UTC.
        open_: The open contracts, each with its trades up to ``at``.
        params: The parameters of :func:`kalshi_gdp_final_week_revision.step`, and ``margin``.
        state: The nowcasts noted at the earlier decisions, or None at the first decision.

    Returns:
        ``(orders, state)``. Each order stays on the book until its market closes.
    """
    orders, history = revision.step(at, open_, params, state)
    margin = float(params.get("margin", MARGIN))
    by_id = {c.market: c for c in open_}
    kept = []
    for order in orders:
        # The earlier rule orders only a market with a threshold and a nowcast of its quarter.
        known = nowcasts(params[SIGNALS][SIGNAL])
        contract = by_id[order.market]
        nowcast, level = known[quarter_of(contract.closes)], threshold(order.market)
        if level is not None and agrees(order.side, nowcast, level, margin):
            kept.append(replace(order, until=contract.closes))
    return kept, history
