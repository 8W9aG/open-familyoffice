"""The ``followed`` input: the positions that the chosen 13F filers opened and closed (#3391)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import expr, spec, strategies
from open_familyoffice.data.markets.filer_holdings import DATASET, FILER, SIGN
from open_familyoffice.grammar import filer_reads
from open_familyoffice.interpreter import Context, interpret
from open_familyoffice.store import KNOWN, Bar
from open_familyoffice.strategies import own
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

DAY = timedelta(days=1)
START = datetime(2025, 1, 1, tzinfo=UTC)
PA, PB = Source("prices", "A"), Source("prices", "B")
A1, A2, B1 = Source(DATASET, "A1"), Source(DATASET, "A2"), Source(DATASET, "B1")
ARGS = {"pick": "skill", "least": "least", "hold": "hold", "share": "share"}
PARAMETERS = {"least": 2, "hold": 2, "share": 0.5}


def _registry():
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", DATASET)}  # fmt: skip
    tickers = {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", (PA, A1, A2)),
               "B": Ticker("B", "B", "equities", "NYSE", True, "USD", (PB, B1))}  # fmt: skip
    return Registry(datasets, tickers, {}, {})


def _closes(count, first, step):
    return [Bar((START + i * DAY).isoformat(), {"Close": first + step * i}) for i in range(count)]


def _event(day, filer, sign, n=0, known=None):
    """A filer's position: filed on ``day``, public at the start of the next unless ``known``."""
    at = START + day * DAY + n * timedelta(microseconds=1)
    public = known if known is not None else (START + (day + 1) * DAY).timestamp()
    return Bar(at.isoformat(), {FILER: float(filer), SIGN: sign, KNOWN: public})


# A rises and B falls. Filer 9 opens A on day 0 and closes B on day 1: both outcomes are above
# 0, one in each ticker. Filer 10 does the reverse. On day 4, filer 9 opens A and 10 closes it.
# The hash at a share of 0.5 chooses 10, not 9. Filer 11 moves from A's first CUSIP to its
# second on day 4: its events cancel.
A1_EVENTS = [_event(0, 9, 1.0), _event(0, 10, -1.0, 1), _event(4, 9, 1.0),
             _event(4, 10, -1.0, 1), _event(4, 11, -1.0, 2)]  # fmt: skip
A2_EVENTS = [_event(4, 11, 1.0)]
B1_EVENTS = [_event(1, 9, -1.0), _event(1, 10, 1.0, 1)]


def _series(count=7):
    return {PA: _closes(count, 10.0, 1.0), PB: _closes(count, 20.0, -1.0), A1: A1_EVENTS,
            A2: A2_EVENTS, B1: B1_EVENTS}  # fmt: skip


def _ctx(series, now, ticker="A", history=None, parameters=PARAMETERS):
    data = strategies.Data(_registry(), series)
    return Context(data, ("A", "B"), parameters, ticker, now,
                   history={} if history is None else history)  # fmt: skip


def test_a_filer_is_ranked_on_its_outcomes_in_every_ticker():
    now = START + 7 * DAY
    # Day 0's events are public at bar 1 and end at bar 3; day 1's at bar 2, ending at bar 4.
    # So at bar 5 filers 9 and 10 each have two outcomes, one in each ticker.
    assert filer_reads.on_bars(_ctx(_series(), now), ARGS) == [0, 0, 0, 0, 0, 1.0, 0]
    hashed = filer_reads.on_bars(_ctx(_series(), now), ARGS | {"pick": "hash"})
    assert hashed == [0, 0, 0, 0, 0, -1.0, 0]
    assert filer_reads.on_bars(_ctx(_series(), now, "B"), ARGS) == [0.0] * 7
    kept = filer_reads.ledger(_ctx(_series(), now), ARGS)
    assert set(kept.records) == {9, 10}  # filer 11's events cancel
    first, second = 13 / 11 - 1, 16 / 18 - 1  # A from bar 1 to 3, and B from bar 2 to 4
    assert kept.records[9].n == 2
    assert kept.records[9].total == pytest.approx(first - second)
    assert kept.records[10].total == pytest.approx(second - first)
    assert kept.records[10].squares == pytest.approx(first**2 + second**2)


