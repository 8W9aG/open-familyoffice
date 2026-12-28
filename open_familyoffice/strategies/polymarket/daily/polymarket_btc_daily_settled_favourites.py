"""Buy the favourite of Polymarket's daily Bitcoin market, on any day, when it has held for hours.

The orders are those of
:mod:`open_familyoffice.strategies.polymarket.polymarket_btc_weekend_settled_favourites`: a side
in the band now, at a fresh price, that was in the band ``settled`` hours before too. That rule
buys at the weekend only. This one's spec sets ``from_weekday`` to 0, which is Monday, so it
buys on every day of the week.
"""

from __future__ import annotations

from open_familyoffice.strategies.polymarket.polymarket_btc_weekend_settled_favourites import step

__all__ = ["step"]
