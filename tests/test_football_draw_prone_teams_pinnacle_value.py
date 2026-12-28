"""Tests for the draw-prone teams rule that bets only above Pinnacle's fair draw odds."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import (
    football_draw_prone_teams_pinnacle_value as fdv,
)

Prices = tuple[float, float, float]
# Pinnacle's scaled probabilities are 0.5, 0.25 and 0.25, so the fair draw odds are 4.
PINNACLE = (2.0 / 1.02, 4.0 / 1.02, 4.0 / 1.02)
VALUE = {"PS": PINNACLE, "B365": (1.9, 4.2, 3.5), "WH": (1.9, 4.1, 3.5)}
FAIR = {"PS": (2.0, 4.0, 4.0)}  # no margin: the market's draw probability is 0.25
PARAMS = {"window": 2, "min_edge": 0.0}
DAY = date(2024, 1, 6)
BET = betting.Bet(1, 1.0, "B365", 4.2)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None = None,
    ago: int = 0,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = VALUE if books is None else books
    prices = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = goals if goals is not None else (None, None)
    return betting.Match("P1", "2324", DAY - timedelta(days=ago), home, away, h, a, prices)


def _played(home: str, away: str, goals: tuple[int, int], ago: int) -> betting.Match:
    return _match(home, away, goals, ago, FAIR)


# The odds expected one draw in four matches. A and B drew two of four together, and A and D one
# of four, exactly as expected. C and D drew none. New has one match.
HISTORY = [
    _played("A", "X1", (0, 0), 30),
    _played("B", "X2", (1, 1), 30),
    _played("C", "X3", (2, 0), 30),
    _played("D", "X4", (0, 1), 30),
    _played("X5", "A", (2, 1), 20),
    _played("X6", "B", (0, 1), 20),
    _played("X7", "C", (1, 0), 20),
    _played("X8", "D", (0, 3), 20),
    _played("New", "X9", (1, 1), 20),
]


def _forecast(fixture: betting.Match, params: dict[str, float] | None = None) -> betting.Forecast:
    (found,), _ = fdv.step(HISTORY, [fixture], params or PARAMS)
    return found


def test_a_draw_prone_pair_is_backed_at_the_best_soft_price() -> None:
    found = _forecast(_match("A", "B"))
    assert found.match_key == (DAY.isoformat(), "A", "B")
    assert found.probs == pytest.approx((0.5, 0.25, 0.25))
    assert found.bets == (BET,)


@pytest.mark.parametrize(
    ("home", "away"),
    [
        ("C", "D"),  # fewer draws than the odds expected
        ("A", "D"),  # exactly as many
        ("A", "New"),  # no full record
    ],
)
def test_a_pair_with_no_draw_excess_keeps_its_forecast_and_loses_its_bet(
    home: str, away: str
) -> None:
    found = _forecast(_match(home, away))
    assert found.probs == pytest.approx((0.5, 0.25, 0.25))
    assert found.bets == ()


def test_a_draw_prone_pair_is_not_backed_under_pinnacles_fair_odds() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 3.9, 3.5)}
    assert _forecast(_match("A", "B", books=books)).bets == ()


def test_min_edge_raises_the_bar() -> None:
    # The best soft price is 5% above the fair odds.
    assert _forecast(_match("A", "B"), {"window": 2, "min_edge": 0.04}).bets == (BET,)
    assert _forecast(_match("A", "B"), {"window": 2, "min_edge": 0.06}).bets == ()


def test_the_window_sets_the_matches_that_a_team_needs() -> None:
    assert _forecast(_match("A", "B"), {"window": 3, "min_edge": 0.0}).bets == ()


def test_a_fixture_without_prices_has_no_forecast() -> None:
    forecasts, _ = fdv.step(HISTORY, [_match("A", "B", books={}), _match("A", "B")], PARAMS)
    assert [fc.bets for fc in forecasts] == [(BET,)]


def test_the_records_carry_over_to_the_next_date() -> None:
    _, records = fdv.step(HISTORY[:4], [], PARAMS)
    forecasts, again = fdv.step(HISTORY, [_match("A", "B")], PARAMS, records)
    assert again is records
    assert records.seen == len(HISTORY)
    assert forecasts[0].bets == (BET,)
