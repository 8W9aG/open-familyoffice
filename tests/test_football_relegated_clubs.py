"""Tests for the relegated-clubs football strategy (Forrest and Simmons 2008)."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_relegated_clubs as frc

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


def _seasons(history: list[betting.Match]) -> frc.Seasons:
    seasons = frc.Seasons()
    seasons.read(history)
    return seasons


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Down", "Stay", betting.Bet(0, 1.0, "WH", 2.1)),
        ("Stay", "Down", betting.Bet(2, 1.0, "WH", 3.8)),
        ("Down", "Fell", None),
        ("Stay", "Small", None),
    ],
)
def test_only_a_relegated_club_against_one_not_relegated_is_backed(
    home: str, away: str, bet: betting.Bet | None
) -> None:
    fc = frc.forecast(_match(home, away), _seasons(LAST_SEASON))
    assert fc is not None
    assert fc.bets == (() if bet is None else (bet,))
    assert fc.match_key == ("2023-08-20", home, away)


def test_relegated_means_in_the_paired_top_division_the_season_before() -> None:
    seasons = _seasons(LAST_SEASON)
    assert seasons.relegated("D2", "2324", "Down")
    assert not seasons.relegated("D2", "2324", "Stay")  # was in D2, not D1
    assert not seasons.relegated("D2", "2425", "Down")  # two seasons on
    assert not seasons.relegated("I2", "2324", "Down")  # D1 is not I2's top division
    seasons.read([*LAST_SEASON, _match("Down", "Top", "2223", "I1")])
    assert seasons.relegated("I2", "2324", "Down")


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = frc.forecast(_match("Stay", "Small", books=books), _seasons(LAST_SEASON))
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    seasons = _seasons(LAST_SEASON)
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.2, 3.6, 4.5), "BFE": (2.3, 3.7, 4.8)}
    assert frc.forecast(_match("Down", "Stay", books=only), seasons) is None
    fc = frc.forecast(_match("Down", "Stay", books={**only, "B365": (2.0, 3.4, 3.6)}), seasons)
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.0),)


def test_the_best_price_on_the_backed_side_wins_whatever_the_other_prices() -> None:
    books = {"B365": (2.3, 3.2, 3.0), "WH": (2.2, 3.5, 3.9)}
    fc = frc.forecast(_match("Down", "Stay", books=books), _seasons(LAST_SEASON))
    assert fc is not None
    assert fc.bets == (betting.Bet(0, 1.0, "B365", 2.3),)


def test_step_reads_only_new_history_and_forecasts_only_second_divisions() -> None:
    fixture, top, bare = (
        _match("Down", "Stay"),
        _match("Top", "Up", division="D1"),
        _match("Down", "Stay", books={}),
    )
    forecasts, state = frc.step([], [fixture, top, bare], {})
    assert state.seen == 0
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    first = state
    forecasts, state = frc.step(LAST_SEASON, [fixture, top], {}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.seen == 3
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(0, 1.0, "WH", 2.1),)]
    state.read(LAST_SEASON[:1])  # a shorter history adds nothing that was not read
    assert state.teams[("D1", "2223")] == {"Down", "Top", "Fell"}


@pytest.mark.parametrize("division", sorted(frc.TOP))
def test_each_second_division_has_its_top_division(division: str) -> None:
    assert frc.TOP[division] == {"E1": "E0", "D2": "D1", "I2": "I1", "SP2": "SP1"}[division]
