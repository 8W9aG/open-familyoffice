"""Tests for the Kalshi payrolls rule that reads weekly jobless claims (draw-1208211721)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_payrolls_claims as k

AT = datetime(2025, 3, 21, tzinfo=UTC)
WEEK = "2025-03-15"  # the Saturday of the week with 12 March 2025
MARKET = "KXPAYROLLS-25MAR-T150000"


def _bars(values: list[float], last: str = WEEK) -> list[Bar]:
    end = date.fromisoformat(last)
    days = [end - timedelta(weeks=len(values) - 1 - i) for i in range(len(values))]
    return [Bar(f"{d}T00:00:00+00:00", {"value": v})
            for d, v in zip(days, values, strict=True)]  # fmt: skip


def _claims(change: float) -> list[Bar]:
    return _bars([200.0] * 4 + [200.0 * (1 + change)] * 4)


def _contract(market: str = MARKET, *prices: float, closes_in: float = 14) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=40),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _params(bars: list[Bar], **more: float) -> dict:
    return {SIGNALS: {k.SIGNAL: bars}, **more}


def test_survey_week_is_the_saturday_of_the_week_with_the_12th():
    assert k.survey_week((2025, 3)) == "2025-03-15"  # the 12th is a Wednesday
    assert k.survey_week((2025, 4)) == "2025-04-12"  # the 12th is the Saturday
    assert k.survey_week((2025, 10)) == "2025-10-18"  # the 12th is a Sunday


def test_claims_change_compares_the_two_means():
    bars = _bars([900, 100, 200, 300, 400, 200, 300, 400, 600])
    assert k.claims_change(bars, WEEK, 4) == pytest.approx(0.5)
    assert k.claims_change(bars, WEEK, 2) == pytest.approx(1.0)
    assert k.claims_change(bars[1:], WEEK, 4) == pytest.approx(0.5)  # exactly enough values


def test_claims_change_leaves_out_weeks_after_the_survey_week():
    bars = [*_claims(0.1), Bar("2025-03-22T00:00:00+00:00", {"value": 9999.0})]
    assert k.claims_change(bars, WEEK, 4) == pytest.approx(0.1)


def test_claims_change_is_none_until_the_survey_week_is_known_or_when_short():
    assert k.claims_change(_bars([200.0] * 9, "2025-03-08"), WEEK, 4) is None
    assert k.claims_change(_claims(0.1)[1:], WEEK, 4) is None
    assert k.claims_change([], WEEK, 4) is None


def test_step_buys_yes_after_a_fall_of_claims_and_no_after_a_rise():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    orders, state = k.step(AT, open_, _params(_claims(-0.03)), "kept")
    assert orders == [Order(MARKET, YES, 0.05)]
    assert state == "kept"
    assert k.step(AT, open_, _params(_claims(0.03)))[0] == [Order(MARKET, NO, 0.05)]
    assert k.step(AT, open_, _params(_claims(0.015)))[0] == []
    assert k.step(AT, open_, _params(_claims(-0.015)))[0] == []
    assert k.step(AT, open_, {})[0] == []
    assert k.step(AT, open_, {SIGNALS: {}})[0] == []


def test_step_reads_the_band_on_the_side_it_buys():
    prices = {"A": 0.14, "B": 0.15, "C": 0.85, "D": 0.86}
    open_ = [_contract(f"KXPAYROLLS-25MAR-{n}", p) for n, p in prices.items()]
    orders, _ = k.step(AT, open_, _params(_claims(-0.03)))
    assert [o.market[-1] for o in orders] == ["B", "C"]
    open_ = [_contract(MARKET, 0.25)]
    assert k.step(AT, open_, _params(_claims(0.03), high=0.7))[0] == []  # no costs 75c


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),
        _contract("KXPAYROLLS", 0.5),
        _contract("KXPAYROLLS-25MAR-T1", 0.5, closes_in=31),
        _contract("KXPAYROLLS-25APR-T2", 0.5),  # its survey week isn't known yet
        _contract("KXPAYROLLS-25MAR-T3", 0.5, closes_in=30),
    ]
    orders, _ = k.step(AT, open_, _params(_claims(-0.03)))
    assert orders == [Order("KXPAYROLLS-25MAR-T3", YES, 0.05)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.10, closes_in=40)]
    bars = _bars([200.0, 198.0])
    given = {"days_to_close": 45, "weeks": 1, "move": 0.005, "low": 0.05, "high": 0.2,
             "stake": 0.01}  # fmt: skip
    assert k.step(AT, open_, _params(bars, **given))[0] == [Order(MARKET, YES, 0.01)]
    for name, value in {"days_to_close": 39, "weeks": 2, "move": 0.02, "low": 0.11,
                        "high": 0.09}.items():  # fmt: skip
        assert k.step(AT, open_, _params(bars, **{**given, name: value}))[0] == []
