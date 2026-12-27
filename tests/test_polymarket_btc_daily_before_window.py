"""Tests for the rule that trades Polymarket's daily Bitcoin market before its window opens."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, YES, Contract, Order, Trade
from open_familyoffice.strategies.polymarket.daily import polymarket_btc_daily_before_window as m

AT = datetime(2025, 6, 11, tzinfo=UTC)
FIRST = AT + timedelta(hours=16)  # noon New York time, in summer
CLOSES = FIRST + timedelta(days=1)
PARAMS = {"high": 0.47, "stake": 0.05}


def _contract(market: str, *prices: float, closes: datetime = CLOSES) -> Contract:
    trades = tuple(Trade(AT - timedelta(hours=len(prices) - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "btc-up-or-down-daily", AT - timedelta(hours=8), closes, trades,
                    None, None)  # fmt: skip


def test_step_buys_the_cheap_side_until_the_first_noon():
    open_ = [
        _contract("UP-CHEAP", 0.40),
        _contract("UP-AT-HIGH", 0.47),
        _contract("UP-ABOVE", 0.48),  # neither side is at 47c or less
        _contract("DOWN-ABOVE", 0.52),
        _contract("DOWN-AT-HIGH", 0.53),
        _contract("DOWN-CHEAP", 0.65),
    ]
    orders, state = m.step(AT, open_, PARAMS, "kept")
    assert orders == [
        Order("UP-CHEAP", YES, 0.05, until=FIRST),
        Order("UP-AT-HIGH", YES, 0.05, until=FIRST),
        Order("DOWN-AT-HIGH", NO, 0.05, until=FIRST),
        Order("DOWN-CHEAP", NO, 0.05, until=FIRST),
    ]
    assert state == "kept"


def test_step_reads_the_last_trade():
    orders, _ = m.step(AT, [_contract("BACK-TO-EVEN", 0.40, 0.50)], PARAMS)
    assert orders == []
    orders, _ = m.step(AT, [_contract("FELL", 0.60, 0.45)], PARAMS)
    assert orders == [Order("FELL", YES, 0.05, until=FIRST)]


def test_step_buys_nothing_without_a_trade_or_a_clear_date():
    assert m.step(AT, [_contract("NO-TRADE")], PARAMS)[0] == []
    early = CLOSES.replace(hour=11)  # a close before 12:00 UTC gives no clear date
    assert m.step(AT, [_contract("NO-DATE", 0.40, closes=early)], PARAMS)[0] == []


def test_step_trades_only_in_the_day_before_the_first_noon():
    market = _contract("M", 0.40)
    assert m.step(FIRST, [market], PARAMS)[0] == []  # the window opens now
    assert m.step(FIRST - timedelta(seconds=1), [market], PARAMS)[0] != []
    assert m.step(FIRST - timedelta(days=1), [market], PARAMS)[0] != []
    assert m.step(FIRST - timedelta(days=1, seconds=1), [market], PARAMS)[0] == []


def test_step_has_the_specs_parameters_as_defaults():
    open_ = [_contract("AT-HIGH", 0.47), _contract("ABOVE", 0.48)]
    assert m.step(AT, open_, {}) == m.step(AT, open_, PARAMS)


def test_step_reads_its_parameters():
    orders, _ = m.step(AT, [_contract("M", 0.40)], {"high": 0.40, "stake": 0.02})
    assert orders == [Order("M", YES, 0.02, until=FIRST)]
    assert m.step(AT, [_contract("M", 0.41)], {"high": 0.40})[0] == []


def test_step_goes_on_after_a_market_that_it_skips():
    orders, _ = m.step(AT, [_contract("NO-TRADE"), _contract("CHEAP", 0.40)], PARAMS)
    assert orders == [Order("CHEAP", YES, 0.05, until=FIRST)]


def test_step_rounds_the_down_price_to_a_cent():
    orders, _ = m.step(AT, [_contract("DOWN-47.4", 0.526)], PARAMS)  # 47.4c reads as 47c
    assert orders == [Order("DOWN-47.4", NO, 0.05, until=FIRST)]
