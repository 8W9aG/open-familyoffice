"""Tests for the Monday Up bet in Polymarket's daily Bitcoin markets (draw-1204110925)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.trading import polymarket_btc_monday_up as m

MONDAY = datetime(2025, 3, 17, tzinfo=UTC)
TUESDAY = MONDAY + timedelta(days=1)


def _contract(market: str, price: float | None, closes: datetime) -> Contract:
    trades = (Trade(MONDAY - timedelta(hours=1), price, 5, True),) if price is not None else ()
    return Contract(market, "btc-up-or-down-daily", MONDAY - timedelta(days=2), closes, trades,
                    None, None)  # fmt: skip


def test_step_buys_up_on_monday_in_the_market_that_closes_that_day_inside_the_band():
    noon = MONDAY + timedelta(hours=16)
    open_ = [
        _contract("LOW-EDGE", 0.35, noon),
        _contract("HIGH-EDGE", 0.65, MONDAY + timedelta(hours=23, minutes=59)),
        _contract("BELOW", 0.34, noon),
        _contract("ABOVE", 0.66, noon),
        _contract("TOMORROW", 0.5, TUESDAY + timedelta(hours=16)),
        _contract("MIDNIGHT", 0.5, TUESDAY),  # closes at the start of the next UTC day
        _contract("NO-TRADE", None, noon),
        _contract("MID", 0.5, noon),
    ]
    orders, state = m.step(MONDAY, open_, {}, "kept")
    assert orders == [Order("LOW-EDGE", YES, m.STAKE), Order("HIGH-EDGE", YES, m.STAKE),
                      Order("MID", YES, m.STAKE)]  # fmt: skip
    assert state == "kept"


def test_step_buys_nothing_on_another_day():
    c = _contract("M", 0.5, TUESDAY + timedelta(hours=16))
    orders, state = m.step(TUESDAY, [c], {}, "kept")
    assert orders == []
    assert state == "kept"


def test_step_reads_the_last_trade():
    c = _contract("M", 0.5, MONDAY + timedelta(hours=16))
    late = Trade(MONDAY - timedelta(minutes=5), 0.9, 5, True)
    moved = Contract(c.market, c.series, c.opened, c.closes, (*c.trades, late), None, None)
    assert m.step(MONDAY, [moved], {})[0] == []


def test_step_reads_its_day_band_and_stake_from_the_parameters():
    params = {"weekday": 1, "low": 0.4, "high": 0.6, "stake": 0.05}
    noon = TUESDAY + timedelta(hours=16)
    assert m.step(MONDAY, [_contract("MON", 0.5, MONDAY + timedelta(hours=16))], params)[0] == []
    assert m.step(TUESDAY, [_contract("CHEAP", 0.38, noon)], params)[0] == []
    assert m.step(TUESDAY, [_contract("DEAR", 0.62, noon)], params)[0] == []
    assert m.step(TUESDAY, [_contract("NEAR", 0.5, noon)], params)[0] == [Order("NEAR", YES, 0.05)]
