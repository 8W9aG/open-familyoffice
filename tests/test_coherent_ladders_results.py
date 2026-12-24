"""Tests of the results of the paper on coherent prediction-market boards (#3785)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import coherent_ladders_boards as cb  # noqa: E402
import coherent_ladders_measures as cm  # noqa: E402
import coherent_ladders_results as cr  # noqa: E402


def _board(event="A", at=0.0, lead=1, family="cpi", quotes=None, paid=(1, 0, 0), **more):
    quotes = quotes or [(0.7, 0.8), (0.3, 0.5), (0.45, 0.55)]
    bids, asks = zip(*quotes, strict=True)
    return {"family": family, "event": event, "end": at + lead * cb.DAY, "at": at, "lead": lead,
            "strikes": [1.0, 2.0, 3.0], "bids": list(bids), "asks": list(asks), "paid": list(paid),
            "mids": [(b + a) / 2 for b, a in quotes], "keep": [0, 1, 2], "ages": [60.0, 60.0, 60.0],
            "next": list(quotes)} | more  # fmt: skip


def _game(event="G", when="pre", quotes=((0.5, 0.52), (0.2, 0.3), (0.3, 0.32)), paid=(1, 0, 0)):
    bids, asks = zip(*quotes, strict=True)
    return {"family": "football", "event": event, "when": when, "bids": list(bids),
            "asks": list(asks), "paid": list(paid), "end": 5.0,
            "mids": [(b + a) / 2 for b, a in quotes]}  # fmt: skip


def test_rounded_drops_a_nan():
    got = cr.rounded({"a": [1.23456789, float("nan")], "b": "x"})
    assert got == {"a": [1.234568, None], "b": "x"}


def test_the_fee_is_kalshi_s_for_a_taker():
    assert cr.fee(0.5) == pytest.approx(0.0175)


def test_samples_and_incoherence():
    fine = _board("B", quotes=[(0.7, 0.8), (0.4, 0.5), (0.1, 0.2)])
    btc = {"family": "btc", "event": "M", "mids": [0.5, 0.2], "end": 1.0}
    got = {r["family"]: r for r in cr.samples([_board(), fine, btc], [_game()])}
    assert (got["cpi"]["events"], got["cpi"]["contracts"]) == (2, 6)
    assert got["btc"]["spread"] is None
    broken, coin, margin = cr.incoherence([_board(), fine], [btc], [_game()])
    assert broken["mids"] == 0.5
    assert broken["quotes"] == 0
    assert coin["quotes"] is None
    assert margin["mids"] == pytest.approx(1.07)
    assert margin["bids_over"] == margin["asks_under"] == 0


def test_arbitrage_counts_a_locked_pair_before_and_after_fees():
    def event(name, bid):
        flat = [([0], [(0.3, 0.4)]), ([0], [(bid, 0.9)])]
        return {"family": "fed", "event": name, "end": 0.0, "quotes": flat}

    (got,) = cr.arbitrage([event("A", 0.5), event("B", 0.41), event("C", 0.2)])
    assert got["hours"] == 3  # the one hour at the cutoff, for each event
    assert got["gross"] == pytest.approx(2 / 3)
    assert got["net"] == pytest.approx(1 / 3)
    assert got["pairs"] == got["events_net"] == 1
    assert got["best"] == pytest.approx(0.1 - cr.fee(0.4) - cr.fee(0.5))


def test_a_blend_s_weight_reads_only_settled_events():
    good = [0.95, 0.05, 0.05]  # an anchor that is right, beside prices that are not
    past = [_board(str(k), at=k * 10.0, anchor=good) for k in range(cr.FEWEST_PAST)]
    late = (1 + 2) * cb.DAY + 100
    now = _board("now", at=late, anchor=good)
    early = _board("early", at=late - 60, anchor=good)
    rows = {r["event"]: r for r in cr.chances([*past, now, early])}
    assert rows["now"]["share"] == 1
    assert "blend" not in rows["early"]["chance"]
    assert "share" not in rows["0"]
    assert rows["now"]["chance"]["blend"] == pytest.approx(good)
    assert not cr.scored(_board(lead=2))


def test_paired_scores_events_not_boards():
    a = {"event": "A", "paid": [1], "chance": {"x": np.array([1.0]), "y": np.array([0.5])}}
    b = {"event": "B", "paid": [1], "chance": {"x": np.array([0.5]), "y": np.array([0.5])}}
    got = cr.paired([a, a, a, b], "x", "y")
    assert got["brier"]["difference"] == pytest.approx(-0.125)
    assert (got["events"], got["boards"]) == (2, 4)
    assert cr.paired([a], "x", "y") is None


def test_the_equal_repair_lowers_the_error_of_every_broken_board():
    rng = np.random.default_rng(0)
    boards = []
    for k in range(60):
        mids = rng.uniform(0.05, 0.95, 3)
        won = int(rng.integers(0, 4))
        boards.append(_board(str(k), quotes=[(m - 0.04, m + 0.04) for m in mids],
                             paid=[int(i < won) for i in range(3)]))  # fmt: skip
    rows = cr.chances(boards)
    (got,) = cr.certain(rows)
    assert got["boards"] == got["tight"]["boards"] > 20
    assert got["level"] == 1 > got["coherent"] - 1e-9
    assert got["wide"] == {"boards": 0, "move": None}
    assert got["ages"] == {"hour": 0, "day": 0, "week": 0}
    assert cr.example(rows)[0]["event"] in {str(k) for k in range(60)}


def test_scores_has_each_group():
    rows = cr.chances([_board(e, at=float(i), anchor=[0.8, 0.4, 0.2]) for i, e in enumerate("ABC")])
    got = {(r["group"], r["method"], r["against"]) for r in cr.scores(rows) if r["kind"] == "score"}
    assert ("macro, wide", "coherent", "raw") in got
    assert ("cpi", "anchor", "coherent") in got
    assert not any(g == "macro, tight" for g, *_ in got)


def test_partitions_compare_with_dividing():
    lines = cr.partitions([_game("G"), _game("H", paid=(0, 1, 0))])
    got = {(r["group"], r["method"], r["against"]) for r in lines}
    assert ("off by 2c or more", "squares", "divide") in got
    assert ("all", "divide", "divide") not in got


def test_a_contract_is_bought_once_and_not_at_the_cutoff():
    cheap = {"chance": {"curve": np.array([0.99, 0.4, 0.5])}}
    rows = [_board(at=2.0, lead=1) | cheap, _board(at=1.0, lead=2) | cheap,
            _board("Z", at=3.0, lead=0) | cheap]  # fmt: skip
    found = cr.taken(rows, "curve", "single", 0.05)
    assert [(t["event"], t["legs"]) for t in found] == [("A", ((0, "yes"),))]
    assert found[0]["standing"]
    assert cr.taken(rows, "blend", "single", 0.05) == []


def test_a_spread_holds_both_of_its_contracts():
    cheap = {"chance": {"curve": np.array([0.99, 0.2, 0.1])}}
    quotes = [(0.5, 0.6), (0.5, 0.6), (0.5, 0.6)]
    found = cr.taken([_board(quotes=quotes) | cheap], "curve", "vertical", 0.02)
    # The first pair takes strikes 1 and 2, so strikes 2 and 3 can't pair as well.
    assert [[i for i, _ in t["legs"]] for t in found] == [[0, 1]]


def test_summary_clusters_and_sizes():
    trades = [{"event": e, "edge": g, "cost": 0.5, "profit": p}
              for e, g, p in (("A", 0.1, 0.5), ("B", 0.3, -0.5))]  # fmt: skip
    got = cr.summary(trades)
    assert got["profit"] == 0
    assert got["sized"] == pytest.approx(-0.25)
    assert got["short"] == pytest.approx(0.2 / got["se"])
    assert cr.summary([]) == {"trades": 0}


def test_trading_and_football_trading_report_every_trial():
    lines = cr.trading(cr.chances([_board()]))
    assert sum(r["group"] == "all" for r in lines) == 12
    assert len(cr.football_trading([_game()])) == 12
    assert cm.crossings([0.1], [0.2]) == []
