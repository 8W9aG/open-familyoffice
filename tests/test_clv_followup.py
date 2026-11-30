"""The closing-line-value study's follow-up (#793): other markets, another close, stale prices."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import clv_followup as f  # noqa: E402

HEADER = ("Date,HomeTeam,AwayTeam,FTHG,FTAG,P>2.5,P<2.5,B365>2.5,B365<2.5,Max>2.5,Max<2.5,"
          "PC>2.5,PC<2.5,AHh,AHCh,PAHH,PAHA,B365AHH,B365AHA,MaxAHH,MaxAHA,PCAHH,PCAHA")  # fmt: skip


def _row(home=2, away=1, line="-0.5", close_line="-0.5", **extra):
    values = ["12/08/23", "A", "B", str(home), str(away), "1.9", "2.0", "1.85", "1.95", "2.1",
              "2.05", "2.0", "2.0", line, close_line, "1.95", "1.95", "1.9", "1.9", "2.05",
              "2.0", "1.9", "2.1"]  # fmt: skip
    row = dict(zip(HEADER.split(","), values, strict=True))
    return row | extra


def test_numbers_and_prices_from_the_files():
    assert f.number("1.5") == 1.5 and f.number(" ") is None and f.number(None) is None
    assert f.number("x") is None and f.number("-0.5") == -0.5
    assert f.price("1.5") == 1.5 and f.price("1") is None and f.price("0") is None
    assert f.price("") is None


def test_each_market_settles_on_goals_and_the_line():
    assert f.won("ou", ">2.5", _row(2, 1)) and not f.won("ou", "<2.5", _row(2, 1))
    assert f.won("ou", "<2.5", _row(1, 1))
    assert f.won("ah", "H", _row(2, 1, "-0.5")) and not f.won("ah", "A", _row(2, 1, "-0.5"))
    assert f.won("ah", "A", _row(2, 1, "-1.5")) and f.won("ah", "H", _row(0, 0, "0.5"))


def test_a_two_way_market_s_bets_and_when_there_are_none():
    got = f.market_bets("ou", _row(2, 1))
    assert {(b["source"], b["outcome"]) for b in got} == {(s, o) for s in ("PS", "B365", "best")
                                                         for o in (">2.5", "<2.5")}  # fmt: skip
    over = next(b for b in got if b["source"] == "PS" and b["outcome"] == ">2.5")
    assert over["clv"] == pytest.approx(math.log(1.9 * 0.5)) and over["profit"] == pytest.approx(
        0.9
    )
    assert over["q_pre"] == pytest.approx((1 / 1.9) / (1 / 1.9 + 1 / 2.0)) and over["ps_pre"] == 1.9
    under = next(b for b in got if b["source"] == "best" and b["outcome"] == "<2.5")
    assert under["profit"] == -1 and under["odds"] == 2.05
    assert f.market_bets("ou", _row(**{"PC>2.5": ""})) == []  # no close
    assert (
        f.market_bets("ou", _row(**{"FTHG": ""})) == []
        and f.market_bets("ou", _row(**{"FTAG": ""})) == []
    )
    no_pre = f.market_bets("ou", _row(**{"P>2.5": "", "B365<2.5": "1"}))
    assert all(b["q_pre"] is None for b in no_pre) and len(no_pre) == 4  # no PS over, no B365 under
    assert len(f.market_bets("ah", _row())) == 6
    for line, close in (("-1", "-1"), ("-0.25", "-0.25"), ("-0.5", "-1.5"), ("", "")):
        assert f.market_bets("ah", _row(line=line, close_line=close)) == []


def _match(odds, home=1, away=0):
    return {"odds": odds, "home_goals": home, "away_goals": away, "date": "2024-08-10"}


EVEN = {f"{b}.{s}.{o}": 3.0 for b in ("PS", "B365", "BFE", "WH") for s in ("pre", "closing")
        for o in "HDA"}  # fmt: skip


def test_betfair_s_close_is_the_fair_close_of_the_reference_bets():
    odds = EVEN | {"WH.pre.H": 3.3, "Max.pre.H": 9.0}  # the market maximum isn't a bookmaker
    got = f.reference_bets(_match(odds))
    best = next(b for b in got if b["source"] == "best" and b["outcome"] == "H")
    assert (
        best["odds"] == 3.3
        and best["clv"] == pytest.approx(math.log(1.1))
        and best["profit"] == 2.3
    )
    assert len(got) == 9
    assert f.reference_bets(_match({k: v for k, v in odds.items() if k != "BFE.closing.D"})) == []
    assert f.reference_bets(_match(odds) | {"home_goals": None}) == []
    draw = f.reference_bets(_match(odds, 1, 1))
    assert {b["outcome"] for b in draw if b["profit"] > 0} == {"D"}
    alone = f.reference_bets(_match({k: v for k, v in odds.items() if not k.endswith(".pre.A")}))
    assert {b["outcome"] for b in alone} == {"H", "D"}  # no price, no bet


def test_the_stale_bets_carry_the_gap_to_the_second_best():
    odds = EVEN | {"WH.pre.H": 3.6, "B365.pre.H": 3.3, "BFE.pre.H": 9.0}  # BFE isn't listed
    got = f.stale_bets(_match(odds))
    home = got[0]
    assert home["gap"] == pytest.approx(math.log(3.6 / 3.3)) and home["profit"] == pytest.approx(
        2.6
    )
    assert home["clv_second"] == pytest.approx(math.log(1.1)) and home[
        "profit_second"
    ] == pytest.approx(2.3)
    assert len(got) == 3 and got[1]["profit"] == -1
    one = {"PS.closing.H": 3, "PS.closing.D": 3, "PS.closing.A": 3, "WH.pre.H": 3}
    assert f.stale_bets(_match(one)) == []  # one listed price: no second best
    assert f.stale_bets(_match(odds) | {"home_goals": None}) == []
    assert f.stale_bets(_match({k: v for k, v in odds.items() if k != "PS.closing.A"})) == []
    draw = f.stale_bets(_match(odds, 2, 2))
    assert [b["profit"] > 0 for b in draw] == [False, True, False]


def _bet(source, outcome, ps_pre=2.0, q_pre=0.5, odds=2.0, clv=0.0, profit=1.0):
    return {"source": source, "outcome": outcome, "ps_pre": ps_pre, "q_pre": q_pre, "odds": odds,
            "clv": clv, "profit": profit}  # fmt: skip


def test_the_rules_of_a_two_way_market():
    rng = np.random.default_rng(0)
    every = f.rules(("H", "A"), rng)
    assert {"value_0.00", "value_0.10", "favourite_b365", "sideH_b365", "sideA_b365"} <= set(every)
    assert sum(k.startswith("random") for k in every) == f.RANDOM
    bets = [_bet("best", "H", odds=2.15), _bet("B365", "H", ps_pre=1.5), _bet("B365", "A"),
            _bet("best", "A", q_pre=None, odds=9)]  # fmt: skip
    assert every["value_0.05"](bets) == [bets[0]] and every["value_0.10"](bets) == []
    assert every["favourite_b365"](bets) == [bets[1]]
    assert every["sideA_b365"](bets) == [bets[2]] and every["sideH_b365"](bets) == [bets[1]]
    drawn = [len(every["random_00"](bets * 50)) for _ in range(20)]
    assert 0 < np.mean(drawn) < 30  # about a tenth of Bet365's 100 bets


def test_the_seasons_sum_each_rule_s_bets():
    every = {"all": lambda bs: bs, "none": lambda bs: []}
    matches = [("E0", "1920", [_bet("PS", "H", clv=0.1, profit=1.0)]),
               ("E0", "1920", [_bet("PS", "A", clv=0.3, profit=-1.0)]),
               ("E0", "2021", [_bet("PS", "A", clv=0.2, profit=0.5)])]  # fmt: skip
    got = f.seasons(matches, every)
    assert got == {("all", "E0", "1920"): {"n": 2, "clv": pytest.approx(0.4), "profit": 0.0},
                   ("all", "E0", "2021"): {"n": 1, "clv": 0.2, "profit": 0.5}}  # fmt: skip


def test_the_bettor_test_has_no_pairs_when_no_rule_has_the_bets():
    rng = np.random.default_rng(1)
    assert f.bettors({}, 50, rng, False) == {"least_bets": 50, "within_family": False, "pairs": 0}
    cells = {(f"value_{k}", d, s): {"n": 60, "clv": k, "profit": k}
             for k in range(3) for d in ("E0", "D1") for s in ("1920", "2021")}  # fmt: skip
    assert f.bettors(cells, 50, rng, False)["pairs"] == 6


def _cache(tmp_path):
    lines = [HEADER] + [",".join(_row(goals % 3, 1).values()) for goals in range(12)] + [","]
    for name in ("E0_1920.csv", "E0_2021.csv"):
        (tmp_path / name).write_text("\n".join(lines))
    return tmp_path


def test_files_and_a_market_s_lines(tmp_path):
    cache = _cache(tmp_path)
    found = f.files(cache)
    assert [(d, s, len(rows)) for d, s, rows in found] == [("E0", "1920", 12), ("E0", "2021", 12)]
    lines = f.market("ou", cache, np.random.default_rng(2))
    parts = [line["part"] for line in lines]
    assert parts[:4] == ["data", "slope", "slope", "slope"] and parts.count("bettors") == 4
    assert lines[0] == {"experiment": "market", "market": "ou", "part": "data", "matches": 24,
                        "bets": 144}  # fmt: skip
    assert all(line["experiment"] == "market" and line["market"] == "ou" for line in lines)
    assert {line["source"] for line in lines if line["part"] == "slope"} == {"PS", "B365", "best"}


def test_the_reference_scores_the_same_matches_against_both_closes():
    rng = np.random.default_rng(3)
    matches = []
    for k in range(40):
        odds = EVEN | {"WH.pre.H": 3.0 + k / 20, "BFE.closing.H": 2.5 + k / 40,
                       "PS.pre.H": 2.9 + k / 25, "B365.pre.H": 2.8 + k / 30}  # fmt: skip
        matches.append(_match(odds, k % 3, 1) | {"date": f"2024-08-{k % 28 + 1:02d}"})
    matches.append(_match({"PS.closing.H": 3.0}))  # no Betfair close: left out
    lines = f.reference(matches, rng)
    data = [line for line in lines if line["part"] == "data"]
    assert [(d["close"], d["matches"], d["bets"]) for d in data] == [
        ("BFE", 40, 360),
        ("PS", 40, 360),
    ]
    assert {(line["close"], line["source"]) for line in lines if line["part"] == "slope"} == {
        (c, s) for c in ("BFE", "PS") for s in ("PS", "B365", "best")}  # fmt: skip
    assert all(line["experiment"] == "reference" for line in lines)


def test_the_stale_lines_split_by_the_gap_and_add_the_second_best():
    rng = np.random.default_rng(4)
    matches = []
    for k in range(60):
        gap = (0.005, 0.02, 0.04, 0.1)[k % 4]
        odds = EVEN | {"WH.pre.H": 3.3 * math.exp(gap), "B365.pre.H": 3.3}
        matches.append(_match(odds, k % 2, 0) | {"date": f"2024-09-{k % 28 + 1:02d}"})
    lines = f.stale(matches, rng)
    assert [line["gap"] for line in lines] == [
        [0.0, 0.01],
        [0.01, 0.03],
        [0.03, 0.06],
        [0.06, None],
        None,
    ]
    assert [line["bets"] for line in lines] == [15, 15, 15, 15, 60]
    assert lines[-1]["price"] == "second" and lines[0]["price"] == "best"
    assert all(line["experiment"] == "stale" for line in lines)
    top = lines[3]
    assert top["shortfall"] == pytest.approx(top["expected"] - top["realised"], abs=1e-4)
    assert top["clv"] == pytest.approx(math.log(3.3 * math.exp(0.1) / 3), abs=1e-4)


def test_the_merge_keeps_the_main_study_and_replaces_the_follow_up():
    old = [{"experiment": "data"}, {"experiment": "stale", "old": 1}, {"experiment": "slope"},
           {"experiment": "market"}, {"experiment": "reference"}]  # fmt: skip
    kept = [{"experiment": "data"}, {"experiment": "slope"}, {"experiment": "stale"}]
    assert f.merge(old, [{"experiment": "stale"}]) == kept
