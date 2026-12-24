"""Buy the underdog of Polymarket's daily Bitcoin markets on the days of the main US releases.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". Some releases, such as CPI, come out at 08:30
New York time. Such a release falls in the hours from 00:00 UTC to that noon. On that day,
Bitcoin should move more in those hours. So the chance of each side is nearer 50% than an
average day's price says. Each day, the rule keeps only the open markets that have a release of
:data:`RELEASES` after the decision and at or before their close. For them it uses the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites`, with the spec's band of an
underdog's price. The days of the releases come from the ``macro-calendar`` dataset, in
``params["signals"]``, by :data:`RELEASES`.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_favourites
from open_familyoffice.units import Source

RELEASES = (  # the releases at 08:30 New York time, as the spec's datasets names them
    Source("macro-calendar", "release.10"),  # CPI
    Source("macro-calendar", "release.50"),  # the Employment Situation (payrolls)
    Source("macro-calendar", "release.46"),  # PPI
    Source("macro-calendar", "release.53"),  # GDP
    Source("macro-calendar", "release.9"),  # retail sales
)


def release_in(signals: Mapping[Source, Sequence[Bar]], start: datetime, end: datetime) -> bool:
    """Whether a release of :data:`RELEASES` falls after ``start`` and at or before ``end``.

    Args:
        signals: Each release's bars known at the decision, by its :class:`Source`.
        start: The start of the span. A release at this time is not in the span.
        end: The end of the span. A release at this time is in the span.

    Returns:
        True when a bar of any release has a time in the span.
    """
    return any(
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
        params: The ``days_to_close``, ``low``, ``high`` and ``stake`` of
            :func:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites.step`, with the
            releases' bars in ``params["signals"]``, by :data:`RELEASES`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``, with orders only for the markets with a release before their close.
    """
    signals = params.get(SIGNALS, {})
    news = [c for c in open_ if release_in(signals, at, c.closes)]
    return kalshi_macro_favourites.step(at, news, params, state)
