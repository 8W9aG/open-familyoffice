"""Tests for the Kalshi daily reversal on volume-weighted prices (draw-1203190440)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_daily_vwap_reversal as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _trade(age: float, price: float, size: float = 100) -> Trade:
    return Trade(AT - timedelta(days=age), price, size, True)


def _contract(market: str, trades: list[Trade], *, closes_in: float = 10) -> Contract:
    trades = sorted(trades, key=lambda t: t.time)
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_vwap_weights_each_price_by_its_size():
    trades = [_trade(0.5, 0.40, 30), _trade(0.25, 0.60, 70)]
    assert k.vwap(trades, AT - timedelta(days=1), AT, 100) == pytest.approx(0.54)


def test_vwap_reads_only_the_span_and_needs_the_least_contracts():
    trades = [_trade(1, 0.90, 500), _trade(0.5, 0.40, 60), _trade(0, 0.60, 40)]
    # The trade at the start is out; the trade at the end is in.
    assert k.vwap(trades, AT - timedelta(days=1), AT, 100) == pytest.approx(0.48)
    assert k.vwap(trades, AT - timedelta(days=1), AT, 101) is None


def test_vwap_of_an_empty_span_is_none_when_contracts_are_needed():
    assert k.vwap([], AT - timedelta(days=1), AT, 1) is None


def test_step_fades_each_large_move_on_enough_volume_by_default():
    open_ = [
        _contract("UP", [_trade(1.5, 0.40), _trade(0.5, 0.60)]),
        _contract("DOWN", [_trade(1.5, 0.60), _trade(0.5, 0.40)]),
        _contract("FLAT", [_trade(1.5, 0.50), _trade(0.5, 0.59)]),
        # One small print makes the last trade's move, but not the day's.
        _contract("ONE-PRINT", [_trade(1.5, 0.40), _trade(0.5, 0.40), _trade(0.1, 0.70, 5)]),
        _contract("THIN-NOW", [_trade(1.5, 0.40), _trade(0.5, 0.60, 99)]),
        _contract("THIN-BEFORE", [_trade(1.5, 0.40, 99), _trade(0.5, 0.60)]),
        _contract("BOUNDARY-IS-BEFORE", [_trade(1, 0.40), _trade(0.5, 0.60)]),
        _contract("TOO-OLD", [_trade(2, 0.40), _trade(0.5, 0.60)]),
        _contract("OUT-OF-BAND", [_trade(1.5, 0.60), _trade(0.5, 0.90)]),
        _contract("FAR", [_trade(1.5, 0.40), _trade(0.5, 0.60)], closes_in=30.1),
        _contract("LAST-DAY-OF-WINDOW", [_trade(1.5, 0.40), _trade(0.5, 0.60)], closes_in=30),
        _contract("NO-TRADE", []),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("UP", NO, k.STAKE),
        Order("DOWN", YES, k.STAKE),
        Order("BOUNDARY-IS-BEFORE", NO, k.STAKE),
        Order("LAST-DAY-OF-WINDOW", NO, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_each_parameter():
    open_ = [_contract("UP", [_trade(3, 0.40, 10), _trade(1, 0.55, 10)], closes_in=50)]
    params = {"days_to_close": 60, "lookback": 2, "min_contracts": 10, "move": 0.15,
              "cap": 0.90, "stake": 0.05}  # fmt: skip
    assert k.step(AT, open_, params) == ([Order("UP", NO, 0.05)], None)
    assert k.step(AT, open_, {**params, "min_contracts": 11}) == ([], None)
    assert k.step(AT, open_, {**params, "move": 0.16}) == ([], None)
    assert k.step(AT, open_, {**params, "cap": 0.54}) == ([], None)
    assert k.step(AT, open_, {**params, "days_to_close": 49}) == ([], None)
    assert k.step(AT, open_, {**params, "lookback": 1}) == ([], None)
