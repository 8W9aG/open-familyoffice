"""Tests for the maker's bid against a week of one-sided Kalshi taker buying (draw-1212032227)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade_maker as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, *trades: tuple[float, float, bool], closes_in: float = 10) -> Contract:
    """A contract whose trades, each ``(yes price, size, yes taker)``, are an hour apart."""
    n = len(trades)
    rows = tuple(
        Trade(AT - timedelta(hours=n - i), p, size, yes) for i, (p, size, yes) in enumerate(trades)
    )
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    rows, None, None)  # fmt: skip


def test_step_bids_for_the_faded_side_at_its_last_price():
    open_ = [
        _contract("NONE"),
        _contract("FADE-YES", (0.50, 600, True), (0.6049, 10, True)),
        _contract("FADE-NO", (0.40, 600, False), (0.3351, 10, False)),
        _contract("EVEN", (0.50, 300, True), (0.50, 300, False)),
        _contract("FAR", (0.50, 600, True), closes_in=30.1),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("FADE-YES", NO, 0.02, limit=0.40),
        Order("FADE-NO", YES, 0.02, limit=0.34),
    ]
    assert state == "kept"


def test_step_passes_the_parameters_to_the_parent_rule():
    open_ = [_contract("SMALL", (0.50, 60, True))]
    assert k.step(AT, open_, {}) == ([], None)
    orders, _ = k.step(AT, open_, {"min_volume": 50, "stake": 0.03})
    assert orders == [Order("SMALL", NO, 0.03, limit=0.50)]
