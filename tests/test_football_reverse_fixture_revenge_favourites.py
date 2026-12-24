"""Tests for the reverse-fixture football strategy that backs only favourites."""

from __future__ import annotations

from datetime import date

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.fixtures import (
    football_reverse_fixture_revenge_favourites as frff,
)
from open_familyoffice.strategies.football.situational import (
    football_reverse_fixture_revenge as parent,
)

FIRST = date(2023, 10, 7)
DAY = date(2024, 3, 2)
# Losers lost 0-2 at home to Winners in the first meeting.
HISTORY = [
    betting.Match("E2", "2324", FIRST, "Losers", "Winners", 0, 2, {}),
]


def _fixture(home: str, away: str, prices: tuple[float, float, float]) -> betting.Match:
    odds = {f"B365.pre.{o}": p for o, p in zip("HDA", prices, strict=True)}
    return betting.Match("E2", "2324", DAY, home, away, None, None, odds)


@pytest.mark.parametrize(
    ("prices", "params", "bets"),
    [
        ((3.0, 3.4, 1.9), {"min_margin": 2}, [(parent.AWAY, 1.9)]),  # the loser is the favourite
        ((3.0, 3.4, 2.0), {"min_margin": 2}, [(parent.AWAY, 2.0)]),  # at the cap
        ((1.9, 3.4, 3.8), {"min_margin": 2}, []),  # the loser is the longshot
        ((1.9, 3.4, 3.8), {"min_margin": 2, "max_odds": 4.0}, [(parent.AWAY, 3.8)]),  # a wider cap
    ],
)
def test_it_keeps_only_the_bets_at_or_below_the_cap(
    prices: tuple[float, float, float], params: dict[str, float], bets: list[tuple[int, float]]
) -> None:
    forecasts, _ = frff.step(HISTORY, [_fixture("Winners", "Losers", prices)], params)
    assert [(b.outcome, b.odds) for b in forecasts[0].bets] == bets


def test_the_forecast_and_meetings_are_the_parents() -> None:
    fixture = _fixture("Winners", "Losers", (1.9, 3.4, 3.8))
    plain, _ = parent.step(HISTORY, [fixture], {"min_margin": 2})
    forecasts, meetings = frff.step(HISTORY, [fixture], {"min_margin": 2})
    assert (forecasts[0].match_key, forecasts[0].probs) == (plain[0].match_key, plain[0].probs)
    assert meetings.margin(fixture, "Losers", "Winners") == -2
    again, kept = frff.step(HISTORY, [], {"min_margin": 2}, meetings)
    assert (again, kept) == ([], meetings)
