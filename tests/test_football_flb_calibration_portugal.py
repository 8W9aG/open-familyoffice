"""Tests for open_familyoffice.strategies.football.football_flb_calibration_portugal."""

from __future__ import annotations

from open_familyoffice import betting
from open_familyoffice.strategies import football_flb_calibration_margin_free as free
from open_familyoffice.units import Strategy


def test_the_unit_id_loads_the_margin_free_step() -> None:
    unit = Strategy(
        "football-flb-calibration-portugal",
        "Margin-free calibration in Portugal",
        "The margin-free rule on P1.",
        "quarterly",
        "prelive",
        ("P1",),
        (),
        {},
        benchmark="cash",
    )
    assert betting.step_for(unit) is free.step
