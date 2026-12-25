"""Football favourite–longshot calibration on margin-free probabilities, in England.

This is :mod:`football_flb_calibration_margin_free` with no change to its rule. Only the spec's
divisions differ: E0, E1, E2 and E3, where :mod:`football_flb_calibration_by_division` placed no
bets. The harness loads a betting rule by the unit's id, so this module gives the revision's id
the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    step,
)

__all__ = ["step"]
