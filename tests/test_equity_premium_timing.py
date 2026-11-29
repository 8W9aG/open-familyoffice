"""Equity premium timing holds SPY when the term spread forecasts a return above bills (#826)."""

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.harness import strategy_policy
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source

START = datetime(2005, 1, 3, 5, tzinfo=UTC)  # a Monday, 00:00 ET
BARS = 40 * 63 + 63 + 30  # 40 quarterly samples, a quarter ahead, and some to spare


def _days():
    out, t = [], START
    while len(out) < BARS:
        if t.weekday() < 5:
            out.append(t)
        t += timedelta(days=1)
    return out


def _line(t, values):
    return {"time": t.isoformat(), "values": values,
            "seen_at": (t + timedelta(hours=20)).isoformat()}  # fmt: skip


def _held(last_long):
    """SPY rises in the quarter after a wide spread and falls after a narrow one."""
    registry = units.load()
    strategy = registry.strategies["equity-premium-timing"]
    days = _days()
    long = [2.0 + 1.5 * math.sin(2 * math.pi * i / 700) for i in range(BARS)]
    long[-1] = last_long  # only today's yield: no past sample reads it
    price, prices = 100.0, []
    for i in range(BARS):
        prices.append(price)
        price *= 1 + 0.0008 * (long[max(i - 1, 0)] - 2.0)
    spy = registry.tickers["SPY"].sources[0]
    records = {spy: [_line(t, {"Close": p}) for t, p in zip(days, prices, strict=True)],
               Source("fred", "DGS10"): [_line(t, {"value": v})
                                         for t, v in zip(days, long, strict=True)],
               Source("fred", "DTB3"): [_line(t, {"value": 2.0}) for t in days]}  # fmt: skip
    now = days[-1] + timedelta(days=1)
    return strategy_policy(registry, strategy, records, targets_for(strategy))(now, {})


def test_the_registered_strategy_is_quarterly_with_one_predictor():
    strategy = units.load().strategies["equity-premium-timing"]
    assert (strategy.horizon, strategy.status, strategy.tickers) == (
        "quarterly",
        "prelive",
        ("SPY",),
    )
    assert [s.symbol for s in strategy.datasets] == ["DGS10", "DTB3"]
    assert len(strategy.rule["when"]["gt"]["a"]["forecast"]["x"]) == 1


def test_it_holds_spy_only_when_the_spread_forecasts_a_premium():
    assert _held(last_long=4.0) == {"SPY": 1.0}  # a wide spread has foretold rises
    assert _held(last_long=0.0) == {}  # a narrow one has foretold falls: bills
