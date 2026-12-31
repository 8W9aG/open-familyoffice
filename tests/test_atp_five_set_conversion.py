"""Tests for the ATP strategy that backs the better player at a price that suits three sets."""

from __future__ import annotations

import math
from datetime import date, timedelta

import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.afl.afl_conversion_luck import AWAY, HOME
from open_familyoffice.strategies.tennis import atp_five_set_conversion as fs

PARAMS = {"window": 365, "shrink": 1.0, "min_matches": 1}
DAY = date(2024, 5, 26)
BEFORE = date(2024, 4, 1)
EVEN = (1.9, 1.9)
LEVELS = {"Good": math.log(0.7 / 0.3), "Bad": 0.0}  # Good wins 70% over three sets


def _match(
    home: str = "Good",
    away: str = "Bad",
    prices: tuple[float, float] | None = EVEN,
    day: date = DAY,
    best_of: int | None = 5,
    won: bool | None = None,
) -> betting.Match:
    odds = {} if prices is None else {"PS.pre.H": prices[0], "PS.pre.A": prices[1]}
    goals = (None, None) if won is None else (int(won), int(not won))
    return betting.Match("ATP", str(day.year), day, home, away, *goals, odds, best_of=best_of)


def _past(home="Good", away="Bad", prices=(1.5, 2.6), day=BEFORE, best_of=3, won=True):
    return _match(home, away, prices, day, best_of, won)


@pytest.mark.parametrize("s", [0.5, 0.55, 0.7, 0.9, 1.0])
def test_the_chance_over_five_sets_comes_from_one_chance_for_each_set(s):
    three = s**2 + 2 * s**2 * (1 - s)
    five = s**3 + 3 * s**3 * (1 - s) + 6 * s**3 * (1 - s) ** 2
    assert fs.longer(three) == pytest.approx(five)


def test_a_longer_match_helps_the_better_player():
    assert fs.longer(0.7) == pytest.approx(0.7439, abs=1e-4)
    assert fs.longer(0.3) == pytest.approx(1 - fs.longer(0.7))


@pytest.mark.parametrize(
    ("needed", "bet"),
    [(0.69, False), (0.701, True), (0.74, True), (0.75, False)],
)
def test_the_bet_needs_a_price_between_the_two_chances(needed, bet):
    good, bad = 1 / needed, 1 / (1.02 - needed)
    assert fs.better_side(_match(prices=(good, bad)), LEVELS) == (HOME if bet else None)
    swapped = _match("Bad", "Good", (bad, good))
    assert fs.better_side(swapped, LEVELS) == (AWAY if bet else None)


def test_the_band_holds_its_lower_end_and_not_its_upper_end():
    # Two equal players have one chance, 1/2, over three sets and over five: an empty band.
    level = {"Good": 0.0, "Bad": 0.0}
    assert fs.better_side(_match(prices=(2.0, 2.0)), level) is None
    exact = {"Good": math.log(3.0), "Bad": 0.0}
    chance = 1.0 / (1.0 + math.exp(-exact["Good"]))
    assert 1.0 / (1.0 / chance) == chance
    assert fs.better_side(_match(prices=(1.0 / chance, 3.0)), exact) == HOME


@pytest.mark.parametrize(
    "match",
    [
        _match(prices=(1.39, 3.2), best_of=3),
        _match(prices=(1.39, 3.2), best_of=None),
        _match(prices=None),
        _match(prices=(1.39, 9.0)),  # the inverse prices sum to less than 1
        _match("Good", "New", (1.39, 3.2)),
        _match("New", "Bad", (1.39, 3.2)),
    ],
)
def test_there_is_no_bet_without_five_sets_two_ratings_and_sound_prices(match):
    assert fs.better_side(_match(prices=(1.39, 3.2)), LEVELS) == HOME
    assert fs.better_side(match, LEVELS) is None


def test_only_the_prices_of_best_of_three_matches_rate_the_players():
    ratings = fs.Ratings()
    history = [_past(), _past(best_of=5), _past(best_of=None), _past(prices=None)]
    ratings.read(history)
    [seen] = ratings.priced
    chance = fs.home_chance(history[0])
    assert (seen.played, seen.home, seen.away) == (BEFORE, "Good", "Bad")
    assert seen.view == pytest.approx(math.log(chance / (1 - chance)))
    assert seen.view > 0
    ratings.read([*history, _past(won=False)])  # a result changes nothing, and none is read twice
    assert ratings.seen == 5
    assert ratings.priced == [seen, seen]


def test_the_fit_is_a_ridge_regression_of_the_views():
    # One match with the view v: each rating is v / (2 + shrink), with opposite signs.
    views = [fs.Priced(BEFORE, "A", "B", 1.2)]
    assert fs.fit(views, DAY, PARAMS) == pytest.approx({"A": 0.4, "B": -0.4})
    assert fs.fit(views, DAY, PARAMS | {"shrink": 2.0}) == pytest.approx({"A": 0.3, "B": -0.3})
    assert fs.fit(views * 2, DAY, PARAMS) == pytest.approx({"A": 0.48, "B": -0.48})
    assert fs.fit([], DAY, PARAMS) == {}


def test_the_fit_reads_the_window_and_leaves_out_a_player_with_few_views():
    edge = DAY - timedelta(days=365)
    views = [
        fs.Priced(edge - timedelta(days=1), "Old", "A", 1.0),
        fs.Priced(edge, "A", "B", 1.0),
        fs.Priced(BEFORE, "A", "C", 1.0),
    ]
    assert set(fs.fit(views, DAY, PARAMS)) == {"A", "B", "C"}
    assert set(fs.fit(views, DAY, PARAMS | {"min_matches": 2})) == {"A"}


def test_the_bet_is_one_unit_at_the_price_now():
    history = [_past(day=BEFORE + timedelta(days=i)) for i in range(20)]
    _, ratings = fs.step(history, [_match()], PARAMS)
    short = 1 / (1 + math.exp(ratings.levels["Bad"] - ratings.levels["Good"]))
    price = 2 / (short + fs.longer(short))
    plain, bet = _match("X", "Y"), _match(prices=(price, 2.5))
    forecasts, _ = fs.step(history, [plain, bet, _match("P", "Q", None)], PARAMS)
    assert [fc.match_key for fc in forecasts] == [plain.key, bet.key]
    assert forecasts[0].bets == ()
    assert forecasts[1].bets == (betting.Bet(HOME, 1.0, "PS", price),)


def test_the_ratings_hold_for_the_quarter_and_then_change():
    history = [_past()]
    _, ratings = fs.step(history, [_match()], PARAMS)
    first = ratings.levels
    assert set(first) == {"Good", "Bad"}
    history = [*history, _past("New", "Bad", day=DAY)]
    _, same = fs.step(history, [_match(day=date(2024, 6, 30))], PARAMS, ratings)
    assert same is ratings
    assert same.levels is first
    assert same.seen == 2
    _, later = fs.step(history, [_match(day=date(2024, 7, 1))], PARAMS, ratings)
    assert set(later.levels) == {"Good", "Bad", "New"}


def test_a_date_with_no_fixture_reads_the_history_and_fits_nothing():
    forecasts, ratings = fs.step([_past()], [], PARAMS)
    assert forecasts == []
    assert (ratings.seen, ratings.quarter, ratings.levels) == (1, None, {})
