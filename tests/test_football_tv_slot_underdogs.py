"""Tests for the television-slot underdog football strategy."""

from __future__ import annotations

from datetime import date

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import football_tv_slot_underdogs as ftv

Prices = tuple[float, float, float]
MONDAY = date(2024, 1, 15)
FRIDAY = date(2024, 1, 19)
SATURDAY = date(2024, 1, 20)
HOME_FAVOURITE = {"B365": (1.8, 3.6, 4.5), "WH": (1.9, 3.5, 4.2)}
AWAY_FAVOURITE = {"B365": (4.5, 3.6, 1.8), "WH": (4.2, 3.5, 1.9)}


def _match(
    books: dict[str, Prices] = HOME_FAVOURITE,
    day: date = MONDAY,
    division: str = "E0",
    home: str = "Home",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", day, home, "Away", None, None, odds)


def test_the_underdog_is_the_side_with_the_lower_win_probability() -> None:
    assert ftv.underdog((0.5, 0.3, 0.2)) == ftv.AWAY
    assert ftv.underdog((0.2, 0.3, 0.5)) == ftv.HOME


def test_equal_win_probabilities_have_no_underdog() -> None:
    assert ftv.underdog((0.35, 0.3, 0.35)) is None


def test_a_monday_match_alone_backs_the_away_underdog_at_its_best_price() -> None:
    forecasts, state = ftv.step([], [_match()], {"max_matches": 2})
    assert state is None
    assert [fc.bets for fc in forecasts] == [(betting.Bet(ftv.AWAY, 1.0, "B365", 4.5),)]


def test_a_friday_match_backs_the_home_underdog() -> None:
    forecasts, _ = ftv.step([], [_match(AWAY_FAVOURITE, FRIDAY)], {})
    assert [fc.bets for fc in forecasts] == [(betting.Bet(ftv.HOME, 1.0, "B365", 4.5),)]


def test_a_saturday_match_is_forecast_but_not_bet() -> None:
    forecasts, _ = ftv.step([], [_match(day=SATURDAY)], {})
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()
    assert forecasts[0].probs[ftv.HOME] > forecasts[0].probs[ftv.AWAY]


def test_a_full_round_on_a_monday_is_not_a_television_slot() -> None:
    # Three matches of one division on Easter Monday: over the bound of 2, none is bet.
    round_ = [_match(home=f"H{i}") for i in range(3)]
    forecasts, _ = ftv.step([], round_, {"max_matches": 2})
    assert [fc.bets for fc in forecasts] == [(), (), ()]


def test_the_bound_is_read_from_the_parameters() -> None:
    round_ = [_match(home=f"H{i}") for i in range(3)]
    forecasts, _ = ftv.step([], round_, {"max_matches": 3})
    assert [len(fc.bets) for fc in forecasts] == [1, 1, 1]


def test_the_bound_counts_each_division_apart_and_includes_its_limit() -> None:
    # Two E0 matches are at the bound; three E1 matches are over it.
    e0 = [_match(home=f"A{i}") for i in range(2)]
    e1 = [_match(home=f"B{i}", division="E1") for i in range(3)]
    forecasts, _ = ftv.step([], e0 + e1, {"max_matches": 2})
    assert [len(fc.bets) for fc in forecasts] == [1, 1, 0, 0, 0]


def test_a_match_with_equal_teams_gets_a_forecast_and_no_bet() -> None:
    forecasts, _ = ftv.step([], [_match({"B365": (2.8, 3.2, 2.8)})], {})
    assert len(forecasts) == 1
    assert forecasts[0].bets == ()


def test_a_fixture_without_odds_has_no_forecast() -> None:
    assert ftv.forecast(_match({}), True) is None
    assert ftv.step([], [_match({})], {}) == ([], None)
