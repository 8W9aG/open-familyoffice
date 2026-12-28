"""Tests for the favourites that have held, of Polymarket's daily Bitcoin markets on any day."""

# Reads data: units

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.betting import event_replay
from open_familyoffice.betting.event_contracts import YES, Contract, Order, Trade

HOUR = timedelta(hours=1)
ID = "polymarket-btc-daily-settled-favourites"


def test_the_spec_buys_a_settled_favourite_on_each_day_of_the_week():
    unit = units.load().strategies[ID]
    step = event_replay.step_for(unit)
    assert step is not None
    for day in range(7):
        at = datetime(2025, 7, 7 + day, 6, tzinfo=UTC)  # 7 July 2025 is a Monday
        closes = at.replace(hour=16)  # noon in New York, in summer time
        for before, orders in ((0.80, [Order("M", YES, 0.05)]), (0.50, [])):
            trades = (Trade(at - 4 * HOUR, before, 10, True), Trade(at, 0.80, 10, True))
            c = Contract("M", "btc-up-or-down-daily", closes - timedelta(days=2), closes, trades,
                         None, None)  # fmt: skip
            assert step(at, [c], unit.parameters, None) == (orders, None), (at, before)
