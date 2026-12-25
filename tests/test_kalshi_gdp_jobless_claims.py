"""Tests for the jobless claims' side of Kalshi GDP markets (draw-1219090033)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.gdp import kalshi_gdp_jobless_claims as m

AT = datetime(2025, 6, 20, tzinfo=UTC)
CLOSES = datetime(2025, 7, 30, tzinfo=UTC)  # resolves on 2025 Q2, inside 90 days of AT
Q2 = "2025-04-01"


def _week(day: date, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value})


def _claims(inside: float, weeks: int = 4, base: int = 13) -> list[Bar]:
    """One old week at 900, ``base`` weeks at 200 to 29 March, ``weeks`` in Q2 and 1 in Q3."""
    last = date(2025, 3, 29)  # the last Saturday before Q2 2025
    before = [_week(last - timedelta(weeks=n), 200.0) for n in range(base)][::-1]
    old = [_week(last - timedelta(weeks=base), 900.0)]
    quarter = [_week(last + timedelta(weeks=n + 1), inside) for n in range(weeks)]
    return [*old, *before, *quarter, _week(date(2025, 7, 5), 900.0)]


def _params(inside: float = 180.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _claims(inside)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "ICSA")
    assert (m.BASE_WEEKS, m.MIN_WEEKS, m.MOVE) == (13, 4, 0.03)
    assert (m.DAYS_TO_CLOSE, m.LOW, m.HIGH, m.STAKE) == (90, 0.15, 0.85, 0.03)


def test_claims_rise_compares_the_quarter_with_the_weeks_before_it():
    # The older week at 900 and the week of the next quarter at 900 are not read.
    assert m.claims_rise(_claims(180.0), Q2, 13, 4) == pytest.approx(-0.1)
    assert m.claims_rise(_claims(220.0), Q2, 13, 4) == pytest.approx(0.1)
    # With 14 weeks before it, the older week at 900 is read: their mean is 250.
    assert m.claims_rise(_claims(220.0), Q2, 14, 4) == pytest.approx(-0.12)


def test_claims_rise_counts_a_week_dated_on_the_quarters_first_day_and_not_on_its_end():
    bars = [_week(date(2025, 3, 31), 100.0), _week(date(2025, 4, 1), 110.0),
            _week(date(2025, 7, 1), 500.0)]  # fmt: skip
    assert m.claims_rise(bars, Q2, 1, 1) == pytest.approx(0.1)


def test_claims_rise_reads_the_newest_vintage_of_a_week():
    revised = [*_claims(180.0, weeks=1), _week(date(2025, 4, 5), 210.0)]
    assert m.claims_rise(revised, Q2, 13, 1) == pytest.approx(0.05)
    assert m.claims_rise(revised, Q2, 13, 2) is None  # a revision is not a second week


def test_claims_rise_sorts_the_weeks_before_the_quarter():
    assert m.claims_rise(_claims(180.0)[::-1], Q2, 13, 4) == pytest.approx(-0.1)


def test_claims_rise_needs_enough_weeks():
    assert m.claims_rise(None, Q2, 13, 4) is None
    assert m.claims_rise(_claims(180.0, weeks=3), Q2, 13, 4) is None
    assert m.claims_rise(_claims(180.0), Q2, 15, 4) is None  # 14 weeks before the quarter


def test_step_buys_yes_after_a_fall_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # yes at 40c
        _contract("KXGDP-25JUL30-T3.0", 0.86),  # yes at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.85),  # yes at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.15),  # yes at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.14),  # yes at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(180.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", YES, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", YES, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_no_after_a_rise():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.85)  # no at 15c: band bottom
    cheap = _contract("KXGDP-25JUL30-T2.5", 0.90)  # no at 10c: too cheap
    assert m.step(AT, [ok, cheap], _params(220.0))[0] == [Order(ok.market, NO, m.STAKE)]


def test_step_skips_small_changes_missing_signals_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(194.2))[0] == []
    assert m.step(AT, [c], _params(205.8))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    few = {SIGNALS: {m.SIGNAL: _claims(180.0, weeks=3)}}
    assert m.step(AT, [edge, far], _params(180.0))[0] == [Order(edge.market, YES, m.STAKE)]
    assert m.step(AT, [c], few)[0] == []


def test_step_reads_each_markets_own_quarter():
    # A market closing in October 2025 resolves on Q3: one week at 900, a rise.
    q3 = _contract("KXGDP-25OCT30-T2.0", 0.50, datetime(2025, 10, 30, tzinfo=UTC))
    q2 = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [q3, q2], _params(180.0, days_to_close=140, min_weeks=1))[0] == [
        Order(q3.market, NO, m.STAKE),
        Order(q2.market, YES, m.STAKE),
    ]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # yes at 40c
    assert m.step(AT, [c], _params(180.0, move=0.11))[0] == []
    assert m.step(AT, [c], _params(180.0, days_to_close=30))[0] == []
    assert m.step(AT, [c], _params(180.0, base_weeks=15))[0] == []
    assert m.step(AT, [c], _params(180.0, min_weeks=5))[0] == []
    assert m.step(AT, [c], _params(180.0, low=0.45))[0] == []
    assert m.step(AT, [c], _params(180.0, high=0.35))[0] == []
    assert m.step(AT, [c], _params(180.0, stake=0.05))[0] == [Order(c.market, YES, 0.05)]