def test_only_outcomes_that_ended_count():
    now = START + 7 * DAY
    # With a hold of 3, day 1's outcome ends at bar 5, at its close: it counts at bar 5.
    three = {**PARAMETERS, "hold": 3}
    assert filer_reads.on_bars(_ctx(_series(), now, parameters=three), ARGS)[5] == 1.0
    # With a hold of 4, it ends at bar 6, after the choice: nobody is eligible at bar 5.
    four = {**PARAMETERS, "hold": 4}
    assert filer_reads.on_bars(_ctx(_series(), now, parameters=four), ARGS) == [0.0] * 7


def test_an_event_before_the_ticker_s_first_bar_is_left_out():
    early = _event(-2, 9, 1.0)  # public at the start of day -1: before bar 0
    on_time = _event(-1, 10, 1.0)  # public at bar 0's time
    series = _series() | {A1: [early, on_time, *A1_EVENTS]}
    kept = filer_reads.ledger(_ctx(series, START + 7 * DAY), ARGS)
    assert kept.lanes["A"].at[0] == {10: 1.0}
    assert kept.lanes["A"].seen == [7, 1]


def test_an_event_public_after_the_newest_bar_counts_there_by_now():
    late = (START + 4 * DAY).timestamp() + 1
    series = _series(5) | {A1: [*A1_EVENTS[:2], _event(4, 9, 1.0, known=late)]}
    # Public a second after bar 4's time: not yet at bar 4, but by now it shows there.
    assert filer_reads.on_bars(_ctx(series, START + 4 * DAY + timedelta(hours=1)), ARGS)[-1] == 1
    assert filer_reads.on_bars(_ctx(series, START + 4 * DAY), ARGS)[-1] == 0
    none = {PA: [], PB: [], A1: A1_EVENTS}
    assert filer_reads.on_bars(_ctx(none, START), ARGS) == []


def test_late_events_net_by_filer_and_are_chosen_by_the_node_s_pick():
    late = (START + 6 * DAY).timestamp() + 1
    events = [*A1_EVENTS[:2], _event(6, 10, -1.0, known=late), _event(6, 9, 1.0, 1, known=late),
              _event(6, 9, -1.0, 2, known=late)]  # fmt: skip
    series = _series() | {A1: events}
    now = START + 6 * DAY + timedelta(hours=1)
    # The hash chooses 10, which closed A; 9's two late events cancel, so skill counts 0.
    assert filer_reads.on_bars(_ctx(series, now), ARGS | {"pick": "hash"})[-1] == -1.0
    assert filer_reads.on_bars(_ctx(series, now), ARGS)[-1] == 0.0


def test_a_filer_counts_once_whatever_its_net():
    ledger = filer_reads.Ledger(picked={9, 10})
    assert filer_reads._count(ledger, {9: 2.0, 10: -3.0, 11: 1.0}, "skill", 2, 0.5) == 0.0
    assert filer_reads._count(ledger, {9: 2.0}, "skill", 2, 0.5) == 1.0
    assert filer_reads._count(ledger, {9: 0.0}, "skill", 2, 0.5) == 0.0


def test_the_reading_keeps_its_work_and_agrees_with_a_fresh_one():
    full = _series(8)
    feed = {PA: [], PB: [], A1: A1_EVENTS, A2: A2_EVENTS, B1: B1_EVENTS}
    history: dict = {}
    kept = None
    for n in range(1, 9):
        for src in (PA, PB):
            feed[src].extend(full[src][len(feed[src]) : n])
        now = START + (n - 1) * DAY + timedelta(hours=21)
        fresh = _series(n)
        for ticker in ("A", "B"):
            got = filer_reads.on_bars(_ctx(feed, now, ticker, history=history), ARGS)
            assert got == filer_reads.on_bars(_ctx(fresh, now, ticker), ARGS)
        ledger = filer_reads.ledger(_ctx(feed, now, history=history), ARGS)
        assert kept is None or ledger is kept
        kept = ledger
    assert kept.lanes["A"].done == 8 and kept.lanes["A"].seen == [5, 1]


