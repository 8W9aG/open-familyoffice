"""Buy the favourite of Polymarket's daily Bitcoin market, on any day, when it has held for hours.

The rule is that of
:mod:`open_familyoffice.strategies.polymarket.polymarket_btc_weekend_settled_favourites`.
It buys a side that is in the band now and was in the band ``settled`` hours before. That module's
own spec buys at the weekend only. This one's spec sets ``from_weekday`` to 0, which is Monday.
So it buys on every day of the week.
"""

from __future__ import annotations

from open_familyoffice.strategies.polymarket.polymarket_btc_weekend_settled_favourites import step

__all__ = ["step"]
