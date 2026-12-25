"""Tests for the Kalshi macro YES-optimism maker without the last week (draw-1213094244)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.strategies.kalshi import kalshi_macro_yes_optimism_early_maker as early

AT = datetime(2025, 3, 1, tzinfo=UTC)
ID = "kalshi-macro-yes-optimism-early-maker"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_revision_bids_only_from_7_to_30_days_before_the_close():
    unit = units.load().strategies[ID]
    assert step_for(unit) is early.step
    assert unit.family == "kalshi-macro-yes-optimism-fade"
    open_ = [
        _contract("EARLY", 0.4, 10),
        _contract("AT-7-DAYS", 0.5, 7),
        _contract("LAST-WEEK", 0.4, 6.9),
        _contract("ABOVE", 0.71, 10),
        _contract("LATER", 0.5, 31),
    ]
    orders, state = early.step(AT, open_, unit.parameters, "kept")
    assert state == "kept"
    assert orders == [
        Order("EARLY", NO, 0.02, pytest.approx(0.6)),
        Order("AT-7-DAYS", NO, 0.02, pytest.approx(0.5)),
    ]


def test_the_default_last_week_is_7_days():
    orders, _ = early.step(AT, [_contract("A", 0.4, 6.9), _contract("B", 0.4, 7)], {})
    assert [o.market for o in orders] == ["B"]


def test_the_spec_sets_the_last_week():
    open_ = [_contract("A", 0.4, 2.9), _contract("B", 0.4, 3)]
    orders, _ = early.step(AT, open_, {"min_days_to_close": 3})
    assert [o.market for o in orders] == ["B"]
