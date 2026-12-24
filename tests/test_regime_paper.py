"""The hourly tick keeps a regime portfolio's switch in its ledger, as the backtest does (#3272)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import tick
from open_familyoffice.portfolios import combined
from open_familyoffice.schedule import due
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.switching import paper
from open_familyoffice.units import Source
from tests.test_portfolios import _world
from tests.test_regime_switch import BLENDED, _read

START = datetime(2026, 1, 1, tzinfo=UTC)  # a Thursday
DAY = timedelta(days=1)
A, B, VIX = Source("prices", "AAA"), Source("prices", "BBB"), Source("prices", "VIX")
# Above 100 the condition holds. A hold of 3 skips some of these flips, so the state's path
# depends on where the switch starts.
LEVELS = [90, 110, 90, 110, 110, 90, 90, 90, 110, 90, 110, 90, 110, 110, 110, 90, 90, 110, 90, 110,
          110, 110, 90, 110, 90, 90, 110, 90, 110, 110]  # fmt: skip
DAYS = len(LEVELS)
WHEN = {"ticker": "VIX", "when": "price > $level", "parameters": {"level": 100}}
TARGETS = {"a": lambda _d, _n: {"AAA": 1.0}, "b": lambda _d, _n: {"BBB": 1.0}}


def _live(horizon="daily", **block):
    """The two-strategy registry, live, with a regime on VIX, which the portfolio never trades."""
    reg, p, _records = _world(weights=(None, None))
    reg.tickers["VIX"] = replace(reg.tickers["AAA"], id="VIX", sources=(VIX,))
    for sid, s in reg.strategies.items():
        reg.strategies[sid] = replace(s, status="live", horizon=horizon)
    regime = _read(**{**WHEN, **block}).regime
    p = replace(p, status="live", weighting="regime", regime=regime)
    reg.portfolios["p"] = p
    return reg, p


def _bars(root, days=DAYS):
    """A store with ``days`` daily bars of each series, each seen at its close."""
    store = Store(root)
    for i in range(days):
        t = START + i * DAY
        for source, close in ((A, 50.0 + i), (B, 80.0 - i), (VIX, float(LEVELS[i]))):
            store.record(source, [Bar(t.isoformat(), {"Close": close})], t + DAY)
    return store


def _records(store):
    return {s: store.records(s) for s in (A, B, VIX)}


def _ticks(reg, store, first, last=DAYS - 1):
    """Act once for each bar from ``first`` to ``last``, each time with a new store object."""
    for i in range(first, last + 1):
        at = START + i * DAY
        for sid, targets in TARGETS.items():
            store.act("strategies", sid, at, targets(None, at), {})
        now = at + DAY + timedelta(minutes=7)  # the bar has closed
        assert tick.act_portfolio(reg, Store(store.root), "p", now) == "acted"
        tickers_at = datetime.fromisoformat(store.ledger("portfolios", "p")[-1]["at"])
        assert tickers_at == at


def _backtest(reg, p, store, horizon="daily"):
    """The backtest's state and its targets at each of its decisions."""
    states, targets, last = {}, {}, None
    policy = combined(reg, p, _records(store), TARGETS, states=states)
    for i in range(DAYS):
        at = START + i * DAY
        if due(last, horizon, at):
            targets[at], last = policy(at, {}), at
    return states, targets


@pytest.fixture(autouse=True)
def a_bar_closes_a_day_after_its_start(monkeypatch):
    """The fake dataset's bars close like a real one's, so a decision never reads its own bar."""
    from open_familyoffice import tick_reads
    from open_familyoffice.evaluation import harness
    from open_familyoffice.strategies import own

    delays = {"prices": DAY}
    monkeypatch.setattr(tick_reads.fetchers, "backfill", lambda _bars: delays)
    monkeypatch.setattr(harness, "backfill", lambda _bars: delays)
    monkeypatch.setattr(own, "backfill", lambda _bars: delays)


