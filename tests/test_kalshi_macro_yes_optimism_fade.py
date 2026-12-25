"""Tests for the Kalshi macro YES-optimism fade's daily choice (draw-1203191842)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_yes_optimism_fade as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, price: float | None, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_buys_no_inside_the_band_and_window_only():
    open_ = [
        _contract("LOW-EDGE", 0.30, 3),
        _contract("HIGH-EDGE", 0.70, 30),  # exactly 30 days before its close
        _contract("MID", 0.5, 10),
        _contract("BELOW", 0.29, 3),
        _contract("ABOVE", 0.71, 3),
        _contract("LATER", 0.5, 30.5),
        _contract("NO-TRADE", None, 3),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [Order("LOW-EDGE", NO, k.STAKE), Order("HIGH-EDGE", NO, k.STAKE),
                      Order("MID", NO, k.STAKE)]  # fmt: skip
    assert state == "kept"


def test_step_reads_the_last_trade():
    c = _contract("M", 0.5, 2)
    late = Trade(AT - timedelta(minutes=5), 0.9, 5, True)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert k.step(AT, [moved], {})[0] == []


def test_step_reads_each_market_after_one_that_it_skips():
    open_ = [_contract("LATER", 0.5, 31), _contract("NO-TRADE", None, 3),
             _contract("MID", 0.5, 3)]  # fmt: skip
    assert k.step(AT, open_, {})[0] == [Order("MID", NO, k.STAKE)]


def test_step_reads_its_band_window_and_stake_from_the_parameters():
    params = {"days_to_close": 2, "low": 0.4, "high": 0.6, "stake": 0.05}
    assert k.step(AT, [_contract("FAR", 0.5, 3)], params)[0] == []
    assert k.step(AT, [_contract("CHEAP", 0.35, 1)], params)[0] == []
    assert k.step(AT, [_contract("DEAR", 0.65, 1)], params)[0] == []
    assert k.step(AT, [_contract("NEAR", 0.5, 1)], params)[0] == [Order("NEAR", NO, 0.05)]
