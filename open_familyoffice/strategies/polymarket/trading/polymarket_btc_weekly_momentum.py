"""Follow a week's large move in Polymarket's monthly Bitcoin hit-price markets.

Each market asks whether Bitcoin touches one strike in one month. Each day, the rule reads each
open market that closes within ``days_to_close`` days. It compares the last traded yes price
with the last one ``lookback`` days earlier. A rise of ``move`` or more to at most ``cap`` buys
yes. A fall of ``move`` or more to at least 1 − ``cap`` buys no. This is the rule of
:mod:`open_familyoffice.strategies.kalshi.trading.kalshi_momentum` on another venue's series. So this module
uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import step

__all__ = ["step"]
