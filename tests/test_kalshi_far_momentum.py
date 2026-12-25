"""Tests for the Kalshi far momentum strategy's daily choice (draw-1204073825)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_far_momentum as k
from open_familyoffice.strategies.kalshi.trading.kalshi_momentum import STAKE

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, before: float, now: float, closes_in: float, *,
              before_age: float = 28, now_age: float = 1) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=before_age), before, 5, True),
              Trade(AT - timedelta(days=now_age), now, 5, True))  # fmt: skip
    return Contract(market, "KXGDP", AT - timedelta(days=200), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_follows_a_month_of_moves_from_100_to_30_days_out_by_default():
    open_ = [
        _contract("SOON", 0.40, 0.60, 29.9),
        _contract("NEAREST", 0.40, 0.60, 30),
        _contract("FARTHEST", 0.60, 0.40, 100),
        _contract("BEYOND", 0.40, 0.60, 100.1),
        _contract("WITHIN-LOOKBACK", 0.40, 0.60, 60, before_age=27.9),
        _contract("JUST-FRESH", 0.40, 0.60, 60, now_age=3),
        _contract("STALE", 0.40, 0.60, 60, now_age=3.1),
        _contract("SMALL", 0.50, 0.64, 60),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("NEAREST", YES, STAKE),
        Order("FARTHEST", NO, STAKE),
        Order("JUST-FRESH", YES, STAKE),
    ]
    assert state == "kept"


def test_step_reads_its_window_from_the_parameters():
    params = {"min_days_to_close": 2, "days_to_close": 5, "stake": 0.05}
    assert k.step(AT, [_contract("NEAR", 0.40, 0.60, 1.9)], params)[0] == []
    assert k.step(AT, [_contract("IN", 0.40, 0.60, 2)], params)[0] == [Order("IN", YES, 0.05)]
    assert k.step(AT, [_contract("FAR", 0.40, 0.60, 5.1)], params)[0] == []
