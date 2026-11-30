"""Closing line value in NFL games (#913): the file's games, the bets and the summaries."""

import math
import sys
from datetime import date, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import clv_nfl as n  # noqa: E402

HEAD = ("Date", "Home Score", "Away Score", "Home Odds Open", "Home Odds Close",
        "Away Odds Open", "Away Odds Close", "Home Line Open", "Home Line Close",
        "Home Line Odds Open", "Home Line Odds Close", "Away Line Odds Open",
        "Away Line Odds Close", "Total Score Open", "Total Score Close",
        "Total Score Over Open", "Total Score Over Close", "Total Score Under Open",
        "Total Score Under Close")  # fmt: skip


def _row(day=datetime(2024, 9, 8), home=24, away=20, line=-3.5, close_line=-3.5, total=44.5):
    return (day, home, away, 1.6, 1.5, 2.4, 2.6, line, close_line, 1.9, 1.95, 1.95, 1.9,
            total, total, 1.9, 1.9, 1.95, 1.95)  # fmt: skip


def _game(**kw):
    return n.games([HEAD, _row(**kw)])[0]


def test_games_keep_rows_with_a_date_and_scores():
    rows = [HEAD, _row(), _row(home=None), _row(away=None), ("not a date",) + _row()[1:]]
    found = n.games(rows)
    assert len(found) == 1 and found[0]["Date"] == date(2024, 9, 8)
    assert found[0]["Home Odds Open"] == 1.6


def test_seasons_and_books_by_date():
    assert n.season(date(2024, 9, 8)) == 2024 and n.season(date(2025, 2, 9)) == 2024
    assert n.season(date(2025, 8, 1)) == 2025
    assert n.book(date(2017, 12, 31)) == "pinnacle" and n.book(date(2018, 3, 1)) == "bet365"
    assert n.book(date(2025, 2, 28)) == "bet365" and n.book(date(2025, 3, 1)) == "betr"


def test_each_market_s_bets_take_the_opening_price_against_the_fair_close():
    found = n.bets(_game())
    assert [(b["market"], b["side"]) for b in found] == [
        ("moneyline", "home"), ("moneyline", "away"), ("line", "home"), ("line", "away"),
        ("total", "over"), ("total", "under")]  # fmt: skip
    home = found[0]
    q = (1 / 1.5) / (1 / 1.5 + 1 / 2.6)  # the close's home chance, margin out in proportion
    assert home["clv"] == pytest.approx(math.log(1.6 * q))
    assert home["profit"] == pytest.approx(0.6) and found[1]["profit"] == -1
    assert home["other"] == 2.4 and home["season"] == 2024 and home["book"] == "bet365"
    assert home["date"] == "2024-09-08"
    line_home, line_away = found[2], found[3]
    assert line_home["profit"] == pytest.approx(0.9) and line_away["profit"] == -1  # 24−3.5 > 20
    assert found[4]["profit"] == -1 and found[5]["profit"] == pytest.approx(0.95)  # 44 < 44.5
    shin = n.bets(_game(), "shin")[0]
    assert shin["clv"] != home["clv"]


def test_a_tie_voids_the_money_line_and_moved_or_whole_points_void_the_rest():
    tied = n.bets(_game(home=20, away=20))
    assert "moneyline" not in {b["market"] for b in tied}
    moved = n.bets(_game(close_line=-4.5))
    assert "line" not in {b["market"] for b in moved}
    whole = n.bets(_game(line=-3.0, close_line=-3.0, total=44.0))
    assert {b["market"] for b in whole} == {"moneyline"}
    game = _game()
    game["Away Odds Close"] = None
    assert {b["market"] for b in n.bets(game)} == {"line", "total"}
    assert n._won("line", _game(home=17, away=20), 3.5) == (True, False)  # 17 + 3.5 > 20
    assert n._won("total", _game(), 40.5) == (True, False)


