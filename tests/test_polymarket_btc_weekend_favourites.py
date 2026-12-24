"""Tests for the weekend favourites in Polymarket's daily Bitcoin markets (draw-1209230842)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket import polymarket_btc_weekend_favourites as m

FRIDAY = datetime(2025, 3, 14, tzinfo=UTC)
SATURDAY = FRIDAY + timedelta(days=1)
SUNDAY = FRIDAY + timedelta(days=2)
PARAMS = {"days_to_close": 1, "low": 0.70, "high": 0.95, "stake": 0.10}


def _contract(market: str, price: float, closes: datetime) -> Contract:
    trades = (Trade(closes - timedelta(hours=17), price, 5, True),)
    return Contract(market, "btc-up-or-down-daily", closes - timedelta(days=2), closes, trades,
                    None, None)  # fmt: skip


def test_step_buys_the_favourite_on_saturday_and_sunday():
    for day in (SATURDAY, SUNDAY):
        noon = day + timedelta(hours=16)
        open_ = [_contract("UP", 0.80, noon), _contract("DOWN", 0.20, noon),
                 _contract("EVEN", 0.50, noon)]  # fmt: skip
        orders, state = m.step(day, open_, PARAMS, "kept")
        assert orders == [Order("UP", YES, 0.10), Order("DOWN", NO, 0.10)]
        assert state == "kept"


def test_step_buys_nothing_on_a_weekday():
    for day in (FRIDAY, FRIDAY - timedelta(days=4)):  # Friday and Monday
        orders, state = m.step(
            day, [_contract("UP", 0.80, day + timedelta(hours=16))], PARAMS, "kept"
        )
        assert orders == []
        assert state == "kept"


def test_step_reads_its_first_day_from_the_parameters():
    params = {**PARAMS, "from_weekday": 6}
    assert (
        m.step(SATURDAY, [_contract("UP", 0.80, SATURDAY + timedelta(hours=16))], params)[0] == []
    )
    assert m.step(SUNDAY, [_contract("UP", 0.80, SUNDAY + timedelta(hours=16))], params)[0] == [
        Order("UP", YES, 0.10)
    ]
