"""Tests for the strategy module football_flb_calibration_southern_europe."""

from __future__ import annotations

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_by_division as div,
)
from open_familyoffice.units import Strategy


def test_the_unit_id_loads_the_by_division_step() -> None:
    unit = Strategy(
        "football-flb-calibration-southern-europe",
        "Calibration in southern Europe",
        "The by-division rule on I1, SP1 and G1.",
        "quarterly",
        "prelive",
        ("I1", "SP1", "G1"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is div.step
