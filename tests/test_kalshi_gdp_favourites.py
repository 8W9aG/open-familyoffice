"""Tests for the Kalshi GDP favourites strategy (draw-1203183316)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_gdp_favourites as k

AT = datetime(2025, 7, 10, tzinfo=UTC)
UNIT = "kalshi-gdp-favourites"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXGDP", AT - timedelta(days=80), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_step_with_the_specs_parameters_buys_favourites_from_85c_in_the_last_21_days():
    params = units.load().strategies[UNIT].parameters
    open_ = [
        _contract("YES-AT-85", 0.85, 10),
        _contract("NO-AT-15", 0.15, 10),
        _contract("BELOW-BAND", 0.84, 10),
        _contract("ABOVE-BAND", 0.98, 10),
        _contract("TOO-FAR", 0.90, 21.1),
        _contract("LAST-DAY-OF-WINDOW", 0.90, 21),
    ]
    orders, _ = k.step(AT, open_, params)
    assert orders == [
        Order("YES-AT-85", YES, 0.05),
        Order("NO-AT-15", NO, 0.05),
        Order("LAST-DAY-OF-WINDOW", YES, 0.05),
    ]
