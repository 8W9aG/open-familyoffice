"""Tests for the Kalshi Fed long-dated favourites strategy's daily choice (draw-1203120118)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies import kalshi_fed_long_dated_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, price: float | None, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXFED", AT - timedelta(days=200), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_orders_favourites_inside_the_window_only():
    open_ = [
        _contract("TOO-NEAR-FIRST", 0.8, 10),  # skipped, and the markets after it still read
        _contract("YES-IN", 0.8, 60),
        _contract("NO-NEAR-EDGE", 0.2, 30),  # exactly 30 days before its close
        _contract("YES-FAR-EDGE", 0.95, 120),  # exactly 120 days before its close
        _contract("TOO-NEAR", 0.8, 29.5),
        _contract("TOO-FAR", 0.8, 120.5),
        _contract("COIN", 0.5, 60),
        _contract("NO-TRADE", None, 60),
    ]
    orders, state = k.step(AT, open_, {"min_days": 30, "max_days": 120, "low": 0.75,
                                       "high": 0.95, "stake": 0.02}, "kept")  # fmt: skip
    assert orders == [Order("YES-IN", YES, 0.02), Order("NO-NEAR-EDGE", NO, 0.02),
                      Order("YES-FAR-EDGE", YES, 0.02)]  # fmt: skip
    assert state == "kept"


def test_step_uses_the_defaults_and_reads_the_last_trade():
    late = Trade(AT - timedelta(minutes=5), 0.6, 5, True)
    c = _contract("M", 0.9, 60)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert k.step(AT, [moved], {})[0] == []  # its last price, 0.6, is no favourite
    assert k.step(AT, [c], {})[0] == [Order("M", YES, k.STAKE)]
    assert k.step(AT, [_contract("N", 0.9, k.MIN_DAYS - 1)], {})[0] == []
    assert k.step(AT, [_contract("F", 0.9, k.MAX_DAYS + 1)], {})[0] == []
    assert k.step(AT, [_contract("H", 0.96, 60)], {})[0] == []
    assert k.step(AT, [_contract("L", 0.74, 60)], {})[0] == []
    assert k.step(AT, [_contract("B", k.LOW, 60)], {})[0] == [Order("B", YES, k.STAKE)]
    assert k.step(AT, [_contract("T", k.HIGH, 60)], {})[0] == [Order("T", YES, k.STAKE)]


def test_step_reads_its_window_and_stake_from_the_parameters():
    params = {"min_days": 5, "max_days": 10, "stake": 0.05}
    assert k.step(AT, [_contract("FAR", 0.9, 60)], params)[0] == []
    assert k.step(AT, [_contract("NEAR", 0.9, 4)], params)[0] == []
    assert k.step(AT, [_contract("IN", 0.9, 7)], params)[0] == [Order("IN", YES, 0.05)]
    assert k.step(AT, [_contract("BAND", 0.9, 60)], {"low": 0.91})[0] == []
    assert k.step(AT, [_contract("TOP", 0.9, 60)], {"high": 0.89})[0] == []
