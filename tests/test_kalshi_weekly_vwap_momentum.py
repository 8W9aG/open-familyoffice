"""Tests for the Kalshi weekly momentum on volume-weighted prices (draw-1204073748)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_weekly_vwap_momentum as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _trade(age: float, price: float, size: float = 100) -> Trade:
    return Trade(AT - timedelta(days=age), price, size, True)


def _contract(market: str, trades: list[Trade], *, closes_in: float = 10) -> Contract:
    trades = sorted(trades, key=lambda t: t.time)
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_step_follows_each_large_weekly_move_on_enough_volume_by_default():
    open_ = [
        _contract("UP", [_trade(10, 0.40), _trade(3, 0.60)]),
        _contract("DOWN", [_trade(10, 0.60), _trade(3, 0.40)]),
        _contract("UP-TO-CAP", [_trade(10, 0.70), _trade(3, 0.85)]),
        _contract("DOWN-TO-FLOOR", [_trade(10, 0.30), _trade(3, 0.15)]),
        _contract("SMALL", [_trade(10, 0.50), _trade(3, 0.64)]),
        # One small print makes the last trade's move, but not the week's.
        _contract("ONE-PRINT", [_trade(10, 0.40), _trade(3, 0.40), _trade(0.1, 0.70, 5)]),
        _contract("THIN-NOW", [_trade(10, 0.40), _trade(3, 0.60, 99)]),
        _contract("THIN-BEFORE", [_trade(10, 0.40, 99), _trade(3, 0.60)]),
        _contract("BOUNDARY-IS-BEFORE", [_trade(7, 0.40), _trade(3, 0.60)]),
        _contract("TOO-OLD", [_trade(14, 0.40), _trade(3, 0.60)]),
        _contract("ABOVE-CAP", [_trade(10, 0.60), _trade(3, 0.90)]),
        _contract("BELOW-FLOOR", [_trade(10, 0.40), _trade(3, 0.10)]),
        _contract("FAR", [_trade(10, 0.40), _trade(3, 0.60)], closes_in=30.1),
        _contract("LAST-DAY-OF-WINDOW", [_trade(10, 0.40), _trade(3, 0.60)], closes_in=30),
        _contract("NO-TRADE", []),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("UP", YES, k.STAKE),
        Order("DOWN", NO, k.STAKE),
        Order("UP-TO-CAP", YES, k.STAKE),
        Order("DOWN-TO-FLOOR", NO, k.STAKE),
        Order("BOUNDARY-IS-BEFORE", YES, k.STAKE),
        Order("LAST-DAY-OF-WINDOW", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_each_parameter():
    open_ = [_contract("UP", [_trade(3, 0.40, 10), _trade(1, 0.55, 10)], closes_in=50)]
    params = {"days_to_close": 60, "lookback": 2, "min_contracts": 10, "move": 0.15,
              "cap": 0.90, "stake": 0.05}  # fmt: skip
    assert k.step(AT, open_, params) == ([Order("UP", YES, 0.05)], None)
    assert k.step(AT, open_, {**params, "min_contracts": 11}) == ([], None)
    assert k.step(AT, open_, {**params, "move": 0.16}) == ([], None)
    assert k.step(AT, open_, {**params, "cap": 0.54}) == ([], None)
    assert k.step(AT, open_, {**params, "days_to_close": 49}) == ([], None)
    assert k.step(AT, open_, {**params, "lookback": 1}) == ([], None)
