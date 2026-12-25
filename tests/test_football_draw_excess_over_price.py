"""Tests for the draw-excess revision of the draw-prone teams football strategy."""

from __future__ import annotations

from collections import deque
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting, odds
from open_familyoffice.strategies.football.form import football_draw_excess_over_price as fde

Prices = tuple[float, float, float]
BOOKS = {"B365": (2.0, 3.4, 3.6), "WH": (2.1, 3.3, 3.8)}
LONG_DRAW = {"B365": (1.2, 6.5, 13.0)}
PARAMS = {"window": 2, "min_fit": 1, "min_edge": 0.0}
DAY = date(2024, 1, 6)
DRAW = betting.OUTCOMES.index("D")


def _match(
    home: str,
    away: str,
    goals: tuple[int, int] | None,
    ago: int = 0,
    division: str = "P1",
    books: dict[str, Prices] | None = None,
    day: date = DAY,
) -> betting.Match:
    quotes = BOOKS if books is None else books
    prices = {f"{b}.pre.{o}": p for b, q in quotes.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match(division, "2324", day - timedelta(days=ago), home, away, h, a, prices)


# A and B each drew two of two. C and D drew none of two. Short has one match.
HISTORY = [
    _match("A", "X1", (0, 0), 30),
    _match("B", "X2", (1, 1), 30),
    _match("C", "X3", (2, 0), 30),
    _match("D", "X4", (0, 1), 30),
    _match("X5", "A", (2, 2), 20),
    _match("X6", "B", (0, 0), 20),
    _match("X7", "C", (1, 0), 20),
    _match("X8", "D", (0, 3), 20),
    _match("Short", "X9", (1, 1), 20),
]


def _q(books: dict[str, Prices] = BOOKS) -> float:
    probs = fde.market_probs(_match("A", "B", None, books=books))
    assert probs is not None
    return probs[1]


def _records(history: list[betting.Match] = HISTORY) -> fde.Records:
    records = fde.Records(2)
    records.read(history)
    return records


def test_the_market_is_the_shin_probability_of_the_mean_implied_odds() -> None:
    mean = [2.0 / (1 / x + 1 / y) for x, y in zip(*BOOKS.values(), strict=True)]
    want, _ = odds.probabilities(mean)
    assert fde.market_probs(_match("A", "B", None)) == pytest.approx(want)


def test_a_match_without_prices_or_with_a_book_below_one_has_no_market() -> None:
    assert fde.market_probs(_match("A", "B", None, books={})) is None
    assert fde.market_probs(_match("A", "B", None, books={"WH": (3.1, 3.1, 3.1)})) is None


def test_a_margin_of_exactly_zero_keeps_its_market() -> None:
    probs = fde.market_probs(_match("A", "B", None, books={"WH": (2.0, 4.0, 4.0)}))
    assert probs == pytest.approx((0.5, 0.25, 0.25))


def test_pinnacle_is_left_out_once_its_prices_are_stale() -> None:
    books = {**BOOKS, "PS": (2.0, 9.0, 3.6)}
    before = _match("A", "B", None, books=books, day=date(2025, 7, 22))
    after = _match("A", "B", None, books=books, day=date(2025, 7, 23))
    assert fde.market_probs(before) != fde.market_probs(_match("A", "B", None))
    assert fde.market_probs(after) == fde.market_probs(_match("A", "B", None))


def test_the_excess_divides_the_draws_by_the_draws_the_odds_expected() -> None:
    records, q = _records(), _q()
    assert records.excess(_match("A", "B", None), 0.2) == pytest.approx(0.2 * (4 / (4 * q) - 1))
    assert records.excess(_match("A", "C", None), 0.2) == pytest.approx(0.2 * (2 / (4 * q) - 1))
    assert records.excess(_match("C", "D", None), 0.2) == pytest.approx(-0.2)


def test_each_past_draw_is_compared_to_the_odds_of_its_own_match() -> None:
    history = [
        _match("A", "X", (0, 0), 9),
        _match("B", "Y", (1, 0), 9, books=LONG_DRAW),
    ]
    records = fde.Records(1)
    records.read(history)
    want = 0.2 * (1 / (_q() + _q(LONG_DRAW)) - 1)
    assert records.excess(_match("A", "B", None), 0.2) == pytest.approx(want)


@pytest.mark.parametrize(
    ("home", "away", "division"),
    [("A", "Short", "P1"), ("Short", "A", "P1"), ("New", "A", "P1"), ("A", "B", "G1")],
)
def test_a_team_without_a_full_record_in_the_division_has_no_excess(
    home: str, away: str, division: str
) -> None:
    assert _records().excess(_match(home, away, None, division=division), 0.2) is None


def test_the_record_keeps_only_the_last_matches() -> None:
    records = _records([*HISTORY, _match("A", "X", (1, 0), 10)])
    own = records.recent[("P1", "A")]
    assert [drawn for drawn, _ in own] == [True, False]


def test_matches_without_prices_or_a_result_are_not_read() -> None:
    extra = [_match("A", "C", None, 10), _match("A", "C", (1, 0), 9, books={})]
    last = _match("A", "B", (1, 1), 8)
    records = _records([*HISTORY, *extra, last])
    want = _records([*HISTORY, last])
    assert records.recent == want.recent
    assert (records.fitted, records.sxy, records.sxx) == (1, want.sxy, want.sxx)


def test_the_weight_is_the_slope_through_the_origin_of_earlier_matches() -> None:
    # Each match enters with its record before it: A-B with 4 draws of 4, C-D with 0 of 4.
    played = [_match("A", "B", (1, 1), 10), _match("C", "D", (0, 0), 10)]
    records, q = _records([*HISTORY, *played]), _q()
    x1, x2 = q * (1 / q - 1), -q
    want = (x1 * (1 - q) + x2 * (1 - q)) / (x1 * x1 + x2 * x2)
    assert records.fitted == 2
    assert records.weight(2) == pytest.approx(want)
    assert records.weight(3) is None


def test_there_is_no_weight_before_any_excess() -> None:
    assert _records().weight(0) is None


def _bets(home: str, away: str, weight: float | None, min_edge: float = 0.0) -> list[betting.Bet]:
    found = fde.forecast(_match(home, away, None), _records(), weight, min_edge)
    assert found is not None
    assert found.probs == fde.market_probs(_match(home, away, None))
    assert found.match_key == (DAY.isoformat(), home, away)
    return list(found.bets)


def test_it_backs_the_draw_at_the_best_price_when_the_estimate_has_value() -> None:
    (bet,) = _bets("A", "B", 0.5)
    assert (bet.outcome, bet.stake, bet.bookmaker, bet.odds) == (DRAW, 1.0, "B365", 3.4)


@pytest.mark.parametrize(
    ("home", "away", "weight"),
    [
        ("A", "B", 0.01),  # the excess that carries over is less than the margin
        ("A", "B", None),  # no regression yet
        ("A", "B", 0.0),
        ("C", "D", 0.5),  # the teams drew less than their odds said
        ("A", "Short", 0.5),  # no full record
    ],
)
def test_it_does_not_bet_without_value(home: str, away: str, weight: float | None) -> None:
    assert _bets(home, away, weight) == []


def test_a_weight_of_zero_never_bets_an_outlier_price() -> None:
    assert _bets("A", "B", 0.0, min_edge=-0.5) == []


def test_teams_that_drew_as_often_as_their_odds_said_get_no_bet() -> None:
    records = fde.Records(1)
    for team in ("A", "B"):
        records.recent[("P1", team)] = deque([(team == "A", 0.5)])
    assert records.excess(_match("A", "B", None), 0.3) == 0.0
    found = fde.forecast(_match("A", "B", None), records, 0.5, -0.5)
    assert found is not None
    assert found.bets == ()


def test_the_edge_is_a_least_value_and_reaches_the_bet_at_its_bound() -> None:
    q = _q()
    x = _records().excess(_match("A", "B", None), q)
    assert x is not None
    edge = (q + 0.5 * x) * 3.4 - 1.0
    assert len(_bets("A", "B", 0.5, edge)) == 1
    assert _bets("A", "B", 0.5, edge + 1e-9) == []


def test_step_fits_and_bets_and_keeps_its_records() -> None:
    history = [*HISTORY, _match("A", "B", (1, 1), 10)]
    fixtures = [_match("C", "D", None, books={}), _match("A", "B", None)]
    _, records = fde.step(HISTORY, [], PARAMS)
    forecasts, again = fde.step(history, fixtures, PARAMS, records)
    assert again is records
    assert (records.seen, records.fitted) == (len(history), 1)
    assert [fc.match_key[1] for fc in forecasts] == ["A"]
    assert [b.outcome for b in forecasts[0].bets] == [DRAW]


def test_step_waits_for_the_least_number_of_matches() -> None:
    history = [*HISTORY, _match("A", "B", (1, 1), 10)]
    forecasts, _ = fde.step(history, [_match("A", "B", None)], {**PARAMS, "min_fit": 2})
    assert forecasts[0].bets == ()


def test_step_uses_the_least_edge() -> None:
    history = [*HISTORY, _match("A", "B", (1, 1), 10)]
    forecasts, _ = fde.step(history, [_match("A", "B", None)], {**PARAMS, "min_edge": 9.0})
    assert forecasts[0].bets == ()
