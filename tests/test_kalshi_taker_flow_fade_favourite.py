"""Tests for the fade of Kalshi taker buying that buys only the favourite (draw-1212223311)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.trading import kalshi_taker_flow_fade_favourite as k

AT = datetime(2025, 3, 1, tzinfo=UTC)


def _contract(market: str, *trades: tuple[float, float, bool], closes_in: float = 10) -> Contract:
    """A contract whose trades, each ``(yes price, size, yes taker)``, are an hour apart."""
    n = len(trades)
    rows = tuple(
        Trade(AT - timedelta(hours=n - i), p, size, yes) for i, (p, size, yes) in enumerate(trades)
    )
    return Contract(market, "KXCPI", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    rows, None, None)  # fmt: skip


def test_step_keeps_only_orders_for_the_favourite():
    open_ = [
        _contract("NONE"),
        # Takers bought yes up to 30c, so no costs 70c: the favourite, kept.
        _contract("BUY-NO", (0.30, 600, True)),
        # Takers bought yes up to 70c, so no costs 30c: a longshot, dropped.
        _contract("SKIP-NO", (0.70, 600, True)),
        # Takers bought no down to 40c yes, so yes costs 40c: dropped.
        _contract("SKIP-YES", (0.40, 600, False)),
        # Takers bought no; yes costs 60c: kept.
        _contract("BUY-YES", (0.60, 600, False)),
        # Exactly 50c on the chosen side is kept.
        _contract("EDGE", (0.50, 600, True)),
    ]
    orders, state = k.step(AT, open_, {}, "kept")
    assert orders == [
        Order("BUY-NO", NO, 0.02),
        Order("BUY-YES", YES, 0.02),
        Order("EDGE", NO, 0.02),
    ]
    assert state == "kept"


def test_step_reads_the_favourite_level_and_passes_the_parent_parameters():
    open_ = [_contract("NO-AT-55", (0.45, 600, True))]
    assert k.step(AT, open_, {"favourite": 0.6}) == ([], None)
    orders, _ = k.step(AT, open_, {"favourite": 0.55, "stake": 0.04})
    assert orders == [Order("NO-AT-55", NO, 0.04)]