def test_the_rules_pick_their_sides():
    rng = np.random.default_rng(0)
    every = n.rules(rng)
    placed = n.bets(_game())
    picked = {name: [(b["market"], b["side"]) for b in rule(placed)]
              for name, rule in every.items() if not name.startswith("random")}  # fmt: skip
    assert picked == {"favourite": [("moneyline", "home")],
                      "underdog": [("moneyline", "away")], "longshot": [],
                      "home": [("moneyline", "home")], "away": [("moneyline", "away")],
                      "home-underdog": [], "away-favourite": [],
                      "line-home": [("line", "home")], "line-away": [("line", "away")],
                      "over": [("total", "over")], "under": [("total", "under")]}  # fmt: skip
    assert sum(name.startswith("random") for name in every) == n.RANDOM_BETTORS
    many = [b for _ in range(200) for b in every["random_00"](placed)]
    assert all(b["market"] == "moneyline" for b in many) and 10 < len(many) < 70


def test_cells_sum_each_rule_by_season():
    placed = [n.bets(_game()), n.bets(_game(day=datetime(2025, 9, 7), home=10))]
    found = n.cells(placed, {"home": n._side("moneyline", "home")})
    assert set(found) == {("home", "NFL", 2024), ("home", "NFL", 2025)}
    assert found["home", "NFL", 2024]["n"] == 1
    assert found["home", "NFL", 2025]["profit"] == -1


def _table(seasons):
    """Cells for three rules over ``seasons``, with return tracking last season's CLV."""
    rng = np.random.default_rng(1)
    out = {}
    for rule in ("a", "b", "c", "random_00"):
        for year in seasons:
            clv = rng.normal()
            out[rule, "NFL", year] = {"n": 50, "clv": 50 * clv, "profit": 50 * rng.normal()}
    return out


def test_persistence_pairs_each_rule_with_its_next_season():
    table = _table(range(2014, 2020))
    got = n.persistence(table, 30, np.random.default_rng(2))
    assert got["pairs"] == 3 * 5 and got["seasons"] == 5 and got["within_rule"] is False
    assert -1 <= got["rho_clv_ci"][0] <= got["rho_clv_ci"][1] <= 1
    none = n.persistence(table, 60, np.random.default_rng(2))
    assert none == {"experiment": "bettors", "least_bets": 60, "within_rule": False, "pairs": 0}
    null = n.within_null(table, 30, np.random.default_rng(3), repeats=20)
    assert null["experiment"] == "within-null" and null["repeats"] == 20
    assert -1 < null["rho_return_range"][0] <= null["rho_return"] <= null["rho_return_range"][1]
    assert null["rho_return"] < 0.05  # taking out each rule's mean pulls it below 0
    assert n.within_null(table, 60, np.random.default_rng(3), repeats=2) == {
        "experiment": "within-null",
        "least_bets": 60,
        "repeats": 0,
    }
    within = n.persistence(table, 30, np.random.default_rng(2), within=True)
    assert within["within_rule"] is True and within["pairs"] == 15


def test_the_summaries_and_the_run():
    found = [_game(), _game(home=10), _game(day=datetime(2025, 9, 7), home=30)] * 40
    lines = n.run(found)
    kinds = {line["experiment"] for line in lines}
    assert kinds == {"data", "calibration", "slope", "noise", "bettors", "within-null", "rules"}
    data = lines[0]
    assert data["games"] == 120 and data["markets"]["moneyline"] == 240
    assert data["books"] == {"betr": 40 * 6, "bet365": 80 * 6, "pinnacle": 0}  # 6 bets a game
    noise = next(line for line in lines if line["experiment"] == "noise")
    assert noise["market"] == "moneyline" and noise["bets"] == 240
    subsets = {(line["market"], line["subset"]) for line in lines if line["experiment"] == "slope"}
    assert ("moneyline", "all") in subsets and ("moneyline", "shin") in subsets
