"""Tests for the Kalshi macro YES-optimism maker's daily bids (draw-1211114154)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.strategies.kalshi import kalshi_macro_yes_optimism_maker as maker

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "kalshi-macro-yes-optimism-maker"


def _contract(market: str, price: float | None, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_revision_bids_for_no_at_the_last_no_price_in_the_familys_band():
    unit = units.load().strategies[ID]
    assert step_for(unit) is maker.step
    assert unit.family == "kalshi-macro-yes-optimism-fade"
    open_ = [
        _contract("MID", 0.4, 10),
        _contract("ABOVE", 0.71, 10),
        _contract("NO-TRADE", None, 10),
        _contract("LATER", 0.5, 31),
    ]
    orders, state = maker.step(AT, open_, unit.parameters, "kept")
    assert state == "kept"
    assert orders == [Order("MID", NO, 0.02, pytest.approx(0.6))]
