"""Tests for the Kalshi payrolls rule that reads the last year of payrolls (draw-1209025033)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from itertools import accumulate

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_base_rate as k

AT = datetime(2025, 3, 21, tzinfo=UTC)
MARKET = "KXPAYROLLS-25MAR-T150000"
YEAR = [100.0, 200.0] * 6  # a mean of 150 thousand, so the chance of MARKET's yes is a half


def _bars(changes: list[float]) -> list[Bar]:
    levels = accumulate(changes, initial=150_000.0)
    return [Bar(f"{2020 + i // 12}-{i % 12 + 1:02d}-01T00:00:00+00:00", {"value": v})
            for i, v in enumerate(levels)]  # fmt: skip


def _contract(
    price: float | None, market: str = MARKET, closes_in: float = 14, age: float = 1
) -> Contract:
    # Two older trades at another price, so a rule that reads the wrong trade fails.
    trades = () if price is None else (
        Trade(AT - timedelta(days=age + 2), 0.5, 5, True),
        Trade(AT - timedelta(days=age + 1), 0.5, 5, True),
        Trade(AT - timedelta(days=age), price, 5, True),
    )  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _orders(*open_: Contract, changes: list[float] = YEAR, **more: float) -> list:
    return k.step(AT, open_, {SIGNALS: {k.SIGNAL: _bars(changes)}, **more})[0]


def test_base_rate_is_the_mean_and_sample_deviation_of_the_newest_changes_in_jobs():
    found = k.base_rate(_bars([9999.0, 100.0, 200.0, 300.0]), 3)
    assert found is not None
    assert found.mean == pytest.approx(200_000)
    assert found.stdev == pytest.approx(100_000)


def test_base_rate_needs_one_more_bar_than_changes():
    assert k.base_rate(_bars([100.0, 200.0]), 2) is not None
    assert k.base_rate(_bars([100.0, 200.0]), 3) is None
    assert k.base_rate([], 2) is None


def test_step_buys_the_side_whose_base_rate_is_above_its_price():
    assert _orders(_contract(0.40)) == [Order(MARKET, YES, 0.05)]  # a gap of exactly 10c
    assert _orders(_contract(0.60)) == [Order(MARKET, NO, 0.05)]
    assert _orders(_contract(0.41)) == []
    assert _orders(_contract(0.59)) == []


def test_step_reads_the_threshold_also_below_zero():
    # Every change is far above −100,000 and far below 900,000, whatever the price says.
    low, high = "KXPAYROLLS-25MAR-T-100000", "KXPAYROLLS-25MAR-T900000"
    assert _orders(_contract(0.5, low), _contract(0.5, high)) == [
        Order(low, YES, 0.05),
        Order(high, NO, 0.05),
    ]


def test_step_reads_the_band_on_the_side_it_buys():
    low, high = "KXPAYROLLS-25MAR-T-100000", "KXPAYROLLS-25MAR-T900000"
    for price, bought in {0.14: False, 0.15: True, 0.85: True, 0.86: False}.items():
        assert bool(_orders(_contract(price, low))) is bought
    assert _orders(_contract(0.25, high)) == [Order(high, NO, 0.05)]  # no costs 75c
    assert _orders(_contract(0.25, high), high=0.7) == []


def test_step_skips_a_market_and_goes_on():
    good = "KXPAYROLLS-25MAR-T150001"
    assert _orders(
        _contract(None),
        _contract(0.3, "KXPAYROLLS-25MAR"),
        _contract(0.3, closes_in=31),
        _contract(0.3, age=3.1),
        _contract(0.3, good, closes_in=30, age=3),
    ) == [Order(good, YES, 0.05)]


def test_step_gives_no_order_without_a_year_of_payrolls_and_keeps_the_state():
    open_ = [_contract(0.3)]
    assert k.step(AT, open_, {}, "kept") == ([], "kept")
    assert k.step(AT, open_, {SIGNALS: {}}, "kept") == ([], "kept")
    assert _orders(*open_, changes=YEAR[1:]) == []
    given = {SIGNALS: {k.SIGNAL: _bars(YEAR)}}
    assert k.step(AT, open_, given, "kept") == ([Order(MARKET, YES, 0.05)], "kept")


def test_step_reads_its_parameters():
    changes = [100.0, 200.0]
    given = {"days_to_close": 45, "fresh": 6, "months": 2, "gap": 0.39, "low": 0.05,
             "high": 0.2, "stake": 0.01}  # fmt: skip
    open_ = _contract(0.10, closes_in=40, age=5)
    assert _orders(open_, changes=changes, **given) == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 39, "fresh": 4, "months": 3, "gap": 0.41,
                        "low": 0.11, "high": 0.09}.items():  # fmt: skip
        assert _orders(open_, changes=changes, **{**given, name: value}) == []
