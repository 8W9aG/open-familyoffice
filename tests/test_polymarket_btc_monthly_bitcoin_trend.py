"""Tests for buying monthly Bitcoin strikes on the side of Bitcoin's trend (draw-1219074830)."""

# Reads data: units

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from itertools import accumulate

import pytest

from open_familyoffice import units
from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.betting.event_replay import step_for
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_monthly_bitcoin_trend as m

AT = datetime(2025, 3, 20, tzinfo=UTC)
ID = "polymarket-btc-monthly-bitcoin-trend"
DAY = timedelta(days=1)
# 28 daily log returns that sum to 0.14, and vary.
RISE = [0.015, -0.005] * 14


def _bars(returns: list[float], last: datetime = AT - DAY) -> list[Bar]:
    """Daily bars whose closes have these log returns. The last one starts at ``last``."""
    logs = list(accumulate(returns, initial=0.0))
    return [Bar((last - (len(logs) - 1 - k) * DAY).isoformat(), {"Close": 100 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(market: str, changes: list[float], price: float,
              closes_in: float = 11) -> Contract:  # fmt: skip
    """A market with a trade an hour before each 00:00 UTC, whose last yes price is ``price``."""
    prices = [price - sum(changes[k:]) for k in range(len(changes) + 1)]
    trades = tuple(Trade(AT - (len(changes) - k) * DAY - timedelta(hours=1), p, 5, True)
                   for k, p in enumerate(prices))  # fmt: skip
    return Contract(market, "bitcoin-hit-price-monthly", AT - 40 * DAY, AT + closes_in * DAY,
                    trades, None, None)  # fmt: skip


def _follow(returns: list[float], sign: int, days: int = 10) -> list[float]:
    """Price changes that move with (1) or against (-1) the last ``days`` returns."""
    return [sign * r for r in returns[-days:]]


def _orders(bars: list[Bar], open_: list[Contract], **params: float) -> list[Order]:
    orders, state = m.step(AT, open_, {**params, SIGNALS: {m.SIGNAL: bars}}, "kept")
    assert state == "kept"
    return orders


def test_daily_returns_are_the_last_ones_up_to_the_decision():
    assert m.daily_returns(_bars([0.3, 0.1, -0.2]), AT, 2) == pytest.approx([0.1, -0.2])


def test_daily_returns_are_unknown_with_too_few_closes_a_gap_or_a_stale_close():
    assert m.daily_returns(_bars([0.1]), AT, 2) is None
    gap = _bars([0.1, 0.1, 0.1, 0.1])
    del gap[3]
    assert m.daily_returns(gap, AT, 2) is None
    assert m.daily_returns(_bars([0.1, 0.1], last=AT - 2 * DAY), AT, 2) is None
    assert m.daily_returns([], AT, 2) is None


def test_link_is_the_correlation_on_the_same_days():
    up = _contract("UP", _follow(RISE, 1), 0.5)
    assert m.link_of(up, AT, RISE, 5) == pytest.approx(1.0)
    assert m.link_of(_contract("DOWN", _follow(RISE, -1), 0.5), AT, RISE, 5) == pytest.approx(-1.0)
    # The same changes a day late have the opposite sign, because the returns alternate.
    late = _contract("LATE", [*_follow(RISE, 1)[1:], RISE[0]], 0.5)
    assert m.link_of(late, AT, RISE, 5) == pytest.approx(-1.0)


def test_link_uses_no_more_changes_than_there_are_returns():
    # The oldest change is larger than the rest, and it is before the two returns.
    c = _contract("OLD", [0.3, 0.01, -0.01], 0.5)
    assert m.link_of(c, AT, [0.02, -0.02], 2) == pytest.approx(1.0)


def test_link_is_zero_with_too_few_changes_or_no_variation():
    five, four = _follow(RISE, 1, 5), _follow(RISE, 1, 4)
    assert m.link_of(_contract("FIVE", five, 0.5), AT, RISE, 5) == pytest.approx(1.0)
    assert m.link_of(_contract("FOUR", four, 0.5), AT, RISE, 5) == 0.0
    assert m.link_of(_contract("FLAT", [0.0] * 8, 0.5), AT, RISE, 5) == 0.0


@pytest.mark.parametrize(("sign", "gains", "loses"), [(1, YES, NO), (-1, NO, YES)])
def test_it_buys_the_side_that_gains_when_the_trend_goes_on(sign, gains, loses):
    unit = units.load().strategies[ID]
    assert step_for(unit) is m.step
    returns = [sign * r for r in RISE]
    open_ = [_contract("REACH", _follow(returns, 1), 0.5),
             _contract("DIP", _follow(returns, -1), 0.5)]  # fmt: skip
    orders = _orders(_bars(returns), open_, **unit.parameters)
    assert orders == [Order("REACH", gains, 0.02), Order("DIP", loses, 0.02)]


def test_it_trades_only_after_a_move_of_the_least_size():
    open_ = [_contract("REACH", _follow(RISE, 1), 0.5)]
    size = sum(RISE)
    assert _orders(_bars(RISE), open_, move=size - 1e-9) == [Order("REACH", YES, m.STAKE)]
    assert _orders(_bars(RISE), open_, move=size + 1e-9) == []
    fall = [-r for r in RISE]
    assert len(_orders(_bars(fall), open_, move=size - 1e-9)) == 1
    assert _orders(_bars(fall), open_, move=size + 1e-9) == []


def test_it_skips_a_weak_link_a_far_close_no_trade_and_a_price_outside_the_band():
    up, down = _follow(RISE, 1), _follow(RISE, -1)
    open_ = [
        _contract("FAR", up, 0.5, closes_in=31.01),
        Contract("NO-TRADE", "s", AT - DAY, AT + DAY, (), None, None),
        _contract("WEAK", [0.01, 0.01, -0.01, -0.01] * 2, 0.5),
        _contract("CHEAP", up, 0.14),
        _contract("DEAR", up, 0.86),
        _contract("CHEAP-NO", down, 0.86),
        _contract("DEAR-NO", down, 0.14),
        _contract("EDGE", up, 0.5, closes_in=31),
    ]
    assert [o.market for o in _orders(_bars(RISE), open_)] == ["EDGE"]


def test_the_band_and_the_link_are_inclusive():
    c = _contract("REACH", _follow(RISE, 1), 0.5)
    last = c.trades[-1].price
    assert len(_orders(_bars(RISE), [c], low=last, high=last)) == 1
    noisy = _contract("NOISY", [0.02, -0.01, 0.0, -0.01, 0.02, 0.01], 0.5)
    found = m.link_of(noisy, AT, m.daily_returns(_bars(RISE), AT, 28), 5)
    assert 0 < found < 1
    assert len(_orders(_bars(RISE), [noisy], link=found)) == 1
    assert _orders(_bars(RISE), [noisy], link=found + 1e-9) == []


def test_a_market_that_does_not_move_with_bitcoin_is_not_bought_yes():
    flat = _contract("FLAT", [0.0] * 8, 0.5)
    assert _orders(_bars(RISE), [flat], link=0.0) == [Order("FLAT", NO, m.STAKE)]


def test_its_defaults_are_the_specs_parameters():
    assert units.load().strategies[ID].parameters == {
        "lookback": m.LOOKBACK, "move": m.MOVE, "min_changes": m.MIN_CHANGES, "link": m.LINK,
        "days_to_close": m.DAYS_TO_CLOSE, "low": m.LOW, "high": m.HIGH, "stake": m.STAKE,
    }  # fmt: skip


def test_it_reads_each_parameter_by_its_name():
    returns = [0.02, -0.01, 0.02, -0.01]
    params = {"lookback": 4, "move": 0.01, "min_changes": 3, "link": 0.9, "days_to_close": 5,
              "low": 0.1, "high": 0.2, "stake": 0.05}  # fmt: skip
    three = _follow(returns, 1, 3)
    open_ = [
        _contract("IN", three, 0.12, closes_in=5),
        _contract("FEW", _follow(returns, 1, 2), 0.15, closes_in=5),
        _contract("FAR", three, 0.15, closes_in=6),
        _contract("LOW", three, 0.09, closes_in=5),
        _contract("HIGH", three, 0.21, closes_in=5),
    ]
    assert _orders(_bars(returns), open_, **params) == [Order("IN", YES, 0.05)]
    # With the defaults, 5 closes are too few.
    assert _orders(_bars(returns), open_) == []


def test_it_buys_nothing_without_the_signal():
    open_ = [_contract("M", _follow(RISE, 1), 0.5)]
    assert m.step(AT, open_, {}, "kept") == ([], "kept")
    assert m.step(AT, open_, {SIGNALS: {}}, "kept") == ([], "kept")
