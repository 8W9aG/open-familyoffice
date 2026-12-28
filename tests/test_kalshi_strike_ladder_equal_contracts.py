"""Tests for equal-contract Kalshi strike-ladder arbitrage (draw-1228113334)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import (
    kalshi_strike_ladder_equal_contracts as k,
)

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(
    market: str,
    price: float | None,
    *,
    closes_in: float = 10,
    age: float = 1 / 24,
) -> Contract:
    trades = () if price is None else (Trade(AT - timedelta(days=age), price, 5, True),)
    return Contract(
        market,
        "KXCPI",
        AT - timedelta(days=60),
        AT + timedelta(days=closes_in),
        trades,
        None,
        None,
    )


def test_stakes_splits_pair_budget_for_equal_contracts():
    low_s, high_s = k.stakes(0.20, 0.30, 0.04) or (0.0, 0.0)
    assert low_s == pytest.approx(0.04 * 0.20 / 0.90)
    assert high_s == pytest.approx(0.04 * 0.70 / 0.90)
    assert low_s + high_s == pytest.approx(0.04)
    # Equal contracts: dollars spent divided by leg price match on both legs.
    assert low_s / 0.20 == pytest.approx(high_s / 0.70)


def test_stakes_rejects_non_positive_leg_prices():
    assert k.stakes(0.0, 0.20, 0.04) is None
    assert k.stakes(-0.01, 0.20, 0.04) is None
    assert k.stakes(0.20, 1.0, 0.04) is None
    assert k.stakes(0.20, 1.05, 0.04) is None


def test_step_sizes_asymmetric_pair_for_equal_contracts_and_keeps_state():
    open_ = [
        _contract("KXCPI-25JAN-T0.2", 0.20),
        _contract("KXCPI-25JAN-T0.3", 0.30),
        _contract("KXPAYROLLS-25JAN-T100000", 0.70),
        _contract("KXPAYROLLS-25JAN-T150000", 0.60),
    ]
    orders, state = k.step(AT, open_, {"pair_stake": 0.06}, "kept")
    assert state == "kept"
    assert len(orders) == 2
    assert orders[0].market == "KXCPI-25JAN-T0.2"
    assert orders[0].side == YES
    assert orders[0].stake == pytest.approx(0.06 * 0.20 / 0.90)
    assert orders[1].market == "KXCPI-25JAN-T0.3"
    assert orders[1].side == NO
    assert orders[1].stake == pytest.approx(0.06 * 0.70 / 0.90)


def test_step_uses_default_pair_stake_and_forwards_parent_filters():
    open_ = [
        _contract("KXCPI-25JAN-T0.2", 0.40),
        _contract("KXCPI-25JAN-T0.3", 0.45),
    ]
    orders, _ = k.step(AT, open_, {})
    assert orders == [
        Order("KXCPI-25JAN-T0.2", YES, pytest.approx(k.PAIR_STAKE * 0.40 / 0.95)),
        Order("KXCPI-25JAN-T0.3", NO, pytest.approx(k.PAIR_STAKE * 0.55 / 0.95)),
    ]
    # Gap filter forwarded to parent.
    assert k.step(AT, open_, {"gap": 0.10})[0] == []


def test_step_skips_boundary_price_pair_and_keeps_later_valid_event():
    open_ = [
        _contract("KXCPI-25JAN-T0.1", None),
        _contract("KXCPI-25JAN-T0.2", 0.0),
        _contract("KXCPI-25JAN-T0.3", 0.10),
        _contract("KXPAYROLLS-25JAN-T0", 0.30),
        _contract("KXPAYROLLS-25JAN-T50000", 0.40),
    ]
    orders, _ = k.step(AT, open_, {})
    assert [(o.market, o.side) for o in orders] == [
        ("KXPAYROLLS-25JAN-T0", YES),
        ("KXPAYROLLS-25JAN-T50000", NO),
    ]
    assert orders[0].stake == pytest.approx(k.PAIR_STAKE * 0.30 / 0.90)
    assert orders[1].stake == pytest.approx(k.PAIR_STAKE * 0.60 / 0.90)


def test_step_emits_orders_for_multiple_crossed_events():
    open_ = [
        _contract("KXCPI-25JAN-T0.2", 0.20),
        _contract("KXCPI-25JAN-T0.3", 0.30),
        _contract("KXPAYROLLS-25JAN-T0", 0.30),
        _contract("KXPAYROLLS-25JAN-T50000", 0.40),
    ]
    orders, _ = k.step(AT, open_, {})
    assert [(o.market, o.side) for o in orders] == [
        ("KXCPI-25JAN-T0.2", YES),
        ("KXCPI-25JAN-T0.3", NO),
        ("KXPAYROLLS-25JAN-T0", YES),
        ("KXPAYROLLS-25JAN-T50000", NO),
    ]
