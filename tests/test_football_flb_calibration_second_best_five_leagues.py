"""Tests for the second-best-price calibration rule in the five leagues the family had not read."""

# Reads data: units

from __future__ import annotations

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_second_best_five_leagues as five,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_second_best_portugal as portugal,
)

UNIT = "football-flb-calibration-second-best-five-leagues"
REVISED = "football-flb-calibration-second-best-portugal"


def test_the_unit_id_loads_the_second_best_step() -> None:
    assert betting.step_for(units.load().strategies[UNIT]) is five.step is portugal.step


def test_only_the_leagues_differ_from_the_revised_trial() -> None:
    registry = units.load().strategies
    assert registry[UNIT].tickers == ("SC0", "F1", "N1", "B1", "T1")
    assert registry[UNIT].parameters == registry[REVISED].parameters
    assert registry[UNIT].benchmark == registry[REVISED].benchmark
