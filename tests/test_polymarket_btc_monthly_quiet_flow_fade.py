"""Tests for the quiet-hour flow fade in Polymarket's monthly Bitcoin markets (draw-1217123354)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice.betting.event_contracts import NO, SIGNALS, YES, Contract, Order, Trade
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.polymarket import polymarket_btc_monthly_quiet_flow_fade as m

HOUR = timedelta(hours=1)
AT = datetime(2025, 7, 10, 15, tzinfo=UTC)
CLOSES = AT + timedelta(days=20)  # within the 30 days by default
STEP = 0.01  # the size of the closes' pattern, in logs
PATTERN = (0.0, STEP, -STEP)  # each 3 hours, so a 3-hour move is 0
COUNT = 7 * 24 + 1  # the bars that the default volatility reads


def _bars(at: datetime = AT, last: float = 0.0, count: int = COUNT) -> list[Bar]:
    """Closes in the 3-hour PATTERN, whose newest close is ``last`` above it in logs."""
    logs = [PATTERN[(k - count + 1) % 3] for k in range(count)]
    logs[-1] += last
    return [Bar((at - (count - k) * HOUR).isoformat(), {"Close": 100 * math.exp(x)})
            for k, x in enumerate(logs)]  # fmt: skip


def _contract(yes: float, no: float, price: float = 0.5, closes: datetime = CLOSES,
              market: str = "M") -> Contract:  # fmt: skip
    """A market whose takers bought ``yes`` and ``no`` contracts in the last two hours."""
    trades = (Trade(AT - 5 * HOUR, 0.5, 10_000, False),  # older than the lookback
              Trade(AT - 2 * HOUR, price, yes, True),
              Trade(AT - HOUR, price, no, False))  # fmt: skip
    return Contract(market, "bitcoin-hit-price-monthly", AT - timedelta(days=5), closes,
                    trades, None, None)  # fmt: skip


def _orders(*contracts: Contract, bars: list[Bar] | None = None, **params: float):
    given = {**params, SIGNALS: {m.SIGNAL: _bars() if bars is None else bars}}
    orders, state = m.step(AT, list(contracts), given, "kept")
    assert state == "kept"
    return orders


def test_step_fades_one_sided_flow_in_a_quiet_hour():
    assert _orders(_contract(900, 100)) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(100, 900)) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(900, 100), stake=0.1) == [Order("M", NO, 0.1)]
    # The 10,000 no contracts older than the lookback don't count, or the rule would buy yes.
    assert _orders(_contract(800, 200)) == []  # 80% on one side is too weak


def test_step_keeps_the_flow_rules_of_the_taker_flow_fade():
    assert _orders(_contract(900, 100), min_volume=1001) == []
    assert _orders(_contract(900, 100, price=0.9)) == []  # the default band ends at 85c
    assert _orders(_contract(900, 100, price=0.9), high=0.95) == [Order("M", NO, m.STAKE)]


def test_step_buys_nothing_when_bitcoin_moved_or_is_unknown():
    assert _orders(_contract(900, 100), bars=_bars(last=0.05)) == []
    assert _orders(_contract(900, 100), bars=[]) == []
    assert _orders(_contract(900, 100), bars=_bars(last=0.05), quiet=10.0) == [
        Order("M", NO, m.STAKE)
    ]
    assert m.step(AT, [_contract(900, 100)], {}, None) == ([], None)


def test_step_reads_only_markets_that_close_within_the_window():
    edge = AT + timedelta(days=30)
    assert _orders(_contract(900, 100, closes=edge)) == [Order("M", NO, m.STAKE)]
    assert _orders(_contract(900, 100, closes=edge + HOUR)) == []
    assert _orders(_contract(900, 100, closes=edge + HOUR), days_to_close=31) == [
        Order("M", NO, m.STAKE)
    ]


def test_step_skips_a_market_with_no_trades_and_reads_the_rest():
    empty = Contract("E", "bitcoin-hit-price-monthly", AT - HOUR, CLOSES, (), None, None)
    far = _contract(900, 100, closes=AT + timedelta(days=60), market="F")
    assert _orders(empty, far, _contract(900, 100)) == [Order("M", NO, m.STAKE)]


def test_step_reads_its_lookback_and_days():
    # Over 6 hours, the 10,000 no contracts count, so the flow is on no and the rule buys yes.
    assert _orders(_contract(900, 100), lookback=6) == [Order("M", YES, m.STAKE)]
    assert _orders(_contract(900, 100), bars=_bars(count=25)) == []
    assert _orders(_contract(900, 100), bars=_bars(count=25), days=1) == [Order("M", NO, m.STAKE)]


def test_step_leaves_out_a_trade_at_the_start_of_the_lookback():
    c = _contract(900, 100)
    edge = Trade(AT - 3 * HOUR, 0.5, 10_000, False)  # exactly 3 hours old, so not counted
    c = Contract(c.market, c.series, c.opened, c.closes, (edge, *c.trades[1:]), None, None)
    assert _orders(c) == [Order("M", NO, m.STAKE)]


def test_step_reads_the_last_traded_price():
    c = _contract(900, 100)
    # The first two trades are out of the band. Only the last trade's price is read.
    trades = (Trade(AT - 5 * HOUR, 0.95, 10, False), Trade(AT - 2 * HOUR, 0.9, 900, True),
              Trade(AT - HOUR, 0.5, 100, False))  # fmt: skip
    c = Contract(c.market, c.series, c.opened, c.closes, trades, None, None)
    assert _orders(c) == [Order("M", NO, m.STAKE)]