@pytest.mark.parametrize("hold", [1, 2, 3, 4])
@pytest.mark.parametrize("first", [1, 4, 5, 6, 7, 12])
def test_the_paper_states_and_targets_are_the_backtest_s(tmp_path, hold, first):
    reg, p = _live(hold=hold)
    store = _bars(tmp_path)
    _ticks(reg, store, first)
    states, targets = _backtest(reg, p, store)
    ledger = store.ledger("portfolios", "p")
    assert len(ledger) == DAYS - first
    assert len(set(states.values())) == 2  # both states are in the path
    for line in ledger:
        at = datetime.fromisoformat(line["at"])
        assert line["regime"]["on"] is states[at]
        assert line["targets"] == targets[at]


def test_a_blend_s_paper_weights_are_the_backtest_s(tmp_path):
    reg, p = _live(**BLENDED)
    store = _bars(tmp_path)
    _ticks(reg, store, 4)
    states, targets = _backtest(reg, p, store)
    for line in store.ledger("portfolios", "p"):
        at = datetime.fromisoformat(line["at"])
        assert line["regime"] == {"on": states[at]} and line["targets"] == targets[at]
    assert line["regime"]["on"] == 110 / 200


def test_the_ledger_line_has_the_reading_the_state_and_the_decisions_since_it_was_set(tmp_path):
    reg, _p = _live(hold=3)
    store = _bars(tmp_path)
    _ticks(reg, store, 1, 5)
    # The first decision has no reading, so the state starts off. Each reads the day before.
    assert [line["regime"] for line in store.ledger("portfolios", "p")] == [
        {"reading": False, "on": False, "kept": 1},
        {"reading": True, "on": False, "kept": 2},
        {"reading": False, "on": False, "kept": 3},
        {"reading": True, "on": True, "kept": 0},
        {"reading": True, "on": True, "kept": 1},
    ]


def test_a_later_revision_of_the_data_doesn_t_change_the_state_in_the_ledger(tmp_path):
    reg, _p = _live(hold=3)
    store = _bars(tmp_path)
    _ticks(reg, store, 1, 5)
    for i in range(5):  # each past level becomes one at which the condition doesn't hold
        store.record(VIX, [Bar((START + i * DAY).isoformat(), {"Close": 1.0})], START + 6 * DAY)
    _ticks(reg, store, 6, 6)
    assert store.ledger("portfolios", "p")[-1]["regime"]["on"] is True  # kept for its hold


def test_the_next_decision_follows_the_ledger_and_not_a_replay_of_the_past(tmp_path):
    reg, p = _live(hold=10)
    store = _bars(tmp_path)
    at = START + 5 * DAY
    # The backtest is off here, so only the ledger can give this state.
    store.act("portfolios", "p", at, {}, {}, {"reading": True, "on": True, "kept": 4})
    store.acted("portfolios", "p", at)
    assert _backtest(reg, p, store)[0][at + DAY] is False
    _ticks(reg, store, 6, 6)
    line = store.ledger("portfolios", "p")[-1]
    assert line["regime"] == {"reading": False, "on": True, "kept": 5}
    assert line["targets"] == {"AAA": 1.0, "BBB": 0.0}


def test_with_a_hold_of_1_the_first_decision_does_not_replay_the_past(tmp_path):
    reg, _p = _live(hold=1)
    store = _bars(tmp_path)
    _ticks(reg, store, 8, 9)  # the condition hasn't held since the bar before
    assert [line["regime"] for line in store.ledger("portfolios", "p")] == [
        {"reading": False, "on": False, "kept": 0}, {"reading": True, "on": True, "kept": 0}
    ]  # fmt: skip


def test_an_hourly_portfolio_s_past_decisions_are_its_hourly_bars(tmp_path):
    reg, p = _live(horizon="hourly")
    hourly, hour = Source("prices", "AAA-1h"), timedelta(hours=1)
    reg.tickers["AAA"] = replace(reg.tickers["AAA"], hourly=hourly)
    store = Store(tmp_path)
    for i in range(4):
        t = START + i * hour
        store.record(hourly, [Bar(t.isoformat(), {"Close": 50.0})], t + hour, "hourly")
    store.record(A, [Bar((START - DAY).isoformat(), {"Close": 50.0})], START)
    # The fake delay is a day, so the bars before START + 3 hours show a day later.
    at = START + DAY + 3 * hour
    assert paper.history(reg, store, p, at) == [START + i * hour for i in range(4)]


