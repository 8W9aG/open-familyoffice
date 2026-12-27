"""Tests for the ATP strategy that backs the fresher opponent of a player after three sets."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_three_set_fade as tsf

TODAY = date(2024, 5, 15)
YESTERDAY = TODAY - timedelta(days=1)
PARAMS = {"tired_min": 3, "fresh_max": 2}


def _played(
    winner: str, sets: int, loser: str = "Z", day: date = YESTERDAY, ended: str = atp.COMPLETED
) -> betting.Match:
    return betting.Match(
        "ATP", "2024", day, winner, loser, 1, 0, {}, ended=ended, full_sets=sets
    )  # fmt: skip


def _fixture(home: str = "Home", away: str = "Away", day: date = TODAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", day, home, away, None, None, odds)


def _bets(history: list[betting.Match], match: betting.Match) -> list[int]:
    [fc], _ = tsf.step(sorted(history, key=lambda m: m.played), [match], PARAMS)
    return [b.outcome for b in fc.bets]


@pytest.mark.parametrize(
    ("home_sets", "away_sets", "bets"),
    [
        (3, 2, [tsf.AWAY]),
        (2, 3, [tsf.HOME]),
        (5, 0, [tsf.AWAY]),
        (0, 5, [tsf.HOME]),
        (3, 3, []),
        (4, 3, []),
        (2, 2, []),
    ],
)
def test_the_bet_is_on_the_fresh_opponent_of_the_tired_player(home_sets, away_sets, bets):
    history = [_played("Home", home_sets), _played("Away", away_sets, "Y")]
    assert _bets(history, _fixture()) == bets


def test_a_player_with_no_match_the_day_before_is_fresh():
    assert _bets([_played("Home", 3)], _fixture()) == [tsf.AWAY]
    assert _bets([_played("Away", 3)], _fixture()) == [tsf.HOME]
    assert _bets([], _fixture()) == []


def test_a_load_between_the_two_limits_is_neither_tired_nor_fresh():
    sets = {(YESTERDAY, "Home"): 4, (YESTERDAY, "Away"): 3}
    assert tsf.fresh_side(_fixture(), sets, 4, 2) is None
    assert tsf.fresh_side(_fixture("Away", "Home"), sets, 4, 2) is None


def test_a_player_with_no_match_has_a_load_of_zero():
    """With the limits at their least, one set makes a player tired, and none doesn't."""
    assert tsf.fresh_side(_fixture(), {}, 1, 0) is None
    assert tsf.fresh_side(_fixture(), {(YESTERDAY, "Home"): 1}, 1, 0) == tsf.AWAY
    assert tsf.fresh_side(_fixture(), {(YESTERDAY, "Away"): 1}, 1, 0) == tsf.HOME


def test_only_the_day_before_counts():
    for days in (0, 2):
        assert _bets([_played("Home", 3, day=TODAY - timedelta(days=days))], _fixture()) == []


def test_the_loser_of_a_match_has_a_load_too():
    """In a round-robin event, a player can lose one day and play on the next."""
    assert _bets([_played("Z", 3, loser="Home")], _fixture()) == [tsf.AWAY]


def test_two_matches_on_one_day_add_up():
    history = [_played("Home", 2), _played("Home", 1, "Y", ended=atp.RETIRED)]
    assert _bets(history, _fixture()) == [tsf.AWAY]
    walkover = _played("Home", 0, "Y", ended=atp.WALKOVER)
    assert _bets([_played("Home", 2), walkover], _fixture()) == []


def test_the_bet_is_one_unit_at_the_price_now():
    [fc], _ = tsf.step([_played("Home", 3)], [_fixture()], PARAMS)
    assert fc.match_key == ("2024-05-15", "Home", "Away")
    assert fc.bets == (betting.Bet(tsf.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", TODAY, "Home", "Away", None, None, {})
    priced = _fixture("A", "B")
    forecasts, _ = tsf.step([_played("Home", 3)], [unpriced, priced], PARAMS)
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_the_state_reads_each_match_once():
    history = [_played("Home", 2)]
    _, state = tsf.step(history, [], PARAMS)
    assert (state.seen, state.sets) == (1, {(YESTERDAY, "Home"): 2, (YESTERDAY, "Z"): 2})
    _, state = tsf.step(history, [], PARAMS, state)
    assert state.sets[(YESTERDAY, "Home")] == 2
    longer = [*history, _played("Away", 3, "Y")]
    [fc], state = tsf.step(longer, [_fixture()], PARAMS, state)
    assert (state.seen, state.sets[(YESTERDAY, "Home")]) == (2, 2)
    assert [b.outcome for b in fc.bets] == [tsf.HOME]


def test_the_loads_of_the_state_are_kept():
    state = tsf.Loads(seen=1, sets={(YESTERDAY, "Home"): 3})
    [fc], kept = tsf.step([_played("X", 2)], [_fixture()], PARAMS, state)
    assert [b.outcome for b in fc.bets] == [tsf.AWAY]
    assert kept.sets == {(YESTERDAY, "Home"): 3}
