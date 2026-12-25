"""Tests for the Kalshi Fed favourites maker strategy (draw-1203140543)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.strategies.kalshi.macro import kalshi_fed_favourites_maker as maker

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "kalshi-fed-favourites-maker"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price else ()
    return Contract(market, "KXFED", AT - timedelta(days=200), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_revision_bids_the_familys_favourites_at_their_last_price():
    unit = units.load().strategies[ID]
    assert step_for(unit) is maker.step
    assert unit.family == "kalshi-fed-far-favourites"
    open_ = [
        _contract("YES-SIDE", 0.9, 110),
        _contract("NO-SIDE", 0.24, 60),
        _contract("NO-TRADE", 0.0, 60),
        _contract("TOO-FAR", 0.9, 121),
    ]
    orders, state = maker.step(AT, open_, unit.parameters, "kept")
    assert state == "kept"
    assert orders == [Order("YES-SIDE", YES, 0.02, 0.9), Order("NO-SIDE", NO, 0.02, 0.76)]
    assert orders[1].limit == pytest.approx(0.76)
