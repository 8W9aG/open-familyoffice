"""Tests for the reverse-fixture football strategy that backs only home favourites."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice import betting
from open_familyoffice.strategies import football_reverse_fixture_revenge as root
from open_familyoffice.strategies.football.fixtures import (
    football_reverse_fixture_revenge_favourites as parent,
)
from open_familyoffice.strategies.football.fixtures import (
    football_reverse_fixture_revenge_home_favourites as frfh,
)

FIRST = date(2023, 10, 7)
DAY = date(2024, 3, 2)
# Losers lost 0-2 at home to Winners in the first meeting.
HISTORY = [
    betting.Match("E2", "2324", FIRST, "Losers", "Winners", 0, 2, {}),
]
PARAMS = {"min_margin": 2, "max_odds": 2.0}


def _fixture(home: str, away: str, prices: tuple[float, float, float]) -> betting.Match:
    odds = {f"B365.pre.{o}": p for o, p in zip("HDA", prices, strict=True)}
    return betting.Match("E2", "2324", DAY, home, away, None, None, odds)


@pytest.mark.parametrize(
    ("home", "away", "prices", "bets"),
    [
        ("Losers", "Winners", (1.9, 3.4, 3.8), [(root.HOME, 1.9)]),  # the loser is at home
        ("Winners", "Losers", (3.8, 3.4, 1.9), []),  # the loser is away
        ("Losers", "Winners", (2.1, 3.4, 3.4), []),  # the loser is at home but not the favourite
    ],
)
def test_it_keeps_only_the_home_bets(
    home: str, away: str, prices: tuple[float, float, float], bets: list[tuple[int, float]]
) -> None:
    forecasts, _ = frfh.step(HISTORY, [_fixture(home, away, prices)], PARAMS)
    assert [(b.outcome, b.odds) for b in forecasts[0].bets] == bets


def test_the_forecast_and_meetings_are_the_parents() -> None:
    fixture = _fixture("Winners", "Losers", (3.8, 3.4, 1.9))
    plain, _ = parent.step(HISTORY, [fixture], PARAMS)
    forecasts, meetings = frfh.step(HISTORY, [fixture], PARAMS)
    assert (forecasts[0].match_key, forecasts[0].probs) == (plain[0].match_key, plain[0].probs)
    assert meetings.margin(fixture, "Losers", "Winners") == -2
    again, kept = frfh.step(HISTORY, [], PARAMS, meetings)
    assert (again, kept) == ([], meetings)
