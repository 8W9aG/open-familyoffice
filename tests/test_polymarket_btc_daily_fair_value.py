"""Tests for Polymarket's daily Bitcoin markets against Bitcoin's price (draw-1209030206)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from statistics import NormalDist

import pytest

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_fair_value as m

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)
AT = END - 4 * HOUR
STEP = 0.01  # each hour's log return, up or down


def _bars(at: datetime = AT, last: float = 0.0, count: int = 169) -> list[Bar]:
    """Closes that go up and down by STEP in turn, and end ``last`` above that in logs."""
    logs = [STEP * (k % 2) for k in range(count)]
    logs[-1] += last
    return [Bar((at - (count - k) * HOUR).isoformat(), {"Close": 100 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(price: float | None, closes: datetime = END, age: timedelta = HOUR) -> Contract:
    trades = () if price is None else (Trade(AT - 2 * HOUR, 0.5, 5, True),
                                       Trade(AT - age, price, 5, True))  # fmt: skip
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


def _orders(c: Contract, at: datetime = AT, bars: list[Bar] | None = None, **params: float):
    given = {**params, SIGNALS: {m.SIGNAL: _bars(at) if bars is None else bars}}
    orders, state = m.step(at, [c], given, "kept")
    assert state == "kept"
    return orders


def test_window_is_noon_to_noon_in_new_york_also_when_the_clocks_change():
    noons = m.window(END)
    assert noons == (START, END)
    assert noons is not None and [t.tzinfo for t in noons] == [UTC, UTC]
    assert m.window(datetime(2025, 7, 2, 12, tzinfo=UTC)) == (START, END)  # an early market's close
    assert m.window(datetime(2025, 7, 2, 11, 59, tzinfo=UTC)) is None
    # The clocks went back on 2 November 2025, so that window has 25 hours.
    assert m.window(datetime(2025, 11, 2, 17, tzinfo=UTC)) == (
        datetime(2025, 11, 1, 16, tzinfo=UTC), datetime(2025, 11, 2, 17, tzinfo=UTC))  # fmt: skip


def test_chance_is_the_move_over_the_volatility_of_the_time_left():
    # The last close is at AT and the first at START, 20 hours before it: no move.
    assert m.chance(_bars(), AT, START, END, 168) == pytest.approx(0.5)
    bars = _bars(last=0.02)
    variance = (167 * STEP**2 + (0.02 - STEP) ** 2) / 168
    want = NormalDist().cdf(0.02 / math.sqrt(variance * 4))
    assert m.chance(bars, AT, START, END, 168) == pytest.approx(want)
    # From an odd hour, the price to beat is one STEP up.
    odd = NormalDist().cdf((0.02 - STEP) / math.sqrt(variance * 4))
    assert m.chance(bars, AT, START + HOUR, END, 168) == pytest.approx(odd)
    # Older bars don't count.
    assert m.chance([*_bars(AT - 169 * HOUR, 9.0), *bars], AT, START, END, 168) == pytest.approx(
        want
    )


def test_chance_is_unknown_with_a_missing_hour_or_no_move():
    bars = _bars(count=170)
    assert m.chance(bars, AT, START, END, 168) is not None
    assert m.chance(bars[:50] + bars[51:], AT, START, END, 168) is None
    assert m.chance(bars[:-1], AT, START, END, 168) is None  # the newest hour isn't known
    assert m.chance(bars[-168:], AT, START, END, 168) is None
    flat = [Bar(b.time, {"Close": 100.0}) for b in bars]
    assert m.chance(flat, AT, START, END, 168) is None


def test_step_buys_the_side_that_is_below_its_chance_by_the_gap():
    # The chance of each side is a half.
    assert _orders(_contract(0.40)) == [Order("M", YES, 0.05)]
    assert _orders(_contract(0.60)) == [Order("M", NO, 0.05)]
    assert _orders(_contract(0.25), gap=0.25) == [Order("M", YES, 0.05)]  # exactly the gap
    assert _orders(_contract(0.46)) == []
    assert _orders(_contract(0.54)) == []


def test_step_buys_only_in_the_band_and_on_a_fresh_trade():
    assert _orders(_contract(0.10)) == [Order("M", YES, 0.05)]
    assert _orders(_contract(0.09)) == []
    high = _bars(last=0.2)  # Up is nearly certain
    assert _orders(_contract(0.90), bars=high) == [Order("M", YES, 0.05)]
    assert _orders(_contract(0.91), bars=high) == []
    assert _orders(_contract(0.40, age=HOUR + timedelta(seconds=1))) == []
    assert _orders(_contract(None)) == []


def test_step_decides_from_an_hour_after_the_start_to_an_hour_before_the_end():
    def at(when: datetime) -> list[Order]:
        c = Contract("M", "s", START - HOUR, END, (Trade(when, 0.3, 5, True),), None, None)
        return _orders(c, when)

    assert at(START) == []
    assert at(START + HOUR) != []
    assert at(END - HOUR) != []
    assert at(END) == []


def test_step_skips_a_market_with_no_clear_date_or_no_signal_and_goes_on():
    good = _contract(0.40)
    unclear = _contract(0.40, closes=datetime(2025, 7, 2, 11, tzinfo=UTC))
    params = {SIGNALS: {m.SIGNAL: _bars()}}
    assert m.step(AT, [unclear, _contract(None), good], params)[0] == [Order("M", YES, 0.05)]
    assert m.step(AT, [good], {})[0] == []
    assert m.step(AT, [good], {SIGNALS: {}})[0] == []


def test_step_reads_its_parameters():
    assert _orders(_contract(0.46), gap=0.03) == [Order("M", YES, 0.05)]
    assert _orders(_contract(0.40), gap=0.11) == []
    assert _orders(_contract(0.40), stake=0.01) == [Order("M", YES, 0.01)]
    assert _orders(_contract(0.40), low=0.41) == []
    assert _orders(_contract(0.40), high=0.39) == []
    assert _orders(_contract(0.40, age=1.5 * HOUR), fresh=2) == [Order("M", YES, 0.05)]
    short = _bars()[-25:]
    assert _orders(_contract(0.40), bars=short) == []
    assert _orders(_contract(0.40), bars=short, lookback=24) == [Order("M", YES, 0.05)]
