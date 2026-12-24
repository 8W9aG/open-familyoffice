"""Tests for the Kalshi CPI rule that buys no after a gasoline-backed fall (draw-1219035822)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_gasoline_month_momentum as taker
from open_familyoffice.strategies.kalshi.trading import kalshi_cpi_gasoline_month_fall as k

AT = datetime(2025, 3, 20, tzinfo=UTC)


def _year(year: int, feb: float, mar: float) -> list[Bar]:
    return [Bar(f"{year}-02-03T00:00:00+00:00", {"value": feb}),
            Bar(f"{year}-03-03T00:00:00+00:00", {"value": mar})]  # fmt: skip


def _params(now: float) -> dict:
    """2024's March rose by 1%, and 2025's March by ``now`` over February."""
    bars = [*_year(2024, 2.0, 2.02), *_year(2025, 4.0, 4.0 * (1 + now))]
    return {SIGNALS: {taker.GASOLINE: bars}}


def _contract(market: str, before: float, now: float) -> Contract:
    trades = (Trade(AT - timedelta(days=8), before, 5, True),
              Trade(AT - timedelta(hours=1), now, 5, True))  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10),
                    trades, None, None)  # fmt: skip


def test_step_buys_no_after_a_fall_that_gasoline_agrees_with():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.62), _contract("KXCPI-25MAR-T0.4", 0.60, 0.38)]
    orders, state = k.step(AT, open_, _params(0.0), "kept")
    assert orders == [Order("KXCPI-25MAR-T0.4", NO, taker.STAKE)]
    assert state == "kept"


def test_step_never_buys_yes_after_a_rise_that_gasoline_agrees_with():
    open_ = [_contract("KXCPI-25MAR-T0.3", 0.40, 0.62), _contract("KXCPI-25MAR-T0.4", 0.60, 0.38)]
    # The taker rule buys yes on the rise here, and nothing on the fall.
    assert [o.side for o in taker.step(AT, open_, _params(0.03))[0]] == ["yes"]
    assert k.step(AT, open_, _params(0.03)) == ([], None)
