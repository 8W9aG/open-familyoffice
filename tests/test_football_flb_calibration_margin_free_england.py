"""Tests for open_familyoffice.strategies.football.football_flb_calibration_margin_free_england."""

from __future__ import annotations

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as free,
)
from open_familyoffice.units import Strategy


def test_the_unit_id_loads_the_margin_free_step() -> None:
    unit = Strategy(
        "football-flb-calibration-margin-free-england",
        "Margin-free calibration in England",
        "The margin-free rule on E0, E1, E2 and E3.",
        "quarterly",
        "prelive",
        ("E0", "E1", "E2", "E3"),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is free.step
