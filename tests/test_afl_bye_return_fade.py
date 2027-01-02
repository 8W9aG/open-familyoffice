"""Tests for the AFL strategy that backs the opponent of a team off a bye."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_bye_return_fade as brf

DAY = date(2024, 6, 14)
PARAMS = {"bye_min": 11, "played_max": 10}
HOME, AWAY = 0, 2


def _played(home: str, away: str, ago: int, season: str = "2024") -> betting.Match:
    return betting.Match("AFL", season, DAY - timedelta(days=ago), home, away, 90, 80, {})


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


@pytest.mark.parametrize(
    ("home_rest", "away_rest", "outcome"),
    [
        (10, 11, HOME),
        (11, 10, AWAY),
        (6, 15, HOME),
        (15, 6, AWAY),
        (11, 11, None),
        (10, 10, None),
        (None, 14, None),
        (14, None, None),
    ],
)
def test_the_bet_is_on_the_opponent_of_the_team_off_a_bye(home_rest, away_rest, outcome):
    assert brf.side(home_rest, away_rest, 11, 10) == outcome


@pytest.mark.parametrize(("home_rest", "away_rest"), [(9, 14), (14, 9)])
def test_an_opponent_between_the_two_limits_has_no_bet(home_rest, away_rest):
    assert brf.side(home_rest, away_rest, 11, 8) is None


@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_one_unit_at_the_opening_price(book):
    history = [_played("Sydney", "Essendon", 14), _played("Geelong", "Carlton", 7)]
    match = _fixture("Geelong", "Sydney", book=book)
    [fc], _ = brf.step(history, [match], PARAMS)
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(HOME, 1.0, book, 1.6),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_the_away_team_of_an_earlier_match_has_a_break_too():
    history = [_played("Sydney", "Essendon", 14), _played("Geelong", "Carlton", 7)]
    [fc], _ = brf.step(history, [_fixture("Essendon", "Carlton")], PARAMS)
    assert fc.bets == (betting.Bet(AWAY, 1.0, "PS", 2.4),)


def test_a_match_without_an_opening_price_is_left_out():
    priced = _fixture("Essendon", "Carlton")
    forecasts, _ = brf.step([], [_fixture("Geelong", "Sydney", book="Avg"), priced], PARAMS)
    assert [(fc.match_key, fc.bets) for fc in forecasts] == [(priced.key, ())]


def test_the_break_between_seasons_is_not_a_bye():
    history = [_played("Sydney", "Essendon", 200, "2023"), _played("Geelong", "Carlton", 7)]
    [fc], _ = brf.step(history, [_fixture("Geelong", "Sydney")], PARAMS)
    assert fc.bets == ()


def test_the_state_carries_the_last_match_of_each_team_to_the_next_date():
    history = [_played("Sydney", "Essendon", 14), _played("Geelong", "Carlton", 7)]
    _, state = brf.step(history, [], PARAMS)
    assert state[0] == 2
    # Sydney then plays, so it is no longer off a bye.
    longer = [*history, _played("Sydney", "Hawthorn", 0)]
    later = [_fixture("Geelong", "Sydney", DAY + timedelta(days=3))]
    [fc], (seen, last) = brf.step(longer, later, PARAMS, state)
    assert seen == 3
    assert last[("AFL", "2024", "Sydney")] == DAY
    assert fc.bets == ()


def test_matches_already_read_are_not_read_again():
    history = [_played("Sydney", "Essendon", 14), _played("Geelong", "Carlton", 7)]
    last = {("AFL", "2024", "Sydney"): DAY - timedelta(days=7),
            ("AFL", "2024", "Geelong"): DAY - timedelta(days=14)}  # fmt: skip
    [fc], _ = brf.step(history, [_fixture("Geelong", "Sydney")], PARAMS, (2, last))
    assert [b.outcome for b in fc.bets] == [AWAY]
