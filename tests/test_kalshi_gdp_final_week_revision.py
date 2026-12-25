"""Tests for the final-week GDPNow revision on Kalshi's GDP markets (draw-1210123039)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_gdp_final_week_revision as m

AT = datetime(2025, 7, 25, tzinfo=UTC)
WEEK_AGO = AT - timedelta(days=7)
CLOSES = datetime(2025, 7, 30, 12, tzinfo=UTC)  # the advance estimate of the second quarter
Q2 = "2025-04-01"


def _contract(market: str, price: float | None, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "KXGDP", AT - timedelta(days=60), closes, trades, None, None)


def _params(nowcast: float | None, **extra: float) -> dict:
    bars = [Bar(f"{Q2}T00:00:00+00:00", {"value": nowcast, "known": 0.0})] if nowcast else []
    return {SIGNALS: {m.SIGNAL: bars}, **extra}


def _history(value: float = 2.0) -> m.History:
    return {Q2: [(WEEK_AGO - timedelta(days=1), 9.9), (WEEK_AGO, value)]}


def test_noted_reads_the_latest_nowcast_at_or_before_a_time():
    history = {Q2: [(WEEK_AGO, 2.0), (AT, 2.5)]}
    assert m.noted(history, Q2, AT) == 2.5
    assert m.noted(history, Q2, AT - timedelta(seconds=1)) == 2.0
    assert m.noted(history, Q2, WEEK_AGO - timedelta(seconds=1)) is None
    assert m.noted(history, "2025-01-01", AT) is None


def test_a_rise_buys_yes_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.5", None),  # no trade: skipped, and the rest still read.
        _contract("KXGDP-25JUL30-T2.0", 0.50),  # yes at 50c.
        _contract("KXGDP-25JUL30-T1.0", 0.85),  # yes at 85c: the band's top.
        _contract("KXGDP-25JUL30-T0.5", 0.86),  # yes at 86c: too dear.
        _contract("KXGDP-25JUL30-T3.0", 0.15),  # yes at 15c: the band's foot.
        _contract("KXGDP-25JUL30-T4.0", 0.14),  # yes at 14c: too cheap.
        _contract("KXGDP-25JUL30", 0.50),  # no threshold.
    ]
    orders, _ = m.step(AT, open_, _params(2.3), _history())
    assert orders == [
        Order("KXGDP-25JUL30-T2.0", YES, m.STAKE),
        Order("KXGDP-25JUL30-T1.0", YES, m.STAKE),
        Order("KXGDP-25JUL30-T3.0", YES, m.STAKE),
    ]


def test_a_fall_buys_no_inside_the_band():
    open_ = [
        _contract("KXGDP-25JUL30-T2.0", 0.40),  # no at 60c.
        _contract("KXGDP-25JUL30-T1.0", 0.90),  # no at 10c: too cheap.
    ]
    orders, _ = m.step(AT, open_, _params(1.7), _history())
    assert orders == [Order("KXGDP-25JUL30-T2.0", NO, m.STAKE)]


def test_a_small_change_buys_nothing():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50)]
    assert m.step(AT, open_, _params(2.29), _history())[0] == []
    assert m.step(AT, open_, _params(1.71), _history())[0] == []


def test_the_rule_reads_only_the_final_week():
    far = _contract("KXGDP-25AUG30-T2.0", 0.50, AT + timedelta(days=7, seconds=1))
    edge = _contract("KXGDP-25AUG01-T2.0", 0.50, AT + timedelta(days=7))
    orders, _ = m.step(AT, [far, edge], _params(2.5), _history())
    assert orders == [Order("KXGDP-25AUG01-T2.0", YES, m.STAKE)]


def test_no_nowcast_now_or_a_week_ago_buys_nothing():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50)]
    assert m.step(AT, open_, _params(None), _history())[0] == []
    # Only a nowcast noted less than a week ago: no change can be read.
    recent = {Q2: [(WEEK_AGO + timedelta(days=1), 2.0)]}
    assert m.step(AT, open_, _params(2.5), recent)[0] == []


def test_the_state_notes_each_decisions_nowcast_and_starts_empty():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50)]
    orders, state = m.step(WEEK_AGO, open_, _params(2.0), None)
    assert orders == []
    assert state == {Q2: [(WEEK_AGO, 2.0)]}
    orders, state = m.step(AT, open_, _params(2.4), state)
    assert orders == [Order("KXGDP-25JUL30-T2.0", YES, m.STAKE)]
    assert state == {Q2: [(WEEK_AGO, 2.0), (AT, 2.4)]}


def test_parameters_override_the_defaults():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50, AT + timedelta(days=10))]
    params = _params(2.1, days_to_close=14, revision=0.1, lookback=8, stake=0.01)
    # A week ago the nowcast was 2.1, eight days ago 2.0: only the 8-day lookback sees a change.
    history = {Q2: [(AT - timedelta(days=8), 2.0), (WEEK_AGO, 2.1)]}
    assert m.step(AT, open_, params, history)[0] == [Order("KXGDP-25JUL30-T2.0", YES, 0.01)]
    assert m.step(AT, open_, {**params, "lookback": 7}, history)[0] == []


def test_the_band_can_be_set_and_is_read_on_the_sides_price():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.80)]  # yes at 80c, no at 20c.
    assert m.step(AT, open_, _params(2.5, low=0.4, high=0.9), _history())[0] == [
        Order("KXGDP-25JUL30-T2.0", YES, m.STAKE)
    ]
    assert m.step(AT, open_, _params(2.5, low=0.85), _history())[0] == []
    assert m.step(AT, open_, _params(2.5, high=0.75), _history())[0] == []


def test_each_quarter_has_its_own_change():
    q3 = _contract("KXGDP-25OCT30-T2.0", 0.50, datetime(2025, 10, 30, 12, tzinfo=UTC))
    q4 = _contract("KXGDP-26JAN30-T2.0", 0.50, datetime(2026, 1, 30, 12, tzinfo=UTC))  # no nowcast
    open_ = [q4, q3, _contract("KXGDP-25JUL30-T2.0", 0.50)]
    params = _params(2.5, days_to_close=200)
    params[SIGNALS][m.SIGNAL].append(Bar("2025-07-01T00:00:00+00:00", {"value": 1.0}))
    history = {**_history(), "2025-07-01": [(WEEK_AGO, 1.1)]}  # the third quarter: -0.1 only
    assert m.step(AT, open_, params, history)[0] == [Order("KXGDP-25JUL30-T2.0", YES, m.STAKE)]


def test_a_change_is_rounded_to_six_decimals():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50)]
    assert m.step(AT, open_, _params(2.29999994), _history())[0] == [
        Order("KXGDP-25JUL30-T2.0", YES, m.STAKE)
    ]


def test_no_signal_buys_nothing_and_notes_nothing():
    open_ = [_contract("KXGDP-25JUL30-T2.0", 0.50)]
    assert m.step(AT, open_, {}, None) == ([], {})
    assert m.step(AT, open_, {SIGNALS: {}}, None) == ([], {})
