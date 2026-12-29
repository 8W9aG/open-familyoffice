"""Tests for the ATP strategy that backs the player whom the price has just marked down."""

from __future__ import annotations

import math
from datetime import date, timedelta

import numpy as np
import pytest

from open_familyoffice.betting import betting
from open_familyoffice.strategies.tennis import atp_market_rating_reversion as mrr

MONDAY = date(2024, 5, 13)
PARAMS = {"window": 365, "half_life": 90, "shrink": 1, "min_matches": 1, "gap": 0.5}


def _match(day: date, home: str, away: str, prices=(2.0, 2.0), **odds: float) -> betting.Match:
    quotes = {"PS.pre.H": prices[0], "PS.pre.A": prices[1], **odds} if prices else odds
    return betting.Match("ATP", str(day.year), day, home, away, None, None, quotes)


def _priced(age: int, home: str = "A", away: str = "B", view: float = 1.0) -> mrr.Priced:
    return mrr.Priced(MONDAY - timedelta(days=age), home, away, view)


def test_the_view_is_the_log_odds_of_the_home_chance():
    # The two inverse prices sum to 1, so there is no margin to remove.
    assert mrr.view(_match(MONDAY, "A", "B", (1.25, 5.0))) == pytest.approx(math.log(4.0))
    assert mrr.view(_match(MONDAY, "A", "B", (5.0, 1.25))) == pytest.approx(-math.log(4.0))


def test_a_match_with_no_usable_price_has_no_view():
    assert mrr.view(_match(MONDAY, "A", "B", None)) is None
    assert mrr.view(_match(MONDAY, "A", "B", (2.5, 2.5))) is None


def test_one_view_is_shared_between_the_two_players_and_shrunk():
    # The two normal equations are (w + 1) a - w b = w v and (w + 1) b - w a = -w v.
    # So a = -b = w v / (2 w + 1), with w = 0.5 at an age of one half-life.
    found = mrr.fit([_priced(90, view=2.0)], MONDAY, PARAMS)
    assert found == pytest.approx({"A": 0.5, "B": -0.5})
    heavier = mrr.fit([_priced(90, view=2.0)], MONDAY, {**PARAMS, "shrink": 3})
    assert heavier == pytest.approx({"A": 0.25, "B": -0.25})


def test_the_ratings_are_the_ridge_solution_of_all_the_views():
    games = [_priced(200, "A", "B", 1.0), _priced(90, "B", "C", 0.5), _priced(7, "C", "A", -2.0)]
    rows = np.array([[1, -1, 0], [0, 1, -1], [-1, 0, 1]], dtype=float)
    weight = np.diag([0.5 ** (age / 90) for age in (200, 90, 7)])
    answer = np.linalg.inv(rows.T @ weight @ rows + np.eye(3)) @ rows.T @ weight @ [1.0, 0.5, -2.0]
    assert mrr.fit(games, MONDAY, PARAMS) == pytest.approx(dict(zip("ABC", answer, strict=True)))


@pytest.mark.parametrize(
    ("age", "read"), [(366, False), (365, True), (1, True), (0, False), (-1, False)]
)
def test_the_fit_reads_only_the_window_before_the_monday(age, read):
    assert bool(mrr.fit([_priced(age)], MONDAY, PARAMS)) is read


def test_a_player_needs_enough_views_to_be_rated():
    games = [_priced(20, "A", "B"), _priced(10, "C", "A")]
    assert set(mrr.fit(games, MONDAY, {**PARAMS, "min_matches": 2})) == {"A"}


@pytest.mark.parametrize(
    ("levels", "side"),
    [
        ({"A": 0.5, "B": 0.0}, mrr.HOME),
        ({"A": 0.0, "B": 0.5}, mrr.AWAY),
        ({"A": 0.49, "B": 0.0}, None),
        ({"A": 0.0, "B": 0.49}, None),
        ({"A": 3.0}, None),
        ({"B": 3.0}, None),
    ],
)
def test_the_bet_is_on_the_player_marked_down_by_the_gap(levels, side):
    assert mrr.marked_down(_match(MONDAY, "A", "B"), levels, 0.5) == side


