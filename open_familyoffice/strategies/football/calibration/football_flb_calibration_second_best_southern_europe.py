"""Football favourite–longshot calibration fitted at Pinnacle, in Italy, Spain and Greece.

This is :mod:`football_flb_calibration_pinnacle_second_best` with no change to its rule. Only the
spec's leagues differ: I1, SP1 and G1, where Angelini and De Angelis (2019) found the bias. The
harness loads a betting rule by the unit's id, so this module gives the revision's id the same
``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.calibration.football_flb_calibration_pinnacle_second_best import (  # noqa: E501
    step,
)

__all__ = ["step"]
