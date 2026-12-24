"""Tests for the Kalshi momentum strategy's daily choice (draw-1203120245)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_momentum as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, before: float | None, now: float | None, *, closes_in: float = 10,
              before_age: float = 8, now_age: float = 1 / 24) -> Contract:  # fmt: skip
    trades = []
    if before is not None:
        trades.append(Trade(AT - timedelta(days=before_age), before, 5, True))
    if now is not None:
        trades.append(Trade(AT - timedelta(days=now_age), now, 5, True))
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    tuple(trades), None, None)  # fmt: skip


def test_side_follows_a_large_move_up_to_the_cap():
    assert k.side(0.65, 0.50, 0.15, 0.85) == YES
    assert k.side(0.64, 0.50, 0.15, 0.85) is None
    assert k.side(0.85, 0.50, 0.15, 0.85) == YES
    assert k.side(0.86, 0.50, 0.15, 0.85) is None
    assert k.side(0.35, 0.50, 0.15, 0.85) == NO
    assert k.side(0.36, 0.50, 0.15, 0.85) is None
    assert k.side(0.15, 0.50, 0.15, 0.85) == NO
    assert k.side(0.14, 0.50, 0.15, 0.85) is None
    assert k.side(0.50, 0.50, 0.0, 0.85) == YES


def test_side_rounds_the_move_and_the_no_price_to_the_cent():
    assert k.side(0.646, 0.50, 0.15, 0.85) == YES
    assert k.side(0.146, 0.50, 0.15, 0.85) == NO


def test_step_orders_the_side_of_each_large_move_by_default():
    open_ = [
        _contract("UP", 0.40, 0.60),
        _contract("DOWN", 0.60, 0.40),
        _contract("FLAT", 0.50, 0.55),
        _contract("FAR", 0.40, 0.60, closes_in=30.1),
        _contract("LAST-DAY-OF-WINDOW", 0.40, 0.60, closes_in=30),
        _contract("STALE", 0.40, 0.60, now_age=1.1),
        _contract("JUST-FRESH", 0.40, 0.60, now_age=1),
        _contract("NO-TRADE", None, None),
        _contract("TOO-NEW", None, 0.60),
        _contract("WITHIN-LOOKBACK", 0.40, 0.60, before_age=6.9),
        _contract("AT-LOOKBACK", 0.40, 0.60, before_age=7),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("UP", YES, k.STAKE),
        Order("DOWN", NO, k.STAKE),
        Order("LAST-DAY-OF-WINDOW", YES, k.STAKE),
        Order("JUST-FRESH", YES, k.STAKE),
        Order("AT-LOOKBACK", YES, k.STAKE),
    ]
    assert state == "kept"


def test_step_reads_the_last_trade_at_the_start_of_the_lookback():
    c = _contract("M", 0.40, 0.60)
    later = Trade(AT - timedelta(days=7.5), 0.55, 5, True)
    trades = (c.trades[0], later, c.trades[1])
    moved = Contract(c.market, c.series, c.opened, c.closes, trades, None, None)
    assert k.step(AT, [moved], {})[0] == []


def test_step_reads_its_parameters():
    params = {"days_to_close": 5, "lookback": 2, "fresh": 0.5, "move": 0.3, "cap": 0.9,
              "stake": 0.05}  # fmt: skip
    hit = _contract("IN", 0.50, 0.88, closes_in=5, before_age=2, now_age=0.5)
    assert k.step(AT, [hit], params)[0] == [Order("IN", YES, 0.05)]
    assert k.step(AT, [_contract("FAR", 0.50, 0.85, closes_in=5.1, before_age=2)], params)[0] == []
    assert k.step(AT, [_contract("OLD", 0.50, 0.85, closes_in=5, before_age=2,
                                 now_age=0.6)], params)[0] == []  # fmt: skip
    assert k.step(AT, [_contract("NEW", 0.50, 0.85, closes_in=5, before_age=1.9)], params)[0] == []
    assert k.step(AT, [_contract("SMALL", 0.60, 0.85, closes_in=5, before_age=2)], params)[0] == []
    assert k.step(AT, [_contract("DEAR", 0.50, 0.91, closes_in=5, before_age=2)], params)[0] == []


def test_step_reads_the_price_now_from_the_last_trade():
    c = _contract("M", 0.40, 0.60)
    middle = Trade(AT - timedelta(days=3), 0.40, 5, True)
    trades = (c.trades[0], middle, c.trades[1])
    moved = Contract(c.market, c.series, c.opened, c.closes, trades, None, None)
    assert k.step(AT, [moved], {})[0] == [Order("M", YES, k.STAKE)]
