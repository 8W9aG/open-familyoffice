"""Tests of the measures of the paper on coherent prediction-market boards (#3785)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import optimize, stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import coherent_ladders_measures as cm  # noqa: E402


def _free(_price: float) -> float:
    return 0.0


def test_usable_needs_a_quote_that_says_something():
    assert cm.usable(0.0, 0.03)
    assert cm.usable(0.97, 1.0)
    assert not cm.usable(0.0, 1.0)
    assert not cm.usable(0.4, 0.4)
    assert not cm.usable(None, 0.4)
    assert not cm.usable(0.4, None)


def test_weights_have_a_floor_of_one_tick():
    assert cm.weights([0.1, 0.001]) == pytest.approx([100, 10_000])


def test_falling_pools_neighbours_by_weight():
    assert cm.falling([0.9, 0.4, 0.6, 0.1]) == pytest.approx([0.9, 0.5, 0.5, 0.1])
    assert cm.falling([0.4, 0.6], [3, 1]) == pytest.approx([0.45, 0.45])
    assert cm.falling([0.2, 0.3, 0.7]) == pytest.approx([0.4] * 3)


def test_falling_is_the_least_squares_and_the_kl_projection():
    v, w = np.array([0.7, 0.75, 0.3, 0.45, 0.4]), np.array([1.0, 2.0, 1.0, 3.0, 1.0])
    ours = cm.falling(v, w)
    falls = {"type": "ineq", "fun": lambda p: p[:-1] - p[1:]}

    def kl(p):
        return float(np.sum(w * (v * np.log(v / p) + (1 - v) * np.log((1 - v) / (1 - p)))))

    for loss in (lambda p: float(np.sum(w * (p - v) ** 2)), kl):
        found = optimize.minimize(loss, np.full(5, 0.5), constraints=[falls],
                                  bounds=[(0.01, 0.99)] * 5, tol=1e-12)  # fmt: skip
        assert ours == pytest.approx(found.x, abs=1e-3)


def test_partitions_sum_to_one():
    v = [0.6, 0.3, 0.2]
    assert cm.divide(v) == pytest.approx([6 / 11, 3 / 11, 2 / 11])
    assert cm.simplex(v, [1, 1, 1]) == pytest.approx([0.6 - 0.1 / 3, 0.3 - 0.1 / 3, 0.2 - 0.1 / 3])
    assert cm.simplex(v, [1e9, 1, 1]) == pytest.approx([0.6, 0.25, 0.15])
    assert cm.simplex([0.9, 0.5, 0.05], [1, 1, 1]) == pytest.approx([0.7, 0.3, 0.0])
    s = cm.shifted(v)
    assert s.sum() == pytest.approx(1)
    moves = cm.logit(s) - cm.logit(v)
    assert moves == pytest.approx([moves[0]] * 3)


def test_shifted_takes_less_from_a_favourite_than_dividing():
    v = [0.85, 0.15, 0.10]
    assert cm.shifted(v)[0] > cm.divide(v)[0]


def test_curve_finds_the_normal_that_made_the_ladder():
    k = np.array([-0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
    truth = stats.norm.cdf((0.23 - k) / 0.12)
    assert cm.curve(k, truth, np.ones(7)) == pytest.approx(truth, abs=1e-4)


def test_curve_follows_the_heavier_quote():
    got = cm.curve([0, 1, 2], [0.8, 0.5, 0.45], [1, 1, 1e4])
    assert got[2] == pytest.approx(0.45, abs=1e-3)


def test_touch():
    assert cm.touch(100, 100, 0.2) == 1
    assert cm.touch(110, 100, 0.2) == pytest.approx(2 * stats.norm.cdf(-np.log(1.1) / 0.2))
    assert cm.touch(100 / 1.1, 100, 0.2) == pytest.approx(cm.touch(110, 100, 0.2))


def test_blend_ends_at_each_side():
    p, a = np.array([0.2, 0.7]), np.array([0.6, 0.5])
    assert cm.blend(p, a, 0) == pytest.approx(p)
    assert cm.blend(p, a, 1) == pytest.approx(a)


def test_losses():
    brier, log = cm.losses([0.8, 0.0], [1, 0])
    assert brier == pytest.approx(0.02)
    assert log == pytest.approx(-(np.log(0.8) + np.log(0.99)) / 2)


def test_interval_holds_the_mean():
    mean, low, high = cm.interval([1.0, 2.0, 3.0, 4.0], 2_000, 0)
    assert mean == 2.5
    assert 1 <= low < mean < high <= 4


def test_crossings_need_the_bid_above_the_ask():
    assert cm.crossings([0.5, 0.4], [0.55, 0.5]) == []
    found = cm.crossings([0.3, 0.45, 0.42], [0.4, 0.5, 0.5])
    assert [(i, j) for i, j, _ in found] == [(0, 1), (0, 2)]
    assert [g for *_, g in found] == pytest.approx([0.05, 0.02])


def _said(trade):
    return [trade["edge"], trade["cost"], trade["profit"], trade["most"]]


def test_singles_buys_each_side_net_of_the_fee():
    got = cm.singles([0.6, 0.2, 0.5], [0.4, 0.3, 0.45], [0.5, 0.35, 0.55], [1, 1, 0], 0.05, _free)
    assert [t["legs"] for t in got] == [((0, "yes"),), ((1, "no"),)]
    assert _said(got[0]) == pytest.approx([0.1, 0.5, 0.5, 1])
    assert _said(got[1]) == pytest.approx([0.1, 0.7, -0.7, 1])
    assert cm.singles([0.6], [0.4], [0.5], [1], 0.05, lambda p: 0.06) == []


def test_singles_skips_a_side_that_is_not_for_sale():
    assert cm.singles([0.5], [0.0], [1.0], [1], -1.0, _free) == []


def test_verticals_trades_both_directions():
    (long,) = cm.verticals([0.7, 0.3], [0.5, 0.4], [0.6, 0.5], [1, 0], 0.05, _free)
    assert long["legs"] == ((0, "yes"), (1, "no"))
    assert _said(long) == pytest.approx([0.2, 1.2, 0.8, 2])
    (short,) = cm.verticals([0.5, 0.5], [0.6, 0.3], [0.7, 0.4], [1, 0], 0.05, _free)
    assert short["legs"] == ((0, "no"), (1, "yes"))
    assert _said(short) == pytest.approx([0.2, 0.8, -0.8, 1])


def test_verticals_skips_a_missing_leg_and_pays_both_fees():
    assert cm.verticals([0.7, 0.3], [0.0, 0.0], [0.6, 1.0], [1, 0], -5.0, _free) == []
    (long,) = cm.verticals([0.7, 0.3], [0.5, 0.4], [0.6, 0.5], [1, 0], 0.05, lambda p: 0.01)
    assert long["cost"] == pytest.approx(1.22)


def test_standing_needs_every_leg_at_its_price_or_better():
    trade = {"legs": ((0, "yes"), (1, "no"))}
    before = [(0.4, 0.5), (0.3, 0.4)]
    assert cm.standing(trade, before, [(0.1, 0.5), (0.3, 0.9)])
    assert not cm.standing(trade, before, [(0.4, 0.51), (0.3, 0.4)])
    assert not cm.standing(trade, before, [(0.4, 0.5), (0.29, 0.4)])
    assert not cm.standing(trade, before, [(0.4, None), (0.3, 0.4)])
    assert not cm.standing(trade, before, [(0.4, 0.5), (None, 0.4)])
