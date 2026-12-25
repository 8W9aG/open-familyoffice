"""Tests for the AFL strategy that bets on a weekly rating averaged with the opening price."""

from __future__ import annotations

from datetime import date, timedelta
from statistics import NormalDist

import pytest

from open_familyoffice.betting import betting, odds
from open_familyoffice.strategies.afl import afl_weekly_rating_value as wrv

MONDAY = date(2024, 5, 6)
PARAMS = {"half_life": 90, "shrink": 2, "spread": 38, "weight": 0.5, "min_edge": 0.02}


def _played(home: str, away: str, margin: int, day: date) -> betting.Match:
    return betting.Match("AFL", "2024", day, home, away, 80 + margin, 80, {})


def _fixture(home="Carlton", away="Essendon", day=MONDAY, prices=(1.9, 1.9), book="PS"):
    quoted = {f"{book}.pre.H": prices[0], f"{book}.pre.A": prices[1]}
    return betting.Match("AFL", "2024", day, home, away, None, None, quoted)


def test_one_match_gives_the_ridge_solution_by_its_age():
    # A weight w and a penalty s on both ratings: r = w * margin / (2w + s), and the other is -r.
    for age, weight in ((90, 0.5), (180, 0.25)):
        game = _played("Carlton", "Essendon", 40, MONDAY - timedelta(days=age))
        found = wrv.fit([game], MONDAY, 90, 2)
        want = weight * 40 / (2 * weight + 2)
        assert found.monday == MONDAY
        assert found.teams == pytest.approx({"Carlton": want, "Essendon": -want})
        assert found.home == pytest.approx(0.0)


def test_the_home_advantage_is_for_teams_from_different_states():
    day = MONDAY - timedelta(days=7)
    games = [_played("Carlton", "Sydney", 12, day), _played("Sydney", "Carlton", 12, day)]
    found = wrv.fit(games, MONDAY, 90, 2)
    assert found.home == pytest.approx(12.0)  # it has no penalty
    assert found.teams == pytest.approx({"Carlton": 0.0, "Sydney": 0.0}, abs=1e-9)
    ratings = wrv.Ratings(MONDAY, {"Carlton": 5.0, "Sydney": 2.0, "Essendon": 1.0}, 10.0)
    assert ratings.margin(_fixture("Carlton", "Sydney")) == pytest.approx(13.0)
    assert ratings.margin(_fixture("Sydney", "Carlton")) == pytest.approx(7.0)
    assert ratings.margin(_fixture("Carlton", "Essendon")) == pytest.approx(4.0)
    assert ratings.margin(_fixture("Carlton", "Unrated")) == pytest.approx(5.0)
    assert ratings.margin(_fixture("Unrated", "Carlton")) == pytest.approx(-5.0)


@pytest.mark.parametrize(
    ("home", "away", "different"),
    [
        ("Carlton", "Geelong", False),
        ("Adelaide", "Port Adelaide", False),
        ("Fremantle", "West Coast", False),
        ("Brisbane Lions", "Gold Coast", False),
        ("Brisbane Bears", "Gold Coast", False),
        ("Sydney", "Greater Western Sydney", False),
        ("Adelaide", "Fremantle", True),
        ("Gold Coast", "Sydney", True),
        ("Geelong", "Adelaide", True),
    ],
)
def test_the_states_of_the_teams(home, away, different):
    assert wrv.travels(_fixture(home, away)) is different


def test_the_fit_reads_three_years_before_the_monday():
    first = MONDAY - timedelta(days=wrv.DAYS)
    games = [
        _played("Hawthorn", "Fitzroy", 9, first - timedelta(days=1)),
        _played("Richmond", "St Kilda", 9, first),
        betting.Match("AFL", "2024", MONDAY - timedelta(days=2), "Geelong", "Footscray",
                      None, 70, {}),
        betting.Match("AFL", "2024", MONDAY - timedelta(days=2), "Geelong", "Footscray",
                      70, None, {}),
        _played("Carlton", "Essendon", 9, MONDAY - timedelta(days=1)),
        _played("Melbourne", "Collingwood", 9, MONDAY),
    ]  # fmt: skip
    found = wrv.fit(games, MONDAY, 90, 2)
    assert set(found.teams) == {"Richmond", "St Kilda", "Carlton", "Essendon"}
    assert wrv.DAYS == 1095


