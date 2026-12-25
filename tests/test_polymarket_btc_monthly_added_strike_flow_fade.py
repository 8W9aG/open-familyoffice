"""Tests for the added-strike flow fade in Polymarket's monthly Bitcoin events (draw-1218213542)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import (
    polymarket_btc_monthly_added_strike_flow_fade as a,
)

EVENT_OPEN = datetime(2026, 8, 1, 4, tzinfo=UTC)
CLOSES = datetime(2026, 9, 1, 4, tzinfo=UTC)
AT = datetime(2026, 8, 12, tzinfo=UTC)
PARAMS = {"min_volume": 500, "imbalance": 0.7, "low": 0.15, "high": 0.85}


def _contract(market: str, opened: datetime, closes: datetime = CLOSES, yes_taker: bool = True,
              price: float = 0.5, size: float = 600) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=1), price, size, yes_taker),)
    return Contract(market, "POLYMARKET-BTC-MONTHLY", opened, closes, trades, None, None)


def test_fades_one_sided_flow_in_a_young_added_strike():
    first = _contract("f", EVENT_OPEN)
    buy_yes = _contract("a", AT - timedelta(days=3), yes_taker=True)
    buy_no = _contract("b", AT - timedelta(days=3), yes_taker=False)
    orders, state = a.step(AT, [first, buy_yes, buy_no], PARAMS)
    # The event's first strike is not added, so only the two added strikes trade.
    assert orders == [Order("a", NO, 0.02), Order("b", YES, 0.02)]
    assert state == {CLOSES: EVENT_OPEN}


def test_the_event_start_is_kept_after_its_first_strike_settles():
    added = _contract("a", AT - timedelta(days=3))
    # With no earlier day, the added strike is the event's first market, so it is not added.
    assert a.step(AT, [added], PARAMS)[0] == []
    assert a.step(AT, [added], PARAMS, {CLOSES: EVENT_OPEN})[0] == [Order("a", NO, 0.02)]


def test_skips_old_strikes_yearly_events_far_closes_and_markets_with_no_trades():
    start = {CLOSES: EVENT_OPEN}
    old = _contract("o", AT - timedelta(days=7, hours=1))
    assert a.step(AT, [old], PARAMS, start)[0] == []
    year_end = datetime(2026, 12, 31, 12, tzinfo=UTC)
    yearly = _contract("y", AT - timedelta(days=3), year_end)
    assert a.step(AT, [yearly], PARAMS, {year_end: datetime(2025, 11, 24, tzinfo=UTC)})[0] == []
    empty = Contract("e", "POLYMARKET-BTC-MONTHLY", AT - timedelta(days=3), CLOSES, (), None, None)
    assert a.step(AT, [empty], PARAMS, start)[0] == []
    # A monthly event whose close is over days_to_close away is skipped too.
    assert a.step(AT, [_contract("n", AT - timedelta(days=3))], PARAMS | {"days_to_close": 10},
                  start)[0] == []  # fmt: skip


def test_bounds_are_inclusive_and_a_skipped_market_does_not_end_the_day():
    start = {CLOSES: EVENT_OPEN}
    # A strike exactly added_days after the first, and exactly young_days old, trades.
    at = EVENT_OPEN + timedelta(days=8)
    trades = (Trade(at - timedelta(days=1), 0.5, 600, True),)
    edge_add = Contract("d", "POLYMARKET-BTC-MONTHLY", EVENT_OPEN + timedelta(days=1), CLOSES,
                        trades, None, None)  # fmt: skip
    early = Contract("x", "POLYMARKET-BTC-MONTHLY", EVENT_OPEN + timedelta(hours=23), CLOSES,
                     trades, None, None)  # fmt: skip
    assert a.step(at, [early, edge_add], PARAMS, start)[0] == [Order("d", NO, 0.02)]
    # An event that spans exactly max_event_days is monthly.
    span = (CLOSES - EVENT_OPEN).days
    added = _contract("a", AT - timedelta(days=3))
    assert a.step(AT, [added], PARAMS | {"max_event_days": span}, start)[0] == [
        Order("a", NO, 0.02)
    ]
    assert a.step(AT, [added], PARAMS | {"max_event_days": span - 0.5}, start)[0] == []
    # The close exactly days_to_close away trades.
    days = (CLOSES - AT) / timedelta(days=1)
    assert a.step(AT, [added], PARAMS | {"days_to_close": days}, start)[0] == [Order("a", NO, 0.02)]


def test_reads_the_spec_parameters():
    start = {CLOSES: EVENT_OPEN}
    market = _contract("a", AT - timedelta(days=3), size=100)
    assert a.step(AT, [market], PARAMS, start)[0] == []
    params = PARAMS | {"min_volume": 50, "stake": 0.05}
    assert a.step(AT, [market], params, start)[0] == [Order("a", NO, 0.05)]
    assert a.step(AT, [market], params | {"young_days": 2}, start)[0] == []
    assert a.step(AT, [market], params | {"added_days": 30}, start)[0] == []
    assert a.step(AT, [market], params | {"lookback": 0.5}, start)[0] == []


def test_an_old_strike_does_not_end_the_day_and_the_lookback_is_strict():
    start = {CLOSES: EVENT_OPEN}
    old = _contract("o", AT - timedelta(days=8))
    young = _contract("a", AT - timedelta(days=3))
    assert a.step(AT, [old, young], PARAMS, start)[0] == [Order("a", NO, 0.02)]
    # A trade exactly one lookback before the decision is outside the lookback.
    edge = Contract("e", "POLYMARKET-BTC-MONTHLY", AT - timedelta(days=7), CLOSES,
                    (Trade(AT - timedelta(days=7), 0.5, 600, True),), None, None)  # fmt: skip
    assert a.step(AT, [edge], PARAMS, start)[0] == []
