"""Tests for the fair-price low-scoring close-match draws football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import (
    football_low_scoring_close_draws_fair_price as flcf,
)
from open_familyoffice.strategies.football.pricing.football_favourites_pinnacle_value import (
    PINNACLE_STALE_FROM,
)

Prices = tuple[float, float, float]
# Close match where B365's draw price (3.70) beats the scaled market fair price (~3.35).
CLOSE_FAIR = {"B365": (2.7, 3.7, 2.8), "WH": (2.75, 2.9, 2.8)}
# Close match where even the best draw price (3.20) is below the scaled fair price (~3.40).
CLOSE_SHORT = {"B365": (2.7, 3.2, 2.8), "WH": (2.75, 3.1, 2.8)}
# Lopsided match even though B365's draw price beats the scaled market fair price.
LOPSIDED_FAIR = {"B365": (2.0, 4.2, 3.6), "WH": (2.1, 3.1, 3.8)}
PARAMS = {"window": 3, "max_goals": 2.0, "max_gap": 0.10}
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    day: date = DAY,
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = CLOSE_FAIR if books is None else books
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
    forecasts, _ = flcf.step(HISTORY, [fixture], params)
    return [b.outcome for b in forecasts[0].bets]


@pytest.mark.parametrize(
    ("home", "away", "books", "bet"),
    [
        ("Dull", "Tight", CLOSE_FAIR, True),
        ("Tight", "Dull", CLOSE_FAIR, True),
        ("Dull", "Tight", CLOSE_SHORT, False),
        ("Dull", "Tight", LOPSIDED_FAIR, False),
        ("Dull", "Open", CLOSE_FAIR, False),
        ("Open", "Tight", CLOSE_FAIR, False),
        ("New", "Tight", CLOSE_FAIR, False),
    ],
)
def test_backs_draw_only_when_low_scoring_close_and_above_fair_price(
    home: str, away: str, books: dict[str, Prices], bet: bool
) -> None:
    assert _bets(_match(home, away, None, books=books)) == ([flcf.DRAW] if bet else [])


def test_fair_price_gate_requires_strictly_greater_than_one() -> None:
    # Zero-margin bookmaker: probs = (0.25, 0.50, 0.25), so probs[DRAW] * 2.0 == 1.0 exactly.
    exact = {"B365": (4.0, 2.0, 4.0)}
    assert _bets(_match("Dull", "Tight", None, books=exact)) == []
    # Negative overround on the draw: probs[DRAW] * 2.05 > 1.0.
    above = {"B365": (4.0, 2.05, 4.0)}
    assert _bets(_match("Dull", "Tight", None, books=above)) == [flcf.DRAW]


def test_gap_must_be_strictly_below_limit() -> None:
    books = {"B365": (2.0, 4.0, 4.0), "WH": (2.0, 4.5, 4.0)}
    fixture = _match("Dull", "Tight", None, books=books)
    fc, _ = flcf.step(HISTORY, [fixture], PARAMS)
    exact_gap = abs(fc[0].probs[0] - fc[0].probs[2])
    assert _bets(fixture, {**PARAMS, "max_gap": exact_gap}) == []
    assert _bets(fixture, {**PARAMS, "max_gap": exact_gap + 1e-6}) == [flcf.DRAW]


def test_parameters_set_limits() -> None:
    lopsided = _match("Dull", "Tight", None, books=LOPSIDED_FAIR)
    assert _bets(lopsided, {**PARAMS, "max_gap": 0.3}) == [flcf.DRAW]
    assert _bets(_match("Dull", "Open", None), {**PARAMS, "max_goals": 3.0}) == [flcf.DRAW]
    assert _bets(_match("Dull", "Tight", None), {**PARAMS, "window": 4}) == []


def test_bet_uses_one_unit_at_best_draw_price() -> None:
    books = {**CLOSE_FAIR, "PS": (2.8, 3.9, 2.75)}
    forecasts, _ = flcf.step(HISTORY, [_match("Dull", "Tight", None, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "PS", 3.9)


def test_pinnacle_excluded_from_stale_date() -> None:
    books = {**CLOSE_SHORT, "PS": (2.8, 4.2, 2.75)}
    before = _match("Dull", "Tight", None, day=PINNACLE_STALE_FROM - timedelta(days=1), books=books)
    on_day = _match("Dull", "Tight", None, day=PINNACLE_STALE_FROM, books=books)

    fc_before, _ = flcf.step(HISTORY, [before], PARAMS)
    assert len(fc_before[0].bets) == 1
    assert fc_before[0].bets[0].bookmaker == "PS"

    fc_on, _ = flcf.step(HISTORY, [on_day], PARAMS)
    assert fc_on[0].bets == ()
    # Forecast on stale date ignores PS and matches CLOSE_SHORT mean odds.
    mean = [(1 / 2.7 + 1 / 2.75) / 2, (1 / 3.2 + 1 / 3.1) / 2, 1 / 2.8]
    assert fc_on[0].probs == pytest.approx([m / sum(mean) for m in mean])

    only_ps = _match("Dull", "Tight", None, day=PINNACLE_STALE_FROM, books={"PS": (2.8, 4.2, 2.75)})
    fc_only_ps, _ = flcf.step(HISTORY, [only_ps], PARAMS)
    assert fc_only_ps == []


def test_forecast_is_scaled_mean_odds() -> None:
    forecasts, _ = flcf.step(HISTORY, [_match("A", "B", None)], PARAMS)
    mean = [(1 / 2.7 + 1 / 2.75) / 2, (1 / 3.7 + 1 / 2.9) / 2, 1 / 2.8]
    assert forecasts[0].probs == pytest.approx([m / sum(mean) for m in mean])
    assert forecasts[0].match_key == (DAY.isoformat(), "A", "B")
    assert forecasts[0].bets == ()


def test_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = flcf.step(HISTORY, [_match("Dull", "Tight", None, books={})], PARAMS)
    assert forecasts == []


def test_step_keeps_records_across_dates() -> None:
    _, records = flcf.step(HISTORY[:4], [], PARAMS)
    forecasts, again = flcf.step(HISTORY, [_match("Dull", "Tight", None)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [flcf.DRAW]
