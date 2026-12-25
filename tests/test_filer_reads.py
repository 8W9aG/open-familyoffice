"""The ``followed`` input: the positions that the chosen 13F filers opened and closed (#3391)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies
from open_familyoffice.data.markets.filers import sizes as filer_sizes
from open_familyoffice.data.markets.filers.holdings import DATASET, FILER, SIGN
from open_familyoffice.grammar import filer_reads
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, interpret
from open_familyoffice.store.store import KNOWN, Bar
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
    assert kept.lanes["A"].at[0] == {10: (1.0, 0.0)}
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
    # Filer 12's outcome ends at bar 6, so the late events choose the filers afresh.
    events = [*A1_EVENTS[:2], _event(3, 12, 1.0), _event(6, 10, -1.0, known=late),
              _event(6, 9, 1.0, 1, known=late),
              _event(6, 9, -1.0, 2, known=late)]  # fmt: skip
    series = _series() | {A1: events}
    now = START + 6 * DAY + timedelta(hours=1)
    # The hash chooses 10, which closed A; 9's two late events cancel, so skill counts 0.
    assert filer_reads.on_bars(_ctx(series, now), ARGS | {"pick": "hash"})[-1] == -1.0
    assert filer_reads.on_bars(_ctx(series, now), ARGS)[-1] == 0.0


def test_a_filer_counts_once_whatever_its_net():
    ledger = filer_reads.Ledger(picked={9, 10})
    nets = {9: (2.0, 0.5), 10: (-3.0, -0.25), 11: (1.0, 1.0)}
    assert filer_reads._count(ledger, nets, "skill", 2, 0.5, False) == 0.0
    assert filer_reads._count(ledger, nets, "skill", 2, 0.5, True) == 0.25  # 11 isn't chosen
    assert filer_reads._count(ledger, {9: (2.0, 0.0)}, "skill", 2, 0.5, False) == 1.0
    assert filer_reads._count(ledger, {9: (0.0, 0.0)}, "skill", 2, 0.5, False) == 0.0
    # A filer whose signs cancel can still have a net weight, and the choice is then made.
    fresh = filer_reads.Ledger()
    assert filer_reads._count(fresh, {9: (0.0, 0.5)}, "skill", 2, 0.5, True) == 0.0
    assert fresh.picked == set()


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


# sec-13f-filer-sizes (#3411): the same events, with kinds and weights, and two more kinds.
S1, SB = Source(filer_sizes.DATASET, "A1"), Source(filer_sizes.DATASET, "B1")


def _sized(day, filer, sign, kind, weight, n=0, known=None):
    bar = _event(day, filer, sign, n, known)
    return Bar(bar.time, bar.values | {filer_sizes.KIND: kind, filer_sizes.WEIGHT: weight})


def _sizes_registry():
    names = ("prices", DATASET, filer_sizes.DATASET)
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in names}  # fmt: skip
    tickers = {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", (PA, A1, S1)),
               "B": Ticker("B", "B", "equities", "NYSE", True, "USD", (PB, B1, SB))}  # fmt: skip
    return Registry(datasets, tickers, {}, {})


# As _series, but filer 9's day-0 event in A is an increase, and filer 10's is a cut. On day 4,
# filer 9 opens A with a weight of 0.25. Filer 10 closes it with 0.75, and an amendment of
# filer 10 opens A with 0.5. So 9 is skilled under every choice of events but opened.
SIZED_A = [_sized(0, 9, 1.0, filer_sizes.RESIZED, 0.1), _sized(0, 10, -1.0, filer_sizes.RESIZED,
                                                                0.2, 1),
           _sized(4, 9, 1.0, filer_sizes.OPENED, 0.25),
           _sized(4, 10, -1.0, filer_sizes.OPENED, 0.75, 1),
           _sized(4, 10, 1.0, filer_sizes.AMENDED, 0.5, 2)]  # fmt: skip
SIZED_B = [_sized(1, 9, -1.0, filer_sizes.OPENED, 0.3), _sized(1, 10, 1.0, filer_sizes.OPENED,
                                                               0.4, 1)]  # fmt: skip


def _sized_ctx(now, ticker="A", count=7):
    series = {PA: _closes(count, 10.0, 1.0), PB: _closes(count, 20.0, -1.0), S1: SIZED_A,
              SB: SIZED_B}  # fmt: skip
    return Context(strategies.Data(_sizes_registry(), series), ("A", "B"), PARAMETERS, ticker,
                   now, history={})  # fmt: skip


@pytest.mark.parametrize(("events", "weight", "pick", "want"), [
    # Opened events only: day 0's resized events are left out. So 9 and 10 have one outcome
    # each, and nobody is eligible at bar 5.
    ("opened", "count", "skill", 0.0),
    # With increases and cuts, 9 is skilled; it opened A on day 4.
    ("resized", "count", "skill", 1.0),
    ("resized", "portfolio", "skill", 0.25),
    # The hash chooses 10: it closed A (-0.75) and an amendment opened it (+0.5): net 0 events.
    ("resized", "count", "hash", -1.0),
    ("amended", "count", "hash", 0.0),
    ("amended", "portfolio", "hash", 0.0),
    ("opened", "portfolio", "hash", 0.0),
])  # fmt: skip
def test_events_and_weight_choose_the_kinds_and_what_each_adds(events, weight, pick, want):
    args = ARGS | {"events": events, "weight": weight, "pick": pick}
    got = filer_reads.on_bars(_sized_ctx(START + 7 * DAY), args)
    assert got[:5] == [0.0] * 5 and got[6] == 0.0
    assert got[5] == pytest.approx(want)


def test_the_hash_with_amendments_reads_the_amended_kind():
    # Filer 10 also opens B on day 2. With a hold of 1, its two opened events in B end by bar 5.
    # So the hash chooses it there. On day 4 it closed A (-0.75) and an amendment opened
    # it (+0.5).
    series = {PA: _closes(7, 10.0, 1.0), PB: _closes(7, 20.0, -1.0), S1: SIZED_A,
              SB: [*SIZED_B, _sized(2, 10, 1.0, filer_sizes.OPENED, 0.1)]}  # fmt: skip
    data = strategies.Data(_sizes_registry(), series)
    one = {**PARAMETERS, "hold": 1}

    def at_five(events, weight):
        ctx = Context(data, ("A", "B"), one, "A", START + 7 * DAY, history={})
        args = ARGS | {"pick": "hash", "events": events, "weight": weight}
        return filer_reads.on_bars(ctx, args)[5]

    assert at_five("amended", "portfolio") == pytest.approx(-0.25)
    assert at_five("amended", "count") == 0.0  # the signs cancel
    assert at_five("opened", "portfolio") == pytest.approx(-0.75)
    assert at_five("opened", "count") == -1.0


def test_late_sized_events_are_read_by_kind_and_weight():
    late = (START + 6 * DAY).timestamp() + 1
    extra = [_sized(6, 9, 1.0, filer_sizes.RESIZED, 0.4, known=late),
             _sized(6, 9, 1.0, filer_sizes.AMENDED, 0.3, 1, known=late)]  # fmt: skip
    series = {PA: _closes(7, 10.0, 1.0), PB: _closes(7, 20.0, -1.0), S1: [*SIZED_A, *extra],
              SB: SIZED_B}  # fmt: skip
    data = strategies.Data(_sizes_registry(), series)
    now = START + 6 * DAY + timedelta(hours=1)

    def last(events):
        ctx = Context(data, ("A", "B"), PARAMETERS, "A", now, history={})
        return filer_reads.on_bars(ctx, ARGS | {"events": events, "weight": "portfolio"})[-1]

    assert last("resized") == pytest.approx(0.4)  # 9 is chosen: its increase
    assert last("opened") == 0.0  # nobody is eligible on opened events alone


def test_the_new_fields_are_checked_and_choose_the_dataset():
    rule = {"score": {"followed": ARGS | {"events": "resized", "weight": "portfolio"}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    assert spec.check(rule, PARAMETERS) == rule
    for field, bad, choices in (("events", "all", "opened, resized, amended"),
                                ("weight", "dollars", "count, portfolio")):  # fmt: skip
        with pytest.raises(spec.SpecError, match=f"followed.{field}: one of {choices}"):
            spec.check({**rule, "score": {"followed": ARGS | {field: bad}}}, PARAMETERS)
    with pytest.raises(spec.SpecError, match="pick: one of skill, hash"):
        spec.check({**rule, "score": {"followed": ARGS | {"pick": "best"}}}, PARAMETERS)
    assert expr.parse("followed(skill, least, hold, share, amended)") == {
        "followed": ARGS | {"events": "amended"}}  # fmt: skip
    assert filer_reads._kinds(ARGS) is None
    assert filer_reads._kinds(ARGS | {"weight": "portfolio"}) == (filer_sizes.OPENED,)
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A", "B"), (), PARAMETERS,
                    rule=spec.check(rule, PARAMETERS))  # fmt: skip
    found = set(own.filed(_sizes_registry(), unit))
    assert {S1, SB} <= found and not {A1, B1} & found


def test_each_weight_of_one_reading_has_its_own_ledger():
    ctx = _sized_ctx(START + 7 * DAY)
    args = ARGS | {"events": "resized"}
    counted = filer_reads.ledger(ctx, args | {"weight": "count"})
    assert filer_reads.ledger(ctx, args | {"weight": "portfolio"}) is not counted


def test_a_rule_that_counts_days_from_earnings_pulls_each_edgar_cik():
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", own.EDGAR)}  # fmt: skip
    edgar = Source(own.EDGAR, "123")
    tickers = {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", (PA, edgar))}
    registry = Registry(datasets, tickers, {}, {})
    rule = {"score": {"since": {"event": "earnings"}}, "sizing": {"weights": "equal"}}
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A",), (), {}, rule=rule)
    assert edgar in own.filed(registry, unit)


@pytest.mark.parametrize(("field", "other"), [("least", "half"), ("hold", "half"),
                                              ("share", "half"), ("events", "resized"),
                                              ("weight", "portfolio")])  # fmt: skip
def test_each_field_of_one_reading_has_its_own_ledger(field, other):
    ctx = _ctx(_series(), START + 7 * DAY, parameters={**PARAMETERS, "half": 2})
    kept = filer_reads.ledger(ctx, ARGS)
    assert filer_reads.ledger(ctx, ARGS | {field: other}) is not kept


def test_a_later_reading_of_the_same_feed_works_out_the_new_bars():
    full, history = _series(8), {}
    feed = {PA: full[PA][:6], PB: full[PB][:6], A1: A1_EVENTS, A2: A2_EVENTS, B1: B1_EVENTS}
    data = strategies.Data(_registry(), feed)
    first = Context(data, ("A", "B"), PARAMETERS, "A", START + 5 * DAY, history=history)
    filer_reads.on_bars(first, ARGS)
    feed[PA].extend(full[PA][6:])
    feed[PB].extend(full[PB][6:])
    later = Context(data, ("A", "B"), PARAMETERS, "A", START + 7 * DAY, history=history)
    assert filer_reads.on_bars(later, ARGS) == filer_reads.on_bars(_ctx(full, START + 7 * DAY),
                                                                    ARGS)  # fmt: skip


def test_a_narrative_rule_pulls_its_xbrl_fields():
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", own.XBRL)}  # fmt: skip
    tickers = {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", (PA, Source(own.XBRL, "7")))}
    rule = {"score": {"narrative": {"field": "value"}}, "sizing": {"weights": "equal"}}
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A",), (), {}, rule=rule)
    found = own.filed(Registry(datasets, tickers, {}, {}), unit)
    assert {Source(own.XBRL, f"7.{f}") for f in own.dcf.XBRL_FIELDS} <= set(found)


def test_a_reading_with_no_ticker_works_out_the_rule_s_tickers():
    data = strategies.Data(_registry(), _series())
    ctx = Context(data, ("A", "B"), PARAMETERS, "", START + 7 * DAY, history={})
    assert set(filer_reads.ledger(ctx, ARGS).lanes) == {"A", "B"}
