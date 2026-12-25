"""Tests for the study that ranks Polymarket wallets on their whole record (#3539)."""

from __future__ import annotations

import math
import random
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import wallet_copy_measures as wm  # noqa: E402
import wallet_copy_study  # noqa: E402
import wallet_every_category_study as ws  # noqa: E402
import wallet_record_measures as rm  # noqa: E402

from open_familyoffice.betting.event_contracts import Contract, Trade  # noqa: E402

T0 = datetime(2025, 3, 1, tzinfo=UTC)
DAY = timedelta(days=1)


def _markets(days: int = 12, wallets: int = 15, seed: int = 1) -> list[wm.Settled]:
    """One settled market a day, in which each wallet has a random profit and stake."""
    rng = random.Random(seed)
    return [wm.Settled(f"m{d}", T0 + d * DAY,
                       {float(w): (rng.uniform(-1, 1) * (d + 1), float(rng.randint(1, 9)))
                        for w in range(wallets)}) for d in range(days)]  # fmt: skip


def _log(rows: list[tuple[float, float, float, float]]) -> rm.Log:
    """A log of (day, wallet, profit, dollars) rows, one market a row."""
    return rm.log_of(np.array([((T0 + d * DAY).timestamp(), w, p, c, 0.0, i)
                               for i, (d, w, p, c) in enumerate(rows)]))  # fmt: skip


def _bar(market: float, outcome: float, **values: float) -> dict[str, float]:
    return {"market": market, "outcome": outcome, "cost": 10.0, "profit": 1.0, "fees": 0.0,
            "crypto": 0.0} | values  # fmt: skip


def test_both_outcomes_of_a_market_make_one_row_known_at_the_later_one():
    bars = [(1.0, _bar(7, 0, profit=-4.0, fees=0.5)), (3.0, _bar(7, 1, cost=5.0, crypto=1.0)),
            (2.0, _bar(8, 0))]  # fmt: skip
    assert rm.merged(bars, 9.0, 1.0) == [(3.0, 9.0, -2.5, 15.0, 1.0, 7),
                                         (2.0, 9.0, 1.0, 10.0, 0.0, 8)]  # fmt: skip


def test_a_position_traded_again_counts_once_and_dust_is_left_out():
    again = [(1.0, _bar(7, 0)), (5.0, _bar(7, 0, profit=3.0)), (6.0, _bar(8, 0, cost=0.99)),
             (7.0, _bar(9, 0, cost=1.0))]  # fmt: skip
    got = rm.merged(again, 9.0, 1.0)
    assert [(r[0], r[2], r[5]) for r in got] == [(5.0, 3.0, 7), (7.0, 1.0, 9)]


def test_a_loss_above_the_dollars_paid_is_not_possible():
    log = _log([(0, 1.0, -1.05, 1.0), (0, 2.0, -1.06, 1.0), (0, 3.0, 0.0, 1e8), (0, 4.0, 0.0, 2e8)])
    assert rm.possible(log).wallet.tolist() == [1.0, 3.0]


def test_the_log_is_in_the_order_that_the_results_were_known():
    log = _log([(2, 1.0, 5.0, 1.0), (0, 2.0, 6.0, 1.0), (2, 3.0, 7.0, 1.0)])
    assert log.wallet.tolist() == [2.0, 1.0, 3.0] and log.market.tolist() == [1, 0, 2]
    assert log.where(log.wallet > 1).profit.tolist() == [6.0, 7.0]
    assert len(rm.log_of(np.array([])).known) == 0


def test_the_equal_skill_is_the_record_s_t_statistic():
    markets = _markets()
    sums = rm.Sums(rm.settled_log(markets))
    for day in (4, 4, 11):  # the sums go on from the last call
        sums.upto(T0 + day * DAY)
        records: dict[float, wm.Record] = {}
        for m in markets[: day + 1]:
            wm.add(records, m)
        assert sums.skills(rm.EQUAL, 2) == pytest.approx({w: r.t() for w, r in records.items()})
        assert sums.counts() == dict.fromkeys(records, day + 1)
    assert sums.skills(rm.EQUAL, 13) == {}


def test_the_stake_skill_is_the_pooled_return_over_its_clustered_error():
    rows = [(0, 1.0, 5.0, 100.0), (1, 1.0, -1.0, 1.0), (2, 1.0, -1.0, 1.0), (3, 1.0, 4.0, 50.0)]
    sums = rm.Sums(_log(rows))
    sums.upto(T0 + 3 * DAY)
    total = sum(d for *_, d in rows)
    pooled = sum(p for _, _, p, _ in rows) / total
    left = sum((p - pooled * d) ** 2 for _, _, p, d in rows)
    error = math.sqrt(left * 4 / 3) / total
    assert sums.skills(rm.STAKE, 2)[1.0] == pytest.approx(pooled / error)
    assert sums.skills(rm.EQUAL, 2)[1.0] < 0 < sums.skills(rm.STAKE, 2)[1.0]


