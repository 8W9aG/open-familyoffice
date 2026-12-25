"""Tests for the Kalshi GDP favourites maker strategy (draw-1203225111)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.macro import kalshi_gdp_favourites_maker as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-gdp-favourites-maker"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXGDP", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_step_with_the_specs_parameters_bids_at_the_last_price_in_the_last_three_weeks():
    params = units.load().strategies[UNIT].parameters
    open_ = [
        _contract("YES-AT-85", 0.85, 3),
        _contract("NO-AT-15", 0.15, 3),
        _contract("BELOW-BAND", 0.84, 3),
        _contract("ABOVE-BAND", 0.98, 3),
        _contract("TOO-FAR", 0.90, 21.1),
        _contract("LAST-DAY-OF-WINDOW", 0.90, 21),
    ]
    orders, _ = k.step(AT, open_, params)
    assert orders == [
        Order("YES-AT-85", YES, 0.05, limit=0.85),
        Order("NO-AT-15", NO, 0.05, limit=0.85),
        Order("LAST-DAY-OF-WINDOW", YES, 0.05, limit=0.90),
    ]
