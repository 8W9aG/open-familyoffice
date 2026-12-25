"""Tests for the Kalshi ladder maker arbitrage strategy's daily bids (draw-1210171933)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi import kalshi_ladder_maker_arbitrage as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
PARAMS = {"days_to_close": 92, "fresh": 3, "gap": 0.05, "stake": 0.02}


def _contract(market: str, prices: tuple[float, ...]) -> Contract:
    trades = tuple(
        Trade(AT - timedelta(days=1, hours=len(prices) - i), p, 10, True)
        for i, p in enumerate(prices)
    )
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=30),
                    trades, None, None)  # fmt: skip


def test_step_bids_each_leg_at_its_side_of_the_last_trade():
    open_ = [
        _contract("CPI-T0.2", (0.70, 0.40)),  # the last trade, 0.40, is read
        _contract("CPI-T0.3", (0.30, 0.55)),
        _contract("CPI-T0.4", ()),  # no trade, so no order
    ]
    orders, state = k.step(AT, open_, PARAMS, "kept")
    assert orders == [
        Order("CPI-T0.2", YES, 0.02, limit=0.40),
        Order("CPI-T0.3", NO, 0.02, limit=pytest.approx(0.45)),
    ]
    assert state == "kept"


def test_step_bids_nothing_on_a_ladder_in_order():
    open_ = [_contract("CPI-T0.2", (0.60,)), _contract("CPI-T0.3", (0.40,))]
    assert k.step(AT, open_, PARAMS) == ([], None)
