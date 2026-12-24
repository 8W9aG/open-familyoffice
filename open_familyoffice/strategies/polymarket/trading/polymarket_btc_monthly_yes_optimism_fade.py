"""Buy no on mid-priced strikes of Polymarket's monthly Bitcoin hit-price markets.

Each market asks whether Bitcoin touches one strike in one month. Bartlett and O'Hara (2026)
find that takers in crypto price markets buy yes more often than yes settles. Each day, for
each open market that closes within ``days_to_close`` days, the rule reads the last traded
price of the first outcome, yes. From ``low`` to ``high`` it buys no. This is the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_macro_yes_optimism_fade` on another venue's series.
So this module uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_macro_yes_optimism_fade import step

__all__ = ["step"]
