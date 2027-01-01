"""Tests for the Kalshi payrolls rule that buys one lagging market after a stock move."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.payrolls import kalshi_payrolls_stock_lag as k

AT = datetime(2025, 3, 3, tzinfo=UTC)
MARKET = "KXPAYROLLS-25FEB-T150000"
MONTH = (2025, 2)


def _bars(older: float, newer: float, days: int) -> list[Bar]:
    end = AT - timedelta(days=1)
    return [
        Bar((end - timedelta(days=days)).isoformat(), {"Close": older}),
        Bar(end.isoformat(), {"Close": newer}),
    ]


def _params(stocks: float, days: int = 28, **more: float) -> dict:
    """The bars of a log change of ``stocks`` over ``days``."""
    return {
        SIGNALS: {k.SIGNAL: _bars(500.0, 500.0 * math.exp(stocks), days)},
        **more,
    }


def _contract(
    market: str = MARKET,
    earlier: tuple[float, float] | None = (7.0, 0.55),
    now: float | None = 0.50,
    closes_in: float = 5,
) -> Contract:
    trades: list[Trade] = []
    if earlier is not None:
        days_ago, price = earlier
        trades.append(Trade(AT - timedelta(days=days_ago), price, 5, True))
    if now is not None:
        trades.append(Trade(AT - timedelta(hours=1), now, 5, True))
    return Contract(
        market,
        "KXPAYROLLS",
        AT - timedelta(days=20),
        AT + timedelta(days=closes_in),
        tuple(trades),
        None,
        None,
    )


def _order(market: str, side: str, stake: float = 0.05, closes_in: float = 5) -> Order:
    return Order(market, side, stake, until=AT + timedelta(days=closes_in))


def test_lagging_price_requires_earlier_trade_and_no_rise():
    lookback = timedelta(days=7)
    # No trades at all.
    assert k.lagging_price(_contract(earlier=None, now=None), AT, YES, lookback) is None
    # Trade exists now, but none at or before 7 days ago.
    assert k.lagging_price(_contract(earlier=(6.0, 0.55), now=0.50), AT, YES, lookback) is None
    # Exactly at 7 days ago: flat or fallen passes, risen fails.
    assert k.lagging_price(_contract(earlier=(7.0, 0.50), now=0.50), AT, YES, lookback) == 0.50
    assert k.lagging_price(_contract(earlier=(7.0, 0.55), now=0.50), AT, YES, lookback) == 0.50
    assert k.lagging_price(_contract(earlier=(7.0, 0.45), now=0.50), AT, YES, lookback) is None
    # For NO, side_price is 1 - yes_price: yes rising from 0.40 to 0.50 means NO fell 0.60 -> 0.50.
    assert k.lagging_price(_contract(earlier=(7.0, 0.40), now=0.50), AT, NO, lookback) == 0.50
    assert k.lagging_price(_contract(earlier=(7.0, 0.50), now=0.50), AT, NO, lookback) == 0.50
    assert k.lagging_price(_contract(earlier=(7.0, 0.60), now=0.50), AT, NO, lookback) is None
    # With three trades, uses the last trade rather than index 1.
    three = Contract(
        MARKET,
        "KXPAYROLLS",
        AT - timedelta(days=20),
        AT + timedelta(days=5),
        (
            Trade(AT - timedelta(days=8), 0.55, 5, True),
            Trade(AT - timedelta(days=3), 0.70, 5, True),
            Trade(AT - timedelta(hours=1), 0.48, 5, True),
        ),
        None,
        None,
    )
    assert k.lagging_price(three, AT, YES, lookback) == 0.48


def test_step_buys_lagging_side_and_remembers_the_month():
    yes_lag = [_contract(MARKET, earlier=(7.0, 0.55), now=0.50)]
    no_lag = [_contract(MARKET, earlier=(7.0, 0.45), now=0.50)]
    assert k.step(AT, yes_lag, _params(0.05)) == ([_order(MARKET, YES)], frozenset({MONTH}))
    assert k.step(AT, no_lag, _params(-0.05)) == ([_order(MARKET, NO)], frozenset({MONTH}))
    # Small move or missing signal returns nothing and keeps prior state.
    kept = frozenset({(2025, 1)})
    assert k.step(AT, yes_lag, _params(0.02), kept) == ([], kept)
    assert k.step(AT, yes_lag, {}, kept) == ([], kept)
    assert k.step(AT, yes_lag, _params(0.05), kept)[1] == kept | {MONTH}


def test_step_skips_market_that_already_moved_and_picks_lagging_nearest_50c():
    open_ = [
        _contract("KXPAYROLLS-25FEB-MOVED", earlier=(7.0, 0.40), now=0.50),  # yes rose -> skip
        _contract("KXPAYROLLS-25FEB-LOW", earlier=(7.0, 0.20), now=0.14),  # below band -> skip
        _contract("KXPAYROLLS-25FEB-HIGH", earlier=(7.0, 0.90), now=0.86),  # above band -> skip
        _contract("KXPAYROLLS-25FEB-FAR", earlier=(7.0, 0.40), now=0.30),
        _contract("KXPAYROLLS-25FEB-NEAR", earlier=(7.0, 0.60), now=0.45),
    ]
    orders, state = k.step(AT, open_, _params(0.05))
    assert orders == [_order("KXPAYROLLS-25FEB-NEAR", YES)]
    assert state == frozenset({MONTH})
    # Tie-break by market id.
    tied = [
        _contract("KXPAYROLLS-25FEB-Z", earlier=(7.0, 0.55), now=0.50),
        _contract("KXPAYROLLS-25FEB-Y", earlier=(7.0, 0.55), now=0.50),
    ]
    assert k.step(AT, tied, _params(0.05))[0] == [_order("KXPAYROLLS-25FEB-Y", YES)]


def test_step_orders_a_month_only_once_and_goes_on_to_the_next():
    march = "KXPAYROLLS-25MAR-T150000"
    open_ = [
        _contract(MARKET, earlier=(7.0, 0.55), now=0.50),
        _contract(march, earlier=(7.0, 0.55), now=0.50),
    ]
    orders, state = k.step(AT, open_, _params(0.05), frozenset({MONTH}))
    assert orders == [_order(march, YES)]
    assert state == frozenset({MONTH, (2025, 3)})
    assert len(k.step(AT, open_, _params(0.05))[0]) == 2


def test_step_reads_band_boundaries_and_skips_invalid_markets():
    for price, bought in {0.14: False, 0.15: True, 0.85: True, 0.86: False}.items():
        open_ = [_contract(MARKET, earlier=(7.0, price + 0.02), now=price)]
        orders, state = k.step(AT, open_, _params(0.05))
        assert bool(orders) is bought
        assert state == (frozenset({MONTH}) if bought else frozenset())
    mixed = [
        _contract("KXPAYROLLS", earlier=(7.0, 0.55), now=0.50),  # no month
        _contract("KXPAYROLLS-25FEB-T1", earlier=(7.0, 0.55), now=0.50, closes_in=8),  # too far
        _contract("KXPAYROLLS-25FEB-T2", earlier=(7.0, 0.55), now=0.40, closes_in=7),  # exact edge
    ]
    assert k.step(AT, mixed, _params(0.05))[0] == [_order("KXPAYROLLS-25FEB-T2", YES, closes_in=7)]


def test_step_reads_its_parameters():
    open_ = [_contract(MARKET, earlier=(10.0, 0.15), now=0.10, closes_in=10)]
    given = {
        "days_to_close": 10,
        "lookback": 14,
        "move": 0.01,
        "price_lookback": 10,
        "low": 0.05,
        "high": 0.20,
        "stake": 0.02,
    }
    orders, _ = k.step(AT, open_, _params(0.011, days=14, **given))
    assert orders == [_order(MARKET, YES, stake=0.02, closes_in=10)]
    for name, value in {
        "days_to_close": 9,
        "lookback": 15,
        "move": 0.012,
        "price_lookback": 11,
        "low": 0.11,
        "high": 0.09,
    }.items():
        assert k.step(AT, open_, _params(0.011, days=14, **{**given, name: value}))[0] == []
