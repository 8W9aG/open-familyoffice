"""Tests for the Kalshi Fed long-dated favourites strategy (draw-1203120118)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.strategies.kalshi.macro import kalshi_fed_far_favourites as far

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "kalshi-fed-long-dated-favourites"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=200), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_revision_replays_the_far_favourites_step_with_its_own_parameters():
    unit = units.load().strategies[ID]
    assert step_for(unit) is far.step
    assert unit.family == "kalshi-fed-far-favourites"
    open_ = [
        _contract("WIDER-WINDOW", 0.9, 110),  # past the family's first window of 100 days
        _contract("WIDER-BAND", 0.24, 60),  # no at 76c, under the first band's 80c
        _contract("TOO-FAR", 0.9, 121),
        _contract("TOO-CHEAP", 0.74, 60),
    ]
    orders, _ = far.step(AT, open_, unit.parameters)
    assert orders == [Order("WIDER-WINDOW", YES, 0.02), Order("WIDER-BAND", NO, 0.02)]
