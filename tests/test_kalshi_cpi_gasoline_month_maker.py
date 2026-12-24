"""Tests for the Kalshi CPI maker bids after a gasoline-backed move (draw-1216014128)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_gasoline_month_momentum as taker
from open_familyoffice.strategies.kalshi.trading import kalshi_cpi_gasoline_month_maker as k

AT = datetime(2025, 3, 20, tzinfo=UTC)


def _year(year: int, feb: float, mar: float) -> list[Bar]:
    return [Bar(f"{year}-02-03T00:00:00+00:00", {"value": feb}),
            Bar(f"{year}-03-03T00:00:00+00:00", {"value": mar})]  # fmt: skip


def _params(now: float) -> dict:
    """2024's March rose by 1%, and 2025's March by ``now`` over February."""
    bars = [*_year(2024, 2.0, 2.02), *_year(2025, 4.0, 4.0 * (1 + now))]
    return {SIGNALS: {taker.GASOLINE: bars}}


def _contract(market: str, before: float, now: float) -> Contract:
    trades = (Trade(AT - timedelta(days=8), before, 5, True),
              Trade(AT - timedelta(hours=1), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                    trades, None, None)  # fmt: skip


def test_step_bids_each_order_at_its_side_of_the_last_trade():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.62), _contract("KXCPI-25MAR-T0.4", 0.60, 0.38)]
    orders, state = k.step(AT, open_, _params(0.03), "kept")
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, taker.STAKE, limit=0.62)]
    assert state == "kept"
    orders, _ = k.step(AT, open_, _params(0.0), None)
    assert orders == [Order("KXCPI-25MAR-T0.4", NO, taker.STAKE, limit=pytest.approx(0.62))]


def test_step_bids_nothing_when_the_taker_rule_orders_nothing():
    open_ = [Contract("KXCPI-25MAR-T0.7", "KXCPI", AT, AT + timedelta(days=5), (), None, None),
             _contract("KXCPI-25MAR-T0.3", 0.50, 0.55)]  # fmt: skip
    assert k.step(AT, open_, _params(0.03)) == ([], None)


def test_step_bids_at_the_last_of_several_trades():
    two = _contract("KXCPI-25MAR-T0.3", 0.40, 0.60)
    three = Contract(two.market, two.series, two.opened, two.closes,
                     (*two.trades, Trade(AT - timedelta(minutes=30), 0.64, 5, True)),
                     None, None)  # fmt: skip
    orders, _ = k.step(AT, [three], _params(0.03))
    assert orders == [Order("KXCPI-25MAR-T0.3", YES, taker.STAKE, limit=0.64)]
