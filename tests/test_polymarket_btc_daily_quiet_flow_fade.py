"""Tests for the quiet-hour flow fade in Polymarket's daily Bitcoin markets (draw-1209224351)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_daily_quiet_flow_fade as m

HOUR = timedelta(hours=1)
END = datetime(2025, 7, 2, 16, tzinfo=UTC)  # noon in New York, in summer time
START = END - timedelta(days=1)
AT = END - 4 * HOUR
STEP = 0.01  # the size of the closes' pattern, in logs
PATTERN = (0.0, STEP, -STEP)  # each 3 hours, so a 3-hour move is 0 and σ² is 2·STEP²
COUNT = 7 * 24 + 1  # the bars that the default volatility reads


def _bars(at: datetime = AT, last: float = 0.0, count: int = COUNT) -> list[Bar]:
    """Closes in the 3-hour PATTERN, whose newest close is ``last`` above it in logs."""
    logs = [PATTERN[(k - count + 1) % 3] for k in range(count)]
    logs[-1] += last
    return [Bar((at - (count - k) * HOUR).isoformat(), {"Close": 100 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(yes: float, no: float, price: float = 0.5, closes: datetime = END,
              at: datetime = AT) -> Contract:  # fmt: skip
    """A market whose takers bought ``yes`` and ``no`` contracts in the last two hours."""
    trades = (Trade(at - 5 * HOUR, 0.5, 10_000, False),  # older than the lookback
              Trade(at - 2 * HOUR, price, yes, True),
              Trade(at - HOUR, price, no, False))  # fmt: skip
    return Contract("M", "btc-up-or-down-daily", START - HOUR, closes, trades, None, None)


def _orders(c: Contract, at: datetime = AT, bars: list[Bar] | None = None, **params: float):
    given = {**params, SIGNALS: {m.SIGNAL: _bars(at) if bars is None else bars}}
    orders, state = m.step(at, [c], given, "kept")
    assert state == "kept"
    return orders


def test_quiet_compares_the_move_with_the_volatility_of_the_hours():
    assert m.quiet(_bars(), AT, 3, 7, 0.5)
    limit = 0.5 * STEP * math.sqrt(2 * 3)  # before ``last`` adds a little to the variance
    assert m.quiet(_bars(last=limit * 0.9), AT, 3, 7, 0.5)
    assert not m.quiet(_bars(last=limit * 1.5), AT, 3, 7, 0.5)
    assert not m.quiet(_bars(last=-limit * 1.5), AT, 3, 7, 0.5)


def test_quiet_is_false_with_a_missing_hour_or_no_move():
    bars = _bars(count=COUNT + 1)
    assert m.quiet(bars, AT, 3, 7, 0.5)
    assert not m.quiet(bars[:50] + bars[51:], AT, 3, 7, 0.5)
    assert not m.quiet(bars[:-1], AT, 3, 7, 0.5)  # the newest hour isn't known
    assert not m.quiet(bars[-COUNT + 1 :], AT, 3, 7, 0.5)
    flat = [Bar(b.time, {"Close": 100.0}) for b in bars]
    assert not m.quiet(flat, AT, 3, 7, 0.5)


def test_step_fades_one_sided_flow_in_a_quiet_hour():
    assert _orders(_contract(900, 100)) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(100, 900)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(900, 100), stake=0.1) == [Order("M", NO, 0.1)]
    # The 10,000 no contracts older than the lookback don't count, or the rule would buy yes.
    assert _orders(_contract(800, 200)) == []  # 80% on one side is too weak


def test_step_keeps_the_flow_rules_of_the_taker_flow_fade():
    assert _orders(_contract(900, 100), min_volume=1001) == []
    assert _orders(_contract(900, 100, price=0.9), high=0.85) == []
    assert _orders(_contract(900, 100, price=0.9)) == []  # the default band ends at 85c


def test_step_buys_nothing_when_bitcoin_moved_or_is_unknown():
    assert _orders(_contract(900, 100), bars=_bars(last=0.05)) == []
    assert _orders(_contract(900, 100), bars=[]) == []
    assert _orders(_contract(900, 100), bars=_bars(last=0.05), quiet=10.0) == [
        Order("M", NO, m.STAKE)
    ]
    assert _orders(_contract(900, 100), bars=_bars(count=COUNT - 1)) == []


def test_step_trades_only_inside_the_markets_window():
    early = START + 2 * HOUR
    assert _orders(_contract(900, 100, at=early), at=early) == []
    first = START + 3 * HOUR
    assert _orders(_contract(900, 100, at=first), at=first) == [Order("M", NO, m.STAKE)]
    last = END - HOUR
    assert _orders(_contract(900, 100, at=last), at=last) == [Order("M", NO, m.STAKE)]
    after = END
    assert _orders(_contract(900, 100, at=after), at=after) == []
    morning = datetime(2025, 7, 2, 11, tzinfo=UTC)  # a close before 12:00 UTC has no date
    assert _orders(_contract(900, 100, closes=morning)) == []


def test_step_skips_a_market_with_no_trades():
    c = Contract("M", "btc-up-or-down-daily", START - HOUR, END, (), None, None)
    assert _orders(c) == []


def test_step_reads_its_lookback_and_days():
    # Over 6 hours, the 10,000 no contracts count, so the flow is on no and the rule buys yes.
    assert _orders(_contract(900, 100), lookback=6) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(900, 100), bars=_bars(count=25)) == []
    assert _orders(_contract(900, 100), bars=_bars(count=25), days=1) == [Order("M", NO, m.STAKE)]


def test_step_buys_nothing_without_bitcoins_bars():
    c = _contract(900, 100)
    assert m.step(AT, [c], {}, None) == ([], None)
    assert m.step(AT, [c], {SIGNALS: {}}, None) == ([], None)


def test_a_move_equal_to_the_limit_is_quiet():
    assert m.quiet(_bars(), AT, 3, 7, 0.0)  # the 3-hour move is 0
    assert _orders(_contract(900, 100), quiet=0.0) == [Order("M", NO, m.STAKE)]


def test_step_reads_the_markets_after_one_it_skips():
    morning = datetime(2025, 7, 2, 11, tzinfo=UTC)
    skipped = _contract(900, 100, closes=morning)
    given = {SIGNALS: {m.SIGNAL: _bars()}}
    orders, _ = m.step(AT, [skipped, _contract(900, 100)], given)
    assert orders == [Order("M", NO, m.STAKE)]


def test_step_reads_the_last_traded_price():
    c = _contract(900, 100)
    first = Trade(c.trades[1].time, 0.9, 900, True)  # out of the band, but not the last
    c = Contract(c.market, c.series, c.opened, c.closes, (c.trades[0], first, c.trades[2]),
                 None, None)  # fmt: skip
    assert _orders(c) == [Order("M", NO, m.STAKE)]


def test_step_reads_the_markets_after_one_with_no_trades():
    empty = Contract("E", "btc-up-or-down-daily", START - HOUR, END, (), None, None)
    orders, _ = m.step(AT, [empty, _contract(900, 100)], {SIGNALS: {m.SIGNAL: _bars()}})
    assert orders == [Order("M", NO, m.STAKE)]
