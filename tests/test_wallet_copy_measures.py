"""Tests of the measures of the paper on the wallet-copy family (#3041)."""

from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import wallet_copy_measures as wm  # noqa: E402

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Trade  # noqa: E402
from open_familyoffice.strategies.polymarket.wallet_book import Record  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
H = timedelta(hours=1)


def _contract(market, trades, payout=1.0, settled=T0 + 24 * H):
    return Contract(market, "s", T0, T0 + 23 * H, tuple(trades), payout, settled)


def _record(*returns):
    r = Record()
    for x in returns:
        r.add(x)
    return r


def test_market_flows_sums_each_wallets_profit_and_dollars():
    trades = [Trade(T0, 0.4, 10.0, True, 1.0), Trade(T0, 0.4, 5.0, False, 1.0),
              Trade(T0, 0.5, 2.0, True, 2.0), Trade(T0, 0.5, 3.0, True, None)]  # fmt: skip
    got = wm.market_flows(trades, 1.0)
    # wallet 1: yes 10 at 0.4 wins 6, no 5 at 0.6 loses 3; paid 4 + 3
    assert got[1.0] == pytest.approx((3.0, 7.0))
    assert got[2.0] == pytest.approx((1.0, 1.0))
    assert set(got) == {1.0, 2.0}


def test_market_flows_pays_no_when_yes_loses():
    got = wm.market_flows([Trade(T0, 0.3, 10.0, False, 1.0)], 0.0)
    assert got[1.0] == pytest.approx((3.0, 7.0))


def test_market_flows_drops_a_wallet_that_paid_nothing():
    assert wm.market_flows([Trade(T0, 1.0, 10.0, False, 1.0)], 0.0) == {}


def test_settled_markets_orders_by_settlement_and_skips_open_ones():
    late = _contract("b", [], settled=T0 + 48 * H)
    early = _contract("a", [Trade(T0, 0.5, 1.0, True, 1.0)])
    open_ = _contract("c", [], payout=None, settled=None)
    got = wm.settled_markets([late, open_, early])
    assert [m.market for m in got] == ["a", "b"]
    assert got[0].flows == {1.0: (0.5, 0.5)}


