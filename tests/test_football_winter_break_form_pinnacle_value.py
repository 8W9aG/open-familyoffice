"""Tests for backing the worse pre-break form team above Pinnacle's fair odds."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.seasonal import (
    football_winter_break_form_pinnacle_value as wpv,
)
from open_familyoffice.strategies.football.situational import (
    football_winter_break_form as winter_break,
)

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.5, 0.25 and 0.25.
PINNACLE = (1.0 / 0.5 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.25 / 1.02)
SOFT = (2.1, 4.1, 4.2)  # every outcome is above its fair odds
BEFORE = date(2023, 12, 15)
AFTER = date(2024, 1, 10)  # 26 days after BEFORE, so it ends the winter break
PARAMS = {
    "min_break_days": 14,
    "form_matches": 2,
    "after_matches": 2,
    "min_gap": 0.5,
    "min_edge": 0.0,
}


def _match(
    home: str,
    away: str,
    books: dict[str, Prices],
    goals: tuple[int, int] | None = None,
    season: str = "2324",
    day: date = AFTER,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("D1", season, day, home, away, h, a, odds)


# Pre-break form over 2 matches: Good 3.0 ppm, Bad 0.0 ppm, Mid 3.0 ppm.
HISTORY = [
    _match("Good", "Bad", {}, (2, 0), day=BEFORE - timedelta(days=7)),
    _match("Good", "Bad", {}, (1, 0), day=BEFORE),
    _match("Mid", "Bad", {}, (1, 0), day=BEFORE - timedelta(days=7)),
    _match("Mid", "Bad", {}, (1, 0), day=BEFORE),
]


def _bets(
    home: str,
    away: str,
    books: dict[str, Prices],
    *,
    min_edge: float = 0.0,
    day: date = AFTER,
    history: list[betting.Match] | None = None,
) -> tuple[betting.Bet, ...]:
    records = winter_break.Records(14)
    records.read(HISTORY if history is None else history)
    params = {**PARAMS, "min_edge": min_edge}
    fc = wpv.forecast(_match(home, away, books, day=day), records, params)
    assert fc is not None
    return fc.bets


@pytest.mark.parametrize(
    ("home", "away", "bets"),
    [
        ("Bad", "Good", (betting.Bet(0, 1.0, "B365", 2.1),)),
        ("Good", "Bad", (betting.Bet(2, 1.0, "B365", 4.2),)),
        ("Good", "Mid", ()),  # equal form
        ("New", "Good", ()),  # New has no pre-break form
    ],
)
def test_only_the_worse_form_team_after_the_break_is_backed(
    home: str, away: str, bets: tuple[betting.Bet, ...]
) -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    assert _bets(home, away, books) == bets


def test_no_bet_before_a_winter_break_exists() -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    # 5 days after BEFORE is under min_break_days=14.
    assert _bets("Bad", "Good", books, day=BEFORE + timedelta(days=5)) == ()


def test_the_bet_takes_the_best_soft_price_on_the_worse_form_team() -> None:
    books = {"PS": PINNACLE, "B365": (2.3, 4.1, 4.1), "WH": (2.1, 4.1, 4.4)}
    assert _bets("Good", "Bad", books) == (betting.Bet(2, 1.0, "WH", 4.4),)
    assert _bets("Bad", "Good", books) == (betting.Bet(0, 1.0, "B365", 2.3),)


def test_a_price_at_or_under_the_fair_odds_is_not_bet() -> None:
    fair = (2.0, 4.0, 4.0)  # no margin, so the fair away odds are exactly 4
    for price in (4.0, 3.9):
        assert _bets("Good", "Bad", {"PS": fair, "B365": (2.2, 4.2, price)}) == ()


def test_min_edge_raises_the_bar() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 3.5, 4.1)}  # 2.5% above the fair odds
    assert _bets("Good", "Bad", books, min_edge=0.02) == (betting.Bet(2, 1.0, "B365", 4.1),)
    assert _bets("Good", "Bad", books, min_edge=0.03) == ()


def test_pinnacles_own_price_is_never_the_bet() -> None:
    assert _bets("Good", "Bad", {"PS": PINNACLE}) == ()


@pytest.mark.parametrize(("day", "count"), [(date(2025, 7, 22), 1), (date(2025, 7, 23), 0)])
def test_no_bet_from_pinnacles_stale_date(day: date, count: int) -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    hist = [
        _match("Good", "Bad", {}, (2, 0), "2425", date(2024, 12, 10)),
        _match("Good", "Bad", {}, (1, 0), "2425", date(2024, 12, 15)),
        _match("X", "Y", {}, (0, 0), "2425", date(2025, 1, 10)),
    ]
    records = winter_break.Records(14)
    records.read(hist)
    fixture = _match("Bad", "Good", books, season="2425", day=day)
    fc = wpv.forecast(fixture, records, PARAMS)
    assert fc is not None
    assert len(fc.bets) == count


def test_the_forecast_is_pinnacles_probabilities_or_else_the_mean_odds() -> None:
    records = winter_break.Records(14)
    records.read(HISTORY)
    match = _match("Good", "Bad", {"PS": PINNACLE, "B365": (1.9, 3.5, 3.5)})
    fc = wpv.forecast(match, records, PARAMS)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    fc = wpv.forecast(_match("Good", "Bad", {"B365": (1.6, 4.0, 8.0)}), records, PARAMS)
    assert fc is not None
    assert fc.bets == ()
    assert fc.probs == pytest.approx((0.625, 0.25, 0.125))
    assert wpv.forecast(_match("Good", "Bad", {}), records, PARAMS) is None


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    fixture = _match("Good", "Bad", {"PS": PINNACLE, "B365": SOFT})
    forecasts, records = wpv.step(HISTORY, [fixture, _match("Bad", "Good", {})], PARAMS)
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "B365", 4.2),)
    assert records.seen == len(HISTORY)
    more = [*HISTORY, _match("Good", "Bad", {}, (0, 2), day=AFTER)]
    again, same = wpv.step(more, [fixture], {**PARAMS, "min_edge": 0.1}, records)
    assert same is records
    assert records.seen == len(more)
    assert again[0].bets == ()


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-winter-break-form-pinnacle-value"

    assert betting.step_for(_Unit()) is wpv.step  # type: ignore[arg-type]
