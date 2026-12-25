"""Tests for the Kalshi Fed far favourites strategy's daily choice (draw-1203114317)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_fed_far_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, price: float | None, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXFED", AT - timedelta(days=200), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_orders_favourites_from_100_to_30_days_out_by_default():
    open_ = [
        _contract("SOON", 0.9, 29.9),
        _contract("NEAREST", 0.9, 30),
        _contract("FARTHEST", 0.1, 100),
        _contract("BEYOND", 0.9, 100.1),
        _contract("COIN", 0.5, 60),
        _contract("NO-TRADE", None, 60),
        _contract("HIGH", 0.95, 60),
        _contract("ABOVE", 0.96, 60),
        _contract("LOW", 0.80, 60),
        _contract("BELOW", 0.79, 60),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("NEAREST", YES, k.STAKE),
        Order("FARTHEST", NO, k.STAKE),
        Order("HIGH", YES, k.STAKE),
        Order("LOW", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_the_last_trade():
    c = _contract("M", 0.9, 60)
    late = Trade(AT - timedelta(minutes=5), 0.6, 5, True)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert k.step(AT, [moved], {})[0] == []


def test_step_reads_its_window_band_and_stake_from_the_parameters():
    params = {"min_days_to_close": 2, "days_to_close": 5, "low": 0.6, "high": 0.7, "stake": 0.05}
    assert k.step(AT, [_contract("NEAR", 0.65, 1.9)], params)[0] == []
    assert k.step(AT, [_contract("IN", 0.65, 2)], params)[0] == [Order("IN", YES, 0.05)]
    assert k.step(AT, [_contract("FAR", 0.65, 5.1)], params)[0] == []
    assert k.step(AT, [_contract("DEAR", 0.9, 3)], params)[0] == []
