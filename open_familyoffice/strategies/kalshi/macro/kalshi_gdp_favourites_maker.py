"""Bid for the favourite side of Kalshi's GDP markets in their last three weeks, as a maker.

A revision of ``kalshi-gdp-favourites``, whose taker orders rarely filled and lost the taker
fee. It chooses the markets and sides as that unit does, in the last ``days_to_close`` days.
Each order gets a limit at its side's last traded price. So the replay fills it as a maker.
It fills only when a taker of the other side trades through that price. This is the rule of
:mod:`open_familyoffice.strategies.kalshi.macro.kalshi_fed_favourites_maker` on another series. So this
module uses the ``step`` of that module, with the spec's own parameters.
"""  # noqa: E501  (a moved module's name, #2158)

from __future__ import annotations

from open_familyoffice.strategies.kalshi.macro.kalshi_fed_favourites_maker import step

__all__ = ["step"]
