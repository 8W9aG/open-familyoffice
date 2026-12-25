"""Fade a quiet day's large move in Kalshi's Fed, CPI and payrolls markets, by its daily VWAP.

This revises :mod:`open_familyoffice.strategies.kalshi.trading.kalshi_daily_vwap_reversal` (draw-1212161519).
The rule is the same, with one more condition. The two spans whose prices it compares run
from 2 × ``lookback`` before the decision to the decision. The rule skips each decision when
a CPI release, an Employment Situation release or an FOMC statement fell in them. The days of those
releases come from the ``macro-calendar`` dataset, in ``params["signals"]``, by
:data:`RELEASES`. A move on such a day is news, which the overreaction that the rule fades
does not cover.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.trading import kalshi_daily_vwap_reversal as vwap_reversal
from open_familyoffice.strategies.kalshi.trading.kalshi_daily_vwap_reversal import LOOKBACK
from open_familyoffice.units import Source

RELEASES = (  # the releases that settle the three series, as the spec's datasets names them
    Source("macro-calendar", "release.10"),  # CPI
    Source("macro-calendar", "release.50"),  # the Employment Situation (payrolls)
    Source("macro-calendar", "fomc.statement"),  # each FOMC statement
)


def quiet(signals: Mapping[Source, Sequence[Bar]], start: datetime, end: datetime) -> bool:
    """Whether no release of :data:`RELEASES` fell after ``start`` and at or before ``end``.

    Args:
        signals: Each release's bars known at the decision, by its :class:`Source`.
        start: The start of the span. A release at this time is not in the span.
        end: The end of the span. A release at this time is in the span.

    Returns:
        True when no bar of any release has a time in the span.
    """
    return not any(
        start < datetime.fromisoformat(bar.time) <= end
        for source in RELEASES
        for bar in signals.get(source, ())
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
        params: The parameters of :func:`kalshi_daily_vwap_reversal.step`, with the releases'
            bars in ``params["signals"]``, by :data:`RELEASES`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``, with no order when a release fell in the two spans.
    """
    lookback = timedelta(days=float(params.get("lookback", LOOKBACK)))
    if not quiet(params.get(SIGNALS, {}), at - 2 * lookback, at):
        return [], state
    return vwap_reversal.step(at, open_, params, state)
