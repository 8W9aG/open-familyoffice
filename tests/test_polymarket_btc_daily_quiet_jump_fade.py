"""Tests for the quiet-hour jump fade in Polymarket's daily Bitcoin markets (draw-1217001645)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_quiet_jump_fade as m

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)
AT = END - 4 * HOUR
STEP = 0.01  # the size of the closes' pattern, in logs
PATTERN = (0.0, STEP, -STEP)  # each 3 hours, so a 3-hour move is 0 and σ² is 2·STEP²
COUNT = 7 * 24 + 1  # the bars that the default volatility reads


def _bars(at: datetime = AT, last: float = 0.0) -> list[Bar]:
    """Closes in the 3-hour PATTERN, whose newest close is ``last`` above it in logs."""
    logs = [PATTERN[(k - COUNT + 1) % 3] for k in range(COUNT)]
    logs[-1] += last
    return [Bar((at - (COUNT - k) * HOUR).isoformat(), {"Close": 100 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(before: float, now: float, closes: datetime = END, at: datetime = AT,
              ago: timedelta = 2 * HOUR) -> Contract:  # fmt: skip
    """A market that traded Up at ``before``, ``ago`` before ``at``, then at ``now``."""
    trades = (Trade(at - 10 * HOUR, 0.5, 10, True), Trade(at - ago, before, 10, True),
              Trade(at - HOUR / 2, now, 10, True))  # fmt: skip
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


def _orders(c: Contract, at: datetime = AT, bars: list[Bar] | None = None, **params: float):
    given = {**params, SIGNALS: {m.SIGNAL: _bars(at) if bars is None else bars}}
    orders, state = m.step(at, [c], given, "kept")
    assert state == "kept"
    return orders


def test_step_buys_the_side_that_fell_in_a_quiet_hour():
    assert _orders(_contract(0.50, 0.40)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, 0.60)) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(0.50, 0.60), stake=0.1) == [Order("M", NO, 0.1)]
    assert _orders(_contract(0.50, 0.41)) == []  # 9c is too small
    assert _orders(_contract(0.50, 0.45), move=0.05) == [Order("M", YES, m.STAKE)]


def test_step_reads_the_price_before_from_the_last_base_hours():
    assert _orders(_contract(0.50, 0.40, ago=3 * HOUR)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, 0.40, ago=4 * HOUR)) == []
    assert _orders(_contract(0.50, 0.40, ago=4 * HOUR), base=4) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.50, 0.40), fresh=0.25) == []  # the last trade is too old


def test_step_buys_only_a_side_in_the_band():
    assert _orders(_contract(0.30, 0.15)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.30, 0.14)) == []
    assert _orders(_contract(0.70, 0.85)) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(0.70, 0.86)) == []
    assert _orders(_contract(0.30, 0.14), low=0.1) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.70, 0.86), low=0.1) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(0.95, 0.85)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(0.96, 0.86)) == []
    assert _orders(_contract(0.96, 0.86), high=0.9) == [Order("M", YES, m.STAKE)]


def test_step_buys_nothing_when_bitcoin_moved_or_is_unknown():
    assert _orders(_contract(0.50, 0.40), bars=_bars(last=0.05)) == []
    assert _orders(_contract(0.50, 0.40), bars=[]) == []
    assert _orders(_contract(0.50, 0.40), bars=_bars(last=0.05), quiet=10.0) == [
        Order("M", YES, m.STAKE)
    ]


def test_step_trades_from_lookback_hours_after_the_first_noon_to_an_hour_before_the_second():
    for at in (START + 3 * HOUR, END - HOUR):
        assert _orders(_contract(0.50, 0.40, at=at), at=at) == [Order("M", YES, m.STAKE)]
    for at in (START + 2 * HOUR, END):
        assert _orders(_contract(0.50, 0.40, at=at), at=at) == []
    at = START + 2 * HOUR
    bars = _bars(at)
    assert _orders(_contract(0.50, 0.40, at=at), at=at, bars=bars, lookback=2) == [
        Order("M", YES, m.STAKE)
    ]
    early = datetime(2025, 7, 2, 11, tzinfo=UTC)  # before 12:00 UTC, so the date isn't clear
    assert _orders(_contract(0.50, 0.40, closes=early)) == []


def test_step_skips_a_market_with_no_trades():
    empty = Contract("M", "btc-up-or-down-daily", START, END, (), None, None)
    assert _orders(empty) == []


def test_step_reads_the_price_in_whole_cents_and_the_days_of_volatility():
    assert _orders(_contract(0.30, 0.146)) == [Order("M", YES, m.STAKE)]  # 14.6c is 15c
    day = _bars()[-25:]  # one day of bars, too few for the default week
    assert _orders(_contract(0.50, 0.40), bars=day) == []
    assert _orders(_contract(0.50, 0.40), bars=day, days=1) == [Order("M", YES, m.STAKE)]


def test_step_buys_nothing_with_no_signals_and_reads_every_market():
    orders, _ = m.step(AT, [_contract(0.50, 0.40)], {})
    assert orders == []
    still = Contract("S", "btc-up-or-down-daily", START - HOUR, END,
                     (Trade(AT - HOUR / 2, 0.5, 10, True),), None, None)  # fmt: skip
    early = _contract(0.50, 0.40, closes=datetime(2025, 7, 2, 11, tzinfo=UTC))
    orders, _ = m.step(AT, [early, still, _contract(0.50, 0.40)], {SIGNALS: {m.SIGNAL: _bars()}})
    assert orders == [Order("M", YES, m.STAKE)]
