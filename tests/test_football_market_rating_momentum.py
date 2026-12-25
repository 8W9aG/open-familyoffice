"""Tests for the market-rating momentum football strategy."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.football.pricing import football_market_rating_momentum as mrm
from open_familyoffice.strategies.football.situational.football_season_start_reversion import (
    AWAY,
    HOME,
)

EVEN = {"B365": (2.6, 3.2, 2.6), "WH": (2.5, 3.3, 2.7)}
HOME_FAV = {"B365": (1.5, 4.0, 6.0), "WH": (1.6, 3.8, 5.5)}
PARAMS = {"k": 0.5, "k_home": 0.1, "lookback": 1, "warmup": 1, "gap": 0.3}
DAY = date(2024, 1, 20)


def _match(
    home: str,
    away: str,
    books: dict[str, tuple[float, float, float]] = EVEN,
    day: int = 0,
    division: str = "E0",
) -> betting.Match:
    odds = {f"{b}.pre.{o}": p for b, q in books.items() for o, p in zip("HDA", q, strict=True)}
    return betting.Match(division, "2324", DAY + timedelta(days=day), home, away, 1, 0, odds)


def _fair(books: dict[str, tuple[float, float, float]]) -> float:
    mean = [sum(1 / q[o] for q in books.values()) / len(books) for o in range(3)]
    return math.log(mean[HOME] / mean[AWAY])


def test_ratings_move_by_k_of_the_error_and_the_home_term_by_k_home() -> None:
    ratings = mrm.Ratings(0.5, 0.1)
    ratings.read([_match("A", "B", HOME_FAV)])
    view = _fair(HOME_FAV)
    assert ratings.rating("E0", "A") == pytest.approx(0.5 * view)
    assert ratings.rating("E0", "B") == pytest.approx(-0.5 * view)
    assert ratings.home["E0"] == pytest.approx(0.1 * view)
    assert ratings.rating("E0", "Nobody") == 0.0
    assert ratings.rating("D1", "A") == 0.0
    ratings.read([_match("A", "B", HOME_FAV), _match("B", "A", HOME_FAV, 7)])
    error = view - (0.1 * view + (-0.5 * view) - 0.5 * view)
    assert ratings.rating("E0", "B") == pytest.approx(-0.5 * view + 0.5 * error)
    assert ratings.rating("E0", "A") == pytest.approx(0.5 * view - 0.5 * error)
    assert ratings.home["E0"] == pytest.approx(0.1 * view + 0.1 * error)
    assert ratings.seen == 2


def test_a_match_with_no_prices_is_skipped() -> None:
    ratings = mrm.Ratings(0.5, 0.1)
    ratings.read([_match("A", "B", {})])
    assert ratings.seen == 1
    assert ratings.path == {}


def test_momentum_needs_warmup_and_lookback_matches() -> None:
    ratings = mrm.Ratings(0.5, 0.0)
    ratings.read([_match("A", "B", HOME_FAV), _match("A", "C", HOME_FAV, 7)])
    path = ratings.path[("E0", "A")]
    assert ratings.momentum("E0", "A", 1, 1) == pytest.approx(path[1] - path[0])
    assert ratings.momentum("E0", "A", 1, 2) is None
    assert ratings.momentum("E0", "A", 2, 0) is None  # no rating two matches before the last
    assert ratings.momentum("E0", "A", 1, 0) == pytest.approx(path[1] - path[0])
    assert ratings.momentum("E0", "B", 1, 1) is None
    assert ratings.momentum("E0", "Nobody", 1, 0) is None


def _rated(home_rise: float, away_rise: float) -> mrm.Ratings:
    ratings = mrm.Ratings(0.5, 0.0)
    ratings.path[("E0", "H")] = [0.0, home_rise]
    ratings.path[("E0", "A")] = [0.0, away_rise]
    return ratings


@pytest.mark.parametrize(
    ("home_rise", "away_rise", "side"),
    [(0.3, 0.0, HOME), (0.0, 0.3, AWAY), (0.29, 0.0, None), (0.5, 0.4, None), (0.1, -0.2, HOME)],
)
def test_forecast_backs_the_team_whose_momentum_leads_by_the_gap(
    home_rise: float, away_rise: float, side: int | None
) -> None:
    fc = mrm.forecast(_match("H", "A"), _rated(home_rise, away_rise), PARAMS)
    assert fc is not None
    assert [b.outcome for b in fc.bets] == ([] if side is None else [side])
    if side is not None:
        assert fc.bets[0].odds == pytest.approx(max(q[side] for q in EVEN.values()))


def test_forecast_makes_no_bet_when_a_team_has_no_momentum() -> None:
    ratings = _rated(1.0, 0.0)
    ratings.path[("E0", "A")] = [0.0]
    fc = mrm.forecast(_match("H", "A"), ratings, PARAMS)
    assert fc is not None and fc.bets == ()
    fc = mrm.forecast(_match("A", "H"), ratings, PARAMS)
    assert fc is not None and fc.bets == ()


def test_forecast_is_none_without_prices() -> None:
    assert mrm.forecast(_match("H", "A", {}), _rated(1.0, 0.0), PARAMS) is None


def test_step_reads_history_once_and_keeps_its_state() -> None:
    history = [_match("H", "X", HOME_FAV), _match("A", "X", EVEN, 1)]
    history += [_match("H", "Y", HOME_FAV, 7), _match("Y", "A", HOME_FAV, 8)]
    upcoming = [_match("H", "A", EVEN, 14), _match("P", "Q", {}, 14)]
    found, ratings = mrm.step(history, upcoming, PARAMS)
    assert ratings.seen == 4
    assert ratings.k == 0.5 and ratings.k_home == 0.1
    assert len(found) == 1
    assert [b.outcome for b in found[0].bets] == [HOME]
    again, same = mrm.step(history, upcoming, PARAMS, ratings)
    assert same is ratings
    assert ratings.seen == 4
    assert [b.outcome for b in again[0].bets] == [HOME]


def test_momentum_spans_the_last_lookback_matches_of_a_long_path() -> None:
    ratings = mrm.Ratings(0.5, 0.0)
    ratings.path[("E0", "A")] = [0.0, 1.0, 3.0, 6.0, 10.0]
    assert ratings.momentum("E0", "A", 1, 0) == pytest.approx(4.0)
    assert ratings.momentum("E0", "A", 3, 0) == pytest.approx(9.0)
