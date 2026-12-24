"""Buy the side of Kalshi's CPI markets that a month's move in the 5-year breakeven favours.

Draw-1219193848. Each Kalshi CPI market asks whether CPI's change over one month is above a
threshold. The signal is the 5-year breakeven inflation rate (FRED's ``T5YIE``), one bar for
each trading day, in percent. The rule reads it as known at the decision
(``params["signals"]``, from the spec's ``datasets``). Its rule is the rule of
:mod:`~open_familyoffice.strategies.kalshi.kalshi_payrolls_two_year_yield`, with the breakeven
in place of the 2-year yield. After a rise of ``move`` points or more over ``lookback`` days,
the side is yes: the bond market prices more inflation. After a fall of ``move`` points or
more, the side is no. The rule buys the side in each market that closes within
``days_to_close`` days, when its last traded price is from ``low`` to ``high``. Each order
spends ``stake`` of the bankroll. :mod:`open_familyoffice.betting.event_replay` fills it as a taker and
holds it to its payout.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import Any

from open_familyoffice.betting.event_contracts import SIGNALS, Contract, Order
from open_familyoffice.strategies.kalshi import kalshi_payrolls_two_year_yield as lead
from open_familyoffice.units import Source

SIGNAL = Source("fred", "T5YIE")  # the 5-year breakeven, as the spec's datasets names it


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
        params: ``days_to_close``, ``lookback``, ``move``, ``low``, ``high`` and ``stake``,
            with the breakeven's bars in ``params["signals"]``, by :data:`SIGNAL`.
        state: Unused; the replay keeps each market to one purchase.

    Returns:
        ``(orders, state)``. There are none when the breakeven's change is unknown or small.
    """
    bars = params.get(SIGNALS, {}).get(SIGNAL)
    return lead.step(at, open_, {**params, SIGNALS: {lead.SIGNAL: bars}}, state)
