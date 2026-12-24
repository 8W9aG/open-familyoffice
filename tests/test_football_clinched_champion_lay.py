"""Tests for the clinched-champion lay football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_leader_fade_run_in import Tables
from open_familyoffice.strategies.football.situational.football_relegation_desired_result import (
    DRAW,
)
from open_familyoffice.strategies.football.situational.football_relegation_sensitive_games import (
    AWAY,
    HOME,
)
from open_familyoffice.strategies.football.table import football_clinched_champion_fade as fcc
from open_familyoffice.strategies.football.table import football_clinched_champion_lay as fcl

Prices = tuple[float, float, float]
BOOKS = {"B365": (1.5, 4.0, 6.0), "WH": (1.6, 3.8, 7.0)}
DAY = date(2024, 4, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    day: date = DAY,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("E0", "2324", day, home, away, h, a, odds)


def _days(results: list[tuple[str, str, tuple[int, int]]]) -> list[betting.Match]:
    start = DAY - timedelta(days=7 * (len(results) + 1))
    return [_match(h, a, g, start + timedelta(days=7 * i)) for i, (h, a, g) in enumerate(results)]


# Three teams, 4 rounds, every team plays at least 2 matches; A has 9 points and clinches.
CLINCHED = _days([("A", "B", (1, 0)), ("A", "C", (2, 0)), ("B", "A", (0, 1)), ("B", "C", (0, 0))])


def test_step_lays_clinched_home_champion_with_equal_payout_bets() -> None:
    home_champion = _match("A", "C")
    forecasts, tables = fcl.step(CLINCHED, [home_champion, _match("B", "C")], {})
    assert isinstance(tables, Tables)
    assert len(forecasts) == 2
    assert forecasts[0].match_key == home_champion.key

    bets = forecasts[0].bets
    assert len(bets) == 2
    assert bets[0].outcome == AWAY
    assert bets[0].bookmaker == "WH"
    assert bets[0].odds == pytest.approx(7.0)
    assert bets[1].outcome == DRAW
    assert bets[1].bookmaker == "B365"
    assert bets[1].odds == pytest.approx(4.0)

    total_inv = 1.0 / 7.0 + 1.0 / 4.0
    assert bets[0].stake == pytest.approx((1.0 / 7.0) / total_inv)
    assert bets[1].stake == pytest.approx((1.0 / 4.0) / total_inv)
    assert bets[0].stake + bets[1].stake == pytest.approx(1.0)
    assert bets[0].stake * bets[0].odds == pytest.approx(bets[1].stake * bets[1].odds)

    assert forecasts[1].bets == ()
    assert sum(forecasts[0].probs) == pytest.approx(1.0)


def test_step_lays_clinched_away_champion_on_home_and_draw() -> None:
    forecasts, _ = fcl.step(CLINCHED, [_match("C", "A")], {})
    bets = forecasts[0].bets
    assert [(b.outcome, b.bookmaker, b.odds) for b in bets] == [
        (HOME, "WH", 1.6),
        (DRAW, "B365", 4.0),
    ]
    total_inv = 1.0 / 1.6 + 1.0 / 4.0
    assert bets[0].stake == pytest.approx((1.0 / 1.6) / total_inv)
    assert bets[1].stake == pytest.approx((1.0 / 4.0) / total_inv)
    assert bets[0].stake * bets[0].odds == pytest.approx(bets[1].stake * bets[1].odds)


def test_step_reuses_state_and_skips_fixture_without_prices() -> None:
    _, state = fcl.step(CLINCHED[:2], [], {})
    forecasts, again = fcl.step(CLINCHED, [_match("C", "A", books={})], {}, state)
    assert again is state
    assert forecasts == []
    assert fcc.champion(again, "E0", "2324") == "A"
