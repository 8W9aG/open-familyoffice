"""Tests for Polymarket's trades with the taker's wallet, and their replay (#3041)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import units
from open_familyoffice.betting import event_replay
from open_familyoffice.betting.event_contracts import HAIRCUTS, SETTLED
from open_familyoffice.betting.event_replay import YES, Contract, Order, Trade
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.contract_replay.feeds import SIGNALS, SettledFeed
from open_familyoffice.data.markets import fetchers, kalshi, polymarket, polymarket_wallets
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

ADDRESS = "0xFB30ac0f213c80db02881dbc411a93c06737c480"
TRADE = {"proxy_wallet": ADDRESS, "side": "SELL", "size": 80.0, "price": 0.87,
         "timestamp": 1797490073, "outcome_index": 1}  # fmt: skip
T0 = datetime(2026, 4, 1, tzinfo=UTC)
SERIES = Source(polymarket_wallets.DATASET, "series:btc-up-or-down-daily")


def _at(days: float) -> datetime:
    return T0 + timedelta(days=days)


def test_a_wallet_id_is_the_address_s_first_52_bits_in_either_case():
    got = polymarket_wallets.wallet_id(ADDRESS)
    assert got == float(0xFB30AC0F213C8) == polymarket_wallets.wallet_id(ADDRESS.lower())
    assert got == int(got) and got < 2**52  # a float64 holds it exactly
    assert polymarket_wallets.wallet_id("0x" + "0" * 12 + "1") == 1.0  # 13 digits is enough


@pytest.mark.parametrize("bad", ["fb30ac0f213c80db02881dbc", "0x" + "f" * 12, "", "1x" + "f" * 13])
def test_a_wallet_id_refuses_what_is_not_an_address(bad: str):
    with pytest.raises(ValueError, match="not a wallet's address"):
        polymarket_wallets.wallet_id(bad)


def test_a_trade_s_values_add_the_wallet_to_polymarket_s():
    got = polymarket_wallets.trade_values(TRADE)
    assert got == polymarket.trade_values(TRADE) | {"wallet": float(0xFB30AC0F213C8)}
    wallet = float(0xFB30AC0F213C8)
    assert got == {kalshi.PRICE: 0.87, kalshi.SIZE: 80.0, polymarket.BUY: 0.0,
                   polymarket.OUTCOME: 1.0, polymarket_wallets.WALLET: wallet}  # fmt: skip
    for missing in ({k: v for k, v in TRADE.items() if k != "proxy_wallet"},
                    TRADE | {"proxy_wallet": ""}):  # fmt: skip
        assert polymarket_wallets.WALLET not in polymarket_wallets.trade_values(missing)


def test_the_dataset_s_fetcher_pulls_into_its_own_folder_with_wallets(tmp_path: Path, monkeypatch):
    def read(url: str):
        if "/trades?" in url:
            return {"data": [TRADE], "pagination": {"has_more": False}}
        if "/resolutions?" in url:
            return {"data": []}
        if "series?slug=" in url:
            return [{"id": 7}]
        if url.startswith(polymarket.GAMMA_URL):
            return []
        if "closed=true" in url:
            return {"events": [{"startDate": "2026-12-16T17:00:00Z",
                                "endDate": "2026-12-17T17:00:00Z",
                                "markets": [{"conditionId": "0xM"}]}]}  # fmt: skip
        return {"events": []}

    assert fetchers.FETCHERS[polymarket_wallets.DATASET] is polymarket_wallets.fetch
    assert polymarket_wallets.DATASET in fetchers.ROOTED
    one = polymarket_wallets.fetch("0xM", "daily", None, read)
    assert [b.values.get(polymarket_wallets.WALLET) for b in one] == [float(0xFB30AC0F213C8)]
    listed = polymarket_wallets.fetch("series:btc-up-or-down-daily", "daily", None, read,
                                      root=tmp_path)  # fmt: skip
    assert len(listed) == 1
    stored = Store(tmp_path).bars(Source(polymarket_wallets.DATASET, "0xM"))
    assert [
        b.values.get(polymarket_wallets.WALLET) for b in stored if kalshi.PRICE in b.values
    ] == [float(0xFB30AC0F213C8)]
    assert not (tmp_path / "observations" / polymarket.DATASET).exists()


def test_the_replay_reads_the_wallet_and_polymarket_s_haircut(tmp_path: Path):
    store, seen = Store(tmp_path), datetime(2026, 6, 1, tzinfo=UTC)
    store.record(SERIES, [Bar(_at(0).isoformat(), {"M": _at(3).timestamp()})], seen)
    values = polymarket_wallets.trade_values(TRADE)
    store.record(Source(polymarket_wallets.DATASET, "M"), [
        Bar(_at(1).isoformat(), values),
        Bar(_at(1.5).isoformat(), {k: v for k, v in values.items() if k != "wallet"}),
        Bar(_at(4).isoformat(), {PAYOUT: 1.0}),
    ], seen)  # fmt: skip
    (got,) = event_replay.load(store, [SERIES], _at(10))
    # A sale of Down at 0.87 is a buy of Up at 0.13.
    assert got.trades[0] == Trade(_at(1), pytest.approx(0.13), 80.0, True, float(0xFB30AC0F213C8))
    assert got.trades[1].wallet is None
    assert got.haircut == HAIRCUTS[polymarket.DATASET] == polymarket.REVERT_HAIRCUT


def _contract(market: str, closes: float, settled: float | None, payout: float | None) -> Contract:
    trades = tuple(Trade(_at(d), 0.5, 1e6, side) for d in (0.5, 1.5, 2.5) for side in (True, False))
    return Contract(market, "S", _at(0), _at(closes), trades, payout,
                    _at(settled) if settled is not None else None)  # fmt: skip


def test_the_settled_feed_gives_a_payout_from_its_settled_time_and_not_before():
    feed = SettledFeed([_contract("A", 1, 2, 1.0), _contract("B", 1, 1.5, 0.0),
                        _contract("C", 1, None, None), _contract("D", 1, 3, None)])  # fmt: skip
    assert dict(feed.params({"x": 1}, _at(1))[SETTLED]) == {}
    assert feed.params({"x": 1}, _at(1.5)) == {"x": 1, SETTLED: {"B": 0.0}}
    got = feed.params({}, _at(9))[SETTLED]
    assert list(got) == ["B", "A"]  # in the order that they settled
    with pytest.raises(TypeError):
        got["A"] = 0.5  # read-only


def test_a_replay_step_sees_each_payout_only_once_it_settled():
    seen: dict[datetime, dict[str, float]] = {}

    def step(at, open_, params, state):
        seen[at] = dict(params[SETTLED])
        return [Order("B", YES, 0.1)] if at == _at(2) else [], state

    contracts = [_contract("A", 1, 1.25, 1.0), _contract("B", 3, 4, 0.0)]
    event_replay.replay(contracts, step, {}, _at(6), fee=lambda *_: 0.0)
    assert seen[_at(1)] == {} and seen[_at(2)] == {"A": 1.0}
    assert all(("B" in got) == (at >= _at(4)) for at, got in seen.items())


def test_no_spec_parameter_shares_a_key_that_the_replay_adds():
    # The replay adds these keys to the spec's parameters, so a parameter of the same name
    # would be lost (#3492).
    registry = units.load()
    added = {SETTLED, SIGNALS}
    assert not [s.id for s in registry.strategies.values() if added & set(s.parameters or {})]
