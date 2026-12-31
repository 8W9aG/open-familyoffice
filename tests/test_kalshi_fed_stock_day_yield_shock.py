"""Tests for the bet on the side that the 2-year yield took on a day of a large stock move."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.kalshi.fed import kalshi_fed_stock_day_yield_shock as m

AT = datetime(2025, 4, 10, tzinfo=UTC)
CLOSES = AT + timedelta(days=30)  # inside the window of 60 days


def _series(logs: list[float | None], rates: list[float | None]) -> tuple[list[Bar], list[Bar]]:
    """Daily bars of both series that end on the day before ``AT``; None leaves a day out."""
    times = [AT - timedelta(days=len(logs) - i) for i in range(len(logs))]
    return ([Bar(t.replace(hour=20).isoformat(), {"Close": 500 * math.exp(x)})
             for t, x in zip(times, logs, strict=True) if x is not None],
            [Bar(t.isoformat(), {"value": y}) for t, y in zip(times, rates, strict=True)
             if y is not None])  # fmt: skip


def _params(moved: float = -0.03, yield_moved: float = -0.10, **extra: float) -> dict:
    """A quiet day, then a day on which SPY and the yield move by these amounts."""
    stocks, yields = _series([0.0, 0.0, moved], [4.0, 4.0, 4.0 + yield_moved])
    return {SIGNALS: {m.STOCKS: stocks, m.YIELD: yields}, **extra}


def _contract(market: str, price: float, closes: datetime = CLOSES) -> Contract:
    trades = (Trade(AT - timedelta(hours=1), price, 5, True),)
    return Contract(market, "KXFED", AT - timedelta(days=90), closes, trades, None, None)


DOUBT = _contract("KXFED-25MAY-T4.25", 0.50)


def _side(params: dict) -> str | None:
    orders, _ = m.step(AT, [DOUBT], params)
    return orders[0].side if orders else None


def test_last_changes_reads_the_last_day_only():
    moved = m.last_changes(*_series([0.0, 0.5, 0.52], [1.0, 3.0, 2.93]))
    assert moved == (pytest.approx(0.02), -0.07)


def test_last_changes_joins_the_days_that_both_have():
    # The yield of the last day is not known, and the day before it has no close.
    moved = m.last_changes(*_series([0.0, 0.1, None, 0.4, 0.9], [1.0, 1.5, 9.0, 1.75, None]))
    assert moved == (pytest.approx(0.3), 0.25)


def test_last_changes_rounds_the_yields_change_to_hundredths():
    assert m.last_changes(*_series([0.0, 0.0], [1.0, 1.0449])) == (0.0, 0.04)


def test_last_changes_needs_two_days_in_common():
    stocks, yields = _series([0.0, 0.1], [1.0, 1.5])
    assert m.last_changes(stocks, yields) == (pytest.approx(0.1), 0.5)
    assert m.last_changes(stocks[1:], yields) is None
    assert m.last_changes(stocks, yields[1:]) is None
    assert m.last_changes(None, yields) is None
    assert m.last_changes(stocks, None) is None


@pytest.mark.parametrize("moved", [-0.03, 0.03])
@pytest.mark.parametrize(("yield_moved", "side"), [(0.10, YES), (-0.10, NO)])
def test_the_side_is_the_yields_direction_whatever_stocks_did(moved, yield_moved, side):
    assert _side(_params(moved, yield_moved)) == side


def test_both_moves_must_reach_their_thresholds():
    for sign in (-1, 1):
        assert _side(_params(moved=sign * 0.0149)) is None
        assert _side(_params(moved=sign * 0.0151)) == NO
        assert _side(_params(yield_moved=sign * 0.04)) is None
        assert _side(_params(yield_moved=sign * 0.05)) is not None
    params = _params(moved=0.02)
    exact = m.last_changes(*params[SIGNALS].values())[0]
    assert _side({**params, "move": exact}) == NO


def test_step_buys_the_threshold_in_doubt_and_keeps_the_state():
    sure = _contract("KXFED-25MAY-T4.50", 0.20)
    orders, state = m.step(AT, [sure, DOUBT], _params(), "kept")
    assert (orders, state) == ([Order(DOUBT.market, NO, m.STAKE)], "kept")
    assert m.step(AT, [DOUBT], {}, "kept") == ([], "kept")
    assert m.step(AT, [DOUBT], _params(yield_moved=0.0), "kept") == ([], "kept")


def test_step_keeps_the_side_inside_the_band_rounded_to_the_cent():
    def bought(price: float, yield_moved: float) -> bool:
        return bool(m.step(AT, [_contract("X-T4.25", price)], _params(-0.03, yield_moved))[0])

    assert bought(0.85, -0.1) and bought(0.1451, -0.1)  # no at 15c, and at 85.49c
    assert not bought(0.86, -0.1) and not bought(0.14, -0.1)
    assert bought(0.15, 0.1) and bought(0.8549, 0.1)
    assert not bought(0.14, 0.1) and not bought(0.86, 0.1)


def test_step_reads_its_parameters():
    c = _contract("KXFED-25MAY-T4.25", 0.30)  # no at 70c
    assert m.step(AT, [c], _params(low=0.75))[0] == []
    assert m.step(AT, [c], _params(high=0.65))[0] == []
    rise = _params(yield_moved=0.1, high=0.35)  # yes at 30c
    assert m.step(AT, [c], rise)[0] == [Order(c.market, YES, m.STAKE)]
    assert m.step(AT, [c], _params(days_to_close=20))[0] == []
    assert m.step(AT, [c], _params(move=0.04))[0] == []
    assert m.step(AT, [c], _params(yield_move=0.11))[0] == []
    assert m.step(AT, [c], _params(stake=0.03))[0] == [Order(c.market, NO, 0.03)]
    near = _contract("KXFED-25JUN-T4.25", 0.50, AT + timedelta(days=60))
    far = _contract("KXFED-25JUL-T4.25", 0.50, AT + timedelta(days=61))
    assert m.step(AT, [near, far], _params())[0] == [Order(near.market, NO, m.STAKE)]
