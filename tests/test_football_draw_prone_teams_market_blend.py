"""Tests for the market-blend revision of the draw-prone teams football strategy."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.form import football_draw_prone_teams_market_blend as fmb

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
PARAMS = {"window": 2, "prior_matches": 4, "min_edge": 0.05}
DAY = date(2024, 1, 6)


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    day: date = DAY,
    division: str = "P1",
    books: dict[str, Prices] | None = None,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    odds = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, "2324", day, home, away, h, a, odds)


def _ago(days: int) -> date:
    return DAY - timedelta(days=days)


# Drawn: two draws. Mixed: one draw of two. Decisive: no draw. Short: one match.
HISTORY = [
    _match("Drawn", "X1", (0, 0), _ago(20)),
    _match("Mixed", "X2", (1, 1), _ago(20)),
    _match("Decisive", "X3", (2, 0), _ago(20)),
    _match("X4", "Drawn", (2, 2), _ago(10)),
    _match("X5", "Mixed", (1, 0), _ago(10)),
    _match("X6", "Decisive", (0, 3), _ago(10)),
    _match("Short", "X7", (1, 1), _ago(10)),
]


def _records() -> fmb.Records:
    records = fmb.Records(2)
    records.read(HISTORY)
    return records


@pytest.mark.parametrize(
    ("home", "away", "draws"),
    [
        ("Drawn", "Mixed", 3),
        ("Mixed", "Decisive", 1),
        ("Decisive", "Decisive", 0),
        ("Drawn", "Short", None),  # the away team has one match of two
        ("Newcomer", "Drawn", None),  # the home team has no match
    ],
)
def test_the_record_counts_both_teams_draws_over_full_windows(
    home: str, away: str, draws: int | None
) -> None:
    assert fmb.record_draws(_match(home, away, None), _records()) == draws


def test_the_record_reads_only_the_fixture_s_division() -> None:
    assert fmb.record_draws(_match("Drawn", "Mixed", None, division="G1"), _records()) is None


def test_the_blend_weights_the_market_by_its_prior_matches() -> None:
    assert fmb.blend(3, 2, 0.25, 4) == pytest.approx((3 + 4 * 0.25) / 8)
    assert fmb.blend(0, 20, 0.3, 0) == 0.0


def _market_draw() -> float:
    mean = [(1 / 2.0 + 1 / 2.1) / 2, (1 / 3.4 + 1 / 3.3) / 2, (1 / 3.6 + 1 / 3.8) / 2]
    return mean[1] / sum(mean)


@pytest.mark.parametrize(
    ("home", "away", "bet"),
    [
        ("Drawn", "Mixed", True),  # blend (3 + 4q) / 8 near 0.51; 0.51 * 3.4 > 1.05
        ("Mixed", "Decisive", False),  # blend (1 + 4q) / 8 near 0.26; 0.26 * 3.4 < 1.05
        ("Drawn", "Short", False),  # the away team has too few matches
    ],
)
def test_it_backs_the_draw_when_the_blend_says_the_best_price_has_value(
    home: str, away: str, bet: bool
) -> None:
    forecasts, _ = fmb.step(HISTORY, [_match(home, away, None)], PARAMS)
    assert [b.outcome for b in forecasts[0].bets] == ([fmb.DRAW] if bet else [])


def test_the_bet_is_one_unit_at_the_best_draw_price() -> None:
    books = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.5, 3.8), "PS": (2.2, 3.2, 4.0)}
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None, books=books)], PARAMS)
    (bet,) = forecasts[0].bets
    assert (bet.stake, bet.bookmaker, bet.odds) == (1.0, "WH", 3.5)


def test_the_edge_is_a_least_value_and_reaches_the_bet_at_its_bound() -> None:
    q = _market_draw()
    p = fmb.blend(3, 2, q, 4)
    at_bound = {**PARAMS, "min_edge": p * 3.4 - 1.0}
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None)], at_bound)
    assert [b.outcome for b in forecasts[0].bets] == [fmb.DRAW]
    above = {**PARAMS, "min_edge": p * 3.4 - 1.0 + 1e-9}
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None)], above)
    assert forecasts[0].bets == ()


def test_a_large_prior_leaves_the_market_alone_and_no_bet() -> None:
    params = {**PARAMS, "prior_matches": 1e9}
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None)], params)
    assert forecasts[0].bets == ()


def test_the_forecast_is_the_parent_s_mean_odds() -> None:
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None)], PARAMS)
    assert forecasts[0].probs[fmb.DRAW] == pytest.approx(_market_draw())
    assert forecasts[0].match_key == (DAY.isoformat(), "Drawn", "Mixed")


def test_a_fixture_with_no_prices_has_no_forecast() -> None:
    forecasts, _ = fmb.step(HISTORY, [_match("Drawn", "Mixed", None, books={})], PARAMS)
    assert forecasts == []


def test_step_keeps_its_records_across_dates() -> None:
    _, records = fmb.step(HISTORY[:3], [], PARAMS)
    forecasts, again = fmb.step(HISTORY, [_match("Drawn", "Mixed", None)], PARAMS, records)
    assert again is records
    assert [b.outcome for b in forecasts[0].bets] == [fmb.DRAW]


def test_a_fixture_with_no_prices_does_not_stop_the_later_fixtures() -> None:
    fixtures = [_match("Mixed", "Decisive", None, books={}), _match("Drawn", "Mixed", None)]
    forecasts, _ = fmb.step(HISTORY, fixtures, PARAMS)
    assert [fc.match_key[1] for fc in forecasts] == ["Drawn"]