def test_the_opening_price_is_pinnacles_then_bet365s():
    assert wrv.opening(_fixture()) == ("PS", (1.9, 1.9))
    assert wrv.opening(_fixture(book="B365")) == ("B365", (1.9, 1.9))
    assert wrv.opening(_fixture(book="Avg")) is None
    assert wrv.opening(_fixture(prices=(2.0, 2.0))) == ("PS", (2.0, 2.0))
    assert wrv.opening(_fixture(prices=(2.1, 2.1))) is None  # a booksum below 1


def test_the_forecast_averages_the_rating_and_the_price():
    match = _fixture(prices=(1.5, 2.7))
    ratings = wrv.Ratings(MONDAY, {"Carlton": 19.0}, 0.0)
    fc = wrv.forecast(match, ratings, {**PARAMS, "weight": 0.25})
    assert fc is not None
    home = 0.25 * NormalDist().cdf(0.5) + 0.75 * odds.probabilities((1.5, 2.7))[0][0]
    assert fc.match_key == match.key
    assert fc.probs == pytest.approx((home, 0.0, 1.0 - home))
    assert wrv.forecast(_fixture(book="Avg"), ratings, PARAMS) is None


@pytest.mark.parametrize(("rating", "outcome"), [(30.0, wrv.HOME), (-30.0, wrv.AWAY), (0.0, None)])
def test_the_bet_is_on_the_side_worth_more_than_its_price(rating, outcome):
    prices = (1.9, 1.92)
    fc = wrv.forecast(_fixture(prices=prices), wrv.Ratings(MONDAY, {"Carlton": rating}), PARAMS)
    assert fc is not None
    price = {wrv.HOME: 1.9, wrv.AWAY: 1.92}
    assert fc.bets == (
        () if outcome is None else (betting.Bet(outcome, 1.0, "PS", price[outcome]),)
    )


def test_a_value_of_exactly_the_least_edge_is_bet():
    # The rating and the price both say 0.5, so each side is worth 0.5 * 2 = 1.
    even = _fixture(prices=(2.0, 2.0))
    bets = {}
    for edge in (0.0, 0.01):
        fc = wrv.forecast(even, wrv.Ratings(MONDAY), {**PARAMS, "min_edge": edge})
        assert fc is not None
        bets[edge] = [b.outcome for b in fc.bets]
    assert bets == {0.0: [wrv.HOME, wrv.AWAY], 0.01: []}


def test_the_ratings_hold_for_a_week():
    before = [_played("Carlton", "Essendon", 60, MONDAY - timedelta(days=1))]
    forecasts, first = wrv.step(before, [_fixture(), _fixture(book="Avg")], PARAMS)
    assert first.monday == MONDAY
    assert [b.outcome for fc in forecasts for b in fc.bets] == [wrv.HOME]
    # A match inside the week changes no rating until the next Monday.
    longer = [*before, _played("Essendon", "Carlton", 60, MONDAY + timedelta(days=3))]
    sunday = _fixture(day=MONDAY + timedelta(days=6))
    _, same = wrv.step(longer, [sunday], PARAMS, first)
    assert same is first
    _, later = wrv.step(longer, [_fixture(day=MONDAY + timedelta(days=7))], PARAMS, first)
    assert later.monday == MONDAY + timedelta(days=7)
    assert later.teams["Carlton"] < first.teams["Carlton"]
    assert later.teams == wrv.fit(longer, later.monday, 90, 2).teams


def test_a_date_with_no_price_makes_no_fit():
    kept = wrv.Ratings(MONDAY)
    later = _fixture(day=MONDAY + timedelta(days=7), book="Avg")
    assert wrv.step([], [later], PARAMS, kept) == ([], kept)
    assert wrv.step([], [], PARAMS) == ([], wrv.Ratings())


def test_a_first_week_with_no_history_has_no_ratings():
    forecasts, found = wrv.step([], [_fixture()], PARAMS)
    assert (found.monday, found.teams, found.home) == (MONDAY, {}, 0.0)
    assert forecasts[0].bets == ()
