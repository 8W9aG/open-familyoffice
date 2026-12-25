"""Tests for the Kalshi Fed blackout deep favourites strategy (draw-1204083605)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_fed_blackout_deep_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-fed-blackout-deep-favourites"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_step_with_the_specs_parameters_buys_favourites_up_to_99c():
    params = units.load().strategies[UNIT].parameters
    open_ = [
        _contract("YES-AT-80", 0.80, 3),
        _contract("YES-AT-99", 0.99, 3),
        _contract("NO-AT-1", 0.01, 9),
        _contract("NO-AT-20", 0.20, 9),
        _contract("BELOW-BAND", 0.79, 3),
        _contract("CERTAIN", 1.00, 3),
        _contract("TOO-FAR", 0.98, 11.1),
    ]
    orders, _ = k.step(AT, open_, params)
    assert orders == [
        Order("YES-AT-80", YES, 0.10),
        Order("YES-AT-99", YES, 0.10),
        Order("NO-AT-1", NO, 0.10),
        Order("NO-AT-20", NO, 0.10),
    ]
