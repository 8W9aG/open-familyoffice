"""Tests for Polymarket's contracts in the contract replay (#1752)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from open_familyoffice.betting import event_replay
from open_familyoffice.betting.contract_fills import fill
from open_familyoffice.betting.event_replay import NO, YES, Contract, Order, Trade
from open_familyoffice.betting.prediction_series import PAYOUT
from open_familyoffice.costs.costs import VENUES
from open_familyoffice.data.markets import kalshi, polymarket
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

T0 = datetime(2026, 4, 1, tzinfo=UTC)  # after Polymarket began to charge crypto (#2507)
NOW = datetime(2026, 5, 1, tzinfo=UTC)
SERIES = Source(polymarket.DATASET, "series:btc-up-or-down-daily")
VENUE = "polymarket-economics"


def _at(days: float) -> datetime:
    return T0 + timedelta(days=days)


def _trade(day: float, price: float, size: float, buy: bool, outcome: int) -> Bar:
    """A Polymarket trade bar, as ``polymarket.bars`` records it."""
    return Bar(_at(day).isoformat(), {kalshi.PRICE: price, kalshi.SIZE: size,
                                      polymarket.BUY: float(buy),
                                      polymarket.OUTCOME: float(outcome)})  # fmt: skip


def _record(store: Store) -> None:
    """One market: it closes on day 3, and a disputed resolution (Up won) lands on day 8."""
    seen = datetime(2026, 6, 1, tzinfo=UTC)
    store.record(SERIES, [Bar(_at(0).isoformat(), {"M": _at(3).timestamp()})], seen)
    store.record(Source(polymarket.DATASET, "M"), [
        _trade(1.1, 0.6, 50.0, True, 0),  # a taker bought Up at 0.6
        _trade(1.2, 0.3, 40.0, True, 1),  # a taker bought Down at 0.3: yes at 0.7
        _trade(1.3, 0.25, 30.0, False, 1),  # a taker sold Down at 0.25: bought Up at 0.75
        _trade(1.4, 0.65, 20.0, False, 0),  # a taker sold Up at 0.65: bought Down at 0.35
        Bar(_at(8).isoformat(), {PAYOUT: 1.0, polymarket.DISPUTED: 1.0}),
    ], seen)  # fmt: skip


def _load(tmp_path: Path, at: datetime = NOW) -> Contract:
    store = Store(tmp_path)
    _record(store)
    (found,) = event_replay.load(store, [SERIES], at, {SERIES: VENUE})
    return found


def test_load_reads_each_trade_as_the_first_outcome_s_price_and_the_taker_s_side(
    tmp_path: Path,
):
    c = _load(tmp_path)
    assert [(t.price, t.size, t.yes_taker) for t in c.trades] == [
        (0.6, 50.0, True),
        (pytest.approx(0.7), 40.0, False),
        (0.75, 30.0, True),
        (0.65, 20.0, False),
    ]
    assert c.venue == VENUE and c.haircut == polymarket.REVERT_HAIRCUT
    # The payout is at UMA's resolution, five days after the close, not at the close.
    assert c.closes == _at(3) and c.settled == _at(8) and c.payout == 1.0
    # Before the resolution, the payout isn't known.
    assert _load(tmp_path, _at(7)).payout is None


def test_a_kalshi_series_has_no_haircut_and_pays_kalshi_s_fee(tmp_path: Path):
    store = Store(tmp_path)
    seen = datetime(2026, 6, 1, tzinfo=UTC)
    store.record(Source("kalshi", "KXCPI"), [Bar(_at(0).isoformat(),
                                                 {"A": _at(3).timestamp()})], seen)  # fmt: skip
    store.record(Source("kalshi", "A"), [Bar(_at(1).isoformat(), {
        kalshi.PRICE: 0.4, kalshi.SIZE: 2.0, kalshi.YES_TAKER: 1.0})], seen)  # fmt: skip
    (c,) = event_replay.load(store, [Source("kalshi", "KXCPI")], NOW)
    assert c.venue == event_replay.FEE_VENUE == "kalshi" and c.haircut == 0.0
    assert c.trades == (Trade(_at(1), 0.4, 2.0, True),)


def test_venues_of_gives_each_ticker_s_fees():
    strat = Strategy("s", "S", "d", "daily", "prelive", ("PM", "KX"), (), {}, benchmark="cash")
    ds = Dataset("polymarket", "p", "d", "p", "https://example.com", "free", ("daily",), "free",
                 "derived")  # fmt: skip
    tickers = {
        "PM": Ticker(
            "PM", "PM", "prediction markets", "Polymarket", True, "USDC", (SERIES,), fees=VENUE
        ),  # fmt: skip
        "KX": Ticker(
            "KX", "KX", "prediction markets", "Kalshi", True, "USD", (Source("kalshi", "KX"),)
        ),  # fmt: skip
    }
    registry = Registry({"polymarket": ds}, tickers, {"s": strat}, {})
    assert event_replay.venues_of(registry, [strat]) == {SERIES: VENUE}


def test_a_fill_is_only_at_a_later_trade_in_which_a_taker_bought_the_same_outcome(
    tmp_path: Path,
):
    c = _load(tmp_path)
    free = VENUES["polymarket-geopolitics"].fee
    # Up fills at the buy of Up (0.6) and the sale of Down (0.75), not at the others.
    up = fill(c, YES, _at(1), 1e6, free)
    assert up.quantity == pytest.approx((50.0 + 30.0) * (1 - polymarket.REVERT_HAIRCUT))
    assert up.cost == pytest.approx(up.quantity / 80.0 * (50.0 * 0.6 + 30.0 * 0.75))
    # Down fills at the buy of Down (0.3) and the sale of Up (0.35).
    down = fill(c, NO, _at(1), 1e6, free)
    assert down.quantity == pytest.approx((40.0 + 20.0) * (1 - polymarket.REVERT_HAIRCUT))
    assert down.last == _at(1.4)
    # A trade at or before the decision doesn't fill it.
    assert fill(c, YES, _at(1.3), 1e6, free).quantity == 0.0


def test_the_haircut_cuts_each_trade_s_size_but_not_a_budget_that_later_trades_fill():
    t = _at(1)
    c = Contract("M", "S", _at(0), _at(3), (Trade(t, 0.5, 100.0, True),
                                            Trade(t + timedelta(hours=1), 0.5, 100.0, True)),
                 None, None, VENUE, 0.25)  # fmt: skip
    free = VENUES["polymarket-geopolitics"].fee
    assert fill(c, YES, _at(0.5), 1e6, free).quantity == pytest.approx(150.0)
    # A budget for 100 is filled in full: the second trade makes up the first trade's revert.
    assert fill(c, YES, _at(0.5), 50.0, free).quantity == pytest.approx(100.0)
    uncut = Contract(c.market, c.series, c.opened, c.closes, c.trades, None, None, VENUE)
    assert fill(uncut, YES, _at(0.5), 1e6, free).quantity == pytest.approx(200.0)


def test_a_disputed_market_ties_up_cash_until_it_resolves_and_pays_its_venue_s_fee(
    tmp_path: Path,
):
    c = _load(tmp_path)

    def step(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        return [Order(o.market, YES, 0.1) for o in open_], state

    rep = event_replay.replay([c], step, {}, NOW, capital=1000.0)
    bought = (50.0 + 30.0) * (1 - polymarket.REVERT_HAIRCUT)
    paid = 0.6 * 50.0 * (1 - polymarket.REVERT_HAIRCUT) + 0.75 * 30.0 * (
        1 - polymarket.REVERT_HAIRCUT
    )
    fee = VENUES[VENUE].fee
    fees = fee(0.6, 50.0 * (1 - polymarket.REVERT_HAIRCUT), False) + fee(
        0.75, 30.0 * (1 - polymarket.REVERT_HAIRCUT), False
    )
    assert rep.filled == 1 and rep.fees == pytest.approx(fees) and rep.fees > 0
    assert rep.staked == pytest.approx(paid + fees)
    # The position is held from day 2 to day 8, five days past the close on day 3.
    ends = [datetime.fromisoformat(t) for t in rep.times]
    held = [e for e, x in zip(ends, rep.exposures, strict=True) if x > 0]
    assert held[0] == _at(2) and held[-1] == _at(8)
    wealth = 1000.0
    for r in rep.returns:
        wealth *= 1 + r
    assert wealth == pytest.approx(1000.0 - paid - fees + bought)


def test_uma_proposal_is_loaded_causally_and_stops_taker_maker_and_pending_fills(tmp_path: Path):
    store = Store(tmp_path)
    seen = datetime(2026, 6, 1, tzinfo=UTC)
    # Market closes on day 10, but UMA proposes an outcome on day 2 and settles on day 3.
    store.record(SERIES, [Bar(_at(0).isoformat(), {"M": _at(10).timestamp()})], seen)
    store.record(Source(polymarket.DATASET, "M"), [
        _trade(1.5, 0.6, 50.0, True, 0),  # before proposal: taker YES can fill
        _trade(1.6, 0.4, 50.0, False, 0),  # before proposal: maker YES (limit 0.5) can fill
        Bar(_at(2).isoformat(), {polymarket.PROPOSED: 1.0}),
        _trade(2.5, 0.6, 50.0, True, 0),  # after proposal: must not fill
        _trade(2.6, 0.4, 50.0, False, 0),  # after proposal: maker must not fill
        Bar(_at(3).isoformat(), {PAYOUT: 1.0, polymarket.DISPUTED: 0.0}),
    ], seen)  # fmt: skip
    (c,) = event_replay.load(store, [SERIES], NOW, {SERIES: VENUE})
    assert c.proposed == _at(2) and c.trade_end() == _at(2)
    assert event_replay.load(store, [SERIES], _at(1.9), {SERIES: VENUE})[0].proposed is None
    # Causal known(): proposal time is hidden before it occurs and visible at/after it.
    assert c.known(_at(1.9)).proposed is None
    assert c.known(_at(2)).proposed == _at(2)
    # trade_end() stays at closes when proposal is after close.
    late = Contract("L", "S", _at(0), _at(3), (), None, None, VENUE, proposed=_at(4))
    assert late.trade_end() == _at(3)
    # fill() stops at proposed for both taker and maker orders, including a trade at exact proposed.
    free = VENUES["polymarket-geopolitics"].fee
    at_boundary = Contract("B", "S", _at(0), _at(10), (Trade(_at(2), 0.6, 50.0, True),),
                           None, None, VENUE, proposed=_at(2))  # fmt: skip
    assert fill(at_boundary, YES, _at(1), 1e6, free, window=timedelta(days=5)).quantity == 0.0
    taker = fill(c, YES, _at(1), 1e6, free, window=timedelta(days=5))
    assert taker.quantity == pytest.approx(50.0 * (1 - polymarket.REVERT_HAIRCUT))
    assert taker.last == _at(1.5)
    maker = fill(c, YES, _at(1), 1e6, free, limit=0.5, window=timedelta(days=5))
    assert maker.quantity == pytest.approx(50.0 * (1 - polymarket.REVERT_HAIRCUT))
    assert maker.last == _at(1.6)
    assert fill(c, YES, _at(2), 1e6, free, window=timedelta(days=5)).quantity == 0.0

    # Pending orders with until=closes stop filling once proposed passes.
    def buy_pending(at: datetime, open_: Sequence[Contract], params: Mapping[str, Any], state: Any):
        if at == _at(1):
            return [Order(open_[0].market, YES, 1.0, until=open_[0].closes)], state
        return [], state

    rep = event_replay.replay([c], buy_pending, {}, NOW, capital=1000.0)
    assert rep.filled == 1 and rep.oracle_caught is True
    # Only the pre-proposal trade (50 shares minus haircut) filled.
    assert rep.staked == pytest.approx(
        0.6 * 50.0 * (1 - polymarket.REVERT_HAIRCUT)
        + VENUES[VENUE].fee(0.6, 50.0 * (1 - polymarket.REVERT_HAIRCUT), False)
    )
    # Oracle leak check catches a feed that exposes a future proposal time.
    leaked = event_replay.replay([c], buy_pending, {}, NOW, capital=1000.0,
                                 feed=lambda contract, _at: Contract(
                                     contract.market, contract.series, contract.opened,
                                     contract.closes, (), None, None, contract.venue,
                                     contract.haircut, contract.events, contract.proposed,
                                 ))  # fmt: skip
    assert leaked.oracle_caught is False
    # A trade or proposal at the exact decision time is not a future leak.
    same_time = Contract("E", "S", _at(0), _at(10), (Trade(_at(2), 0.5, 1.0, True),),
                         None, None, VENUE, proposed=_at(2))  # fmt: skip
    assert event_replay._leaks([same_time], _at(2)) is False
