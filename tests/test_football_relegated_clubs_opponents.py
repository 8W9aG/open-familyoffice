"""Tests for the strategy that backs the opponents of relegated football clubs."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice import betting
from open_familyoffice.strategies import football_relegated_clubs as frc
from open_familyoffice.strategies import football_relegated_clubs_opponents as opp

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
DAY = date(2023, 8, 20)


def _match(
    home: str,
    away: str,
    season: str = "2324",
    division: str = "D2",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, season, DAY, home, away, 1, 0, odds)


# Season 2223: "Down" and "Fell" played in D1, and "Stay" in D2.
LAST_SEASON = [
    _match("Down", "Top", "2223", "D1"),
    _match("Top", "Fell", "2223", "D1"),
    _match("Stay", "Small", "2223", "D2"),
]


def _seasons() -> frc.Seasons:
    seasons = frc.Seasons()
    seasons.read(LAST_SEASON)
    return seasons


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Down", "Stay", betting.Bet(2, 1.0, "WH", 3.8)),  # the relegated club at home
        ("Stay", "Down", betting.Bet(0, 1.0, "WH", 2.1)),  # the relegated club away
        ("Down", "Fell", None),
        ("Stay", "Small", None),
    ],
)
def test_the_club_not_relegated_is_backed_against_a_relegated_club(
    home: str, away: str, bet: betting.Bet | None
) -> None:
    fc = opp.forecast(_match(home, away), _seasons())
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == ("2023-08-20", home, away)


def test_the_best_price_is_taken_on_the_side_backed_not_the_parents_side() -> None:
    books = {"B365": (2.3, 3.2, 3.0), "WH": (2.2, 3.5, 3.9)}
    fc = opp.forecast(_match("Down", "Stay", books=books), _seasons())
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 3.9),)
    parent = frc.forecast(_match("Down", "Stay", books=books), _seasons())
    assert parent is not None
    assert fc.probs == parent.probs


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.2, 3.6, 4.5), "BFE": (2.3, 3.7, 4.8)}
    assert opp.forecast(_match("Down", "Stay", books=only), _seasons()) is None
    books = {**only, "B365": (2.0, 3.4, 3.6)}
    fc = opp.forecast(_match("Down", "Stay", books=books), _seasons())
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 3.6),)


def test_step_reads_only_new_history_and_forecasts_only_second_divisions() -> None:
    fixture, top, bare = (
        _match("Down", "Stay"),
        _match("Top", "Up", division="D1"),
        _match("Down", "Stay", books={}),
    )
    forecasts, state = opp.step([], [fixture, top, bare], {})
    assert state.seen == 0
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    first = state
    forecasts, state = opp.step(LAST_SEASON, [fixture, top], {}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.seen == 3
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(2, 1.0, "WH", 3.8),)]


def test_other_swaps_home_and_away() -> None:
    assert opp.OTHER == {frc.HOME: frc.AWAY, frc.AWAY: frc.HOME}


def test_the_best_price_wins_whatever_the_bookmakers_name() -> None:
    books = {"B365": (2.0, 3.4, 4.1), "WH": (2.1, 3.3, 3.8)}
    fc = opp.forecast(_match("Down", "Stay", books=books), _seasons())
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.1),)
