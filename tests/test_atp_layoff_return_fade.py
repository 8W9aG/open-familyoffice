"""Tests for the ATP strategy that backs the opponent of a player back from a layoff."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.data import atp
from open_familyoffice.strategies.tennis import atp_layoff_return_fade as lrf

TODAY = date(2024, 5, 15)
PARAMS = {"absent_min": 21, "regular_min": 3, "active_max": 14}


def _ago(*days: int) -> list[date]:
    return [TODAY - timedelta(days=n) for n in days]


def _played(player: str, days: int, ended: str = atp.COMPLETED, other: str = "Z") -> betting.Match:
    [day] = _ago(days)
    return betting.Match("ATP", "2024", day, player, other, 1, 0, {}, ended=ended)


def _fixture(home: str = "Home", away: str = "Away") -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("ATP", "2024", TODAY, home, away, None, None, odds)


def _history(*matches: betting.Match) -> list[betting.Match]:
    return sorted(matches, key=lambda m: m.played)


def _bets(history: list[betting.Match], match: betting.Match) -> list[int]:
    [fc], _ = lrf.step(history, [match], PARAMS)
    return [b.outcome for b in fc.bets]


@pytest.mark.parametrize(
    ("dates", "expected"),
    [
        (_ago(40, 30, 21), True),
        (_ago(40, 30, 20), False),
        (_ago(30, 21), False),
        (_ago(385, 30, 21), True),
        (_ago(386, 30, 21), False),
        (_ago(30, 30, 30, 30), True),
        ([], False),
    ],
)
def test_a_regular_is_back_after_enough_days(dates, expected):
    assert lrf.back(dates, TODAY, 21, 3) is expected


def test_a_player_with_no_match_is_never_back():
    assert lrf.back([], TODAY, 0, 0) is False


@pytest.mark.parametrize(
    ("dates", "expected"), [(_ago(14), True), (_ago(15), False), (_ago(40, 1), True), ([], False)]
)
def test_an_active_player_played_recently(dates, expected):
    assert lrf.active(dates, TODAY, 14) is expected


def test_the_bet_is_on_the_active_opponent():
    away = _ago(40, 30, 21)
    assert lrf.active_side(_fixture(), {"Home": away, "Away": _ago(2)}, 21, 3, 14) == lrf.AWAY
    assert lrf.active_side(_fixture(), {"Away": away, "Home": _ago(2)}, 21, 3, 14) == lrf.HOME


@pytest.mark.parametrize(
    "dates",
    [
        {},
        {"Home": _ago(40, 30, 21)},
        {"Away": _ago(40, 30, 21)},
        {"Home": _ago(40, 30, 21), "Away": _ago(40, 30, 21)},
        {"Home": _ago(40, 30, 21), "Away": _ago(18)},
        {"Home": _ago(3), "Away": _ago(2)},
    ],
)
def test_no_bet_without_one_returning_player_and_one_active_one(dates):
    assert lrf.active_side(_fixture(), dates, 21, 3, 14) is None


def test_a_walkover_is_no_match():
    layoff = [_played("Home", 40), _played("Home", 30), _played("Home", 25)]
    assert _bets(_history(*layoff, _played("Away", 2)), _fixture()) == [lrf.AWAY]
    walkover = _played("Home", 5, atp.WALKOVER)
    assert _bets(_history(*layoff, walkover, _played("Away", 2)), _fixture()) == [lrf.AWAY]
    assert _bets(_history(*layoff, _played("Away", 2, atp.WALKOVER)), _fixture()) == []
    retired = _played("Home", 5, atp.RETIRED)
    assert _bets(_history(*layoff, retired, _played("Away", 2)), _fixture()) == []


def test_the_loser_of_a_match_played_too():
    layoff = [_played("Y", days, other="Home") for days in (40, 30, 25)]
    assert _bets(_history(*layoff, _played("X", 2, other="Away")), _fixture()) == [lrf.AWAY]


def test_the_bet_is_one_unit_at_the_price_now():
    layoff = [_played("Home", days) for days in (40, 30, 25)]
    [fc], _ = lrf.step(_history(*layoff, _played("Away", 2)), [_fixture()], PARAMS)
    assert fc.match_key == ("2024-05-15", "Home", "Away")
    assert fc.bets == (betting.Bet(lrf.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("ATP", "2024", TODAY, "Home", "Away", None, None, {})
    priced = _fixture("A", "B")
    forecasts, _ = lrf.step([], [unpriced, priced], PARAMS)
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_the_state_reads_each_match_once():
    history = [_played("Home", 40)]
    _, state = lrf.step(history, [], PARAMS)
    assert (state.seen, state.dates) == (1, {"Home": _ago(40), "Z": _ago(40)})
    longer = [*history, _played("Home", 30)]
    _, kept = lrf.step(longer, [], PARAMS, state)
    assert (kept.seen, kept.dates["Home"]) == (2, _ago(40, 30))


def test_the_dates_of_the_state_are_kept():
    state = lrf.Calendar(seen=1, dates={"Home": _ago(40, 30, 25), "Away": _ago(2)})
    [fc], _ = lrf.step([_played("X", 50)], [_fixture()], PARAMS, state)
    assert [b.outcome for b in fc.bets] == [lrf.AWAY]
