"""Tests for the study that ranks Polymarket wallets on both sides of each fill (#3408)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import wallet_both_sides_study as bs  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
DAY = timedelta(days=1)


def _contract(market, series, trades, settled=T0 + DAY):
    return Contract(market, series, T0, settled - DAY / 2, tuple(trades), 1.0, settled)


def _trade(hours, size=1.0, wallet=1.0, yes=True):
    return Trade(T0 + timedelta(hours=hours), 0.5, size, yes, wallet)


def test_both_sides_adds_each_market_s_maker_rows_in_time_order():
    takers = [_contract("a", "btc", [_trade(1), _trade(3)]), _contract("b", "btc", [_trade(2)]),
              _contract("a", "eth", [_trade(1)])]  # fmt: skip
    makers = [_contract("a", "btc", [_trade(1, wallet=7.0), _trade(2, wallet=8.0)]),
              _contract("z", "btc", [_trade(5, wallet=9.0)])]  # fmt: skip
    got = bs.both_sides(takers, makers)
    assert [c.market for c in got] == ["a", "b", "a"]
    assert [(t.time.hour, t.wallet) for t in got[0].trades] == [(1, 1.0), (1, 7.0), (2, 8.0),
                                                                (3, 1.0)]  # fmt: skip
    assert got[1] == takers[1] and got[2] == takers[2]  # another series' market a is not btc's


def test_maker_shares_gives_the_ratio_of_maker_to_taker_shares():
    takers = [_contract(m, "btc", [_trade(1, size=10.0)]) for m in "abcd"]
    takers += [_contract("e", "btc", []), _contract("f", "btc", [_trade(1, size=0.0)])]
    makers = [_contract(m, "btc", [_trade(1, size=s / 2), _trade(2, size=s / 2)])
              for m, s in zip("abcf", (10.0, 9.0, 11.0, 1.0), strict=True)]  # fmt: skip
    got = bs.maker_shares(takers, makers)
    assert got["markets"] == 5 and got["with makers"] == 3  # e has no trades, f no taker shares
    assert got["quantiles"]["0.50"] == pytest.approx(1.0)
    assert got["quantiles"]["0.05"] == pytest.approx(0.91)
    assert got["quantiles"]["0.95"] == pytest.approx(1.09)
    one = bs.maker_shares(takers[:1], makers[:1])
    assert one["with makers"] == 1 and set(one["quantiles"].values()) == {None}


def test_both_lines_gives_each_ranking_the_gains_and_the_shares():
    wallets = [float(w) for w in range(12)]
    btc = [_contract(f"b{d}", "btc", [_trade(24 * d, 1.0 + w, w) for w in wallets],
                     T0 + (d + 1) * DAY) for d in range(3)]  # fmt: skip
    eth = [_contract(f"o{d}", "eth", [_trade(24 * d, 1.0, w) for w in wallets],
                     T0 + (d + 1) * DAY) for d in range(2)]  # fmt: skip
    # Each maker sells yes to the takers, so on both sides every wallet nets out.
    makers = [_contract(c.market, c.series, [_trade(24 * d, t.size, t.wallet + 100.0, False)
                                             for t in c.trades], c.settled)
              for d, c in [*enumerate(btc), *enumerate(eth)]]  # fmt: skip
    lines = bs.both_lines(btc, eth, makers, [T0 + 2 * DAY + DAY / 2], min_markets=2)
    shares = [x for x in lines if x["experiment"] == "maker shares"]
    assert [(x["series"], x["markets"], x["with makers"]) for x in shares] == [
        ("btc", 3, 3), ("eth", 2, 2)]  # fmt: skip
    assert shares[0]["quantiles"]["0.50"] == pytest.approx(1.0)
    persistence = [x for x in lines if x["experiment"] in ("persistence", "deciles")]
    assert [x["ranking"] for x in persistence[::2]] == [r[0] for r in bs.RANKINGS]
    assert [x["experiment"] for x in persistence[:2]] == ["persistence", "deciles"]
    deciles = {x["ranking"]: x["rows"] for x in lines if x["experiment"] == "deciles"}
    # The takers alone fill the deciles; with the makers, there are twice as many wallets.
    taker = [r for r in next(x["rows"] for x in persistence if x["ranking"] == bs.RANKINGS[0][0])]
    every = next(x["rows"] for x in persistence if x["ranking"] == bs.RANKINGS[2][0])
    same = next(x["rows"] for x in persistence if x["ranking"] == bs.RANKINGS[1][0])
    assert sum(r["wallets"] for r in taker) == 12 == sum(r["wallets"] for r in same)
    assert sum(r["wallets"] for r in every) == 24
    assert deciles[bs.RANKINGS[0][0]][-1]["decile"] == "top less bottom"
    gains = {x["ranking"] for x in lines if x["experiment"] == "latency"}
    assert gains == {"taker side, series only", "both sides, series only", "both sides, wider"}
