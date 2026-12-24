"""Tests for the Kalshi daily reversal on volume-weighted prices between releases (#2848)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi import kalshi_quiet_day_vwap_reversal as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
CPI, PAYROLLS, FOMC = k.RELEASES


def _trade(age: float, price: float, size: float = 100) -> Trade:
    return Trade(AT - timedelta(days=age), price, size, True)


def _up(closes_in: float = 10) -> Contract:
    trades = (_trade(1.5, 0.40), _trade(0.5, 0.60))
    return Contract("UP", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def _bar(age: float) -> Bar:
    return Bar((AT - timedelta(days=age)).isoformat(), {"released": 1.0})


def test_quiet_reads_only_the_span_of_each_release():
    start, end = AT - timedelta(days=2), AT
    assert k.quiet({}, start, end)
    # A release at the start is out of the span; one at the end is in it.
    assert k.quiet({CPI: [_bar(2), _bar(3)], PAYROLLS: [_bar(-1)]}, start, end)
    assert not k.quiet({CPI: [_bar(0)]}, start, end)
    assert not k.quiet({PAYROLLS: [_bar(1.9)]}, start, end)
    assert not k.quiet({FOMC: [_bar(0.5)]}, start, end)
    # A series that is not a release of the rule doesn't count.
    other = k.Source("macro-calendar", "release.46")
    assert k.quiet({other: [_bar(1)]}, start, end)


def test_step_fades_a_move_only_between_releases():
    params = {"stake": 0.05}
    assert k.step(AT, [_up()], params, "kept") == ([Order("UP", NO, 0.05)], "kept")
    loud = {**params, SIGNALS: {CPI: [_bar(1.5)]}}
    assert k.step(AT, [_up()], loud, "kept") == ([], "kept")
    # A release before the two days doesn't stop the order.
    old = {**params, SIGNALS: {FOMC: [_bar(2.5)]}}
    assert k.step(AT, [_up()], old) == ([Order("UP", NO, 0.05)], None)


def test_step_reads_the_lookback_for_the_quiet_span():
    params = {"lookback": 2, "min_contracts": 100, SIGNALS: {PAYROLLS: [_bar(3.5)]}}
    trades = (_trade(3, 0.40), _trade(1, 0.60))
    c = Contract("UP", "KXCPI", AT - timedelta(days=60), AT + timedelta(days=10), trades,
                 None, None)  # fmt: skip
    assert k.step(AT, [c], params) == ([], None)
    assert k.step(AT, [c], {**params, SIGNALS: {PAYROLLS: [_bar(4)]}}) == (
        [Order("UP", NO, 0.02)],
        None,
    )
