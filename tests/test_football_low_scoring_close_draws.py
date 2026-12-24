"""Tests for the low-scoring close-match draws football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_low_scoring_close_draws as flc

Prices = tuple[float, float, float]
# Home and away probabilities about 0.36 and 0.35: a close match.
CLOSE = {"B365": (2.7, 3.2, 2.8), "WH": (2.75, 3.1, 2.8)}
# Home about 0.48, away about 0.27: a lopsided match.
LOPSIDED = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window": 3, "max_goals": 2.0, "max_gap": 0.10}
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    day: date = DAY,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = CLOSE if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("F2", "2324", day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


# Dull: totals 1, 2, 3 (mean 2.0). Tight: totals 0, 2, 1 (mean 1.0). Open: totals 4, 3, 2.
HISTORY = [
    _match("Tight", "X1", (0, 0), _ago(40)),
    _match("Dull", "X2", (1, 0), _ago(30)),
    _match("X3", "Tight", (1, 1), _ago(30)),
    _match("Open", "X4", (2, 2), _ago(30)),
    _match("Dull", "X5", (1, 1), _ago(20)),
    _match("Tight", "X6", (1, 0), _ago(20)),
    _match("X7", "Open", (2, 1), _ago(20)),
    _match("X9", "Dull", (2, 1), _ago(10)),
    _match("Open", "X10", (1, 1), _ago(10)),
]


def _bets(fixture: betting.Match, params: dict[str, float] = PARAMS) -> list[int]:
    forecasts, _ = flc.step(HISTORY, [fixture], params)
    return [b.outcome for b in forecasts[0].bets]


@pytest.mark.parametrize(
    ("home", "away", "books", "bet"),
    [
        ("Dull", "Tight", CLOSE, True),
        ("Tight", "Dull", CLOSE, True),
        ("Dull", "Tight", LOPSIDED, False),  # both low-scoring, but not a close match
        ("Dull", "Open", CLOSE, False),  # close, but the away team is not low-scoring
        ("Open", "Tight", CLOSE, False),  # close, but the home team is not low-scoring
        ("New", "Tight", CLOSE, False),  # the home team has no matches
    ],
)
def test_it_backs_the_draw_only_when_low_scoring_and_close(
    home: str, away: str, books: dict[str, Prices], bet: bool
) -> None:
    assert _bets(_match(home, away, None, books=books)) == ([flc.DRAW] if bet else [])


def test_the_gap_must_be_strictly_below_the_limit() -> None:
    books = {"B365": (2.0, 4.0, 4.0)}  # home 0.5, away 0.25: a gap of exactly 0.25
    fixture = _match("Dull", "Tight", None, books=books)
    assert _bets(fixture, {**PARAMS, "max_gap": 0.25}) == []
    assert _bets(fixture, {**PARAMS, "max_gap": 0.2501}) == [flc.DRAW]


def test_the_parameters_set_the_limits() -> None:
    assert _bets(_match("Dull", "Tight", None, books=LOPSIDED), {**PARAMS, "max_gap": 0.3}) == [
        flc.DRAW
    ]
    assert _bets(_match("Dull", "Open", None), {**PARAMS, "max_goals": 3.0}) == [flc.DRAW]
    assert _bets(_match("Dull", "Tight", None), {**PARAMS, "window": 4}) == []


def test_the_bet_is_one_unit_at_the_best_draw_price() -> None:
    books = {**CLOSE, "PS": (2.8, 3.3, 2.75)}
    forecasts, _ = flc.step(HISTORY, [_match("Dull", "Tight", None, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "PS", 3.3)


def test_the_forecast_is_the_scaled_mean_odds() -> None:
    forecasts, _ = flc.step(HISTORY, [_match("A", "B", None)], PARAMS)
    mean = [(1 / 2.7 + 1 / 2.75) / 2, (1 / 3.2 + 1 / 3.1) / 2, 1 / 2.8]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")
    assert forecasts[0].bets == ()


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = flc.step(HISTORY, [_match("Dull", "Tight", None, books={})], PARAMS)
    assert forecasts == []


def test_step_keeps_its_records_across_dates() -> None:
    _, records = flc.step(HISTORY[:4], [], PARAMS)
    forecasts, again = flc.step(HISTORY, [_match("Dull", "Tight", None)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [flc.DRAW]