def test_the_past_decisions_of_a_store_filled_later_are_its_bars_not_its_pulls(tmp_path):
    reg, p = _live()
    store = Store(tmp_path)
    late = START + 400 * DAY  # one pull gave every bar, long after each one closed
    store.record(A, [Bar((START + i * DAY).isoformat(), {"Close": 50.0}) for i in range(9)], late)
    assert paper.history(reg, store, p, START + 4 * DAY) == [START + i * DAY for i in range(4)]


def test_the_past_decisions_are_the_first_bar_of_each_earlier_period(tmp_path):
    reg, p = _live(horizon="weekly")
    store = _bars(tmp_path)
    days = [(t - START) // DAY for t in paper.history(reg, store, p, START + 20 * DAY)]
    assert days == [0, 4, 11]  # Thursday, then each Monday before the week of the decision
    assert paper.history(reg, store, p, START) == []
    assert paper.history(reg, Store(tmp_path / "empty"), p, START + 20 * DAY) == []


def test_a_bar_with_no_price_above_0_is_no_decision(tmp_path):
    reg, p = _live()
    store = Store(tmp_path)
    for i, values in enumerate(({"Close": 1.0}, {"Open": 1.0}, {"Close": 0.0}, {"Close": 0.5})):
        t = START + i * DAY
        store.record(A, [Bar(t.isoformat(), values)], t + DAY)
    assert paper.history(reg, store, p, START + 9 * DAY) == [START, START + 3 * DAY]


def test_the_switch_is_rebuilt_from_the_last_line_before_the_decision():
    def line(day, **regime):
        return {"at": (START + day * DAY).isoformat(), **({"regime": regime} if regime else {})}

    ledger = [line(1, on=True, kept=0), line(2, on=True, kept=1), line(3, on=0.5), line(4)]
    switch = paper.rebuilt(ledger, 3, START + 5 * DAY)
    assert (switch.hold, switch.state, switch.kept) == (3, True, 1)
    # A line at the decision's own time is the same decision, written twice.
    assert paper.rebuilt(ledger, 3, START + 2 * DAY).kept == 0
    assert paper.rebuilt(ledger, 3, START + DAY) is None
    assert paper.rebuilt(ledger[2:], 3, START + 5 * DAY) is None  # a blend keeps no switch
    assert paper.rebuilt([], 3, START) is None


def test_the_tick_pulls_the_series_of_each_active_condition():
    reg, p = _live()
    (condition,) = paper.conditions(reg)
    assert (condition.id, condition.status) == ("p-regime", "live")
    first, rest = tick.live_first(reg, tick.needs(reg, []))
    assert (VIX, "daily") in first and (VIX, "daily") not in rest
    reg.portfolios["p"] = replace(p, status="prelive")
    first, rest = tick.live_first(reg, tick.needs(reg, []))
    assert (VIX, "daily") in rest and (VIX, "daily") not in first
    reg.portfolios["p"] = replace(p, status="retired")
    assert (VIX, "daily") not in tick.needs(reg, [])
    reg.portfolios["p"] = replace(p, weighting=None, regime=None)
    assert paper.conditions(reg) == []


def test_a_condition_that_fails_stops_only_its_portfolio(tmp_path, monkeypatch):
    reg, _p = _live()
    store = _bars(tmp_path, 5)
    for sid in TARGETS:
        store.act("strategies", sid, START + 4 * DAY, TARGETS[sid](None, None), {})

    def broken(*_args):
        raise ValueError("x" * 400)

    monkeypatch.setattr(paper, "strategy_policy", broken)
    status = tick.act_portfolio(reg, store, "p", START + 5 * DAY + timedelta(minutes=7))
    assert status == "error: ValueError: " + "x" * 281
    assert store.ledger("portfolios", "p") == []


def test_a_portfolio_without_a_regime_has_no_regime_in_its_ledger(tmp_path):
    reg, p = _live()
    reg.portfolios["p"] = plain = replace(p, weighting=None, regime=None)
    store = _bars(tmp_path)
    assert paper.decide(reg, store, plain, START + 5 * DAY) is None
    _ticks(reg, store, 5, 5)
    (line,) = store.ledger("portfolios", "p")
    assert set(line) == {"at", "targets", "prices"}
    assert line["targets"] == {"AAA": 0.5, "BBB": 0.5}
