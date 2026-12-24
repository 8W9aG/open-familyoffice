"""Tests for the strategy that backs the opponents of newly promoted clubs."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.clubs import football_promoted_club_fade as fpc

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


# Season 2223: "Down" played in D1, "Stay" and "Small" in D2, and "Old" in E0.
LAST_SEASON = [
    _match("Down", "Top", "2223", "D1"),
    _match("Stay", "Small", "2223", "D2"),
    _match("Old", "Older", "2223", "E0"),
]


def _seasons(history: list[betting.Match] | None = None) -> fpc.Seasons:
    seasons = fpc.Seasons()
    seasons.read(LAST_SEASON if history is None else history)
    return seasons


@pytest.mark.parametrize(
    ("team", "division", "promoted"),
    [
        ("Up", "D2", True),  # in neither D2 nor D1 the season before
        ("Stay", "D2", False),  # in D2 the season before
        ("Down", "D2", False),  # relegated from D1, not promoted
        ("Up", "E0", True),  # a top division has no division above
        ("Old", "E0", False),
        ("Up", "I1", False),  # no I1 season before, so no club is promoted
    ],
)
def test_a_promoted_club_played_in_neither_its_division_nor_the_one_above(
    team: str, division: str, promoted: bool
) -> None:
    assert _seasons().promoted(division, "2324", team) is promoted


def test_no_club_is_promoted_when_the_division_above_has_no_season_before() -> None:
    seasons = _seasons([_match("Stay", "Small", "2223", "D2")])
    assert seasons.promoted("D2", "2324", "Up") is False


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Up", "Stay", betting.Bet(2, 1.0, "WH", 3.8)),
        ("Stay", "Up", betting.Bet(0, 1.0, "WH", 2.1)),
        ("Up", "New", None),
        ("Stay", "Down", None),
    ],
)
def test_only_the_opponent_of_a_promoted_club_is_backed(
    home: str, away: str, bet: betting.Bet | None
) -> None:
    fc = fpc.forecast(_match(home, away), _seasons())
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == ("2023-08-20", home, away)


def test_the_bet_takes_the_best_price_on_the_opponent() -> None:
    books = {"B365": (2.3, 3.2, 4.1), "WH": (2.2, 3.5, 3.9)}
    fc = fpc.forecast(_match("Up", "Stay", books=books), _seasons())
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.1),)


def test_the_forecast_is_the_mean_odds_scaled_to_one() -> None:
    fc = fpc.forecast(_match("Stay", "Up"), _seasons())
    assert fc is not None
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    assert fc.probs == pytest.approx(tuple(m / sum(mean) for m in mean))


def test_a_fixture_with_no_bookmaker_prices_gets_no_forecast() -> None:
    only = {"Avg": (2.0, 3.4, 4.0), "BFE": (2.3, 3.7, 4.8)}
    assert fpc.forecast(_match("Up", "Stay", books=only), _seasons()) is None


def test_step_reads_only_new_history_and_forecasts_only_bet_divisions() -> None:
    fixture, other, bare = (
        _match("Up", "Stay"),
        _match("Up", "Stay", division="F2"),
        _match("Up", "Stay", books={}),
    )
    forecasts, state = fpc.step([], [fixture, other, bare], {})
    assert state.seen == 0
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    first = state
    forecasts, state = fpc.step(LAST_SEASON, [fixture, other], {}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.seen == 3
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(2, 1.0, "WH", 3.8),)]
