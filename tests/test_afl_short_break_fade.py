"""Tests for the AFL strategy that backs the team with a full week of rest."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl import afl_short_break_fade as sbf

DAY = date(2024, 5, 10)
PARAMS = {"tired_max": 6, "rested_min": 7, "rested_max": 10}


def _played(home: str, away: str, ago: int, season: str = "2024") -> betting.Match:
    return betting.Match("AFL", season, DAY - timedelta(days=ago), home, away, 90, 80, {})


def _fixture(home: str, away: str, day: date = DAY, book: str = "PS") -> betting.Match:
    odds = {f"{book}.pre.H": 1.6, f"{book}.pre.A": 2.4}
    return betting.Match("AFL", "2024", day, home, away, None, None, odds)


def _history(home_rest: int, away_rest: int, season: str = "2024") -> list[betting.Match]:
    """The last matches of Home (at home) and Away (away), in date order."""
    last = [
        _played("Home", "X", home_rest, season),
        _played("Y", "Away", away_rest, season),
    ]
    return sorted(last, key=lambda m: m.played)


@pytest.mark.parametrize(
    ("home_rest", "away_rest", "outcome"),
    [
        (7, 6, sbf.HOME),
        (10, 5, sbf.HOME),
        (6, 7, sbf.AWAY),
        (6, 10, sbf.AWAY),
        (6, 6, None),
        (7, 7, None),
        (11, 6, None),  # the rested team comes from a bye
        (6, 11, None),
    ],
)
def test_the_bet_is_on_the_rested_team(home_rest, away_rest, outcome):
    forecasts, _ = sbf.step(_history(home_rest, away_rest), [_fixture("Home", "Away")], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([] if outcome is None else [outcome])


@pytest.mark.parametrize(("side", "price"), [(sbf.HOME, 1.6), (sbf.AWAY, 2.4)])
@pytest.mark.parametrize("book", ["PS", "B365"])
def test_the_bet_is_one_unit_at_the_opening_price(side, price, book):
    fc = sbf.forecast(_fixture("Home", "Away", book=book), side)
    assert fc is not None
    assert fc.match_key == ("2024-05-10", "Home", "Away")
    assert fc.bets == (betting.Bet(side, 1.0, book, price),)
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_with_no_rested_team_has_a_forecast_and_no_bet():
    match = _fixture("Home", "Away")
    fc = sbf.forecast(match, None)
    assert fc is not None
    assert (fc.match_key, fc.bets) == (match.key, ())
    assert fc.probs == pytest.approx((0.6, 0.0, 0.4))


def test_a_match_without_an_opening_price_is_left_out():
    unpriced = _fixture("Home", "Away", book="Avg")
    assert sbf.forecast(unpriced, sbf.HOME) is None
    priced = _fixture("Y", "X")
    forecasts, _ = sbf.step(_history(7, 6), [unpriced, priced], PARAMS)
    assert [fc.match_key for fc in forecasts] == [priced.key]


def test_the_first_match_of_a_season_has_no_rest():
    forecasts, _ = sbf.step(_history(7, 6, "2023"), [_fixture("Home", "Away")], PARAMS)
    assert forecasts[0].bets == ()


def test_the_state_carries_the_last_match_of_each_team_to_the_next_date():
    history = _history(7, 6)
    _, state = sbf.step(history, [], PARAMS)
    assert state[0] == 2
    # Home then has 8 days of rest and Away has 7. A day sooner, they have 7 and 6.
    longer = [*history, _played("Home", "Y", 0), _played("X", "Away", -1)]
    later = _fixture("Home", "Away", DAY + timedelta(days=8))
    forecasts, state = sbf.step(longer, [later], PARAMS, state)
    assert state[0] == 4
    assert state[1][("AFL", "2024", "Home")] == DAY
    assert state[1][("AFL", "2024", "Y")] == DAY
    assert state[1][("AFL", "2024", "Away")] == DAY + timedelta(days=1)
    assert forecasts[0].bets == ()
    sooner = _fixture("Home", "Away", DAY + timedelta(days=7))
    forecasts, _ = sbf.step(longer, [sooner], PARAMS, state)
    assert [b.outcome for b in forecasts[0].bets] == [sbf.HOME]


def test_matches_already_read_are_not_read_again():
    history = _history(7, 6)
    _, (_, last) = sbf.step(history, [], PARAMS)
    last[("AFL", "2024", "Home")] = DAY
    _, (_, kept) = sbf.step(history, [], PARAMS, (len(history), last))
    assert kept[("AFL", "2024", "Home")] == DAY


def test_the_rule_bets_on_a_quoted_match_of_the_paper_trade():
    from open_familyoffice.paper_trading import betting as betting_paper

    history = [_played("Sydney", "Geelong", 8), _played("Essendon", "Carlton", 6)]
    quote = {"kickoff": f"{DAY}T09:30:00+00:00", "home": "Sydney Swans", "away": "Carlton Blues",
             "books": {"pinnacle": [1.9, None, 1.95]}}  # fmt: skip
    [fc], _ = sbf.step(history, [betting_paper.fixture(quote, "AFL")], PARAMS)
    assert fc.match_key == (DAY.isoformat(), "Sydney", "Carlton")
    assert fc.bets == (betting.Bet(0, 1.0, "PS", 1.9),)  # 8 days of rest against 6 (#3509)
