"""Tests for the Kalshi Fed rule that reads employment growth (draw-1209005610)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_fed_employment_premium as k

AT = datetime(2025, 3, 21, tzinfo=UTC)
MARKET = "KXFED-25JUN-T4.25"


def _bar(month: str, value: float) -> Bar:
    return Bar(f"{month}-01T00:00:00+00:00", {"value": value})


def _payrolls(growth: float) -> list[Bar]:
    return [_bar("2024-02", 1000.0), _bar("2025-02", 1000.0 * math.exp(growth))]


def _contract(market: str = MARKET, *prices: float, closes_in: float = 90) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXFED", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_yearly_growth_reads_the_same_month_a_year_before():
    bars = [_bar("2024-01", 50.0), _bar("2024-02", 100.0), _bar("2024-03", 70.0),
            _bar("2025-02", 110.0)]  # fmt: skip
    assert k.yearly_growth(bars) == pytest.approx(math.log(1.1))


def test_yearly_growth_is_none_with_no_bar_or_no_value_a_year_before():
    assert k.yearly_growth([]) is None
    assert k.yearly_growth(None) is None
    assert k.yearly_growth([_bar("2024-03", 100.0), _bar("2025-02", 110.0)]) is None


def test_step_buys_no_only_when_growth_is_weak():
    open_ = [_contract(MARKET, 0.95, 0.5)]
    orders, state = k.step(AT, open_, _params(_payrolls(0.013)), "kept")
    assert orders == [Order(MARKET, NO, 0.03)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_payrolls(0.014)), "kept") == ([], "kept")
    assert k.step(AT, open_, {}) == ([], None)
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_is_off_when_growth_is_at_the_level():
    bars = [_bar("2024-02", 100.0), _bar("2025-02", 100.0)]
    open_ = [_contract(MARKET, 0.5)]
    assert k.step(AT, open_, _params(bars, growth=0.0))[0] == []
    assert len(k.step(AT, open_, _params(bars, growth=0.001))[0]) == 1


def test_step_reads_the_band_on_the_price_of_no():
    yes = {"T1": 0.125, "T2": 0.25, "T3": 0.75, "T4": 0.875}
    open_ = [_contract(f"KXFED-25JUN-{n}", p) for n, p in yes.items()]
    orders, _ = k.step(AT, open_, _params(_payrolls(0.0)))
    assert [o.market[-2:] for o in orders] == ["T2", "T3"]
    orders, _ = k.step(AT, open_, _params(_payrolls(0.0), low=0.25, high=0.75))
    assert [o.market[-2:] for o in orders] == ["T2", "T3"]  # both ends are in the band
    orders, _ = k.step(AT, open_, _params(_payrolls(0.0), low=0.125, high=0.25))
    assert [o.market[-2:] for o in orders] == ["T3", "T4"]


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),
        _contract("KXFED-25JUN", 0.5),
        _contract("KXFED-25JUN-T1", 0.5, closes_in=59),
        _contract("KXFED-25JUN-T2", 0.5, closes_in=181),
        _contract("KXFED-25JUN-T3", 0.5, closes_in=60),
        _contract("KXFED-25JUN-T4", 0.5, closes_in=180),
    ]
    orders, _ = k.step(AT, open_, _params(_payrolls(0.0)))
    assert [o.market[-2:] for o in orders] == ["T3", "T4"]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.90, closes_in=40)]
    given = {"min_days_to_close": 30, "days_to_close": 45, "growth": 0.03, "low": 0.05,
             "high": 0.2, "stake": 0.01}  # fmt: skip
    bars = _payrolls(0.02)
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, NO, 0.01)]
    for name, value in {"min_days_to_close": 41, "days_to_close": 39, "growth": 0.01,
                        "low": 0.11, "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []


def test_the_defaults_are_the_thesis_band():
    assert (k.LOW, k.HIGH) == (0.15, 0.85)
