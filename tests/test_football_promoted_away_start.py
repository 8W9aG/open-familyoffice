"""Tests for the promoted-away football strategy (Deutscher, Frick and Ötting 2018)."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.situational import football_promoted_away_start as fpa

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
LAST = ("Old", "Stay", "Down")  # the teams of season 2223
DAY = date(2023, 8, 20)


def _match(
    home: str,
    away: str,
    season: str = "2324",
    played: date = DAY,
    books: dict[str, Prices] | None = None,
    division: str = "D1",
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, season, played, home, away, 1, 0, odds)


def _seasons(history: list[betting.Match]) -> fpa.Seasons:
    seasons = fpa.Seasons()
    seasons.read(history)
    return seasons


LAST_SEASON = [_match("Old", "Stay", "2223", date(2023, 3, 1)), _match("Down", "Old", "2223")]


@pytest.mark.parametrize(("season", "before"), [("2324", "2223"), ("0001", "9900")])
def test_previous_is_the_season_before(season: str, before: str) -> None:
    assert fpa.previous(season) == before


def test_a_promoted_away_team_is_backed_at_the_best_book() -> None:
    fc = fpa.forecast(_match("Old", "New"), _seasons(LAST_SEASON), 9)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "WH", 3.8),)
    assert fc.match_key == ("2023-08-20", "Old", "New")


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [("Old", "New", True), ("New", "Old", False), ("Old", "Stay", False), ("New", "Up", False)],
)
def test_only_a_promoted_away_team_against_an_established_home_team_is_bet(
    home: str, away: str, bet: bool
) -> None:
    fc = fpa.forecast(_match(home, away), _seasons(LAST_SEASON), 9)
    assert fc is not None
    assert bool(fc.bets) is bet


def test_no_bet_without_the_season_before_in_the_division() -> None:
    seasons = _seasons(LAST_SEASON)
    fc = fpa.forecast(_match("Old", "New", "2425"), seasons, 9)
    assert fc is not None and fc.bets == ()
    other = fpa.forecast(_match("Old", "New", division="I1"), seasons, 9)
    assert other is not None and other.bets == ()


@pytest.mark.parametrize(("played", "bet"), [(8, True), (9, False), (10, False)])
def test_only_the_first_matches_of_the_season_are_bet(played: int, bet: bool) -> None:
    start = date(2023, 8, 1)
    games = [_match("Stay", "New", played=start + timedelta(days=i)) for i in range(played)]
    fc = fpa.forecast(_match("Old", "New"), _seasons(LAST_SEASON + games), 9)
    assert fc is not None
    assert bool(fc.bets) is bet


def test_the_forecast_is_the_mean_implied_probability_scaled_to_one() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.5, 3.2, 4.0)}
    fc = fpa.forecast(_match("Old", "Stay", books=books), _seasons(LAST_SEASON), 9)
    assert fc is not None
    total = 0.45 + 0.28125 + 0.25
    assert fc.probs == pytest.approx((0.45 / total, 0.28125 / total, 0.25 / total))
    assert fc.bets == ()


def test_summary_columns_and_the_exchange_are_ignored() -> None:
    seasons = _seasons(LAST_SEASON)
    only = {"Avg": (2.0, 3.4, 4.0), "Max": (2.2, 3.6, 4.5), "BFE": (2.3, 3.7, 4.8)}
    assert fpa.forecast(_match("Old", "New", books=only), seasons, 9) is None
    fc = fpa.forecast(_match("Old", "New", books={**only, "B365": (2.0, 3.4, 3.6)}), seasons, 9)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 3.6),)


def test_the_best_away_price_wins_whatever_the_book_name_or_home_price() -> None:
    books = {"B365": (1.9, 3.2, 4.2), "WH": (2.2, 3.5, 3.9)}
    fc = fpa.forecast(_match("Old", "New", books=books), _seasons(LAST_SEASON), 9)
    assert fc is not None
    assert fc.bets == (betting.Bet(2, 1.0, "B365", 4.2),)


def test_step_reads_only_new_history_and_the_matches_parameter() -> None:
    fixture, bare = _match("Old", "New"), _match("Old", "New", books={})
    forecasts, state = fpa.step([], [fixture, bare], {})
    assert state.seen == 0
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    first = state
    forecasts, state = fpa.step(LAST_SEASON, [fixture], {}, state)
    assert state is first  # the state carries on, so each call reads only the new matches
    assert state.seen == 2
    assert state.played[("D1", "2223", "Old")] == 2
    assert [fc.bets for fc in forecasts] == [(betting.Bet(2, 1.0, "WH", 3.8),)]
    none, _ = fpa.step(LAST_SEASON, [fixture], {"matches": 0}, state)
    assert [fc.bets for fc in none] == [()]
