"""Tests for the chance with a volatility for each hour of the day (draw-1209203541)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from statistics import NormalDist

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_fair_value_hourly_vol as m

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)
AT = END - 4 * HOUR  # 12:00 UTC, so the hours left start at 12, 13, 14 and 15 UTC
DAYS = 2


def _bars(size: dict[int, float], at: datetime = AT, days: int = DAYS, last: float = 0.0):
    """Closes whose return in each hour of the day is ``size[hour]``, up and down in turn.

    Each hour of the day that ``size`` doesn't name has a return of 0.01.
    """
    count = days * 24
    times = [at - (count + 1 - k) * HOUR for k in range(count + 1)]
    logs = [0.0]
    for k, t in enumerate(times[1:]):
        logs.append(logs[-1] + (1 if k % 2 == 0 else -1) * size.get(t.hour, 0.01))
    logs[-1] += last
    return [
        Bar(t.isoformat(), {"Close": 100 * math.exp(x)}) for t, x in zip(times, logs, strict=True)
    ]


def _contract(price: float) -> Contract:
    trades = (Trade(AT - HOUR, price, 5, True),)
    return Contract("M", "btc-up-or-down-daily", START - HOUR, END, trades, None, None)


def test_chance_sums_the_variance_of_each_hour_of_the_day_left():
    quiet = dict.fromkeys(range(12, 16), 0.001)  # the four hours left are quiet
    bars = _bars(quiet, last=0.004)
    move = math.log(bars[-1].values["Close"]) - math.log(bars[-1 - 20].values["Close"])
    # Each hour of the day has DAYS equal squared returns, so its variance is the square.
    want = NormalDist().cdf(move / math.sqrt(4 * 0.001**2))
    assert m.chance(bars, AT, START, END, DAYS) == pytest.approx(want)
    # The decision's own last hour isn't left: one hour left is the variance of 15 UTC only.
    late = _bars(quiet, at=END - HOUR, last=0.003)
    late_move = math.log(late[-1].values["Close"]) - math.log(late[-1 - 23].values["Close"])
    assert late_move != 0
    one = m.chance(late, END - HOUR, START, END, DAYS)
    assert one == pytest.approx(NormalDist().cdf(late_move / 0.001))
    # A loud hour left widens the distribution, so the same move is less sure.
    loud = _bars({**quiet, 15: 0.05}, last=0.004)
    loud_chance = m.chance(loud, AT, START, END, DAYS)
    assert loud_chance is not None and 0.5 < loud_chance < want


def test_chance_reads_only_the_last_days_of_returns():
    bars = _bars({}, days=DAYS)
    old = _bars({}, at=AT - (DAYS * 24 + 1) * HOUR, days=DAYS, last=9.0)
    assert m.chance([*old, *bars], AT, START, END, DAYS) == pytest.approx(
        m.chance(bars, AT, START, END, DAYS)
    )


def test_chance_is_unknown_with_a_missing_hour_or_no_variance_left():
    bars = _bars({})
    assert m.chance(bars, AT, START, END, DAYS) is not None
    assert m.chance(bars[:10] + bars[11:], AT, START, END, DAYS) is None
    assert m.chance(bars[:-1], AT, START, END, DAYS) is None
    assert m.chance(bars[1:], AT, START, END, DAYS) is None
    flat_left = _bars(dict.fromkeys(range(12, 16), 0.0))
    assert m.chance(flat_left, AT, START, END, DAYS) is None


def test_step_buys_the_cheap_side_with_the_parents_rule():
    params = {"days": DAYS, SIGNALS: {m.SIGNAL: _bars({})}}
    # No move since the start, so each side's chance is a half.
    assert m.step(AT, [_contract(0.40)], params, "kept") == ([Order("M", YES, 0.05)], "kept")
    assert m.step(AT, [_contract(0.60)], params)[0] == [Order("M", NO, 0.05)]
    assert m.step(AT, [_contract(0.46)], params)[0] == []
    assert m.step(AT, [_contract(0.40)], {**params, "gap": 0.11})[0] == []
    assert m.step(AT, [_contract(0.40)], {**params, "stake": 0.01})[0] == [Order("M", YES, 0.01)]
    # Without ``days``, it reads DAYS days, more than the bars give.
    assert m.step(AT, [_contract(0.40)], {SIGNALS: params[SIGNALS]})[0] == []
    assert m.step(AT, [_contract(0.40)], {})[0] == []
