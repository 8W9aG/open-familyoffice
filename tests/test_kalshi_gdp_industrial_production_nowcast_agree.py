"""Tests for the side that industrial production favours, when GDPNow agrees (draw-1217174554)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_industrial_production as parent
from open_familyoffice.strategies.kalshi.gdp import (
    kalshi_gdp_industrial_production_nowcast_agree as m,
)
from open_familyoffice.strategies.kalshi.macro.kalshi_gdp_nowcast import SIGNAL as NOWCAST

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT
UNIT = "kalshi-gdp-industrial-production-nowcast-agree"


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value})


def _params(end: float, nowcast: float | None) -> dict:
    """The spec's parameters, with the index at 100 before Q2 2025 and ``end`` in it."""
    params = dict(units.load().strategies[UNIT].parameters)
    signals = {parent.SIGNAL: [_bar("2025-03-01", 100.0), _bar("2025-05-01", end)]}
    if nowcast is not None:
        signals[NOWCAST] = [_bar("2025-01-01", -9.0), _bar("2025-04-01", nowcast)]
    params[SIGNALS] = signals
    return params


def _contract(market: str, price: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXGDP", AT - timedelta(days=30), CLOSES, trades, None, None)


def test_the_unit_runs_this_module_with_its_parents_parameters():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is m.step
    assert strategy.family == "kalshi-gdp-industrial-production"
    params = dict(strategy.parameters)
    assert params.pop("margin") == m.MARGIN == 0.0
    assert params == dict(units.load().strategies["kalshi-gdp-industrial-production"].parameters)


def test_agrees_reads_the_side_against_the_threshold():
    assert m.agrees(YES, 2.0, 2.0, 0.0)
    assert m.agrees(YES, 2.0, 2.5, 0.5)
    assert not m.agrees(YES, 2.0, 2.4, 0.5)
    assert not m.agrees(YES, 2.0, 1.9, 0.0)
    assert m.agrees(NO, 2.0, 2.0, 0.0)
    assert m.agrees(NO, 2.0, 1.5, 0.5)
    assert not m.agrees(NO, 2.0, 1.6, 0.5)
    assert not m.agrees(NO, 2.0, 2.1, 0.0)
    assert not m.agrees(YES, 2.0, None, 0.0)
    assert not m.agrees(NO, 2.0, None, 0.0)
    assert not m.agrees(YES, None, 2.0, 0.0)


def test_step_keeps_yes_only_where_the_nowcast_is_above_the_threshold():
    below = _contract("KXGDP-25JUL30-T2.0", 0.40)
    above = _contract("KXGDP-25JUL30-T1.0", 0.40)
    orders, state = m.step(AT, [below, above], _params(102.0, 1.5), "kept")
    assert orders == [Order(above.market, YES, 0.03)]
    assert state == "kept"


def test_step_keeps_no_only_where_the_nowcast_is_below_the_threshold():
    below = _contract("KXGDP-25JUL30-T2.0", 0.60)  # no at 40c
    above = _contract("KXGDP-25JUL30-T1.0", 0.60)
    orders, _ = m.step(AT, [below, above], _params(98.0, 1.5))
    assert orders == [Order(below.market, NO, 0.03)]


def test_step_needs_the_nowcast_of_the_markets_quarter():
    c = _contract("KXGDP-25JUL30-T1.0", 0.40)
    assert m.step(AT, [c], _params(102.0, None))[0] == []
    other = _params(102.0, None)
    other[SIGNALS][NOWCAST] = [_bar("2025-01-01", 9.0)]  # only Q1's nowcast is known
    assert m.step(AT, [c], other)[0] == []


def test_step_orders_nothing_when_the_parent_orders_nothing():
    c = _contract("KXGDP-25JUL30-T1.0", 0.40)
    assert m.step(AT, [c], _params(100.5, 5.0))[0] == []
    assert m.step(AT, [c], {})[0] == []


def test_step_honours_the_margin():
    c = _contract("KXGDP-25JUL30-T1.0", 0.40)
    params = _params(102.0, 1.5)
    assert m.step(AT, [c], {**params, "margin": 0.6})[0] == []
    assert m.step(AT, [c], {**params, "margin": 0.5})[0] == [Order(c.market, YES, 0.03)]
