"""Back the league leader in the run-in, in the divisions the family hasn't tested.

This is :mod:`football_leader_back_run_in` with no change to its rule. Only the spec's divisions
differ: E0, D1, I1, I2, SP1, SP2, G1 and P1. The harness loads a betting rule by the unit's id, so
this module gives the revision's id the same ``step``.
"""

from __future__ import annotations

from open_familyoffice.strategies.football.football_leader_back_run_in import step

__all__ = ["step"]
