"""Tests for the football strategy that backs the team that dominated its last meetings."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_head_to_head_dominance as h2h

PRICES = {"B365.pre.H": 2.0, "B365.pre.D": 3.4, "B365.pre.A": 4.0}
DAY = date(2024, 9, 14)


def _meeting(days_before: int, home: str, away: str, goals: tuple[int, int]) -> betting.Match:
    played = DAY - timedelta(days=days_before)
    return betting.Match("E2", "2324", played, home, away, goals[0], goals[1], PRICES)


def _fixture(home: str = "Big", away: str = "Small", odds=None) -> betting.Match:
    return betting.Match("E2", "2425", DAY, home, away, None, None, odds or PRICES)


# Big won four of the five meetings at either ground, and drew one: Big dominates.
DOMINANT = [
    _meeting(1500, "Big", "Small", (2, 0)),
    _meeting(1300, "Small", "Big", (0, 1)),
    _meeting(1100, "Big", "Small", (1, 1)),
    _meeting(700, "Small", "Big", (1, 3)),
    _meeting(400, "Big", "Small", (2, 1)),
]


def _bets(history, fixture, params=None, state=None):
    (fc,), meetings = h2h.step(history, [fixture], params or {}, state)
    assert fc.match_key == fixture.key
    assert sum(fc.probs) == pytest.approx(1.0)
    return fc.bets, meetings


def test_the_dominant_home_team_is_backed_at_the_best_price() -> None:
    odds = {**PRICES, "WH.pre.H": 2.1, "WH.pre.D": 3.2, "WH.pre.A": 3.8}
    bets, meetings = _bets(DOMINANT, _fixture(odds=odds))
    assert isinstance(meetings, h2h.Meetings)
    (bet,) = bets
    assert (bet.outcome, bet.stake, bet.bookmaker, bet.odds) == (0, 1.0, "WH", 2.1)


def test_the_dominant_away_team_is_backed_at_the_best_price() -> None:
    # B365 sorts before WH, so only the price picks B365 here.
    odds = {**PRICES, "WH.pre.H": 2.1, "WH.pre.D": 3.6, "WH.pre.A": 3.8}
    bets, _ = _bets(DOMINANT, _fixture(home="Small", away="Big", odds=odds))
    assert [(b.outcome, b.bookmaker, b.odds) for b in bets] == [(2, "B365", 4.0)]


@pytest.mark.parametrize(
    ("label", "history"),
    [
        ("one win for the other team", [*DOMINANT[:4], _meeting(400, "Big", "Small", (0, 1))]),
        ("only three wins", [*DOMINANT[:4], _meeting(400, "Big", "Small", (0, 0))]),
        ("only four meetings", DOMINANT[1:]),
        ("no meetings", []),
        ("five draws", [_meeting(d, "Big", "Small", (1, 1)) for d in (1500, 1300, 1100, 700, 400)]),
        ("a meeting outside the window", [_meeting(2191, "Big", "Small", (2, 0)), *DOMINANT[1:]]),
        ("another pair's meetings", [_meeting(400, "Big", "Other", (2, 0)), *DOMINANT[1:]]),
    ],
)
def test_no_bet_without_a_dominant_team(label, history) -> None:
    bets, _ = _bets(history, _fixture())
    assert bets == (), label


def test_a_meeting_exactly_max_days_before_counts() -> None:
    history = [_meeting(2190, "Big", "Small", (2, 0)), *DOMINANT[1:]]
    bets, _ = _bets(history, _fixture())
    assert len(bets) == 1
    bets, _ = _bets(history, _fixture(), {"max_days": 2189})
    assert bets == ()


def test_only_the_last_meetings_count() -> None:
    # An old loss falls out of the last five once a sixth meeting is read.
    history = [_meeting(1700, "Small", "Big", (3, 0)), *DOMINANT]
    bets, _ = _bets(history, _fixture())
    assert len(bets) == 1
    bets, _ = _bets(history, _fixture(), {"meetings": 6})
    assert bets == ()


def test_the_parameters_set_the_wins_needed() -> None:
    history = [*DOMINANT[:4], _meeting(400, "Big", "Small", (0, 0))]
    bets, _ = _bets(history, _fixture(), {"min_wins": 3})
    assert len(bets) == 1


def test_a_match_without_a_result_is_not_a_meeting() -> None:
    unplayed = betting.Match(
        "E2", "2324", DAY - timedelta(days=10), "Small", "Big", None, None, PRICES
    )
    bets, _ = _bets([*DOMINANT[1:], unplayed], _fixture())
    assert bets == ()
    # A played meeting after a match without a result is still read.
    bets, _ = _bets([*DOMINANT[1:4], unplayed, DOMINANT[0], DOMINANT[4]], _fixture())
    assert len(bets) == 1


def test_the_state_reads_only_new_matches() -> None:
    _, meetings = _bets(DOMINANT[:4], _fixture())
    assert meetings.seen == 4
    bets, meetings = _bets(DOMINANT, _fixture(), state=meetings)
    assert meetings.seen == 5
    assert len(bets) == 1
    assert sum(len(v) for v in meetings.results.values()) == 5


def test_a_fixture_without_three_prices_gives_no_forecast() -> None:
    found, _ = h2h.step(DOMINANT, [_fixture(odds={"B365.pre.H": 2.0})], {})
    assert found == []
