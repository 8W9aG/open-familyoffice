"""Tests for the maker's fade of a one-hour Kalshi jump (draw-1208185118)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_jump_fade_maker as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, *prices: float, closes_in: float = 20) -> Contract:
    """A contract whose last yes trade was 30 minutes ago, and each earlier one an hour before."""
    n = len(prices)
    trades = tuple(
        Trade(AT - timedelta(hours=n - 1 - i, minutes=30), p, 100, True)
        for i, p in enumerate(prices)
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_rests_a_bid_for_the_side_that_fell_for_a_day_by_default():
    open_ = [
        _contract("NO-TRADES"),
        _contract("FELL", 0.70, 0.60),
        _contract("ROSE", 0.30, 0.45),
        _contract("SMALL", 0.50, 0.41),
        _contract("TOO-CHEAP", 0.30, 0.14),
        _contract("FAR", 0.70, 0.60, closes_in=30.1),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    until = AT + timedelta(hours=24)
    assert orders == [
        Order("FELL", YES, 0.05, limit=0.60, until=until),
        Order("ROSE", NO, 0.05, limit=0.55, until=until),
    ]
    assert state == "kept"


def test_step_reads_overrides_and_rounds_the_limit_to_the_cent():
    open_ = [_contract("FELL", 0.90, 0.70, 0.6449)]
    orders, _ = k.step(AT, open_, {"move": 0.05, "stake": 0.03, "rest": 6})
    assert orders == [Order("FELL", YES, 0.03, limit=0.64, until=AT + timedelta(hours=6))]