def test_the_drop_is_against_the_price_now():
    levels = {"A": 1.0, "B": 0.0}
    assert mrr.marked_down(_match(MONDAY, "A", "B", (1.25, 5.0)), levels, 0.3) == mrr.AWAY
    assert mrr.marked_down(_match(MONDAY, "A", "B", (1.25, 5.0)), levels, 0.4) is None
    assert mrr.marked_down(_match(MONDAY, "A", "B", None), levels, 0.4) is None


def test_no_bet_at_a_price_above_the_highest_of_the_market():
    for side, price in ((mrr.HOME, 1.6), (mrr.AWAY, 2.4)):
        at = _match(MONDAY, "A", "B", (1.6, 2.4), **{"Max.pre.H": 1.6, "Max.pre.A": 2.4})
        assert mrr.guarded(at, side).bets == (betting.Bet(side, 1.0, "PS", price),)
        above = _match(MONDAY, "A", "B", (1.6, 2.4), **{"Max.pre.H": 1.59, "Max.pre.A": 2.39})
        assert mrr.guarded(above, side).bets == ()
        assert mrr.guarded(above, side).probs == pytest.approx((0.6, 0.0, 0.4))


def test_the_guard_reads_the_highest_price_of_the_side_that_it_backs():
    odds = {"Max.pre.H": 1.59, "Max.pre.A": 2.4}
    assert mrr.guarded(_match(MONDAY, "A", "B", (1.6, 2.4), **odds), mrr.AWAY).bets
    assert not mrr.guarded(_match(MONDAY, "A", "B", (1.6, 2.4), **odds), mrr.HOME).bets


def test_a_match_with_no_highest_price_keeps_its_bet():
    assert mrr.guarded(_match(MONDAY, "A", "B"), mrr.HOME).bets
    assert mrr.guarded(_match(MONDAY, "A", "B", None), mrr.HOME) is None


def test_the_state_reads_each_match_once():
    early = [_match(MONDAY - timedelta(days=9), "A", "B", (1.25, 5.0)),
             _match(MONDAY - timedelta(days=8), "A", "C", None)]  # fmt: skip
    _, state = mrr.step(early, [], PARAMS)
    assert (state.seen, state.monday, state.levels) == (2, None, {})
    assert state.priced == [mrr.Priced(early[0].played, "A", "B", pytest.approx(math.log(4.0)))]
    _, kept = mrr.step([*early, _match(MONDAY, "B", "C")], [], PARAMS, state)
    assert (kept.seen, [p.home for p in kept.priced]) == (3, ["A", "B"])


def test_a_week_keeps_its_ratings_until_the_next_monday():
    history = [_match(MONDAY - timedelta(days=7), "A", "B", (1.25, 5.0))]
    unpriced = _match(MONDAY + timedelta(days=2), "A", "C", None)
    [fc], state = mrr.step(
        history, [unpriced, _match(MONDAY + timedelta(days=2), "A", "B")], PARAMS
    )
    assert fc.match_key == ("2024-05-15", "A", "B")
    assert fc.bets == (betting.Bet(mrr.HOME, 1.0, "PS", 2.0),)
    assert state.monday == MONDAY
    first = dict(state.levels)
    # A result of this week changes no rating on Sunday, and it does on the next Monday.
    longer = [*history, _match(MONDAY + timedelta(days=3), "B", "A", (1.25, 5.0))]
    _, state = mrr.step(longer, [_match(MONDAY + timedelta(days=6), "A", "B")], PARAMS, state)
    assert (state.monday, state.levels) == (MONDAY, first)
    _, state = mrr.step(longer, [_match(MONDAY + timedelta(days=7), "A", "B")], PARAMS, state)
    assert state.monday == MONDAY + timedelta(days=7)
    assert state.levels["A"] < 0 < state.levels["B"]
