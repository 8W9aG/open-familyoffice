"""Tests for the Kalshi dip buy between releases (draw-1203192611)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_hourly_dip_buy as parent
from open_familyoffice.strategies.kalshi.trading import kalshi_quiet_dip_buy as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, closes_in: float) -> Contract:
    """A contract whose yes side last traded at its five-day low, 40c."""
    trades = (
        Trade(AT - timedelta(days=2), 0.50, 100, True),
        Trade(AT - timedelta(minutes=30), 0.40, 100, False),
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_step_buys_the_dip_only_from_min_days_to_days_to_close_by_default():
    open_ = [
        _contract("LAST-WEEK", 6.9),
        _contract("ON-MIN-DAYS", 7),
        _contract("BETWEEN", 20),
        _contract("ON-DAYS-TO-CLOSE", 30),
        _contract("FAR", 30.1),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("ON-MIN-DAYS", YES, parent.STAKE),
        Order("BETWEEN", YES, parent.STAKE),
        Order("ON-DAYS-TO-CLOSE", YES, parent.STAKE),
    ]
    assert state == "kept"


def test_step_reads_min_days_and_the_parent_parameters():
    open_ = [_contract("NEAR", 2), _contract("MID", 10)]
    orders, _ = k.step(AT, open_, {"min_days": 1, "days_to_close": 5, "stake": 0.05})
    assert orders == [Order("NEAR", YES, 0.05)]
