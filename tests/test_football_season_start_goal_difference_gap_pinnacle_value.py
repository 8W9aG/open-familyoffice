"""Tests for the rule that backs last season's stronger team above Pinnacle's fair odds."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.football_season_start_goal_difference import Records
from open_familyoffice.strategies.football.seasonal import (
    football_season_start_goal_difference_gap_pinnacle_value as gpv,
)

Prices = tuple[float, float, float]
# Pinnacle's prices with a margin: the scaled probabilities are 0.5, 0.25 and 0.25.
PINNACLE = (1.0 / 0.5 / 1.02, 1.0 / 0.25 / 1.02, 1.0 / 0.25 / 1.02)
SOFT = (2.1, 4.1, 4.2)  # every outcome is above its fair odds
START = date(2023, 8, 1)
PARAMS = {"window_days": 31, "min_gd_gap": 0.5, "min_edge": 0.0}


def _match(
    home: str,
    away: str,
    books: dict[str, Prices],
    goals: tuple[int, int] | None = None,
    season: str = "2324",
    day: date = START,
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    h, a = (None, None) if goals is None else goals
    return betting.Match("D2", season, day, home, away, h, a, odds)


# Last season's goal difference per match: Strong +1, Weak -1, Even +1.
HISTORY = [
    _match("Strong", "Weak", {}, (1, 0), "2223", date(2022, 8, 1)),
    _match("Even", "Weak", {}, (1, 0), "2223", date(2022, 8, 2)),
    _match("X", "Y", {}, (0, 0)),
]


def _bets(
    home: str,
    away: str,
    books: dict[str, Prices],
    min_edge: float = 0.0,
    day: date = START,
    min_gd_gap: float = 0.5,
) -> tuple[betting.Bet, ...]:
    records = Records()
    records.read(HISTORY)
    fc = gpv.forecast(_match(home, away, books, day=day), records, 31, min_gd_gap, min_edge)
    assert fc is not None
    return fc.bets


@pytest.mark.parametrize(
    ("home", "away", "days", "bets"),
    [
        ("Strong", "Weak", 0, (betting.Bet(0, 1.0, "B365", 2.1),)),
        ("Weak", "Strong", 0, (betting.Bet(2, 1.0, "B365", 4.2),)),
        ("Weak", "Strong", 30, (betting.Bet(2, 1.0, "B365", 4.2),)),  # last day of the window
        ("Weak", "Strong", 31, ()),  # past the window
        ("Strong", "Even", 0, ()),  # no gap
        ("New", "Weak", 0, ()),  # New has no record
    ],
)
def test_only_the_stronger_team_in_the_first_month_is_backed(
    home: str, away: str, days: int, bets: tuple[betting.Bet, ...]
) -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    assert _bets(home, away, books, day=START + timedelta(days=days)) == bets


def test_min_gd_gap_is_the_least_gap_for_a_bet() -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    assert _bets("Strong", "Weak", books, min_gd_gap=2.0) != ()
    assert _bets("Strong", "Weak", books, min_gd_gap=2.01) == ()


def test_the_bet_takes_the_best_soft_price_on_the_stronger_team() -> None:
    books = {"PS": PINNACLE, "B365": (2.3, 4.1, 4.1), "WH": (2.1, 4.1, 4.4)}
    assert _bets("Weak", "Strong", books) == (betting.Bet(2, 1.0, "WH", 4.4),)
    assert _bets("Strong", "Weak", books) == (betting.Bet(0, 1.0, "B365", 2.3),)


def test_a_price_at_or_under_the_fair_odds_is_not_bet() -> None:
    fair = (2.0, 4.0, 4.0)  # no margin, so the fair away odds are exactly 4
    for price in (4.0, 3.9):
        assert _bets("Weak", "Strong", {"PS": fair, "B365": (2.2, 4.2, price)}) == ()


def test_min_edge_raises_the_bar() -> None:
    books = {"PS": PINNACLE, "B365": (1.9, 3.5, 4.1)}  # 2.5% above the fair odds
    assert _bets("Weak", "Strong", books, 0.02) == (betting.Bet(2, 1.0, "B365", 4.1),)
    assert _bets("Weak", "Strong", books, 0.03) == ()


def test_pinnacles_own_price_is_never_the_bet() -> None:
    assert _bets("Weak", "Strong", {"PS": PINNACLE}) == ()


@pytest.mark.parametrize(("day", "count"), [(date(2025, 7, 22), 1), (date(2025, 7, 23), 0)])
def test_no_bet_from_pinnacles_stale_date(day: date, count: int) -> None:
    books = {"PS": PINNACLE, "B365": SOFT}
    records = Records()
    records.read(
        [
            _match("Strong", "Weak", {}, (1, 0), "2425", date(2024, 8, 1)),
            _match("X", "Y", {}, (0, 0), "2526", date(2025, 7, 20)),
        ]
    )
    fixture = _match("Strong", "Weak", books, season="2526", day=day)
    fc = gpv.forecast(fixture, records, 31, 0.5, 0.0)
    assert fc is not None
    assert len(fc.bets) == count


def test_the_forecast_is_pinnacles_probabilities_or_else_the_mean_odds() -> None:
    records = Records()
    records.read(HISTORY)
    match = _match("Weak", "Strong", {"PS": PINNACLE, "B365": (1.9, 3.5, 3.5)})
    fc = gpv.forecast(match, records, 31, 0.5, 0.0)
    assert fc is not None
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((0.5, 0.25, 0.25))
    fc = gpv.forecast(_match("Weak", "Strong", {"B365": (1.6, 4.0, 8.0)}), records, 31, 0.5, 0.0)
    assert fc is not None
    assert fc.bets == ()
    assert fc.probs == pytest.approx((0.625, 0.25, 0.125))


def test_step_reads_history_once_and_forecasts_each_priced_fixture() -> None:
    fixture = _match("Weak", "Strong", {"PS": PINNACLE, "B365": SOFT})
    forecasts, records = gpv.step(HISTORY, [fixture, _match("Strong", "Weak", {})], PARAMS)
    assert [fc.match_key for fc in forecasts] == [fixture.key]
    assert forecasts[0].bets == (betting.Bet(2, 1.0, "B365", 4.2),)
    assert records.seen == len(HISTORY)
    more = [*HISTORY, _match("Weak", "Strong", {}, (0, 2))]
    again, same = gpv.step(more, [fixture], {**PARAMS, "min_edge": 0.1}, records)
    assert same is records
    assert records.goals[("D2", "2324", "Weak")] == [-2]
    assert again[0].bets == ()


def test_step_finds_the_module_by_the_strategy_id() -> None:
    class _Unit:
        id = "football-season-start-goal-difference-gap-pinnacle-value"

    assert betting.step_for(_Unit()) is gpv.step  # type: ignore[arg-type]
