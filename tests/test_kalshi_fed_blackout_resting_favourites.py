"""Tests for the Kalshi Fed blackout resting favourites strategy (draw-1211220210)."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_contracts, event_replay
from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.kalshi import kalshi_fed_blackout_resting_favourites as k

AT = datetime(2025, 3, 1, tzinfo=UTC)
UNIT = "kalshi-fed-blackout-resting-favourites"


def _contract(market: str, price: float, closes_in: float) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=40), AT + timedelta(days=closes_in),
                    trades, None, None)  # fmt: skip


def test_the_replay_finds_this_modules_step():
    strategy = units.load().strategies[UNIT]
    assert event_contracts.step_for(strategy) is k.step


def test_step_rests_each_favourite_order_until_its_contracts_close():
    params = units.load().strategies[UNIT].parameters
    yes, no = _contract("YES-AT-80", 0.80, 3), _contract("NO-AT-20", 0.20, 9)
    open_ = [yes, no, _contract("ABOVE-BAND", 0.98, 3), _contract("TOO-FAR", 0.90, 11.1)]
    orders, state = k.step(AT, open_, params, "kept")
    assert orders == [
        Order("YES-AT-80", YES, 0.10, until=yes.closes),
        Order("NO-AT-20", NO, 0.10, until=no.closes),
    ]
    assert state == "kept"


def test_a_resting_order_fills_on_a_later_day_after_a_partial_fill():
    # One small yes trade on the first day, then a larger one three days later.
    start = datetime(2025, 3, 1, tzinfo=UTC)
    trades = (
        Trade(start - timedelta(hours=1), 0.90, 5, True),
        Trade(start + timedelta(hours=2), 0.90, 10, True),
        Trade(start + timedelta(days=3, hours=2), 0.90, 1000, True),
    )
    contract = Contract("M", "KXFED", start - timedelta(days=40), start + timedelta(days=5),
                        trades, 1.0, start + timedelta(days=5))  # fmt: skip
    params = {"days_to_close": 11, "low": 0.80, "high": 0.97, "stake": 0.10}
    end = start + timedelta(days=8)
    resting = event_replay.replay([contract], k.step, params, end, capital=1000.0, fee=None)
    once = event_replay.replay([contract], event_contracts.step_for(
        units.load().strategies["kalshi-fed-blackout-favourites"]), params, end,
        capital=1000.0, fee=None)  # fmt: skip
    assert once.filled == resting.filled == 1
    assert resting.staked > 5 * once.staked
