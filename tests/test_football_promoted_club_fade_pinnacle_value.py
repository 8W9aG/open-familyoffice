"""Tests for the rule that backs a promoted club's opponent above Pinnacle's fair odds."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.clubs import (
    football_promoted_club_fade_pinnacle_value as fpv,
)
from open_familyoffice.strategies.football.clubs.football_promoted_club_fade import Seasons

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.5, 0.25 and 0.25.
PINNACLE = (1.0 / 0.5 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.25 / 1.02)
SOFT = (2.1, 4.1, 4.2)  # every outcome is above its fair odds
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    books: dict[str, Prices],
    season: str = "2324",
    division: str = "E0",
    played: date = DAY,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, season, played, home, away, None, None, odds)


LAST_SEASON = [_match("Stay", "Other", {}, "2223")]


def _bets(
    home: str,
    away: str,
    books: dict[str, Prices],
    min_edge: float = 0.0,
    played: date = DAY,
) -> tuple[betting.Bet, ...]:
    seasons = Seasons()
    seasons.read(LAST_SEASON)
    fc = fpv.forecast(_match(home, away, books, played=played), seasons, min_edge)
    assert fc is not None
    return fc.bets


@pytest.mark.parametrize(
    ("home", "away", "bets"),
    [
        ("Up", "Stay", (betting.Bet(2, 1.0, "B365", 4.2),)),
        ("Stay", "Up", (betting.Bet(0, 1.0, "B365", 2.1),)),
        ("Up", "New", ()),  # two promoted clubs
        ("Stay", "Other", ()),  # no promoted club
    ],
)
def test_only_the_opponent_of_a_promoted_club_is_backed(
    home: str, away: str, bets: tuple[betting.Bet, ...]
) -> None:
    assert _bets(home, away, {"PS": PINNACLE, "B365": SOFT}) == bets


def test_the_bet_takes_the_best_soft_price_on_the_opponent() -> None:
    books = {"PS": PINNACLE, "B365": (2.3, 4.1, 4.1), "WH": (2.1, 4.1, 4.4)}
    assert _bets("Up", "Stay", books) == (betting.Bet(2, 1.0, "WH", 4.4),)
    assert _bets("Stay", "Up", books) == (betting.Bet(0, 1.0, "B365", 2.3),)


def test_an_opponent_at_or_under_its_fair_odds_is_not_backed() -> None:
    fair = (2.0, 4.0, 4.0)  # no margin, so the fair away odds are exactly 4
    for price in (4.0, 3.9):
        assert _bets("Up", "Stay", {"PS": fair, "B365": (2.2, 4.2, price)}) == ()


def test_min_edge_raises_the_bar() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 3.5, 4.1)}  # 2.5% above the fair odds
    assert _bets("Up", "Stay", books, 0.02) == (betting.Bet(2, 1.0, "B365", 4.1),)
    assert _bets("Up", "Stay", books, 0.03) == ()


def test_pinnacles_own_price_is_never_the_bet() -> None:
    assert _bets("Up", "Stay", {"PS": PINNACLE}) == ()


def test_no_bet_from_pinnacles_stale_date() -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    assert _bets("Up", "Stay", books, played=date(2025, 7, 23)) == ()
    assert _bets("Up", "Stay", books, played=date(2025, 7, 22)) != ()


def test_the_forecast_is_pinnacles_probabilities_or_else_the_mean_odds() -> None:
    match = _match("Up", "Stay", {"PS": PINNACLE, "B365": (1.9, 3.5, 3.5)})
    fc = fpv.forecast(match, Seasons(), 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    seasons = Seasons()
    seasons.read(LAST_SEASON)
    fc = fpv.forecast(_match("Up", "Stay", {"B365": (1.6, 4.0, 8.0)}), seasons, 0.0)
    assert fc is not None
    assert fc.bets == ()
    assert fc.probs == pytest.approx((0.625, 0.25, 0.125))


def test_step_reads_only_new_history_and_forecasts_only_bet_divisions() -> None:
    # 0.5% above the fair odds, so a default min_edge above 0.005 would place no bet.
    books = {"PS": PINNACLE, "B365": (1.9, 3.5, 4.02)}
    fixture = _match("Up", "Stay", books)
    day = [fixture, _match("Up", "Stay", books, division="F2"), _match("Up", "Stay", {})]
    forecasts, first = fpv.step([], day, {})
    assert [fc.bets for fc in forecasts] == [()]  # no season before yet
    forecasts, state = fpv.step(LAST_SEASON, day, {}, first)
    assert state is first
    assert state.seen == 1
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert [fc.bets for fc in forecasts] == [(betting.Bet(2, 1.0, "B365", 4.02),)]
    assert fpv.step(LAST_SEASON, day, {"min_edge": 0.05}, state)[0][0].bets == ()


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-promoted-club-fade-pinnacle-value"

    assert betting.step_for(_Unit()) is fpv.step  # type: ignore[arg-type]
