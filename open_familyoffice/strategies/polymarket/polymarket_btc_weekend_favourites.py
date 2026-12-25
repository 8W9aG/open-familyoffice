"""Buy the favourite side of Polymarket's daily Bitcoin up-or-down markets at the weekend only.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". On Saturday and Sunday, the hours from 00:00 UTC to
the close are all in the weekend, when Bitcoin moves less. So a favourite at 00:00 UTC is less
likely to lose than on the other days. The rule decides on ``from_weekday`` (5 is Saturday)
and each later day of the week. There, it uses the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites`, with the spec's own parameters. On
the other days, it buys nothing.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import Contract, Order
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_favourites

FROM_WEEKDAY = 5  # the first day of the decisions, as datetime.weekday() counts it: Saturday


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
        params: ``from_weekday``, and the ``days_to_close``, ``low``, ``high`` and ``stake`` of
            :func:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites.step`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``.
    """
    if at.weekday() < int(params.get("from_weekday", FROM_WEEKDAY)):
        return [], state
    return kalshi_macro_favourites.step(at, open_, params, state)
