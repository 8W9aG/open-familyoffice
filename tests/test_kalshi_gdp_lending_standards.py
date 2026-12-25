"""Tests for the lending-standards side of Kalshi GDP markets (draw-1209064830)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_lending_standards as m

AT = datetime(2025, 7, 1, tzinfo=UTC)
CLOSES = AT + timedelta(days=45)  # inside the default 90-day window


def _bar(day: str, value: float) -> Bar:
    return Bar(f"{day}T00:00:00+00:00", {"value": value, "known": 0.0})


def _surveys(moved: float) -> list[Bar]:
    """Three surveys: 30 points, 20 points, then 20 + ``moved`` points."""
    return [_bar("2024-10-01", 30.0), _bar("2025-01-01", 20.0), _bar("2025-04-01", 20.0 + moved)]


def _params(moved: float = 12.0, **extra: float) -> dict:
    return {SIGNALS: {m.SIGNAL: _surveys(moved)}, **extra}


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=30), closes, trades, None, None)


def test_signal_source_and_defaults():
    assert (m.SIGNAL.dataset, m.SIGNAL.symbol) == ("fred", "DRTSCILM")
    assert m.DAYS_TO_CLOSE == 90
    assert m.MOVE == 10.0
    assert (m.LOW, m.HIGH) == (0.15, 0.85)
    assert m.STAKE == 0.03


def test_change_is_the_newest_survey_less_the_one_before():
    assert m.change(_surveys(12.0)) == 12.0
    assert m.change(_surveys(-7.5)) == -7.5
    # Bars out of date order: the dates, not the list order, say which survey is newest.
    assert m.change([_bar("2025-04-01", 5.0), _bar("2025-01-01", 20.0)]) == -15.0
    # A revision of the newest survey replaces its first value.
    revised = [*_surveys(12.0), _bar("2025-04-01", 25.0)]
    assert m.change(revised) == 5.0


def test_change_needs_two_surveys():
    assert m.change(None) is None
    assert m.change([]) is None
    assert m.change([_bar("2025-04-01", 5.0)]) is None
    assert m.change([_bar("2025-04-01", 5.0), _bar("2025-04-01", 9.0)]) is None


def test_step_buys_no_after_a_rise_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", None),  # no trade
        _contract("KXGDP-25JUL30-T2.5", 0.40),  # no at 60c
        _contract("KXGDP-25JUL30-T3.0", 0.14),  # no at 86c: too dear
        _contract("KXGDP-25JUL30-T3.5", 0.15),  # no at 85c: band top
        _contract("KXGDP-25JUL30-TN0.5", 0.85),  # no at 15c: band bottom, negative threshold
        _contract("KXGDP-25JUL30-T4.0", 0.86),  # no at 14c: too cheap
        _contract("KXGDP-25JUL30", 0.50),  # no threshold
    ]
    orders, state = m.step(AT, open_, _params(10.0), "kept")
    assert orders == [
        Order("KXGDP-25JUL30-T2.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-T3.5", NO, m.STAKE),
        Order("KXGDP-25JUL30-TN0.5", NO, m.STAKE),
    ]
    assert state == "kept"


def test_step_buys_yes_after_a_fall():
    ok = _contract("KXGDP-25JUL30-T2.0", 0.15)  # yes at 15c: band bottom
    dear = _contract("KXGDP-25JUL30-T2.5", 0.90)  # yes at 90c: too dear
    assert m.step(AT, [ok, dear], _params(-10.0))[0] == [Order(ok.market, YES, m.STAKE)]
    mid = _contract("KXGDP-25JUL30-T3.0", 0.40)  # yes 40c in [15c, 50c], no 60c outside
    assert m.step(AT, [mid], _params(-12.0, high=0.50))[0] == [Order(mid.market, YES, m.STAKE)]


def test_step_skips_small_changes_missing_surveys_and_far_markets():
    c = _contract("KXGDP-25JUL30-T2.0", 0.50)
    assert m.step(AT, [c], _params(9.9))[0] == []
    assert m.step(AT, [c], _params(-9.9))[0] == []
    assert m.step(AT, [c], {})[0] == []
    assert m.step(AT, [c], {SIGNALS: {}})[0] == []
    edge = _contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=90))
    far = _contract("KXGDP-25JUL30-T2.5", 0.50, AT + timedelta(days=90, seconds=1))
    assert m.step(AT, [edge, far], _params(12.0))[0] == [Order(edge.market, NO, m.STAKE)]


def test_step_honours_each_parameter():
    c = _contract("KXGDP-25JUL30-T2.0", 0.40)  # no at 60c
    assert m.step(AT, [c], _params(12.0, move=13.0))[0] == []
    assert m.step(AT, [c], _params(12.0, days_to_close=44))[0] == []
    assert m.step(AT, [c], _params(12.0, low=0.65))[0] == []
    assert m.step(AT, [c], _params(12.0, high=0.55))[0] == []
    assert m.step(AT, [c], _params(12.0, stake=0.05))[0] == [Order(c.market, NO, 0.05)]
