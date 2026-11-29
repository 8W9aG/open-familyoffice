"""The RQ6 experiments' building blocks: fair odds, CLV, profit and the summaries (#33)."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import clv_experiments as clv  # noqa: E402


def _match(close, pre, goals=(2, 1), b365=None):
    odds = {f"PS.closing.{o}": v for o, v in zip("HDA", close, strict=True)}
    odds |= {f"PS.pre.{o}": v for o, v in zip("HDA", pre, strict=True)}
    if b365:
        odds |= {f"B365.pre.{o}": v for o, v in zip("HDA", b365, strict=True)}
    return {"odds": odds, "home_goals": goals[0], "away_goals": goals[1], "date": "2024-01-06"}


def test_both_margin_methods_give_probabilities_that_sum_to_one():
    for method in (clv.fair, clv.shin):
        assert sum(method([1.5, 4.2, 6.8])) == pytest.approx(1.0)


def test_shin_moves_probability_from_the_longshot_to_the_favourite():
    odds = [1.2, 6.5, 15.0]
    proportional, shin = clv.fair(odds), clv.shin(odds)
    assert shin[0] > proportional[0]
    assert shin[2] < proportional[2]


def test_shin_with_no_margin_changes_nothing():
    odds = [2.0, 4.0, 4.0]  # 1/2 + 1/4 + 1/4 = 1
    assert clv.shin(odds) == pytest.approx([0.5, 0.25, 0.25], abs=1e-6)


def test_a_bet_gets_the_clv_and_profit_of_its_price():
    m = _match(close=[2.0, 4.0, 4.0], pre=[2.2, 3.8, 3.8], goals=(1, 0))
    home = next(b for b in clv.bets(m) if b["source"] == "PS" and b["outcome"] == "H")
    assert home["clv"] == pytest.approx(math.log(2.2 * 0.5))
    assert home["profit"] == pytest.approx(1.2)
    draw = next(b for b in clv.bets(m) if b["source"] == "PS" and b["outcome"] == "D")
    assert draw["profit"] == -1


def test_best_takes_the_highest_listed_price():
    m = _match(close=[2.0, 4.0, 4.0], pre=[2.1, 3.8, 3.8], b365=[2.3, 3.5, 3.6])
    best = next(b for b in clv.bets(m) if b["source"] == "best" and b["outcome"] == "H")
    assert best["odds"] == 2.3


def test_a_match_without_closing_odds_or_a_result_gives_no_bets():
    m = _match(close=[2.0, 4.0, 4.0], pre=[2.1, 3.8, 3.8])
    del m["odds"]["PS.closing.D"]
    assert clv.bets(m) == []
    m = _match(close=[2.0, 4.0, 4.0], pre=[2.1, 3.8, 3.8], goals=(None, None))
    assert clv.bets(m) == []


def test_the_slope_is_one_when_profit_follows_the_closing_line():
    rng = np.random.default_rng(0)
    n = 20_000
    q = rng.uniform(0.2, 0.6, n)
    odds = 1 / q * np.exp(rng.normal(0, 0.05, n))  # prices around the fair line
    win = rng.random(n) < q
    table = {"clv": np.log(odds * q), "profit": odds * win - 1,
             "date": np.arange(n) // 10}  # fmt: skip
    fit = clv.slope(table, np.ones(n, bool), rng)
    assert fit["slope_ci"][0] < 1 < fit["slope_ci"][1]
    assert fit["intercept_ci"][0] < 0 < fit["intercept_ci"][1]


def test_persistence_ranks_a_lasting_edge_and_ignores_noise():
    rng = np.random.default_rng(1)
    cells = {}
    for b in range(200):
        edge = rng.normal(0, 0.05)
        for season in ("2122", "2223"):
            n = 300
            profit = (edge + rng.normal(0, 0.09)) * n
            cells[(f"value_{b}", "E0", season)] = {"n": n, "clv": edge * n, "profit": profit}
    out = clv.persistence(cells, 50, rng)
    assert out["pairs"] == 200
    assert out["rho_clv"] > out["rho_return"] > 0


def test_rule_totals_pool_the_random_bettors():
    rng = np.random.default_rng(2)
    cells = {("random_00", "E0", "2122"): {"n": 10, "clv": -0.5, "profit": -1.0},
             ("random_01", "E0", "2122"): {"n": 10, "clv": -0.5, "profit": 1.0},
             ("home_b365", "E0", "2122"): {"n": 20, "clv": -1.0, "profit": -2.0}}  # fmt: skip
    out = {r["rule"]: r for r in clv.rule_totals(cells, rng)}
    assert set(out) == {"random", "home_b365"}
    assert out["random"]["bets"] == 20
    assert out["random"]["return"] == 0.0


def test_persistence_leaves_out_the_random_bettors():
    rng = np.random.default_rng(3)
    cells = {}
    for b in range(30):
        for season in ("2122", "2223"):
            for rule in (f"value_{b}", f"random_{b:02d}"):
                cells[(rule, "E0", season)] = {"n": 100, "clv": rng.normal() * 100,
                                               "profit": rng.normal() * 100}  # fmt: skip
    assert clv.persistence(cells, 50, rng)["pairs"] == 30


def test_an_exchange_price_is_never_the_best_price():
    m = _match(close=[2.0, 4.0, 4.0], pre=[2.1, 3.8, 3.8], b365=[2.2, 3.5, 3.6])
    m["odds"]["BFE.pre.H"] = 2.6
    best = next(b for b in clv.bets(m) if b["source"] == "best" and b["outcome"] == "H")
    assert best["odds"] == 2.2
