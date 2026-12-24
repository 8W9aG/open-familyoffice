"""Tests for the yearly Polymarket Bitcoin taker-flow fade's daily choice (draw-1216132025)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import polymarket_btc_yearly_taker_flow_fade as y

AT = datetime(2025, 6, 1, tzinfo=UTC)
YEAR_END = datetime(2025, 12, 31, 12, tzinfo=UTC)
PARAMS = {"min_volume": 500, "imbalance": 0.7, "low": 0.15, "high": 0.85}


def _contract(market: str, opened: datetime, closes: datetime, yes_taker: bool = True,
              price: float = 0.5, size: float = 600) -> Contract:  # fmt: skip
    trades = (Trade(AT - timedelta(days=1), price, size, yes_taker),)
    return Contract(market, "POLYMARKET-BTC-MONTHLY", opened, closes, trades, None, None)


def test_starts_keeps_the_earliest_open_of_each_event():
    early = _contract("a", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END)
    late = _contract("b", datetime(2025, 5, 1, tzinfo=UTC), YEAR_END)
    assert y.starts([late, early], {}) == {YEAR_END: early.opened}
    # A market that settled early leaves the open set, and its open time stays known.
    assert y.starts([late], {YEAR_END: early.opened}) == {YEAR_END: early.opened}


def test_fades_one_sided_flow_in_a_yearly_market():
    buy_yes = _contract("a", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END, yes_taker=True)
    buy_no = _contract("b", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END, yes_taker=False)
    orders, state = y.step(AT, [buy_yes, buy_no], PARAMS)
    assert orders == [Order("a", NO, 0.02), Order("b", YES, 0.02)]
    assert state == {YEAR_END: buy_yes.opened}


def test_a_strike_added_late_belongs_to_its_yearly_event():
    late = _contract("b", AT - timedelta(days=5), YEAR_END)
    params = PARAMS | {"min_event_days": 300}
    assert y.step(AT, [late], params)[0] == []
    orders, _ = y.step(AT, [late], params, {YEAR_END: datetime(2024, 12, 30, tzinfo=UTC)})
    assert orders == [Order("b", NO, 0.02)]


def test_skips_monthly_events_markets_near_the_close_and_markets_with_no_trades():
    monthly = _contract("m", datetime(2025, 6, 1, tzinfo=UTC), datetime(2025, 7, 1, tzinfo=UTC))
    near = _contract("n", datetime(2024, 12, 30, tzinfo=UTC), AT + timedelta(days=30))
    empty = Contract("e", "POLYMARKET-BTC-MONTHLY", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END,
                     (), None, None)  # fmt: skip
    assert y.step(AT, [monthly, near, empty], PARAMS)[0] == []
    # The market just past the bound trades.
    past = _contract("p", datetime(2024, 12, 30, tzinfo=UTC), AT + timedelta(days=30, hours=1))
    assert y.step(AT, [past], PARAMS)[0] == [Order("p", NO, 0.02)]


def test_reads_the_spec_parameters():
    market = _contract("a", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END, size=100)
    assert y.step(AT, [market], PARAMS)[0] == []
    params = PARAMS | {"min_volume": 50, "stake": 0.05}
    assert y.step(AT, [market], params)[0] == [Order("a", NO, 0.05)]
    assert y.step(AT, [market], params | {"min_days_to_close": 300})[0] == []
    assert y.step(AT, [market], params | {"min_event_days": 400})[0] == []
    assert y.step(AT, [market], params | {"lookback": 0.5})[0] == []


def test_bounds_are_strict_and_a_skipped_market_does_not_end_the_day():
    yearly = _contract("y", datetime(2024, 12, 30, tzinfo=UTC), YEAR_END)
    # An event that spans exactly min_event_days is not yearly.
    exact = PARAMS | {"min_event_days": (YEAR_END - yearly.opened).days + 0.5}
    assert y.step(AT, [yearly], exact)[0] == []
    # A monthly market first in the list doesn't stop the rule from reading the next market.
    monthly = _contract("m", datetime(2025, 6, 1, tzinfo=UTC), datetime(2025, 7, 1, tzinfo=UTC))
    assert y.step(AT, [monthly, yearly], PARAMS)[0] == [Order("y", NO, 0.02)]
    # A trade exactly one lookback before the decision is outside the lookback.
    edge = Contract("e", "POLYMARKET-BTC-MONTHLY", yearly.opened, YEAR_END,
                    (Trade(AT - timedelta(days=7), 0.5, 600, True),), None, None)  # fmt: skip
    assert y.step(AT, [edge], PARAMS)[0] == []
