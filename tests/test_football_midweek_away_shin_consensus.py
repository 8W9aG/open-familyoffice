"""Tests for the midweek away rule with a check against the market's Shin fair odds."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting, odds
from open_familyoffice.strategies.football.situational import (
    football_midweek_away_shin_consensus as fms,
)

Prices = tuple[float, float, float]
MONDAY, TUESDAY, THURSDAY, FRIDAY = (
    date(2024, 1, 1),
    date(2024, 1, 2),
    date(2024, 1, 4),
    date(2024, 1, 5),
)
AVG: Prices = (2.0, 3.4, 3.6)
PARAMS = {"first_day": 1, "last_day": 3, "min_edge": 0.0}
# Shin's fair away odds on AVG are near 3.86. Both books' home prices beat the fair home odds.
LONG: dict[str, Prices] = {"Avg": AVG, "B365": (2.5, 3.4, 3.7), "WH": (2.4, 3.3, 4.2)}


def _match(books: dict[str, Prices], played: date = TUESDAY) -> betting.Match:
    prices = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match("D1", "2324", played, "Home", "Away", None, None, prices)


def test_only_the_away_team_is_backed_at_the_best_price_above_fair() -> None:
    fc = fms.forecast(_match(LONG), 1, 3, 0.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 4.2),)
    assert fc.match_key == ("2024-01-02", "Home", "Away")
    assert fc.probs == pytest.approx(odds.probabilities(AVG)[0])


def test_no_bet_when_the_best_away_price_is_not_above_the_fair_odds() -> None:
    fair = 1.0 / odds.probabilities(AVG)[0][2]
    under = _match({"Avg": AVG, "WH": (2.5, 3.4, fair - 0.01)})
    over = _match({"Avg": AVG, "WH": (2.5, 3.4, fair + 0.01)})
    low, high = fms.forecast(under, 1, 3, 0.0), fms.forecast(over, 1, 3, 0.0)
    assert low is not None and low.bets == ()
    assert high is not None and [b.outcome for b in high.bets] == [2]


def test_a_long_price_has_no_upper_bound() -> None:
    fc = fms.forecast(_match({"Avg": (1.1, 9.0, 20.0), "WH": (1.1, 9.0, 40.0)}), 1, 3, 0.0)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 40.0),)


@pytest.mark.parametrize(
    ("played", "bet"), [(MONDAY, False), (TUESDAY, True), (THURSDAY, True), (FRIDAY, False)]
)
def test_only_midweek_matches_are_bet(played: date, bet: bool) -> None:
    fc = fms.forecast(_match(LONG, played), 1, 3, 0.0)
    assert fc is not None
    assert bool(fc.bets) is bet


def test_no_forecast_without_the_market_average() -> None:
    assert fms.forecast(_match({"WH": (2.4, 3.3, 4.2)}), 1, 3, 0.0) is None


def test_step_reads_the_parameters_and_skips_fixtures_without_an_average() -> None:
    fixtures = [_match(LONG), _match({"WH": (2.4, 3.3, 4.2)}), _match(LONG, FRIDAY)]
    found, state = fms.step([], fixtures, PARAMS)
    assert state is None
    assert [len(fc.bets) for fc in found] == [1, 0]
    friday, _ = fms.step([], fixtures, {**PARAMS, "first_day": 4, "last_day": 4})
    assert [len(fc.bets) for fc in friday] == [0, 1]
    strict, _ = fms.step([], fixtures, {**PARAMS, "min_edge": 0.5})
    assert [len(fc.bets) for fc in strict] == [0, 0]
