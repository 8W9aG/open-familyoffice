"""Football favourite–longshot calibration on margin-free probabilities, in Portugal.

This is :mod:`football_flb_calibration_margin_free` with no change to its rule. Only the spec's
league differs: P1. Angelini and De Angelis (2019) found a significant best-odds slope there, and
the family had not tested it. The harness loads a betting rule by the unit's id, so this module
gives the revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.calibration.football_flb_calibration_margin_free import (
    step,
)

__all__ = ["step"]
