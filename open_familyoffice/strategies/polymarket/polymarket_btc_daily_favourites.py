"""Buy the favourite side of Polymarket's daily Bitcoin up-or-down markets.

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the
day before. Its first outcome, yes, is "Up". Each day at 00:00 UTC, for each open market that
closes within ``days_to_close`` days, the rule reads the last traded Up price. From ``low`` to
``high`` it buys Up. From 1 − ``high`` to 1 − ``low`` it buys Down. This is the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites` on another venue's series. So this
module uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_macro_favourites import step

__all__ = ["step"]
