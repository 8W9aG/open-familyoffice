"""Tests for the ATP strategy that backs the rested opponent of a player after a deep run."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_deep_run_fade as drf

MONDAY = date(2024, 5, 13)
BEFORE = MONDAY - timedelta(days=7)
PARAMS = {"min_wins": 4, "rested_max": 1}


def _played(day: date, winner: str, loser: str = "Z", ended: str = atp.COMPLETED) -> betting.Match:
    return betting.Match("ATP", "2024", day, winner, loser, 1, 0, {}, ended=ended)


def _fixture(home: str, away: str, day: date = MONDAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", day, home, away, None, None, odds)


def _wins(player: str, number: int, week: date = BEFORE) -> list[betting.Match]:
    """A player's wins on the first days of a week, one a day."""
    return [_played(week + timedelta(days=i), player) for i in range(number)]


def _bets(history: list[betting.Match], match: betting.Match) -> list[int]:
    ordered = sorted(history, key=lambda m: m.played)
    [fc], _ = drf.step(ordered, [match], PARAMS)
    return [b.outcome for b in fc.bets]


@pytest.mark.parametrize(
    ("home_wins", "away_wins", "bets"),
    [
        (4, 0, [drf.AWAY]),
        (0, 4, [drf.HOME]),
        (5, 1, [drf.AWAY]),
        (1, 5, [drf.HOME]),
        (3, 0, []),
        (0, 3, []),
        (4, 2, []),  # the opponent isn't rested
        (2, 4, []),
        (4, 4, []),
        (0, 0, []),
    ],
)
def test_the_bet_is_on_the_rested_opponent_of_the_tired_player(home_wins, away_wins, bets):
    history = _wins("Home", home_wins) + _wins("Away", away_wins)
    assert _bets(history, _fixture("Home", "Away")) == bets


def test_a_win_by_the_away_player_counts():
    history = [
        betting.Match("ATP", "2024", BEFORE + timedelta(days=i), "Z", "Away", 0, 1, {})
        for i in range(4)
    ]
    assert _bets(history, _fixture("Home", "Away")) == [drf.HOME]


def test_the_bet_is_one_unit_at_the_price_now():
    [fc], _ = drf.step(_wins("Home", 4), [_fixture("Home", "Away")], PARAMS)
    assert fc.match_key == ("2024-05-13", "Home", "Away")
    assert fc.bets == (betting.Bet(drf.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_only_the_first_match_of_the_week_counts():
    """A played match of this week ends the player's first match, whether he won it or not."""
    later = _fixture("Home", "Away", MONDAY + timedelta(days=2))
    history = _wins("Home", 4)
    assert _bets(history, later) == [drf.AWAY]
    assert _bets([*history, _played(MONDAY, "Home")], later) == []
    assert _bets([*history, _played(MONDAY, "Z", "Home")], later) == []
    # The opponent may have played this week.
    assert _bets([*history, _played(MONDAY, "Away")], later) == [drf.AWAY]


def test_a_walkover_is_no_match():
    walkover = _played(BEFORE + timedelta(days=5), "Home", ended=atp.WALKOVER)
    assert _bets([*_wins("Home", 3), walkover], _fixture("Home", "Away")) == []
    retired = _played(BEFORE + timedelta(days=5), "Home", ended=atp.RETIRED)
    assert _bets([*_wins("Home", 3), retired], _fixture("Home", "Away")) == [drf.AWAY]
    given = _played(MONDAY, "Home", ended=atp.WALKOVER)
    later = _fixture("Home", "Away", MONDAY + timedelta(days=2))
    assert _bets([*_wins("Home", 4), given], later) == [drf.AWAY]


def test_only_the_week_before_counts():
    """The week before runs from its Monday to its Sunday."""
    older = _wins("Home", 4, BEFORE - timedelta(days=7))
    assert _bets(older, _fixture("Home", "Away")) == []
    # Four wins from Thursday to Sunday, and then three with one on the Sunday before.
    late = _wins("Home", 4, BEFORE + timedelta(days=3))
    assert _bets(late, _fixture("Home", "Away", MONDAY + timedelta(days=6))) == [drf.AWAY]
    early = _wins("Home", 4, BEFORE - timedelta(days=1))
    assert _bets(early, _fixture("Home", "Away")) == []


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", MONDAY, "Home", "Away", None, None, {})
    priced = _fixture("A", "B")
    forecasts, _ = drf.step(_wins("Home", 4), [unpriced, priced], PARAMS)
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_the_state_reads_each_match_once():
    history = _wins("Home", 2)
    _, state = drf.step(history, [], PARAMS)
    assert (state.seen, state.wins[(BEFORE, "Home")], state.wins[(BEFORE, "Z")]) == (2, 2, 0)
    _, state = drf.step(history, [], PARAMS, state)
    assert state.wins[(BEFORE, "Home")] == 2
    longer = [*history, *_wins("Home", 2, BEFORE + timedelta(days=2))]
    [fc], state = drf.step(longer, [_fixture("Home", "Away")], PARAMS, state)
    assert (state.seen, state.wins[(BEFORE, "Home")]) == (4, 4)
    assert [b.outcome for b in fc.bets] == [drf.AWAY]


@pytest.mark.parametrize(
    ("day", "first"),
    [(MONDAY, MONDAY), (MONDAY + timedelta(days=6), MONDAY), (MONDAY - timedelta(days=1), BEFORE)],
)
def test_the_monday_of_a_week(day, first):
    assert drf.monday(day) == first


def test_a_player_who_did_not_play_the_week_before_has_no_wins():
    """With the limits at their least, one win makes a player tired, and none does not."""
    match = _fixture("Home", "Away")
    assert drf.rested_side(match, {}, 1, 0) is None
    assert drf.rested_side(match, {(BEFORE, "Home"): 1}, 1, 0) == drf.AWAY


def test_the_matches_after_a_walkover_are_read():
    walkover = _played(BEFORE, "Home", ended=atp.WALKOVER)
    later = _wins("Home", 4, BEFORE + timedelta(days=1))
    assert _bets([walkover, *later], _fixture("Home", "Away")) == [drf.AWAY]


def test_the_wins_of_the_state_are_kept():
    state = drf.Weeks(seen=2, wins={(BEFORE, "Home"): 4})
    [fc], kept = drf.step(_wins("X", 2), [_fixture("Home", "Away")], PARAMS, state)
    assert [b.outcome for b in fc.bets] == [drf.AWAY]
    assert kept.wins == {(BEFORE, "Home"): 4}
