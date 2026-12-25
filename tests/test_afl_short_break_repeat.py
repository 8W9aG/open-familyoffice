"""Tests for the AFL strategy that backs the rested team when the tired one's break is a repeat."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_short_break_repeat as sbr

DAY = date(2024, 5, 10)
PARAMS = {"tired_max": 6, "rested_min": 7, "rested_max": 10, "lookback": 2}
HOME, AWAY = 0, 2
RESTED = [30, 23, 15, 7]  # the days before DAY of the rested team's matches: no short break


def _season(team: str, days: list[int], season: str = "2024") -> list[betting.Match]:
    """A team's earlier matches, each against another opponent, by the days before ``DAY``."""
    return [
        betting.Match("AFL", season, DAY - timedelta(days=ago), team, f"{team} {ago}", 90, 80, {})
        for ago in days
    ]


def _history(tired: list[int], rested: list[int] = RESTED) -> list[betting.Match]:
    """The earlier matches of Carlton, the tired team, and of Geelong, in date order."""
    rows = [*_season("Carlton", tired), *_season("Geelong", rested)]
    return sorted(rows, key=lambda m: m.played)


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


def _outcomes(history: list[betting.Match], match: betting.Match) -> list[int]:
    """The outcomes that the rule backs in one fixture."""
    forecasts, _ = sbr.step(history, [match], PARAMS)
    return [b.outcome for b in forecasts[0].bets]


@pytest.mark.parametrize(
    ("tired", "bets"),
    [
        ([12, 6], True),  # breaks of 6 and 6
        ([13, 6], False),  # breaks of 7 and 6
        ([20, 14, 6], True),  # breaks of 6, 8 and 6: the second break before is short
        ([28, 22, 14, 6], False),  # breaks of 6, 8, 8 and 6: the short one is too far back
        ([6], False),  # the first break of the season
        ([13, 7], False),  # a short break, and then a full week
    ],
)
def test_the_bet_needs_a_short_break_that_is_a_repeat(tired, bets):
    assert _outcomes(_history(tired), _fixture("Geelong", "Carlton")) == ([HOME] if bets else [])
    assert _outcomes(_history(tired), _fixture("Carlton", "Geelong")) == ([AWAY] if bets else [])


@pytest.mark.parametrize("rested", [[17, 11], [11, 6]])
def test_the_opponent_must_be_rested(rested):
    assert _outcomes(_history([12, 6], rested), _fixture("Geelong", "Carlton")) == []


def test_the_first_match_of_the_history_is_read():
    # Carlton's match 12 days before is the first row, and it makes the first of its two breaks.
    assert _outcomes(_history([12, 6], [7]), _fixture("Geelong", "Carlton")) == [HOME]


def test_the_rested_team_s_own_short_breaks_do_not_count():
    history = _history([14, 6], [18, 13, 7])
    assert _outcomes(history, _fixture("Geelong", "Carlton")) == []


@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_one_unit_at_the_opening_price(book):
    match = _fixture("Geelong", "Carlton", book=book)
    [fc], _ = sbr.step(_history([12, 6]), [match], PARAMS)
    assert fc.match_key == match.key
    assert fc.bets == (betting.Bet(HOME, 1.0, book, 1.6),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_without_an_opening_price_is_left_out():
    unpriced = _fixture("Geelong", "Carlton", book="Avg")
    priced = _fixture("Essendon", "Hawthorn")
    forecasts, _ = sbr.step([], [unpriced, priced], PARAMS)
    assert [(fc.match_key, fc.bets) for fc in forecasts] == [(priced.key, ())]


def test_the_breaks_of_another_season_do_not_count():
    old = _season("Carlton", [18, 12], "2023")
    assert _outcomes([*old, *_history([6])], _fixture("Geelong", "Carlton")) == []


def test_the_state_carries_the_breaks_of_each_team_to_the_next_date():
    carlton = ("AFL", "2024", "Carlton")
    history = _history([13, 6])
    _, state = sbr.step(history, [], PARAMS)
    assert state[0] == len(history)
    assert state[1][carlton] == DAY - timedelta(days=6)
    assert state[2][carlton] == [7]
    # Both teams then play on DAY, and Carlton plays again 6 days later: 7, 6 and 6 days.
    longer = [*history, *_season("Carlton", [0]), *_season("Geelong", [-1])]
    later = _fixture("Geelong", "Carlton", DAY + timedelta(days=6))
    forecasts, state = sbr.step(longer, [later], PARAMS, state)
    assert state[0] == len(longer)
    assert state[2][carlton] == [7, 6]
    assert forecasts[0].bets == ()  # Geelong played 5 days before
    rested = _fixture("Hawthorn", "Carlton", DAY + timedelta(days=6))
    state[1][("AFL", "2024", "Hawthorn")] = DAY - timedelta(days=1)
    forecasts, _ = sbr.step(longer, [rested], PARAMS, state)
    assert [b.outcome for b in forecasts[0].bets] == [HOME]