@pytest.mark.parametrize("kind", [rm.EQUAL, rm.STAKE])
def test_a_wallet_with_one_return_in_every_market_has_an_infinite_or_zero_skill(kind: str):
    rows = [(d, w, p, 1.0) for d in range(3) for w, p in ((1.0, 0.5), (2.0, -1.0), (3.0, 0.0))]
    sums = rm.Sums(_log(rows))
    sums.upto(T0 + 3 * DAY)
    assert sums.skills(kind, 2) == {1.0: math.inf, 2.0: -math.inf, 3.0: 0.0}


def test_persistence_from_a_log_is_persistence_from_the_markets():
    narrow, wide = _markets(20), _markets(20, seed=2)
    cutoffs = [T0 + k * DAY for k in (1, 6, 12)]  # at the first, no wallet has 3 markets
    got = rm.persistence(narrow, cutoffs, rm.settled_log(wide), rm.EQUAL, 3)
    assert got == wm.persistence(narrow, cutoffs, 3, ranked_on=wide)
    assert {r["cutoff"] for r in got} == {"2025-03-07", "2025-03-13"}


def test_only_the_wallets_of_the_pool_are_ranked():
    markets = _markets(20)
    log = rm.settled_log(markets)
    cut = T0 + 9 * DAY
    few = rm.pool_of(log.where(log.wallet < 12), 5, [cut])
    assert few(cut) == set(map(float, range(12)))
    rows = rm.persistence(markets, [cut], log, rm.EQUAL, 2, few)
    assert sum(r["wallets"] for r in rows) == 12
    assert rm.persistence(markets, [cut], log, rm.EQUAL, 2, lambda _: {1.0, 2.0}) == []


def _rows(spread: dict[str, tuple[float | None, float | None]]) -> list[dict]:
    return [{"cutoff": c, "decile": d, "mean": m, "wallets": 4, "traded": 0 if m is None else 3}
            for c, (low, high) in spread.items() for d, m in ((1, low), (10, high))]  # fmt: skip


def test_two_rankings_are_compared_at_the_cut_offs_that_both_have():
    one = _rows({"a": (-0.2, 0.1), "b": (-0.1, 0.1), "c": (None, 0.1), "d": (0.0, 1.0)})
    two = _rows({"a": (-0.1, 0.1), "b": (-0.1, 0.0), "c": (0.0, 0.1)})
    assert rm.spreads(one) == pytest.approx({"a": 0.3, "b": 0.2, "d": 1.0})
    got = rm.paired(one, two)
    assert got["n"] == 2 and got["mean"] == pytest.approx(statistics.fmean([0.1, 0.1]))
    stayed = rm.stayed(one)
    assert stayed[0] == {"decile": 1, "wallets": 16, "traded": 9, "share": 9 / 16}
    assert stayed[1]["share"] is None and stayed[9]["share"] == 12 / 16


def test_halves_counts_the_skilled_wallets_that_stay_skilled_turn_or_leave():
    good, bad = (0.5, 0.6, 0.5, 0.6), (-0.5, -0.6, -0.5, -0.6)
    path = {1.0: good + good, 2.0: good + bad, 3.0: good, 4.0: bad + good}
    log = _log([(d, w, p, 1.0) for w, ps in path.items() for d, p in enumerate(ps)])
    got = rm.halves(log, T0 + 3 * DAY, rm.EQUAL, 4)
    assert got == {"split": "2025-03-04", "skill": "equal", "ranked": 4, "skilled": 3,
                   "skilled, ranked after": 2, "skilled, skilled after": 1,
                   "ranked, ranked after": 3, "ranked, skilled after": 2}  # fmt: skip
    none = rm.halves(log, T0 + 9 * DAY, rm.EQUAL, 4)
    assert none["ranked"] == 4 and none["ranked, ranked after"] == 0


def test_the_groups_are_those_of_the_earlier_follower():
    rng = random.Random(3)
    records = {}
    for w in range(60):
        records[float(w)] = wm.Record()
        for _ in range(5):
            records[float(w)].add(rng.uniform(-1, 1.3))
    followed = wm.Followed(records, {})
    followed.rank(5, 4)
    assert rm.groups({w: r.t() for w, r in records.items()}, 4) == followed.groups


