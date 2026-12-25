"""Tests for the upset-favourite rebound football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_upset_favourite_rebound as fur
from open_familyoffice.strategies.football.situational import (
    football_heavy_defeat_rebound as rebound,
)
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

HOME_FAV = {"B365": (1.5, 4.0, 6.0), "WH": (1.6, 3.8, 5.5)}  # home fair probability 0.60
AWAY_FAV = {"B365": (6.0, 4.0, 1.5), "WH": (5.5, 3.8, 1.6)}  # away fair probability 0.60
EVEN = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}  # home fair probability 0.46
PARAMS = {"min_prob": 0.5}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = (1, 0),
    day: date = DAY,
    books: dict[str, tuple[float, float, float]] = HOME_FAV,
    season: str = "2324",
    division: str = "P1",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, season, day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


def test_records_keep_each_teams_last_probability_and_margin() -> None:
    records = fur.Records()
    records.read(
        [
            _match("Fav", "X", (2, 0), _ago(14)),
            _match("Fav", "Y", (0, 2), _ago(7)),
            _match("Z", "Out", (1, 3), _ago(7), books=AWAY_FAV),
            _match("Bare", "W", (0, 1), _ago(7), books={}),
        ]
    )
    prob, margin = records.last[("P1", "2324", "Fav")] or (0.0, 0)
    assert prob == pytest.approx(0.6, abs=0.01)
    assert margin == -2
    assert (records.last[("P1", "2324", "Y")] or (0.0, 0))[1] == 2
    assert (records.last[("P1", "2324", "Out")] or (0.0, 0))[1] == 2
    assert records.last[("P1", "2324", "Bare")] is None
    fixture = _match("Fav", "Y", None)
    assert records.upset(fixture, "Fav", 0.5)
    assert not records.upset(fixture, "Fav", 0.7)
    assert not records.upset(fixture, "Y", 0.1)  # won
    assert records.upset(fixture, "Z", 0.15)  # Z lost at a fair probability of 0.17
    assert not records.upset(fixture, "Z", 0.5)
    assert not records.upset(fixture, "Bare", 0.0)
    assert not records.upset(fixture, "Nobody", 0.0)
    assert not records.upset(_match("Fav", "Y", None, season="2425"), "Fav", 0.5)
    assert not records.upset(_match("Fav", "Y", None, division="F2"), "Fav", 0.5)


def test_a_draw_is_not_an_upset() -> None:
    records = fur.Records()
    records.read([_match("Fav", "X", (1, 1), _ago(7))])
    assert not records.upset(_match("Fav", "X", None), "Fav", 0.5)


def test_unplayed_matches_are_skipped_and_history_is_read_once() -> None:
    records = fur.Records()
    half = betting.Match("P1", "2324", _ago(10), "Fav", "X", 0, None, {})
    history = [_match("Fav", "X", None, _ago(14)), half, _match("Fav", "X", (0, 1), _ago(7))]
    records.read(history)
    assert set(records.last) == {("P1", "2324", "Fav"), ("P1", "2324", "X")}
    assert records.seen == 3
    records.read(history)
    assert records.upset(_match("Fav", "X", None), "Fav", 0.5)


def test_step_backs_the_upset_team_only_when_it_is_the_favourite_again() -> None:
    history = [
        _match("Fav", "A", (0, 1), _ago(7)),  # Fav lost at home as the favourite
        _match("B", "Away", (2, 1), _ago(7), books=AWAY_FAV),  # Away lost as the favourite
        _match("Dog", "C", (0, 1), _ago(7), books=EVEN),  # Dog lost, but not as the favourite
    ]
    upcoming = [
        _match("Fav", "D", None),  # Fav is the home favourite
        _match("E", "Away", None, books=AWAY_FAV),  # Away is the away favourite
        _match("Dog", "F", None),  # Dog is the favourite, but had no upset
        _match("A", "Fav", None),  # Fav is the away underdog
        _match("G", "H", None, books={}),  # no prices
    ]
    forecasts, state = fur.step(history, upcoming, PARAMS, None)
    assert len(forecasts) == 4
    assert [fc.bets for fc in forecasts] == [
        (betting.Bet(HOME, 1.0, "WH", 1.6),),
        (betting.Bet(AWAY, 1.0, "WH", 1.6),),
        (),
        (),
    ]
    assert forecasts[0].probs[HOME] == pytest.approx(0.6, abs=0.01)
    assert state.seen == 3
    # With a higher least probability, no upset qualifies.
    forecasts, _ = fur.step(history, upcoming, {"min_prob": 0.7}, state)
    assert [fc.bets for fc in forecasts] == [(), (), (), ()]


def test_step_reads_the_records_from_its_state() -> None:
    state = fur.Records()
    state.last[("P1", "2324", "Fav")] = (0.55, -1)
    forecasts, records = fur.step([], [_match("Fav", "A", None)], PARAMS, state)
    assert records is state
    assert [fc.bets for fc in forecasts] == [(betting.Bet(HOME, 1.0, "WH", 1.6),)]


def test_a_probability_equal_to_the_least_counts() -> None:
    fixture = _match("Fav", "A", None)
    priced = rebound.priced(fixture, None)
    assert priced is not None
    prob = priced.probs[HOME]
    state = fur.Records()
    state.last[("P1", "2324", "Fav")] = (prob, -1)
    assert state.upset(fixture, "Fav", prob)
    forecasts, _ = fur.step([], [fixture], {"min_prob": prob}, state)
    assert [fc.bets for fc in forecasts] == [(betting.Bet(HOME, 1.0, "WH", 1.6),)]