def test_each_pick_of_one_reading_has_its_own_ledger():
    history: dict = {}
    ctx = _ctx(_series(), START + 7 * DAY, history=history)
    skilled = filer_reads.ledger(ctx, ARGS)
    hashed = filer_reads.ledger(ctx, ARGS | {"pick": "hash"})
    assert hashed is not skilled and sum(k[0] == "followed" for k in history) == 2
    assert filer_reads.ledger(ctx, ARGS) is skilled


def test_a_cusip_with_no_series_yet_has_no_events():
    now = START + 7 * DAY
    series = {k: v for k, v in _series().items() if k != A2}
    got = filer_reads.on_bars(_ctx(series, now), ARGS)
    assert got == filer_reads.on_bars(_ctx(_series() | {A2: []}, now), ARGS)


def test_a_new_list_or_fewer_bars_start_a_new_ledger():
    now, history = START + 7 * DAY, {}
    series = _series() | {A1: []}
    filer_reads.on_bars(_ctx(series, now, history=history), ARGS)
    got = filer_reads.on_bars(_ctx(_series(), now, history=history), ARGS)
    assert got == [0, 0, 0, 0, 0, 1.0, 0]
    lane = filer_reads.Lane([1.0, 2.0], [1.0, 2.0], ([],), [0], done=2)
    assert not filer_reads._moved(None, [], [], ())
    assert not filer_reads._moved(lane, lane.stamps, lane.closes, lane.parts)
    assert filer_reads._moved(lane, [1.0, 2.0], lane.closes, lane.parts)
    assert filer_reads._moved(lane, lane.stamps, [1.0, 2.0], lane.parts)
    assert filer_reads._moved(lane, lane.stamps, lane.closes, ([],))
    assert filer_reads._moved(lane, lane.stamps, lane.closes, (*lane.parts, []))
    lane.done = 3
    assert filer_reads._moved(lane, lane.stamps, lane.closes, lane.parts)


def test_followed_parses_and_checks_its_numbers():
    node = {"followed": ARGS}
    assert expr.parse("followed(skill, least, hold, share)") == node
    rule = {"score": node, "sizing": {"weights": "equal", "side": "long"}}
    assert spec.check(rule, PARAMETERS) == rule
    with pytest.raises(spec.SpecError, match="pick: one of skill, hash"):
        spec.check({**rule, "score": {"followed": ARGS | {"pick": "best"}}}, PARAMETERS)


def test_a_rule_reads_followed_and_the_strategy_pulls_each_cusip():
    parameters = {**PARAMETERS, "window": 2, "zero": 0}
    rule = spec.check(expr.compile_rule({
        "score": "price", "when": "sum(followed(skill, least, hold, share), window) > $zero",
        "sizing": {"weights": "equal", "side": "long"}}), parameters)  # fmt: skip
    held = interpret(rule, ("A", "B"), parameters)
    data = strategies.Data(_registry(), _series(6))
    assert held(data, START + 5 * DAY + timedelta(hours=21)) == {"A": 1.0}
    early = strategies.Data(_registry(), _series(5))
    assert held(early, START + 4 * DAY + timedelta(hours=21)) == {}
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A", "B"), (), parameters, rule=rule)
    assert {A1, A2, B1} <= set(own.filed(_registry(), unit))


def test_the_other_tickers_of_one_reading_find_the_ledger_done():
    now, history = START + 7 * DAY, {}
    data = strategies.Data(_registry(), _series())
    first = Context(data, ("A", "B"), PARAMETERS, "A", now, history=history)
    kept = filer_reads.ledger(first, ARGS)
    assert (kept.data, kept.now) == (data, now)
    kept.lanes["B"].values.append(9.0)  # a mark: a check of the lanes would not undo it
    other = Context(data, ("A", "B"), PARAMETERS, "B", now, history=history)
    assert filer_reads.on_bars(other, ARGS)[-1] == 9.0
    later = Context(data, ("A", "B"), PARAMETERS, "B", now + DAY, history=history)
    assert filer_reads.ledger(later, ARGS) is kept
    alone = {}
    only = Context(data, ("A",), PARAMETERS, "A", now, history=alone)
    assert set(filer_reads.ledger(only, ARGS).lanes) == {"A"}
    both = Context(data, ("A", "B"), PARAMETERS, "B", now, history=alone)
    assert set(filer_reads.ledger(both, ARGS).lanes) == {"A", "B"}  # a ticker it lacks