def _contract(market: str, day: int, trades: list[Trade]) -> Contract:
    return Contract(market, "btc", T0, T0 + day * DAY, tuple(trades), 1.0, T0 + (day + 1) * DAY)


def _trade(hours: float, wallet: float, price: float = 0.5) -> Trade:
    return Trade(T0 + timedelta(hours=hours), price, 2.0, True, wallet)


def test_the_follower_reads_only_the_results_known_at_the_start_of_the_day():
    # Wallet 1 has its second result at noon of day 2, so it is ranked from day 3 only.
    log = _log([(0, 1.0, 0.5, 1.0), (2.5, 1.0, 0.6, 1.0)])
    contracts = [_contract("early", 2, [_trade(48 + 13, 1.0)]),
                 _contract("late", 3, [_trade(72 + 1, 1.0), _trade(72 + 3, 5.0, 0.6),
                                       _trade(72 + 4, 1.0, 0.97)])]  # fmt: skip
    got = rm.follow(contracts, lambda *_: 0.0, log, rm.EQUAL, 2)
    top = {delay: gains for (group, delay), gains in got.items() if group == "top 20 by skill"}
    assert top["leader's price"] == {"late": [1.0]}  # the trade at 97c is outside the band
    assert top["next trade"]["late"] == pytest.approx([0.4 / 0.6])
    assert top["1 hour"]["late"] == pytest.approx([0.4 / 0.6])
    pool = _log([(0, 1.0, 1.0, 1.0), (1, 1.0, 1.0, 1.0), (0, 5.0, 1.0, 1.0)])
    assert rm.follow(contracts, lambda *_: 0.0, log, rm.EQUAL, 2, pool) == got
    assert rm.follow(contracts, lambda *_: 0.0, log, rm.EQUAL, 2, log.where(log.known < 0)) == {}


def test_the_study_gives_every_ranking_and_stops_on_a_changed_decile(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(wallet_copy_study, "fee_of", lambda *_: 0.0)
    markets = _markets(30, wallets=20)
    contracts = [_contract(m.market, d, [_trade(24 * d + 1, float(w)) for w in range(20)])
                 for d, m in enumerate(markets)]  # fmt: skip
    cutoffs = [T0 + k * DAY for k in (8, 14, 20)]
    bitcoin = rm.settled_log(markets)
    logs = dict.fromkeys((ws.BITCOIN, ws.SIX, ws.EVERY, ws.BRIDGE, ws.OUTSIDE, ws.CRYPTO,
                          ws.POSSIBLE), bitcoin)  # fmt: skip
    sample = {float(w) for w in range(12)}
    lines = ws.study_lines(contracts, markets, cutoffs, logs, sample, None, 5)
    deciles = {x["ranking"]: x["rows"] for x in lines if x["experiment"] == "deciles"}
    assert list(deciles) == [ws.name(*r) for r in ws.RANKINGS] and len(deciles) == 26
    assert deciles["every, same, equal"] == wm.by_decile(wm.persistence(markets, cutoffs, 5))
    assert [x["mean"] for x in lines if x["experiment"] == "paired"][:3] == [0.0, 0.0, 0.0]
    assert {x["ranking"] for x in lines if x["experiment"] == "latency"} == {
        "six, wider, equal", "every, wider, equal", "every, wider, stake",
        "possible, wider, equal"}  # fmt: skip
    halves = [x for x in lines if x["experiment"] == "halves"]
    assert [(x["wallets"], x["skill"], x["ranked"]) for x in halves] == [
        ("sample", "equal", 12), ("sample", "stake", 12)]  # fmt: skip
    record = next(x for x in lines if x["experiment"] == "record")
    assert (record["wallets"], record["median"], record["markets"]) == (20, 21.0, 420)
    earlier = [{"experiment": "deciles", "ranking": r, "rows": deciles["bitcoin, same, equal"]}
               for r in ("series only", "wider, same wallets")]  # fmt: skip
    ws.study_lines(contracts, markets, cutoffs, logs, sample, earlier, 5)
    earlier[1] = {**earlier[1], "rows": [{**r, "mean": 9.0} for r in earlier[1]["rows"]]}
    with pytest.raises(SystemExit, match="decile 1"):
        ws.study_lines(contracts, markets, cutoffs, logs, sample, earlier, 5)


def test_the_run_ends_when_the_earlier_paper_s_did():
    lines = [{"experiment": "deciles"}, {"experiment": "sample", "at": "2026-12-17T11:00:00+00:00"}]
    assert ws.run_time(lines) == datetime(2026, 12, 17, 11, tzinfo=UTC)
