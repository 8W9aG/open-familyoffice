"""Tests for the Kalshi macro favourites strategy's daily choice (draw-1203105520)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, price: float | None, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXCPI", AT - timedelta(days=20), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_side_takes_the_favourite_inside_the_bands():
    assert k.side(0.85, 0.85, 0.97) == YES
    assert k.side(0.97, 0.85, 0.97) == YES
    assert k.side(0.98, 0.85, 0.97) is None
    assert k.side(0.15, 0.85, 0.97) == NO
    assert k.side(0.03, 0.85, 0.97) == NO
    assert k.side(0.02, 0.85, 0.97) is None
    assert k.side(0.5, 0.85, 0.97) is None


def test_step_orders_favourites_in_their_last_week_only():
    open_ = [
        _contract("YES-SOON", 0.9, 3),
        _contract("NO-SOON", 0.1, 7),  # exactly a week before its close
        _contract("YES-LATER", 0.9, 7.5),
        _contract("COIN", 0.5, 3),
        _contract("NO-TRADE", None, 3),
    ]
    orders, state = k.step(AT, open_, {"days_to_close": 7, "low": 0.85, "high": 0.97,
                                       "stake": 0.02}, "kept")  # fmt: skip
    assert orders == [Order("YES-SOON", YES, 0.02), Order("NO-SOON", NO, 0.02)]
    assert state == "kept"


def test_step_uses_the_defaults_and_reads_the_last_trade():
    late = Trade(AT - timedelta(minutes=5), 0.6, 5, True)
    c = _contract("M", 0.9, 2)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert k.step(AT, [moved], {})[0] == []  # its last price, 0.6, is no favourite
    assert k.step(AT, [c], {})[0] == [Order("M", YES, k.STAKE)]
    assert k.step(AT, [_contract("W", 0.9, k.DAYS_TO_CLOSE + 1)], {})[0] == []
    assert k.step(AT, [_contract("H", 0.98, 2)], {})[0] == []
    assert k.step(AT, [_contract("L", 0.84, 2)], {})[0] == []


def test_step_reads_its_window_and_stake_from_the_parameters():
    params = {"days_to_close": 2, "stake": 0.05}
    assert k.step(AT, [_contract("FAR", 0.9, 3)], params)[0] == []
    assert k.step(AT, [_contract("NEAR", 0.9, 1)], params)[0] == [Order("NEAR", YES, 0.05)]
