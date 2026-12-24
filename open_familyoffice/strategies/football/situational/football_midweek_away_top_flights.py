"""Back the away team in midweek matches, in the top divisions of Germany, Italy and Spain.

This is :mod:`football_midweek_away` with no change to its rule. Only the spec's divisions
differ: D1, I1 and SP1. The harness loads a betting rule by the unit's id, so this module gives
the revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.situational.football_midweek_away import step

__all__ = ["step"]
