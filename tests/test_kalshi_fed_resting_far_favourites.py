"""Tests for the Kalshi Fed resting far favourites strategy (draw-1216173956)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts, event_replay
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_resting_far_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-fed-resting-far-favourites"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_step_rests_each_favourite_order_until_the_window_ends():
    params = units.load().strategies[UNIT].parameters
    yes, no = _contract("YES-AT-80", 0.80, 60), _contract("NO-AT-20", 0.20, 119)
    open_ = [yes, no, _contract("ABOVE-BAND", 0.98, 60), _contract("TOO-NEAR", 0.90, 29),
             _contract("TOO-FAR", 0.90, 121)]  # fmt: skip
    orders, state = k.step(AT, open_, params, "kept")
    assert orders == [
        Order("YES-AT-80", YES, 0.02, until=yes.closes - timedelta(days=30)),
        Order("NO-AT-20", NO, 0.02, until=no.closes - timedelta(days=30)),
    ]
    assert state == "kept"


def test_the_window_end_defaults_to_the_familys_nearest_day():
    params = {"days_to_close": 120, "low": 0.75, "high": 0.95, "stake": 0.02}
    yes = _contract("YES-AT-90", 0.90, 60)
    orders, _ = k.step(AT, [yes], params)
    assert orders == [Order("YES-AT-90", YES, 0.02, until=yes.closes - timedelta(days=30))]


def test_the_window_end_follows_the_specs_nearest_day():
    params = {"min_days_to_close": 45, "days_to_close": 120, "low": 0.75, "high": 0.95,
              "stake": 0.02}  # fmt: skip
    yes = _contract("YES-AT-90", 0.90, 60)
    orders, _ = k.step(AT, [yes], params)
    assert orders == [Order("YES-AT-90", YES, 0.02, until=yes.closes - timedelta(days=45))]


def test_a_resting_order_fills_on_a_later_day_but_not_after_the_window():
    # A small yes trade comes on the first day, and a larger one three days later. A huge
    # one comes in the last 30 days, and the order must miss it.
    start = AT
    closes = start + timedelta(days=40)
    trades = (
        Trade(start - timedelta(hours=1), 0.90, 5, True),
        Trade(start + timedelta(hours=2), 0.90, 10, True),
        Trade(start + timedelta(days=3, hours=2), 0.90, 100, True),
        Trade(closes - timedelta(days=20), 0.90, 100000, True),
    )
    contract = Contract("M", "KXFED", start - timedelta(days=40), closes, trades, 1.0, closes)
    params = {"min_days_to_close": 30, "days_to_close": 120, "low": 0.75, "high": 0.95,
              "stake": 0.02}  # fmt: skip
    end = closes + timedelta(days=2)
    resting = event_replay.replay([contract], k.step, params, end, capital=100000.0, fee=None)
    once = event_replay.replay([contract], event_contracts.step_for(
        units.load().strategies["kalshi-fed-long-dated-favourites"]), params, end,
        capital=100000.0, fee=None)  # fmt: skip
    assert once.filled == resting.filled == 1
    # Each fill pays a fee on its cost, so the stakes are a little above the prices paid.
    assert 0.90 * 10 <= once.staked < 0.90 * 11
    assert 0.90 * 110 <= resting.staked < 0.90 * 120  # far below the stake of 2,000
