"""Buy the favourite side of Kalshi's GDP markets 21 to 100 days before the close.

A revision of ``kalshi-gdp-favourites``, whose favourites in the last 21 days were priced
about right. Page and Clemen (2013) find that a prediction market underprices favourites far
from expiry. So each day, the rule reads each open market that closes from
``min_days_to_close`` to ``days_to_close`` days later, and buys the favourite side from
``low`` to ``high``. This is the rule of
:mod:`open_familyoffice.strategies.kalshi_fed_far_favourites` on another series. So this
module uses the ``step`` of that module, with the spec's own parameters.
"""

from __future__ import annotations

from open_familyoffice.strategies.kalshi_fed_far_favourites import step

__all__ = ["step"]
