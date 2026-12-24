"""Buy the favourite side of Kalshi's Fed decision markets from the start of the FOMC blackout.

The FOMC's blackout starts on the second Saturday before a meeting, about 11 days before the
decision. From then on, the committee says nothing in public about policy. So in each Fed
market's last ``days_to_close`` days, the rule buys the favourite side as a taker. This is the
rule of :mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites` with a longer window and
a larger stake. So this module uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import step

__all__ = ["step"]
