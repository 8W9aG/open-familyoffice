"""Tests for the lending-standards maker on Kalshi GDP markets (draw-1217171119)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_lending_standards as parent
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_lending_standards_maker as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
UNIT = "kalshi-gdp-lending-standards-maker"


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value, "known": 0.0})


def _params(moved: float) -> dict:
    params = dict(units.load().strategies[UNIT].parameters)
    params[SIGNALS] = {parent.SIGNAL: [_bar("2025-01-01", 20.0), _bar("2025-04-01", 20.0 + moved)]}
    return params


def _contract(market: str, price: float | None, closes_in: float = 45) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is m.step
    assert strategy.family == "kalshi-gdp-lending-standards"


def test_step_bids_for_no_at_its_last_price_after_a_rise():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # no at 60c
        _contract("KXGDP-25JUL30-T3.0", 0.14),  # no at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.30, closes_in=91),  # too far
    ]
    orders, state = m.step(AT, open_, _params(10.0), "kept")
    assert orders == [Order("KXGDP-25JUL30-T2.5", NO, 0.03, limit=0.60)]
    assert state == "kept"


def test_step_bids_for_yes_after_a_fall_and_for_nothing_after_a_small_move():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.35)]
    assert m.step(AT, open_, _params(-10.0))[0] == [
        Order("KXGDP-25JUL30-T2.0", YES, 0.03, limit=0.35)
    ]
    assert m.step(AT, open_, _params(9.9))[0] == []
