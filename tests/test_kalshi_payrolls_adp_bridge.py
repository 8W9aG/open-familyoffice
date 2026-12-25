"""Tests for the Kalshi payrolls rule that reads ADP's private payrolls (draw-1212045057)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from itertools import accumulate

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_adp_bridge as k

AT = datetime(2025, 3, 6, tzinfo=UTC)
MONTH = (2025, 2)
MARKET = "KXPAYROLLS-25FEB-T150000"
# ADP's changes, in jobs, from 2023-01 to 2025-02: 25 months of gaps, then the report's month.
ADP_CHANGES = [100_000.0] * 25 + [120_000.0]
# PAYEMS's changes, in thousands, from 2023-01 to 2025-01. The first gap is 900 thousand, and is
# outside the newest 24 months. The newest are +20 and +40 thousand, a mean of +30 thousand.
PAYEMS_CHANGES = [1000.0] + [120.0, 140.0] * 12


def _bars(changes: list[float], start: float, first: tuple[int, int] = (2022, 12)) -> list[Bar]:
    year, month = first
    bars = []
    for i, value in enumerate(accumulate(changes, initial=start)):
        y, m = divmod(month - 1 + i, 12)
        bars.append(Bar(f"{year + y}-{m + 1:02d}-01T00:00:00+00:00", {"value": value}))
    return bars


def _signals(adp: list[float] = ADP_CHANGES, payrolls: list[float] = PAYEMS_CHANGES) -> dict:
    return {SIGNALS: {k.ADP: _bars(adp, 130e6), k.PAYROLLS: _bars(payrolls, 155_000.0)}}


def _contract(
    price: float | None, market: str = MARKET, closes_in: float = 1, age: float = 1
) -> Contract:
    # Two older trades at another price, so a rule that reads the wrong trade fails.
    trades = () if price is None else (
        Trade(AT - timedelta(days=age + 2), 0.5, 5, True),
        Trade(AT - timedelta(days=age + 1), 0.5, 5, True),
        Trade(AT - timedelta(days=age), price, 5, True),
    )  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _orders(*open_: Contract, signals: dict | None = None, **more: float) -> list:
    return k.step(AT, open_, {**(signals or _signals()), **more})[0]


def test_changes_are_in_jobs_by_month_and_skip_a_gap_in_months():
    bars = [
        Bar("2024-11-01T00:00:00+00:00", {"value": 10.0}),
        Bar("2024-12-01T00:00:00+00:00", {"value": 12.0}),
        Bar("2025-01-01T00:00:00+00:00", {"value": 15.0}),
        Bar("2025-03-01T00:00:00+00:00", {"value": 30.0}),
    ]
    assert k.changes(bars, 1000.0) == {(2024, 12): 2000.0, (2025, 1): 3000.0}
    assert k.changes(bars[:1], 1.0) == {}


def test_forecast_is_adp_change_plus_the_mean_gap_with_the_gap_spread():
    adp, payrolls = _signals()[SIGNALS][k.ADP], _signals()[SIGNALS][k.PAYROLLS]
    found = k.forecast(adp, payrolls, MONTH, 24)
    assert found is not None
    assert found.mean == pytest.approx(150_000)  # 120,000 + 30,000
    assert found.stdev == pytest.approx(k.NormalDist.from_samples([20e3, 40e3] * 12).stdev)


def test_forecast_reads_only_the_newest_months_before_the_report():
    adp, payrolls = _signals()[SIGNALS][k.ADP], _signals()[SIGNALS][k.PAYROLLS]
    found = k.forecast(adp, payrolls, MONTH, 25)  # with the old gap of 900 thousand
    assert found is not None
    assert found.mean > 150_000


def test_forecast_needs_adp_for_the_month_no_payrolls_for_it_and_enough_months():
    adp, payrolls = _signals()[SIGNALS][k.ADP], _signals()[SIGNALS][k.PAYROLLS]
    assert k.forecast(adp[:-1], payrolls, MONTH, 24) is None  # ADP's report isn't out
    published = _bars(PAYEMS_CHANGES + [150.0], 155_000.0)
    assert k.forecast(adp, published, MONTH, 24) is None  # the BLS report is out
    assert k.forecast(adp, payrolls, MONTH, 26) is None
    assert k.forecast(adp, payrolls[2:], MONTH, 23) is not None
    assert k.forecast(adp, payrolls[2:], MONTH, 24) is None


def test_step_buys_the_side_whose_chance_is_above_its_price():
    assert _orders(_contract(0.40)) == [Order(MARKET, YES, 0.05)]  # a gap of exactly 10c
    assert _orders(_contract(0.60)) == [Order(MARKET, NO, 0.05)]
    assert _orders(_contract(0.41)) == []
    assert _orders(_contract(0.59)) == []


def test_step_reads_the_band_on_the_side_it_buys():
    low, high = "KXPAYROLLS-25FEB-T-100000", "KXPAYROLLS-25FEB-T900000"
    for price, bought in {0.14: False, 0.15: True, 0.85: True, 0.86: False}.items():
        assert bool(_orders(_contract(price, low))) is bought
    assert _orders(_contract(0.25, high)) == [Order(high, NO, 0.05)]  # no costs 75c
    assert _orders(_contract(0.25, high), high=0.7) == []


def test_step_skips_a_market_and_goes_on():
    good = "KXPAYROLLS-25FEB-T150001"
    assert _orders(
        _contract(None),
        _contract(0.3, "KXPAYROLLS-25FEB"),
        _contract(0.3, "KXPAYROLLS-T150000"),
        _contract(0.3, "KXPAYROLLS-25JAN-T150000"),  # a month with no forecast
        _contract(0.3, closes_in=7.1),
        _contract(0.3, age=3.1),
        _contract(0.3, good, closes_in=7, age=3),
    ) == [Order(good, YES, 0.05)]


def test_step_gives_no_order_without_its_signals_and_keeps_the_state():
    open_ = [_contract(0.3)]
    assert k.step(AT, open_, {}, "kept") == ([], "kept")
    assert k.step(AT, open_, {SIGNALS: {}}, "kept") == ([], "kept")
    assert k.step(AT, open_, _signals(), "kept") == ([Order(MARKET, YES, 0.05)], "kept")


def test_step_reads_its_parameters():
    given = {"days_to_close": 10, "fresh": 6, "months": 2, "gap": 0.29, "low": 0.05,
             "high": 0.2, "stake": 0.01}  # fmt: skip
    open_ = _contract(0.20, closes_in=9, age=5)
    assert _orders(open_, **given) == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 8, "fresh": 4, "months": 26, "gap": 0.6,
                        "low": 0.21, "high": 0.19}.items():  # fmt: skip
        assert _orders(open_, **{**given, name: value}) == []
