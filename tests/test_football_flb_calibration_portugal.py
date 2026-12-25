"""Tests for open_familyoffice.strategies.football.football_flb_calibration_portugal."""

# Reads data: units

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting import betting
from open_familyoffice.data import odds_api
from open_familyoffice.data.markets import football
from open_familyoffice.paper_trading import betting as betting_paper
from open_familyoffice.store.store import Store
from open_familyoffice.strategies.football.calibration import (
    football_flb_calibration_margin_free as free,
)

UNIT = "football-flb-calibration-portugal"
NOW = datetime(2026, 12, 17, 9, 7, tzinfo=UTC)


def test_the_unit_id_loads_the_margin_free_step() -> None:
    assert betting.step_for(units.load().strategies[UNIT]) is free.step


def _history(matches: int) -> list[dict]:
    """Past matches whose home favourite wins 9 in 10 at a price of 1.5, so the rule backs it."""
    first = date(2020, 1, 1)
    return [{"division": "P1", "season": "1920", "date": str(first + timedelta(days=i)),
             "home": "Porto", "away": "Arouca", "kickoff": None,
             "home_goals": int(i % 10 != 0), "away_goals": int(i % 10 == 0),
             "odds": {"PS.pre.H": 1.5, "PS.pre.D": 4.0, "PS.pre.A": 6.0 + i % 3,
                      "Max.pre.H": 1.6, "Max.pre.D": 4.2, "Max.pre.A": 9.0}}
            for i in range(matches)]  # fmt: skip


@pytest.mark.parametrize(("key", "code"), odds_api.BOOKS.items())
def test_the_live_rule_forecasts_a_quote_and_names_the_bookmaker(tmp_path, key, code) -> None:
    """A quote has no ``Max``. The rule reads named bookmakers, so any one of them is enough."""
    registry = units.load()
    unit = replace(registry.strategies[UNIT], status=units.LIVE)  # only a live one decides
    football.save(tmp_path, "P1", _history(unit.parameters["min_matches"]), NOW)
    event = {"id": "e", "commence_time": "2026-12-18T19:00:00Z", "home_team": "FC Porto",
             "away_team": "Arouca", "bookmakers": [{"key": key, "markets": [
                 {"key": "h2h", "outcomes": [{"name": "FC Porto", "price": 1.5},
                                             {"name": "Draw", "price": 4.0},
                                             {"name": "Arouca", "price": 7.0}]}]}]}  # fmt: skip
    odds_api.save(tmp_path, odds_api.ODDS, "P1", odds_api.quotes("P1", lambda u, q: [event]), NOW)
    own = betting.step_for(unit)
    assert own is not None
    forecast = []

    def step(history, upcoming, params, state):
        assert not any(price.startswith("Max.") for m in upcoming for price in m.odds)
        found, state = own(history, upcoming, params, state)
        forecast.extend((fc.match_key, m.key) for fc, m in zip(found, upcoming, strict=True))
        return found, state

    decided = betting_paper.decide(registry, Store(tmp_path), unit, NOW, step, set())
    assert decided[0] == ["e"]
    assert len(forecast) == 1 and forecast[0][0] == forecast[0][1]
    [bet] = decided[1]
    assert (bet["outcome"], bet["bookmaker"], bet["book"], bet["odds"]) == ("H", code, key, 1.5)
