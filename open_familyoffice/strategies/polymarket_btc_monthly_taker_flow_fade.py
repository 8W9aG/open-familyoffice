"""Fade a week of one-sided taker buying in Polymarket's monthly Bitcoin hit-price markets.

Each market asks whether Bitcoin touches one strike in one month. Each day, for each open
market that closes within ``days_to_close`` days, the rule adds the contracts that takers bought
on each side over the last ``lookback`` days. When ``imbalance`` or more of the flow is on one
side, and the last yes price is from ``low`` to ``high``, it buys the other side. This is the
rule of :mod:`open_familyoffice.strategies.kalshi_taker_flow_fade` on another venue's series.
So this module uses the ``step`` of that module, with the spec's own parameters.
"""

from __future__ import annotations

from open_familyoffice.strategies.kalshi_taker_flow_fade import step

__all__ = ["step"]
