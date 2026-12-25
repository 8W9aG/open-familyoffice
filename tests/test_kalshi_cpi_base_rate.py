"""Tests for the Kalshi CPI rule that reads the last year of the CPI (draw-1213013215)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from itertools import accumulate

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_cpi_base_rate as k

AT = datetime(2025, 3, 21, tzinfo=UTC)
# The changes' mean is 0.3%. A change rounds above 0.25 from 0.30, so the chance of yes is a half.
MARKET = "KXCPI-25MAR-T0.25"
YEAR = [0.2, 0.4] * 6  # monthly changes in percent


def _bars(changes: list[float], skip: int | None = None) -> list[Bar]:
    levels = list(accumulate(changes, lambda v, c: v * (1 + c / 100), initial=300.0))
    bars = [Bar(f"{2020 + i // 12}-{i % 12 + 1:02d}-01T00:00:00+00:00", {"value": v})
            for i, v in enumerate(levels)]  # fmt: skip
    return bars if skip is None else bars[:skip] + bars[skip + 1 :]


def _contract(
    price: float | None, market: str = MARKET, closes_in: float = 14, age: float = 1
) -> Contract:
    # Two older trades at another price, so a rule that reads the wrong trade fails.
    trades = () if price is None else (
        Trade(AT - timedelta(days=age + 2), 0.5, 5, True),
        Trade(AT - timedelta(days=age + 1), 0.5, 5, True),
        Trade(AT - timedelta(days=age), price, 5, True),
    )  # fmt: skip
    return Contract(market, "KXCPI", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _orders(*open_: Contract, changes: list[float] = YEAR, **more: float) -> list:
    return k.step(AT, open_, {SIGNALS: {k.SIGNAL: _bars(changes)}, **more})[0]


def test_base_rate_is_the_mean_and_sample_deviation_of_the_newest_changes_in_percent():
    found = k.base_rate(_bars([9.0, 0.1, 0.2, 0.3]), 3)
    assert found is not None
    assert found.mean == pytest.approx(0.2)
    assert found.stdev == pytest.approx(0.1)


def test_base_rate_needs_as_many_changes_as_months():
    assert k.base_rate(_bars([0.1, 0.2]), 2) is not None
    assert k.base_rate(_bars([0.1, 0.2]), 3) is None
    assert k.base_rate([], 2) is None


def test_base_rate_reads_no_change_across_a_missing_month():
    # Without the third value, the change from the second to the fourth spans two months.
    bars = _bars([0.1, 0.2, 0.3, 5.0], skip=2)
    assert k.base_rate(bars, 3) is None
    found = k.base_rate(bars, 2)
    assert found is not None
    assert found.mean == pytest.approx(2.55)  # the first and last changes, not the 2-month one


def test_base_rate_reads_a_change_across_the_new_year():
    bars = [Bar("2024-12-01T00:00:00+00:00", {"value": 100.0}),
            Bar("2025-01-01T00:00:00+00:00", {"value": 101.0}),
            Bar("2025-02-01T00:00:00+00:00", {"value": 101.0})]  # fmt: skip
    found = k.base_rate(bars, 2)
    assert found is not None
    assert found.mean == pytest.approx(0.5)


def test_step_buys_the_side_whose_base_rate_is_above_its_price():
    assert _orders(_contract(0.40)) == [Order(MARKET, YES, 0.03)]  # a gap of exactly 10c
    assert _orders(_contract(0.60)) == [Order(MARKET, NO, 0.03)]
    assert _orders(_contract(0.41)) == []
    assert _orders(_contract(0.59)) == []


def test_step_reads_the_threshold_with_the_rounding_of_the_published_change():
    # Every change is 0.2% or 0.4%: far above -0.5 and far below 1.0, whatever the price says.
    low, high = "KXCPI-25MAR-TN0.5", "KXCPI-25MAR-T1.0"
    assert _orders(_contract(0.5, low), _contract(0.5, high)) == [
        Order(low, YES, 0.03),
        Order(high, NO, 0.03),
    ]
    # At 0.3 the chance is below a half, because 0.30 rounds to 0.3, which is not above it.
    assert _orders(_contract(0.40, "KXCPI-25MAR-T0.3")) == []


def test_step_reads_the_band_on_the_side_it_buys():
    low, high = "KXCPI-25MAR-TN0.5", "KXCPI-25MAR-T1.0"
    for price, bought in {0.14: False, 0.15: True, 0.85: True, 0.86: False}.items():
        assert bool(_orders(_contract(price, low))) is bought
    assert _orders(_contract(0.25, high)) == [Order(high, NO, 0.03)]  # no costs 75c
    assert _orders(_contract(0.25, high), high=0.7) == []


def test_step_skips_a_market_and_goes_on():
    good = "KXCPI-25MAR-T0.0"
    assert _orders(
        _contract(None),
        _contract(0.3, "KXCPI-25MAR"),
        _contract(0.3, closes_in=31),
        _contract(0.3, age=1.1),
        _contract(0.3, good, closes_in=30, age=1),
    ) == [Order(good, YES, 0.03)]


def test_step_gives_no_order_without_a_year_of_cpi_and_keeps_the_state():
    open_ = [_contract(0.3)]
    assert k.step(AT, open_, {}, "kept") == ([], "kept")
    assert k.step(AT, open_, {SIGNALS: {}}, "kept") == ([], "kept")
    assert _orders(*open_, changes=YEAR[1:]) == []
    given = {SIGNALS: {k.SIGNAL: _bars(YEAR)}}
    assert k.step(AT, open_, given, "kept") == ([Order(MARKET, YES, 0.03)], "kept")


def test_step_reads_its_parameters():
    changes = [0.2, 0.4]
    given = {"days_to_close": 45, "fresh": 6, "months": 2, "gap": 0.39, "low": 0.05,
             "high": 0.2, "stake": 0.01}  # fmt: skip
    open_ = _contract(0.10, closes_in=40, age=5)
    assert _orders(open_, changes=changes, **given) == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 39, "fresh": 4, "months": 3, "gap": 0.41,
                        "low": 0.11, "high": 0.09}.items():  # fmt: skip
        assert _orders(open_, changes=changes, **{**given, name: value}) == []
