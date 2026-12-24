"""Back teams whose last month ran below their odds, in six divisions outside England.

This is :mod:`football_cod_overreaction` with no change to its rule. Only the spec's divisions
differ: D1, I1, I2, SP1, SP2 and G1. The harness loads a betting rule by the unit's id, so this
module gives the revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.situational.football_cod_overreaction import step

__all__ = ["step"]
