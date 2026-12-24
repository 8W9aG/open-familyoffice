"""Back the team in danger of relegation in a sensitive last-day match, in SP2 and I2.

This is :mod:`football_relegation_sensitive_games` with no change to its rule. Only the spec's
divisions and parameters differ: the Segunda División and Serie B, the source's own divisions
for Spain and Italy. The harness loads a betting rule by the unit's id, so this module gives the
revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    step,
)

__all__ = ["step"]
