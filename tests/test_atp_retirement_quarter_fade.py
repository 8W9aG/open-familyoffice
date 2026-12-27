"""Tests for the ATP strategy that fades a player for the quarter after he retired."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_retirement_quarter_fade as rqf

PARAMS = {"min_retirements": 1}
MAY = date(2024, 5, 13)


def _played(
    day: date, winner: str, loser: str, ended: str = atp.RETIRED, away_won: bool = False
) -> betting.Match:
    if away_won:
        return betting.Match("ATP", "2024", day, loser, winner, 0, 1, {}, ended=ended)
    return betting.Match("ATP", "2024", day, winner, loser, 1, 0, {}, ended=ended)


def _fixture(home: str = "Home", away: str = "Away", day: date = MAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", day, home, away, None, None, odds)


def _bets(history: list[betting.Match], match: betting.Match, least: int = 1) -> list[int]:
    [fc], _ = rqf.step(history, [match], {"min_retirements": least})
    return [b.outcome for b in fc.bets]


@pytest.mark.parametrize(
    ("day", "number"),
    [
        (date(2024, 1, 1), 8096),
        (date(2024, 3, 31), 8096),
        (date(2024, 4, 1), 8097),
        (date(2024, 12, 31), 8099),
        (date(2025, 1, 1), 8100),
    ],
)
def test_the_quarters_are_numbered_in_order(day, number):
    assert rqf.quarter(day) == number


@pytest.mark.parametrize("away_won", [False, True])
def test_the_bet_is_on_the_opponent_of_the_player_who_retired(away_won):
    history = [_played(date(2024, 2, 1), "Z", "Hurt", away_won=away_won)]
    assert _bets(history, _fixture("Hurt", "Away")) == [rqf.AWAY]
    assert _bets(history, _fixture("Home", "Hurt")) == [rqf.HOME]
    assert _bets(history, _fixture("Z", "Away")) == []  # the winner isn't listed


def test_the_bet_is_one_unit_at_the_price_now():
    history = [_played(date(2024, 2, 1), "Z", "Home")]
    [fc], _ = rqf.step(history, [_fixture()], PARAMS)
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.bets == (betting.Bet(rqf.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_two_listed_players_get_no_bet():
    history = [
        _played(date(2024, 2, 1), "Z", "Home"),
        _played(date(2024, 2, 2), "Z", "Away"),
    ]
    assert _bets(history, _fixture()) == []


@pytest.mark.parametrize(
    ("day", "bets"),
    [
        (date(2023, 12, 31), []),
        (date(2024, 1, 1), [rqf.AWAY]),
        (date(2024, 3, 31), [rqf.AWAY]),
        (date(2024, 4, 1), []),
    ],
)
def test_only_the_quarter_before_counts(day, bets):
    assert _bets([_played(day, "Z", "Home")], _fixture()) == bets


def test_the_quarter_before_is_read_behind_this_quarter_s_matches():
    history = [
        _played(date(2024, 2, 1), "Z", "Home"),
        _played(date(2024, 4, 2), "Y", "X"),
    ]
    assert _bets(history, _fixture()) == [rqf.AWAY]


@pytest.mark.parametrize("ended", [atp.COMPLETED, atp.WALKOVER])
def test_only_a_retirement_counts(ended):
    history = [
        _played(date(2024, 2, 1), "Z", "Home"),
        _played(date(2024, 2, 2), "Z", "Away", ended=ended),
    ]
    assert _bets(history, _fixture()) == [rqf.AWAY]


def test_the_least_number_of_retirements():
    once = [_played(date(2024, 2, 1), "Z", "Home")]
    twice = [*once, _played(date(2024, 3, 1), "Y", "Home", away_won=True)]
    assert _bets(once, _fixture(), 2) == []
    assert _bets(twice, _fixture(), 2) == [rqf.AWAY]


def test_the_list_holds_for_the_quarter_and_then_changes():
    history = [_played(date(2024, 2, 1), "Z", "Home")]
    _, state = rqf.step(history, [_fixture()], PARAMS)
    assert state == rqf.Listed(8097, frozenset({"Home"}))
    history = [*history, _played(MAY, "Y", "Away")]
    [fc], same = rqf.step(history, [_fixture(day=date(2024, 6, 30))], PARAMS, state)
    assert same is state
    assert [b.outcome for b in fc.bets] == [rqf.AWAY]
    [fc], later = rqf.step(history, [_fixture(day=date(2024, 7, 1))], PARAMS, state)
    assert later == rqf.Listed(8098, frozenset({"Away"}))
    assert [b.outcome for b in fc.bets] == [rqf.HOME]


def test_a_date_with_no_fixture_keeps_the_list():
    assert rqf.step([], [], PARAMS) == ([], rqf.Listed(None, frozenset()))
    state = rqf.Listed(8097, frozenset({"Home"}))
    assert rqf.step([], [], PARAMS, state) == ([], state)


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", MAY, "Home", "Away", None, None, {})
    forecasts, _ = rqf.step([], [unpriced, _fixture("A", "B")], PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-13", "A", "B")]
