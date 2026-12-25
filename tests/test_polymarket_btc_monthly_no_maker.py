"""Tests for the Polymarket monthly Bitcoin no maker strategy (draw-1204162651)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.strategies.polymarket.trading import polymarket_btc_monthly_no_maker as maker

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "polymarket-btc-monthly-no-maker"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price else ()
    return Contract(market, "bitcoin-hit-price-monthly", AT - timedelta(days=20),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def test_the_revision_bids_for_no_at_its_last_price_in_the_band():
    unit = units.load().strategies[ID]
    assert step_for(unit) is maker.step
    assert unit.family == "polymarket-btc-monthly-yes-optimism-fade"
    open_ = [
        _contract("MID", 0.4, 20),
        _contract("HIGH-EDGE", 0.7, 31),
        _contract("TOO-HIGH", 0.71, 20),
        _contract("TOO-LOW", 0.29, 20),
        _contract("NO-TRADE", 0.0, 20),
        _contract("TOO-FAR", 0.5, 32),
    ]
    orders, state = maker.step(AT, open_, unit.parameters, "kept")
    assert state == "kept"
    assert [o.market for o in orders] == ["MID", "HIGH-EDGE"]
    assert orders[0] == Order("MID", NO, 0.02, pytest.approx(0.6))
    assert orders[1].limit == pytest.approx(0.3)
