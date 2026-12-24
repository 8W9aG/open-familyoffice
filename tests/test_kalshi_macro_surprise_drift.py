"""Tests for the Kalshi rule that follows the last surprise (draw-1224021638)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.macro import kalshi_macro_surprise_drift as k
from open_familyoffice.units import Source

AT = datetime(2025, 3, 3, tzinfo=UTC)
CPI, PAYROLLS = "KXCPI", "KXPAYROLLS"


def _bars(*surprises: float, age: float = 10) -> list[Bar]:
    """Surprises 30 days apart, the newest ``age`` days before the decision."""
    count = len(surprises)
    return [Bar((AT - timedelta(days=age + 30 * (count - 1 - i))).isoformat(), {"surprise": s})
            for i, s in enumerate(surprises)]  # fmt: skip


def _contract(series: str, *prices: float, name: str = "T1", closes_in: float = 20) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(f"{series}-{name}", series, AT - timedelta(days=20),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(cpi: list[Bar] | None = None, payrolls: list[Bar] | None = None, **more: float) -> dict:
    found = {"cpi.surprise": cpi, "payrolls.surprise": payrolls}
    bars = {Source("release-forecasts", s): b for s, b in found.items() if b is not None}
    return {SIGNALS: bars, **more}


def test_each_series_follows_its_own_release():
    open_ = [_contract(CPI, 0.9, 0.5), _contract(PAYROLLS, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_bars(0.1), _bars(-25000.0)), "kept")
    assert orders == [Order("KXCPI-T1", YES, 0.05), Order("KXPAYROLLS-T1", NO, 0.05)]
    assert state == "kept"
    orders, _ = k.step(AT, open_, _params(_bars(-0.1), _bars(25000.0)))
    assert orders == [Order("KXCPI-T1", NO, 0.05), Order("KXPAYROLLS-T1", YES, 0.05)]
    # One release alone gives orders in its own series only.
    assert k.step(AT, open_, _params(cpi=_bars(0.1)))[0] == [Order("KXCPI-T1", YES, 0.05)]


@pytest.mark.parametrize("sign", [1, -1])
def test_a_small_surprise_buys_nothing(sign):
    open_ = [_contract(CPI, 0.5), _contract(PAYROLLS, 0.5)]
    assert k.step(AT, open_, _params(_bars(0.09 * sign), _bars(24999.0 * sign)), "kept") == (
        [],
        "kept",
    )


def test_only_the_newest_surprise_counts_and_not_an_old_one():
    open_ = [_contract(CPI, 0.5)]
    assert k.step(AT, open_, _params(_bars(-0.2, 0.1)))[0] == [Order("KXCPI-T1", YES, 0.05)]
    assert k.step(AT, open_, _params(_bars(-0.2, 0.0)))[0] == []
    assert len(k.step(AT, open_, _params(_bars(0.1, age=40)))[0]) == 1
    assert k.step(AT, open_, _params(_bars(0.1, age=40.1)))[0] == []


def test_no_surprise_buys_nothing():
    open_ = [_contract(CPI, 0.5)]
    assert k.step(AT, open_, _params(cpi=[]))[0] == []
    assert k.step(AT, open_, {})[0] == []


@pytest.mark.parametrize("surprise", [0.1, -0.1])
def test_step_reads_the_band_on_the_side_it_buys(surprise):
    prices = {"A": 0.14, "B": 0.15, "C": 0.85, "D": 0.86}
    open_ = [_contract(CPI, price, name=name) for name, price in prices.items()]
    orders, _ = k.step(AT, open_, _params(_bars(surprise)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    # At a yes price of 20c, only the yes side is from 10c to 30c.
    orders, _ = k.step(AT, [_contract(CPI, 0.2)], _params(_bars(surprise), low=0.1, high=0.3))
    assert len(orders) == (surprise > 0)


def test_step_skips_untraded_and_far_markets():
    open_ = [
        _contract(CPI),  # no trade
        _contract(CPI, 0.5, name="far", closes_in=28.1),
        _contract(CPI, 0.5, name="near", closes_in=28),
    ]
    assert k.step(AT, open_, _params(_bars(0.1)))[0] == [Order("KXCPI-near", YES, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(CPI, 0.10, closes_in=35), _contract(PAYROLLS, 0.10, closes_in=35)]
    given = {"days_to_close": 35, "max_age": 50, "cpi_surprise": 0.05,
             "payrolls_surprise": 10000, "low": 0.05, "high": 0.20, "stake": 0.02}  # fmt: skip

    def orders(**more: float) -> list[Order]:
        bars = _bars(0.06, age=45), _bars(12000.0, age=45)
        return k.step(AT, open_, _params(*bars, **{**given, **more}))[0]

    both = [Order("KXCPI-T1", YES, 0.02), Order("KXPAYROLLS-T1", YES, 0.02)]
    assert orders() == both
    assert orders(cpi_surprise=0.07) == both[1:]
    assert orders(payrolls_surprise=13000) == both[:1]
    for name, value in {"days_to_close": 34, "max_age": 44, "low": 0.11, "high": 0.09}.items():
        assert orders(**{name: value}) == []
