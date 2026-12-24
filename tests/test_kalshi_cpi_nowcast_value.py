"""Tests for the Kalshi CPI rule that buys the side the nowcast says is cheap (draw-1212150450)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_nowcast_value as k

AT = datetime(2025, 3, 20, tzinfo=UTC)
MARKET = "KXCPI-25MAR-T0.3"


def _contract(market: str, price: float, *, closes_in: float = 10, age: float = 1 / 24,
              trades: bool = True) -> Contract:  # fmt: skip
    kept = (Trade(AT - timedelta(days=age), price, 5, True),) if trades else ()
    return Contract(market, "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    kept, None, None)  # fmt: skip


def _params(value: float | None, **more: float) -> dict:
    bars = [] if value is None else [Bar("2025-03-18T00:00:00+00:00", {"value": value})]
    return {SIGNALS: {k.NOWCAST: bars}, **more}


def test_step_buys_yes_when_its_chance_is_well_above_its_price():
    c = _contract(MARKET, 0.60)
    orders, state = k.step(AT, [c], _params(0.49), "kept")  # the chance of yes is 0.84
    assert orders == [Order(MARKET, YES, k.STAKE)]
    assert state == "kept"
    assert k.step(AT, [c], _params(0.40))[0] == []  # the chance is 0.64: neither side gains 10c


def test_step_buys_no_when_its_chance_is_well_above_its_price():
    c = _contract(MARKET, 0.60)  # no costs 0.40
    assert k.step(AT, [c], _params(0.21))[0] == [Order(MARKET, NO, k.STAKE)]  # no's chance 0.84


def test_step_takes_a_gap_at_the_edge():
    c = _contract(MARKET, 0.40)  # at 0.35 the chance of yes is 0.50, a gap of 0.10
    assert k.step(AT, [c], _params(0.35))[0] == [Order(MARKET, YES, k.STAKE)]
    assert k.step(AT, [c], _params(0.349))[0] == []


def test_step_keeps_to_the_price_band_on_both_edges():
    assert k.step(AT, [_contract(MARKET, 0.15)], _params(0.49))[0] == [Order(MARKET, YES, k.STAKE)]
    assert k.step(AT, [_contract(MARKET, 0.14)], _params(0.49))[0] == []
    assert k.step(AT, [_contract(MARKET, 0.85)], _params(0.9))[0] == [Order(MARKET, YES, k.STAKE)]
    assert k.step(AT, [_contract(MARKET, 0.86)], _params(0.9))[0] == []


def test_step_skips_markets_that_it_cannot_judge_and_goes_on():
    good = _contract(MARKET, 0.60)
    open_ = [
        _contract(MARKET, 0.60, trades=False),
        _contract(MARKET, 0.60, closes_in=31),
        _contract(MARKET, 0.60, age=2),
        _contract("KXCPI-T0.3", 0.60),  # no month
        _contract("KXCPI-25MAR", 0.60),  # no threshold
        _contract("KXCPI-25APR-T0.3", 0.60),  # no nowcast of April yet
        good,
    ]
    assert k.step(AT, open_, _params(0.49))[0] == [Order(MARKET, YES, k.STAKE)]


def test_step_buys_nothing_with_no_nowcast():
    c = _contract(MARKET, 0.60)
    assert k.step(AT, [c], _params(None))[0] == []
    assert k.step(AT, [c], {})[0] == []


def test_step_includes_the_edges_of_its_windows():
    edge = _contract(MARKET, 0.60, closes_in=30, age=1)
    assert k.step(AT, [edge], _params(0.49))[0] == [Order(MARKET, YES, k.STAKE)]


def test_step_reads_its_parameters():
    c = _contract(MARKET, 0.50, closes_in=40, age=2)
    params = _params(0.45, days_to_close=45, fresh=3, error=0.1, gap=0.34, low=0.5, high=0.5,
                     stake=0.05)  # fmt: skip
    assert k.step(AT, [c], params)[0] == [Order(MARKET, YES, 0.05)]  # the chance is 0.84
    for name, value in {"days_to_close": 39, "fresh": 1, "error": 0.11, "gap": 0.35,
                        "low": 0.51, "high": 0.49}.items():  # fmt: skip
        assert k.step(AT, [c], {**params, name: value})[0] == [], name
