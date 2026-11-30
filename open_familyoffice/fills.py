"""Each fill capped at a share of its bar's volume (#383).

``harness.simulate`` caps each fill at :data:`stress.PARTICIPATION` of the volume of the bar it
trades at. This was ``harness._capped``, moved out so the harness stays under its line limit.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from open_familyoffice.stress import PARTICIPATION

if TYPE_CHECKING:  # the harness imports this module, so its types come in only for checks
    from open_familyoffice.harness import Market


def capped(m: Market, ticker: str, at: datetime, quantity: float) -> tuple[float, float | None]:
    """A fill's quantity, at most :data:`stress.PARTICIPATION` of its bar's volume (#383).

    Args:
        m: The market.
        ticker: The ticker.
        at: The bar's time, when the fill trades.
        quantity: The quantity the policy wants.

    Returns:
        The quantity to fill, and the wanted quantity's share of the bar's volume. The share
        is None when the bar has no volume, or a volume of 0, and then nothing is capped.
    """
    volume = m.volumes.get(ticker, {}).get(at)
    if not volume or volume < 0:
        return quantity, None
    return min(quantity, PARTICIPATION * volume), quantity / volume