def test_add_and_deciles():
    records = {}
    wm.add(records, wm.Settled("m", T0, {1.0: (1.0, 2.0), 2.0: (-1.0, 4.0)}))
    assert records[1.0].total == 0.5 and records[2.0].total == -0.25
    ranked = {float(w): _record(w / 10, w / 10 + 0.1) for w in range(20)}
    ranked[99.0] = _record(-1.0, -0.9)  # the lowest t
    got = wm.deciles(ranked, 7)
    assert got[99.0] == 0 and max(got.values()) == 6
    assert sorted(got.values()) == [i * 7 // 21 for i in range(21)]


def _settled(day, flows):
    return wm.Settled(f"m{day}", T0 + timedelta(days=day), flows)


def test_persistence_measures_the_window_after_each_cutoff():
    wallets = [float(w) for w in range(10)]
    # Two markets before the cut-off give wallet w a return of w/100 then w/100 + 0.01.
    before = [_settled(d, {w: (w / 100 + d / 100, 1.0) for w in wallets}) for d in (0, 1)]
    after = _settled(5, {9.0: (0.5, 1.0), 0.0: (-0.5, 1.0), 42.0: (1.0, 1.0)})
    too_late = _settled(40, {9.0: (-9.0, 1.0)})
    rows = wm.persistence([*before, after, too_late], [T0 + timedelta(days=2)], min_markets=2)
    by = {r["decile"]: r for r in rows}
    assert len(rows) == 10
    assert by[10]["mean"] == 0.5 and by[10]["traded"] == 1 and by[10]["positive"] == 1.0
    assert by[1]["mean"] == -0.5 and by[1]["positive"] == 0.0
    assert by[5]["mean"] is None and by[5]["traded"] == 0 and by[5]["wallets"] == 1


def test_persistence_skips_a_cutoff_with_too_few_wallets():
    one = _settled(0, {1.0: (1.0, 1.0)})
    assert wm.persistence([one], [T0 + timedelta(days=1)], min_markets=1) == []


def test_summary():
    assert wm.summary([]) == {"n": 0, "mean": None, "se": None, "t": None}
    assert wm.summary([2.0]) == {"n": 1, "mean": 2.0, "se": None, "t": None}
    got = wm.summary([1.0, 3.0])
    assert got["mean"] == 2.0 and got["se"] == pytest.approx(1.0) and got["t"] == pytest.approx(2.0)
    assert wm.summary([1.0, 1.0])["t"] is None


def test_by_decile_pairs_the_spread_by_cutoff():
    rows = [{"cutoff": c, "decile": d, "mean": m} for c, d, m in
            [("a", 10, 0.3), ("a", 1, 0.1), ("b", 10, 0.5), ("b", 1, 0.1), ("c", 10, 0.2),
             ("c", 1, None), ("a", 5, None)]]  # fmt: skip
    got = wm.by_decile(rows)
    assert len(got) == 11
    assert got[9]["n"] == 3 and got[0]["n"] == 2 and got[4]["n"] == 0
    assert got[10]["decile"] == "top less bottom"
    assert got[10]["mean"] == pytest.approx(0.3) and got[10]["n"] == 2


def test_follower_price():
    trades = [Trade(T0, 0.4, 1.0, True, 1.0), Trade(T0 + 30 * timedelta(seconds=1), 0.5, 1.0, True),
              Trade(T0 + 2 * H, 0.6, 1.0, True)]  # fmt: skip
    c = _contract("m", trades)
    assert wm.follower_price(c, T0, None, trades[0]) is trades[0]
    assert wm.follower_price(c, T0, timedelta(0), trades[0]) is trades[1]
    assert wm.follower_price(c, T0, H, trades[0]) is trades[2]
    assert wm.follower_price(c, T0, 3 * H, trades[0]) is None


def test_gain():
    t = Trade(T0, 0.4, 1.0, True)
    assert wm.gain(YES, t, 1.0, 0.0) == pytest.approx(1.5)
    assert wm.gain(NO, t, 1.0, 0.0) == pytest.approx(-1.0)
    assert wm.gain(NO, t, 0.0, 0.1) == pytest.approx(0.3 / 0.7)


def _two(settled):
    """Two settled markets that wallet 1 wins, at returns of 1 and 1.5, and wallet 2 loses."""
    return [
        _contract(
            m,
            [Trade(T0, p, 10.0, True, 1.0), Trade(T0, p, 10.0, False, 2.0)],
            payout=1.0,
            settled=settled,
        )
        for m, p in (("a", 0.5), ("a2", 0.4))
    ]


def test_follow_gains_ranks_only_on_markets_settled_by_each_trade():
    # Wallet 1 wins the first two markets; wallet 2 loses them. Each needs 2 to be eligible.
    first = _two(T0 + 24 * H)
    # A trade before the first market settles is not followed: no wallet is eligible yet.
    early = Trade(T0 + 10 * H, 0.5, 1.0, True, 1.0)
    later = [Trade(T0 + 30 * H, 0.4, 1.0, False, 1.0), Trade(T0 + 31 * H, 0.5, 1.0, True, 3.0),
             Trade(T0 + 40 * H, 0.98, 1.0, True, 1.0)]  # fmt: skip
    second = _contract("b", [early, *later], payout=0.0, settled=T0 + 48 * H)
    found = wm.follow_gains([*first, second, _contract("c", [], None, None)],
                            lambda c, when, price: 0.0, min_markets=2, top=1)  # fmt: skip
    top = found[("top 20 by skill", "leader's price")]
    assert top == {"b": [pytest.approx(1 / 0.6 - 1)]}  # wallet 1 bought no at 0.6 and won
    nxt = found[("top 20 by skill", wm.NEXT)]["b"]
    assert nxt == [pytest.approx(1 / 0.5 - 1)]  # the next trade's no price is 0.5
    assert ("top 20 by skill", "1 hour") in found  # the follower buys at the trade at 40 h
    assert found[("top 20 by skill", "1 hour")]["b"] == [pytest.approx(1.0 / (1 - 0.98) - 1)]
    assert ("20 by hash", "leader's price") not in found  # the hash picks wallet 2
    assert ("skilled, t at least 3", "leader's price") in found  # wallet 1's t is 5
    every = found[("every eligible wallet", "leader's price")]["b"]
    assert len(every) == 1  # wallet 3 is not eligible; the trade at 0.98 is outside the band


def test_follow_gains_skips_a_delay_with_no_later_trade():
    second = _contract("b", [Trade(T0 + 2 * H, 0.5, 1.0, True, 1.0)], settled=T0 + 3 * H)
    found = wm.follow_gains([*_two(T0 + H), second], lambda c, w, p: 0.01, min_markets=2, top=1)
    assert found[("top 20 by skill", "leader's price")]["b"] == [pytest.approx(0.49 / 0.51)]
    assert ("top 20 by skill", wm.NEXT) not in found


def test_gain_lines_cluster_by_market():
    found = {("g", "d"): {"a": [1.0, 3.0], "b": [0.0]}}
    (line,) = wm.gain_lines(found)
    assert line["trades"] == 3 and line["n"] == 2 and line["mean"] == pytest.approx(1.0)
    assert line["group"] == "g" and line["delay"] == "d" and line["experiment"] == "latency"


def _named(name, day, flows):
    return wm.Settled(name, T0 + timedelta(days=day), flows)


def test_persistence_ranks_on_the_wider_markets_when_given():
    wallets = [float(w) for w in range(10)]
    # In the outcome's series, wallet w returns w/100 then w/100 + 0.01: wallet 9 ranks top.
    before = [_settled(d, {w: (w / 100 + d / 100, 1.0) for w in wallets}) for d in (0, 1)]
    after = _settled(5, {9.0: (0.5, 1.0), 0.0: (-0.5, 1.0)})
    # In another series, wallet w loses w at two markets in a row: wallet 0 ranks top there.
    other = [_named(f"x{d}", d, {w: (-w - d / 100, 1.0) for w in wallets}) for d in (0, 1)]
    cut = [T0 + timedelta(days=2)]
    narrow = {r["decile"]: r["mean"] for r in wm.persistence([*before, after], cut, 2)}
    assert narrow[10] == 0.5 and narrow[1] == -0.5
    wide = sorted([*before, *other], key=lambda m: (m.settled, m.market))
    rows = wm.persistence([*before, after], cut, 2, ranked_on=wide)
    by = {r["decile"]: r["mean"] for r in rows}
    assert by[10] == -0.5 and by[1] == 0.5  # the outcome is still the series' own window


def test_persistence_same_wallets_keeps_the_series_eligibility():
    wallets = [float(w) for w in range(10)]
    before = [_settled(d, {w: (w / 100 + d / 100, 1.0) for w in wallets}) for d in (0, 1)]
    after = _settled(5, {42.0: (1.0, 1.0)})
    # Wallet 42 has two settled markets only in the other series.
    other = [_named(f"x{d}", d, {42.0: (1.0 + d / 1000, 1.0)}) for d in (0, 1)]
    wide = sorted([*before, *other], key=lambda m: (m.settled, m.market))
    cut = [T0 + timedelta(days=2)]
    wider = wm.persistence([*before, after], cut, 2, ranked_on=wide)
    assert sum(r["wallets"] for r in wider) == 11
    assert {r["decile"] for r in wider if r["traded"]} == {10}  # wallet 42 ranks top
    same = wm.persistence([*before, after], cut, 2, ranked_on=wide, same_wallets=True)
    assert sum(r["wallets"] for r in same) == 10
    assert all(r["traded"] == 0 for r in same)


def test_persistence_same_wallets_skips_a_wallet_missing_from_the_ranking():
    wallets = [float(w) for w in range(10)]
    own = [_settled(d, {w: (w / 100 + d / 100, 1.0) for w in wallets}) for d in (0, 1)]
    # The ranking's markets hold only wallets 1 to 9 and 42, so wallet 0 can't be ranked.
    other = [_named(f"x{d}", d, {w: (w + d, 1.0) for w in [*wallets[1:], 42.0]})
             for d in (0, 1)]  # fmt: skip
    cut = [T0 + timedelta(days=2)]
    rows = wm.persistence(own, cut, 2, ranked_on=other, same_wallets=True)
    assert len(rows) == 0  # 9 wallets are fewer than the 10 deciles
    rows = wm.persistence(own, cut, 2, ranked_on=other)
    assert sum(r["wallets"] for r in rows) == 10  # wallets 1 to 9 and 42


def test_follow_gains_ranks_on_the_wider_markets_when_given():
    # In the series, wallet 1 wins and wallet 2 loses. In the wider set, wallet 2 wins.
    first = _two(T0 + 24 * H)
    trade = Trade(T0 + 30 * H, 0.4, 1.0, False, 2.0)
    second = _contract("b", [trade], payout=0.0, settled=T0 + 48 * H)
    wide = [_named(f"x{d}", 0.5, {2.0: (1.0 + d, 1.0), 1.0: (-1.0 - d, 1.0)}) for d in (0, 1)]
    fee = lambda c, when, price: 0.0  # noqa: E731
    narrow = wm.follow_gains([*first, second], fee, min_markets=2, top=1)
    assert ("top 20 by skill", "leader's price") not in narrow  # wallet 2 ranks last
    found = wm.follow_gains([*first, second], fee, min_markets=2, top=1, ranked_on=wide)
    assert found[("top 20 by skill", "leader's price")] == {"b": [pytest.approx(1 / 0.6 - 1)]}
