"""Tests for open_familyoffice.strategies.football.calibration's second-best rule in the south."""

# Reads data: units

from __future__ import annotations

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_pinnacle_second_best as second_best,
)
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_second_best_southern_europe as south,
)

UNIT = "football-flb-calibration-second-best-southern-europe"
ENGLAND = "football-flb-calibration-pinnacle-second-best"


def test_the_unit_id_loads_the_second_best_step() -> None:
    assert betting.step_for(units.load().strategies[UNIT]) is south.step is second_best.step


def test_only_the_leagues_differ_from_the_english_trial() -> None:
    registry = units.load().strategies
    assert registry[UNIT].tickers == ("I1", "SP1", "G1")
    assert registry[UNIT].parameters == registry[ENGLAND].parameters
    assert registry[UNIT].benchmark == registry[ENGLAND].benchmark
