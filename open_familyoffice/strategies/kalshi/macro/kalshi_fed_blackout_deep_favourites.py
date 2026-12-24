"""Buy the favourite side of Kalshi's Fed decision markets in the FOMC blackout, up to 99c.

The window of ``days_to_close`` days starts near the FOMC's blackout. In it, the rule buys the
favourite side of each Fed market as a taker, from ``low`` to ``high``. This is the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_fed_blackout_favourites` with ``high`` at 0.99 in
place of 0.97. So this module uses the ``step`` of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites`, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import step

__all__ = ["step"]
