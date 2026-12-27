"""Tests for the Kalshi payrolls rule that needs stocks and the 2-year yield to agree."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.payrolls import kalshi_payrolls_stock_yield_agree as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"
MONTH = (2025, 2)


def _bars(field: str, older: float, newer: float, days: int) -> list[Bar]:
    end = AT - timedelta(days=1)
    return [
        Bar((end - timedelta(days=days)).isoformat(), {field: older}),
        Bar(end.isoformat(), {field: newer}),
    ]


def _params(stocks: float, yields: float, days: int = 28, **more: float) -> dict:
    """The bars of a log change of ``stocks`` and a change of ``yields`` points."""
    return {
        SIGNALS: {
            k.STOCKS: _bars("Close", 500.0, 500.0 * math.exp(stocks), days),
            k.YIELD: _bars("value", 4.0, 4.0 + yields, days),
        },
        **more,
    }


def _contract(market: str = MARKET, *prices: float, closes_in: float = 5) -> Contract:
    count = len(prices)
    trades = tuple(Trade(AT - timedelta(hours=count - i), p, 5, True)
                   for i, p in enumerate(prices))  # fmt: skip
    return Contract(market, "KXPAYROLLS", AT - timedelta(days=20),
                    AT + timedelta(days=closes_in), trades, None, None)  # fmt: skip


def _order(market: str, side: str, stake: float = 0.05, closes_in: float = 5) -> Order:
    return Order(market, side, stake, until=AT + timedelta(days=closes_in))


@pytest.mark.parametrize(
    ("stocks", "yields", "side"),
    [
        (0.031, 0.11, YES),
        (-0.031, -0.11, NO),
        (0.031, -0.11, None),  # stocks rose on the hope of a cut
        (-0.031, 0.11, None),
        (0.029, 0.11, None),
        (0.031, 0.09, None),
        (-0.029, -0.11, None),
        (-0.031, -0.09, None),
        (0.0, 0.0, None),
    ],
)
def test_both_series_must_pass_their_move_one_way(stocks, yields, side):
    assert k.agreed_side(_params(stocks, yields)) == side


def test_an_unknown_change_favours_no_side():
    params = _params(0.05, 0.2)
    for missing in (k.STOCKS, k.YIELD):
        signals = {name: bars for name, bars in params[SIGNALS].items() if name != missing}
        assert k.agreed_side({SIGNALS: signals}) is None
    assert k.agreed_side({}) is None
    assert k.agreed_side(_params(0.05, 0.2, days=27)) is None


def test_agreed_side_reads_its_parameters():
    given = {"lookback": 14, "stock_move": 0.01, "yield_move": 0.05}
    assert k.agreed_side(_params(0.011, 0.06, days=14, **given)) == YES
    for name, value in {"lookback": 15, "stock_move": 0.012, "yield_move": 0.07}.items():
        assert k.agreed_side(_params(0.011, 0.06, days=14, **{**given, name: value})) is None


def test_step_buys_the_agreed_side_and_remembers_the_month():
    open_ = [_contract(MARKET, 0.9, 0.5)]
    assert k.step(AT, open_, _params(0.05, 0.2)) == ([_order(MARKET, YES)], frozenset({MONTH}))
    assert k.step(AT, open_, _params(-0.05, -0.2))[0] == [_order(MARKET, NO)]
    assert k.step(AT, open_, _params(0.05, -0.2)) == ([], frozenset())
    kept = frozenset({(2025, 1)})
    assert k.step(AT, open_, _params(0.05, -0.2), kept) == ([], kept)
    assert k.step(AT, open_, _params(0.05, 0.2), kept)[1] == kept | {MONTH}


def test_step_orders_a_month_only_once_and_goes_on_to_the_next():
    march = "KXPAYROLLS-25MAR-T150000"
    open_ = [_contract(MARKET, 0.5), _contract(march, 0.5)]
    orders, state = k.step(AT, open_, _params(0.05, 0.2), frozenset({MONTH}))
    assert orders == [_order(march, YES)]
    assert state == frozenset({MONTH, (2025, 3)})
    assert len(k.step(AT, open_, _params(0.05, 0.2))[0]) == 2


def test_step_buys_the_market_nearest_50c_in_the_band():
    prices = {"A": 0.14, "B": 0.30, "C": 0.62, "D": 0.40, "E": 0.86}
    open_ = [_contract(f"KXPAYROLLS-25FEB-{n}", p) for n, p in prices.items()]
    for sign, side in ((1, YES), (-1, NO)):
        orders, _ = k.step(AT, open_, _params(0.05 * sign, 0.2 * sign))
        assert orders == [_order("KXPAYROLLS-25FEB-D", side)]
    tied = [_contract("KXPAYROLLS-25FEB-Z", 0.5), _contract("KXPAYROLLS-25FEB-Y", 0.5)]
    assert k.step(AT, tied, _params(0.05, 0.2))[0] == [_order("KXPAYROLLS-25FEB-Y", YES)]


def test_step_reads_the_band_on_the_side_it_buys():
    for price, bought in {0.14: False, 0.15: True, 0.85: True, 0.86: False}.items():
        orders, state = k.step(AT, [_contract(MARKET, price)], _params(0.05, 0.2))
        assert bool(orders) is bought
        assert state == (frozenset({MONTH}) if bought else frozenset())
    # At a yes price of 20c, only the yes side is from 10c to 30c.
    cheap, band = [_contract(MARKET, 0.20)], {"low": 0.10, "high": 0.30}
    assert k.step(AT, cheap, _params(0.05, 0.2, **band))[0] == [_order(MARKET, YES)]
    assert k.step(AT, cheap, _params(-0.05, -0.2, **band))[0] == []


def test_step_skips_a_market_and_goes_on():
    open_ = [
        _contract(MARKET),  # no trade
        _contract("KXPAYROLLS", 0.5),  # no month in its id
        _contract("KXPAYROLLS-25FEB-T1", 0.5, closes_in=8),
        _contract("KXPAYROLLS-25FEB-T2", 0.4, closes_in=7),
    ]
    orders, _ = k.step(AT, open_, _params(0.05, 0.2))
    assert orders == [_order("KXPAYROLLS-25FEB-T2", YES, closes_in=7)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, 0.10, closes_in=10)]
    given = {"days_to_close": 10, "low": 0.05, "high": 0.20, "stake": 0.02}
    orders, _ = k.step(AT, open_, _params(0.05, 0.2, **given))
    assert orders == [_order(MARKET, YES, stake=0.02, closes_in=10)]
    for name, value in {"days_to_close": 9, "low": 0.11, "high": 0.09}.items():
        assert k.step(AT, open_, _params(0.05, 0.2, **{**given, name: value}))[0] == []
