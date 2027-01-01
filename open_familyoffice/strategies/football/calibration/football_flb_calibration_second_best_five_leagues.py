"""Football favourite–longshot calibration at the second-best price, in five unread leagues.

This is :mod:`football_flb_calibration_second_best_portugal` with no change to its rule. Only the
spec's leagues differ: SC0, F1, N1, B1 and T1, which no earlier trial of the family had read. The
harness loads a betting rule by the unit's id, so this module gives the revision's id the same
``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.calibration.football_flb_calibration_second_best_portugal import (  # noqa: E501
    step,
)

__all__ = ["step"]
