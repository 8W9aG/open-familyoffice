"""A rule gated on ``clock`` = c holds the bar that registry/README.md says (#1235).

The README's rule: at each bar's start t, the rule acts. It reads the bars closed by t, and
``clock`` reads t. Its order fills at the close of the bar that starts at t, and it holds the
position to the close of the next bar. These tests run hand-built hourly bars through the
harness's own policy and loop, and through the tick.
"""

# Reads data: units

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from open_familyoffice import tick, tick_reads, units
from open_familyoffice.data.markets.fetchers import backfill
from open_familyoffice.evaluation.harness import market, simulate, strategy_policy
from open_familyoffice.rules.bartime import HOUR, acting
from open_familyoffice.rules.interpreter_context import Context
from open_familyoffice.schedule import HOURLY
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.strategies import targets_for
from tests.test_harness import FREE

NY = ZoneInfo("America/New_York")
DAY = datetime(2026, 1, 13, tzinfo=UTC)  # a Tuesday in winter, so London time is UTC
LATER = "2026-04-01T00:00:00+00:00"  # a back-fill: every line was pulled weeks later


def _gated(zone, start, end, ticker):
    """A registered hourly strategy, changed to hold ``ticker`` long while start <= clock < end."""
    clock = {"clock": {"zone": zone}}
    rule = {"score": {"price": {}},
            "when": {"and": {"of": [{"ge": {"a": clock, "b": {"value": {"name": "start"}}}},
                                    {"lt": {"a": clock, "b": {"value": {"name": "end"}}}}]}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    s = units.load().strategies["eurusd-us-hours"]
    return replace(s, tickers=(ticker,), parameters={"start": start, "end": end}, rule=rule)


def _lines(starts, close_of=lambda i: 100.0 + i):
    """Back-filled hourly lines, one at each start, each with its own close."""
    return [{"time": t.isoformat(), "values": {"Close": close_of(i)}, "seen_at": LATER}
            for i, t in enumerate(starts)]  # fmt: skip


def _run(strategy, starts, close_of=lambda i: 100.0 + i):
    """The harness's run of ``strategy`` over the bars, and the market it ran on."""
    registry = units.load()
    ticker = strategy.tickers[0]
    source = registry.tickers[ticker].price(HOURLY)
    records = {source: _lines(starts, close_of)}
    delay = backfill(HOURLY)[source.dataset]
    m = market({ticker: records[source]}, starts[-1] + timedelta(days=30), {ticker: delay})
    policy = strategy_policy(registry, strategy, records, targets_for(strategy))
    return simulate(m, policy, FREE, 1000.0, HOURLY), m


def _held(run, m, ticker):
    """The (start, end) of each period that holds ``ticker``: from one close to the next."""
    return [(m.times[i], m.times[i + 1]) for i, w in enumerate(run.held) if w.get(ticker)]


def test_a_gate_on_c_holds_from_the_close_of_the_bar_at_c_to_the_next_close():
    starts = [DAY + i * HOUR for i in range(30)]  # a market open around the clock
    run, m = _run(_gated("Europe/London", 15, 16, "EURUSD"), starts)
    # The rule acts on the 15:00 bar. It fills at that bar's close, 16:00, and holds to the
    # close of the 16:00 bar, 17:00. So it earns the bar from 16:00 to 17:00, once a day.
    assert _held(run, m, "EURUSD") == [(DAY + 15 * HOUR, DAY + 16 * HOUR)]
    buy, sell = run.trades
    assert buy.quantity > 0 > sell.quantity
    assert buy.price == 100.0 + 15  # the close of the bar that starts at 15:00
    assert sell.price == 100.0 + 16  # the close of the bar that starts at 16:00


def test_a_gate_on_1430_new_york_holds_spy_s_last_half_hour():
    days = [datetime(2026, 1, d, tzinfo=NY) for d in (13, 14)]
    starts = [d.replace(hour=h, minute=30).astimezone(UTC) for d in days for h in range(9, 16)]
    run, m = _run(_gated("America/New_York", 14.5, 15, "SPY"), starts)
    # It acts on the 14:30 bar and fills at its close (15:30). It holds to the close of the
    # 15:30 bar, which is the session's close at 16:00.
    ny = [(a.astimezone(NY).time(), b.astimezone(NY).time()) for a, b in _held(run, m, "SPY")]
    assert ny == [(starts[5].astimezone(NY).time(), starts[6].astimezone(NY).time())] * 2
    assert all(a.hour == 14 and b.hour == 15 for a, b in ny)


def test_the_decision_reads_only_the_bars_closed_by_the_start_of_its_bar():
    registry = units.load()
    strategy = _gated("Europe/London", 15, 16, "EURUSD")
    source = registry.tickers["EURUSD"].price(HOURLY)
    starts = [DAY + i * HOUR for i in range(30)]
    seen = {}

    def targets(data, now):
        seen[now] = [datetime.fromisoformat(b.time) for b in data.ticker("EURUSD")]
        return {}

    policy = strategy_policy(registry, strategy, {source: _lines(starts)}, targets)
    for t in starts[1:]:
        policy(t, {})
        assert seen[t][-1] + HOUR == t  # the newest bar closed at t, and none closed later
    # A close planted in the bar that starts at t, the bar it fills at, changes nothing.
    rule = targets_for(_gated("Europe/London", 0, 24, "EURUSD"))
    plain = strategy_policy(registry, strategy, {source: _lines(starts)}, rule)
    planted = strategy_policy(registry, strategy,
                              {source: _lines(starts, lambda i: 1e6 if i == 15 else 100.0 + i)},
                              rule)  # fmt: skip
    assert plain(starts[15], {}) == planted(starts[15], {}) == {"EURUSD": 1.0}


@pytest.mark.parametrize(
    ("newest", "now", "want"),
    [(datetime(2026, 1, 13, 14, tzinfo=UTC), datetime(2026, 1, 13, 15, tzinfo=UTC), 15),
     (datetime(2026, 1, 13, 14, tzinfo=UTC), datetime(2026, 1, 13, 15, 59, tzinfo=UTC), 15),
     (datetime(2026, 1, 13, 14, tzinfo=UTC), datetime(2026, 1, 13, 14, 30, tzinfo=UTC), 14),
     (datetime(2026, 1, 13, 14, tzinfo=UTC), None, 15)],
)  # fmt: skip
def test_acting_is_the_hour_that_now_falls_in_on_the_newest_bar_s_grid(newest, now, want):
    assert acting(newest, now) == newest.replace(hour=want)


def test_acting_keeps_a_half_hour_grid_over_a_night():
    newest = datetime(2026, 1, 13, 15, 30, tzinfo=NY)  # SPY's last bar of a day
    open_ = datetime(2026, 1, 14, 9, 30, tzinfo=NY)
    assert acting(newest, open_) == acting(newest, open_ + timedelta(minutes=59)) == open_


def _tick_world(tmp_path, starts):
    """A store holding EURUSD's hourly bars, each pulled when it closed, and the strategy."""
    registry = units.load()
    strategy = replace(_gated("Europe/London", 15, 16, "EURUSD"), status="live")
    source = registry.tickers["EURUSD"].price(HOURLY)
    store = Store(tmp_path)
    for i, t in enumerate(starts):
        store.record(source, [Bar(t.isoformat(), {"Close": 100.0 + i})], t + HOUR, HOURLY)
    return registry, strategy, source, store


def test_the_tick_records_the_backtest_s_decision_and_fill_for_the_newest_closed_bar(tmp_path):
    starts = [DAY + i * HOUR for i in range(16)]  # the newest bar starts at 15:00
    registry, strategy, source, store = _tick_world(tmp_path, starts)
    tick_time = DAY + 16 * HOUR + timedelta(minutes=7)  # the 15:00 bar closed at 16:00
    assert tick.act_strategy(registry, store, strategy, tick_time, lambda _id: None) == "acted"
    policy = strategy_policy(registry, strategy, {source: store.records(source, HOURLY)},
                             targets_for(strategy))  # fmt: skip
    backtest = policy(starts[-1], {})
    assert backtest == {"EURUSD": 1.0}
    # The decision at the start of the 15:00 bar, filled at that bar's close.
    assert store.ledger("strategies", strategy.id) == [
        {"at": starts[-1].isoformat(), "targets": backtest, "prices": {"EURUSD": 115.0}}
    ]
    # An hour later no bar has closed since, as out of a session: the tick records nothing.
    later = tick_time + HOUR
    assert tick.act_strategy(registry, store, strategy, later, lambda _id: None) == "no new bar"
    assert len(store.ledger("strategies", strategy.id)) == 1


def test_the_tick_reads_a_back_filled_hourly_bar_from_its_close(tmp_path):
    starts = [DAY + i * HOUR for i in range(4)]
    registry = units.load()
    strategy = replace(_gated("Europe/London", 0, 24, "EURUSD"), status="live", rule=None)
    source = registry.tickers["EURUSD"].price(HOURLY)
    store = Store(tmp_path)
    pulled = starts[-1] + 2 * HOUR  # one pull, after every bar closed
    store.record(source, [Bar(t.isoformat(), {"Close": 1.0}) for t in starts], pulled, HOURLY)
    seen = []

    def targets(data, now):
        seen.append([b.time for b in data.ticker("EURUSD")])
        return {}

    assert tick.act_strategy(registry, store, strategy, pulled, lambda _id: targets) == "acted"
    # The hourly delay shows each bar from its close, not from the pull, nor a day later.
    assert seen == [[t.isoformat() for t in starts[:-1]]]


def test_the_tick_records_nothing_when_its_tickers_have_no_hourly_bar(tmp_path):
    registry, strategy, _source, store = _tick_world(tmp_path, [])
    assert tick_reads.newest_bar(registry, store, strategy) is None
    assert tick.act_strategy(registry, store, strategy, DAY, lambda _id: None) == "no new bar"


def test_the_tick_s_fill_keeps_a_ticker_s_last_close_when_it_has_no_bar_at_that_start(tmp_path):
    starts = [DAY + i * HOUR for i in range(3)]
    registry, strategy, _source, store = _tick_world(tmp_path, starts)
    assert tick_reads.fills(registry, store, strategy.tickers, starts[-1] + HOUR, HOURLY) == {
        "EURUSD": 102.0
    }
    assert tick_reads.fills(registry, store, strategy.tickers, starts[0], HOURLY) == {
        "EURUSD": 100.0
    }
    assert tick_reads.fills(registry, store, strategy.tickers, starts[0] - HOUR, HOURLY) == {}


class _Bars:
    """A feed of one ticker's hourly bars, for the interpreter's context."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, starts):
        self.bars = [Bar(t.isoformat(), {"Close": 1.0}) for t in starts]

    def ticker(self, _ticker):
        return self.bars


def test_the_context_s_clock_reads_the_bar_that_now_falls_in():
    starts = [DAY + i * HOUR for i in range(3)]  # the newest bar starts at 02:00 UTC
    clock = ("clock", {"zone": "UTC"})
    at = Context(_Bars(starts), ("X",), {}, "X", now=DAY + 5 * HOUR + timedelta(minutes=7))
    assert at.values(*clock) == [1.0, 2.0, 5.0]
    assert Context(_Bars(starts), ("X",), {}, "X").values(*clock) == [1.0, 2.0, 3.0]
    assert Context(_Bars([]), ("X",), {}, "X", now=DAY).values(*clock) == []
