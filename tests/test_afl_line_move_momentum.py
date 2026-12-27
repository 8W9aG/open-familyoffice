"""Tests for the AFL strategy that backs the team whose opening price has been too long."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_line_move_momentum as lm

PARAMS = {"window": 1, "min_gap": 0.1}
MAY = date(2024, 5, 2)
# The home team's chance goes from 0.5 to 0.6 at Pinnacle.
SHORTER = {"PS.pre.H": 1.9, "PS.pre.A": 1.9, "PS.closing.H": 1.6, "PS.closing.A": 2.4}
FLAT = {"PS.pre.H": 1.9, "PS.pre.A": 1.9, "PS.closing.H": 1.9, "PS.closing.A": 1.9}


def _played(
    home: str, away: str, odds: dict[str, float] = SHORTER, day: date = date(2024, 3, 20)
) -> betting.Match:
    return betting.Match("AFL", "2024", day, home, away, 80, 90, odds)


def _fixture(home: str = "Home", away: str = "Away", day: date = MAY) -> betting.Match:
    odds = {"PS.pre.H": 1.6, "PS.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


def test_the_move_is_the_closing_chance_less_the_opening_chance():
    assert lm.chance((1.6, 2.4)) == pytest.approx(0.6)
    assert lm.home_move(_played("A", "B")) == pytest.approx(0.1)


def test_the_move_needs_all_four_prices_of_one_bookmaker():
    bet365 = {"B365.pre.H": 1.6, "B365.pre.A": 2.4, "B365.closing.H": 1.9, "B365.closing.A": 1.9}
    assert lm.home_move(_played("A", "B", SHORTER | bet365)) == pytest.approx(0.1)
    for missing in SHORTER:
        rest = {key: price for key, price in SHORTER.items() if key != missing}
        assert lm.home_move(_played("A", "B", rest)) is None
        assert lm.home_move(_played("A", "B", rest | bet365)) == pytest.approx(-0.1)


def test_a_match_is_read_once_and_the_away_team_has_the_opposite_move():
    moves = lm.Moves()
    history = [_played("A", "B"), _played("A", "C", {})]
    moves.read(history)
    moves.read(history)
    assert moves.seen == 2
    assert moves.moves == {"A": [pytest.approx(0.1)], "B": [pytest.approx(-0.1)]}
    moves.read([*history, _played("C", "A")])
    assert moves.moves["A"] == [pytest.approx(0.1), pytest.approx(-0.1)]
    assert moves.moves["C"] == [pytest.approx(0.1)]


def test_a_record_is_the_mean_of_the_last_moves():
    assert lm.records({"A": [9.0, 1.0, 2.0], "B": [1.0], "C": [3.0, 5.0]}, 2) == {
        "A": 1.5,
        "C": 4.0,
    }


@pytest.mark.parametrize(
    ("home", "away", "side"),
    [
        (0.5, 0.25, lm.HOME),
        (0.25, 0.5, lm.AWAY),
        (0.5, 0.3, None),
        (0.3, 0.5, None),
        (None, 0.5, None),
        (0.5, None, None),
    ],
)
def test_the_bet_needs_two_records_and_the_least_gap(home, away, side):
    kept = {name: v for name, v in (("Home", home), ("Away", away)) if v is not None}
    assert lm.shortening_side(_fixture(), kept, 0.25) == side


def test_the_bet_is_one_unit_at_the_opening_price():
    [fc], _ = lm.step([_played("Away", "Home")], [_fixture()], PARAMS)
    assert fc.match_key == ("2024-05-02", "Home", "Away")
    assert fc.bets == (betting.Bet(lm.AWAY, 1.0, "PS", 2.4),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_the_records_hold_for_the_quarter_and_then_change():
    history = [_played("Home", "Away")]
    [fc], kept = lm.step(history, [_fixture()], PARAMS)
    assert [b.outcome for b in fc.bets] == [lm.HOME]
    history = [*history, _played("Away", "Home", day=MAY)]
    [fc], same = lm.step(history, [_fixture(day=date(2024, 6, 30))], PARAMS, kept)
    assert same is kept
    assert [b.outcome for b in fc.bets] == [lm.HOME]
    [fc], kept = lm.step(history, [_fixture(day=date(2024, 7, 1))], PARAMS, kept)
    assert [b.outcome for b in fc.bets] == [lm.AWAY]
    assert kept.quarter == 4 * 2024 + 2


def test_a_small_gap_gets_a_forecast_and_no_bet():
    [fc], _ = lm.step([_played("Home", "Away", FLAT)], [_fixture()], PARAMS)
    assert fc.bets == ()


def test_a_date_with_no_fixture_reads_the_history_and_makes_no_record():
    forecasts, kept = lm.step([_played("Home", "Away")], [], PARAMS)
    assert forecasts == []
    assert (kept.seen, kept.quarter, kept.records) == (1, None, {})


def test_a_match_without_a_price_is_left_out():
    unpriced = betting.Match("AFL", "2024", MAY, "Home", "Away", None, None, {})
    forecasts, _ = lm.step([], [unpriced, _fixture("A", "B")], PARAMS)
    assert [fc.match_key for fc in forecasts] == [("2024-05-02", "A", "B")]
