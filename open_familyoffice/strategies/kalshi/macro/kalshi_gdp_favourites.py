"""Buy the favourite side of Kalshi's quarterly GDP markets in their last three weeks.

The BEA's advance estimate of GDP sums monthly data that are mostly public before it.
Bürgi, Deng and Whelan (2025) find that cheap contracts on Kalshi win too rarely. So in each
GDP market's last ``days_to_close`` days, the rule buys yes when the last traded yes price is
from ``low`` to ``high``. It buys no when that price is from 1 − ``high`` to 1 − ``low``. This is
the rule of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites` on another series. So
this module uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import step

__all__ = ["step"]
