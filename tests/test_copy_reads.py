"""The ``copied`` input: what the chosen insiders of a company bought (#3385)."""

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies
from open_familyoffice.data.markets.insider_owners import DATASET, OWNER
from open_familyoffice.grammar import copy_reads
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, interpret
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.strategies import own
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

DAY = timedelta(days=1)
START = datetime(2025, 1, 1, tzinfo=UTC)
PX = Source("prices", "A")
OWNERS = Source(DATASET, "100")
ARGS = {"pick": "skill", "least": "least", "hold": "hold", "share": "share"}
PARAMETERS = {"least": 2, "hold": 2, "share": 0.5}


def _registry():
    datasets = {n: Dataset(n, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for n in ("prices", "sec-insiders", DATASET)}  # fmt: skip
    sources = (PX, Source("sec-insiders", "100"))
    return Registry(datasets, {"A": Ticker("A", "A", "equities", "NYSE", True, "USD", sources)},
                    {}, {})  # fmt: skip


def _closes(count):
    return [Bar((START + i * DAY).isoformat(), {"Close": 10.0 + i}) for i in range(count)]


def _net(net):
    """A net purchase, or a net sale, of shares at $1."""
    bought, sold = max(net, 0.0), max(-net, 0.0)
    return {"buys": bought, "sells": sold, "buy_value": bought, "sell_value": sold}


def _event(day, owner, net, n=0, known=None):
    """An owner's day: filed on ``day``, public at the start of the next unless ``known``."""
    at = START + day * DAY + n * timedelta(microseconds=1)
    public = known if known is not None else (START + (day + 1) * DAY).timestamp()
    return Bar(at.isoformat(), {OWNER: float(owner), **_net(net), KNOWN: public})


# Owner 9 buys on days 0 and 1, and the stock rises: a skill above 0. Owner 10 sells then:
# a skill below 0. Both buy on day 4. The hash at a share of 0.5 chooses 10, not 9.
EVENTS = [_event(0, 9, 100.0), _event(0, 10, -40.0, 1), _event(1, 9, 50.0),
          _event(1, 10, -30.0, 1), _event(4, 9, 100.0), _event(4, 10, 50.0, 1)]  # fmt: skip


def _ctx(series, now, history=None):
    data = strategies.Data(_registry(), series)
    return Context(data, ("A",), PARAMETERS, "A", now, history={} if history is None else history)


def test_the_chosen_insiders_are_ranked_only_on_outcomes_that_ended():
    series = {PX: _closes(7), OWNERS: EVENTS}
    now = START + 7 * DAY
    # Day 0's events are public at bar 1, and their outcomes end at bar 3; day 1's at bar 4.
    # So at bar 5 each owner has two outcomes, and is eligible.
    assert copy_reads.on_bars(_ctx(series, now), ARGS) == [0, 0, 0, 0, 0, 100.0, 0]
    assert copy_reads.on_bars(_ctx(series, now), ARGS | {"pick": "hash"}) == [0, 0, 0, 0, 0,
                                                                             50.0, 0]  # fmt: skip
    # With a hold of 3, day 1's outcomes end at bar 5, at its close: they count at bar 5.
    # With a hold of 4, they end at bar 6, after the choice: nobody is eligible at bar 5.
    three = Context(strategies.Data(_registry(), series), ("A",), {**PARAMETERS, "hold": 3},
                    "A", now)  # fmt: skip
    assert copy_reads.on_bars(three, ARGS)[5] == 100.0
    late = {**PARAMETERS, "hold": 4}
    ctx = Context(strategies.Data(_registry(), series), ("A",), late, "A", now)
    assert copy_reads.on_bars(ctx, ARGS) == [0.0] * 7


def test_the_records_are_the_signed_returns_after_each_event():
    series = {PX: _closes(7), OWNERS: EVENTS}
    kept = copy_reads.book(_ctx(series, START + 7 * DAY), ARGS)
    nine, ten = kept.records[9], kept.records[10]
    first, second = 13 / 11 - 1, 14 / 12 - 1  # bars 1 to 3, and 2 to 4
    assert nine.n == ten.n == 2  # day 4's outcomes end at bar 7, after the newest bar
    assert nine.total == pytest.approx(first + second)
    assert ten.total == pytest.approx(-first - second)
    assert ten.squares == pytest.approx(first**2 + second**2)


def test_an_event_public_after_the_newest_bar_counts_there_by_now():
    events = [*EVENTS[:4], _event(4, 9, 100.0, known=(START + 4 * DAY).timestamp() + 1)]
    series = {PX: _closes(5), OWNERS: events}
    # Public a second after bar 4's time: not yet at bar 4, but by now it shows there.
    assert copy_reads.on_bars(_ctx(series, START + 4 * DAY + timedelta(hours=1)), ARGS)[-1] == 100
    assert copy_reads.on_bars(_ctx(series, START + 4 * DAY), ARGS)[-1] == 0
    at_once = START + 4 * DAY + timedelta(seconds=1)  # the moment at which it is public
    assert copy_reads.on_bars(_ctx(series, at_once), ARGS)[-1] == 100
    assert copy_reads.on_bars(_ctx({PX: [], OWNERS: events}, START), ARGS) == []


def test_late_events_sum_by_insider_and_are_chosen_by_the_node_s_pick():
    late = (START + 6 * DAY).timestamp() + 1
    events = [*EVENTS[:4], _event(6, 10, 20.0, known=late), _event(6, 10, 30.0, 1, known=late)]
    series = {PX: _closes(7), OWNERS: events}
    now = START + 6 * DAY + timedelta(hours=1)
    # The hash chooses 10, and skill doesn't: the two late purchases add up for the hash only.
    assert copy_reads.on_bars(_ctx(series, now), ARGS | {"pick": "hash"})[-1] == 50.0
    assert copy_reads.on_bars(_ctx(series, now), ARGS)[-1] == 0.0


def test_the_reading_keeps_its_work_and_agrees_with_a_fresh_one():
    closes, feed = _closes(8), []
    series = {PX: feed, OWNERS: EVENTS}
    history: dict = {}
    kept = None
    for n in range(1, 9):
        feed.extend(closes[len(feed) : n])
        now = START + (n - 1) * DAY + timedelta(hours=21)
        got = copy_reads.on_bars(_ctx(series, now, history=history), ARGS)
        fresh = copy_reads.on_bars(_ctx({PX: closes[:n], OWNERS: EVENTS}, now), ARGS)
        assert got == fresh
        book = copy_reads.book(_ctx(series, now, history=history), ARGS)
        assert kept is None or book is kept
        kept = book
    assert kept.done == 8 and kept.seen == len(EVENTS)


def test_a_new_list_of_events_on_the_same_bars_starts_a_new_book():
    closes, history = _closes(7), {}
    now = START + 7 * DAY
    copy_reads.on_bars(_ctx({PX: closes, OWNERS: []}, now, history=history), ARGS)
    got = copy_reads.on_bars(_ctx({PX: closes, OWNERS: EVENTS}, now, history=history), ARGS)
    assert got == [0, 0, 0, 0, 0, 100.0, 0]


def test_an_insider_whose_buys_and_sells_cancel_out_gets_no_outcome():
    events = [*EVENTS, _event(0, 11, 0.0, 2)]
    kept = copy_reads.book(_ctx({PX: _closes(7), OWNERS: events}, START + 7 * DAY), ARGS)
    assert set(kept.records) == {9, 10}


def test_an_event_behind_a_later_one_counts_late_never_early():
    slow = _event(0, 9, 100.0, known=(START + 3 * DAY).timestamp())
    fast = _event(0, 10, 100.0, 1)
    book = copy_reads.Book([(START + i * DAY).timestamp() for i in range(6)], [slow, fast])
    book.done = 4
    copy_reads._place(book, (START + 5 * DAY).timestamp())
    assert book.at == {4: {9: 100.0, 10: 100.0}}


def test_a_purchase_of_under_a_dollar_still_counts():
    book = copy_reads.Book([], [], picked={9})
    assert copy_reads._bought(book, {9: 0.5, 10: -3.0}, "skill", 2, 0.5) == 0.5
    assert copy_reads._bought(book, {9: -0.5}, "skill", 2, 0.5) == 0.0


def test_purchases_only_leave_sales_out_of_the_record():
    series = {PX: _closes(7), OWNERS: EVENTS}
    args = ARGS | {"trades": "purchases"}
    kept = copy_reads.book(_ctx(series, START + 7 * DAY), args)
    assert set(kept.records) == {9} and kept.records[9].n == 2
    assert copy_reads.on_bars(_ctx(series, START + 7 * DAY), args)[5] == 100.0
    # Insider 10 only sold before, so no pick can choose them now.
    hashed = args | {"pick": "hash"}
    assert copy_reads.on_bars(_ctx(series, START + 7 * DAY), hashed) == [0.0] * 7


def _yearly(day, year, net=100.0, n=0):
    """An event filed in January of ``year``, and public at the start of 2025-01-(day + 1)."""
    at = datetime(year, 1, 5, tzinfo=UTC) + n * timedelta(microseconds=1)
    return Bar(at.isoformat(), {OWNER: 9.0, **_net(net), KNOWN: (START + day * DAY).timestamp()})


def test_routine_purchases_count_for_neither_the_record_nor_the_copy():
    # A trade in January of 2022 (a sale), 2023 and 2024 makes the one of January 2025 routine.
    events = [_yearly(0, 2022, -50.0), _yearly(1, 2023), _yearly(2, 2024), _yearly(5, 2025)]
    series = {PX: _closes(9), OWNERS: events}
    now = START + 9 * DAY
    every = copy_reads.on_bars(_ctx(series, now), ARGS | {"trades": "purchases"})
    assert every == [0, 0, 0, 0, 0, 100.0, 0, 0, 0]
    args = ARGS | {"trades": "opportunistic"}
    assert copy_reads.on_bars(_ctx(series, now), args) == [0.0] * 9
    assert copy_reads.book(_ctx(series, now), args).records[9].n == 2  # not bar 5's
    # A day of 2022 that only repeats an earlier filing is no trade (#3920).
    again = [_yearly(0, 2022, 0.0), *events[1:]]
    series = {PX: _closes(9), OWNERS: again}
    assert copy_reads.on_bars(_ctx(series, now), args)[5] == 100.0
    # Without the sale of 2022, the same purchase is opportunistic.
    series = {PX: _closes(9), OWNERS: events[1:]}
    assert copy_reads.on_bars(_ctx(series, now), args)[5] == 100.0


def test_a_routine_purchase_after_the_newest_bar_is_left_out_too():
    events = [_yearly(0, 2022, -50.0), _yearly(1, 2023), _yearly(2, 2024), _yearly(7, 2025)]
    series = {PX: _closes(7), OWNERS: events}
    now = START + 7 * DAY + timedelta(hours=1)
    assert copy_reads.on_bars(_ctx(series, now), ARGS | {"trades": "purchases"})[-1] == 100.0
    assert copy_reads.on_bars(_ctx(series, now), ARGS | {"trades": "opportunistic"})[-1] == 0.0


def test_each_choice_of_trades_keeps_its_own_book():
    history: dict = {}
    series = {PX: _closes(7), OWNERS: EVENTS}
    every = copy_reads.book(_ctx(series, START + 7 * DAY, history), ARGS)
    buys = copy_reads.book(_ctx(series, START + 7 * DAY, history), ARGS | {"trades": "purchases"})
    assert every is not buys and set(every.records) == {9, 10} and set(buys.records) == {9}


def test_each_number_and_pick_keeps_its_own_book():
    history: dict = {}
    series = {PX: _closes(7), OWNERS: EVENTS}
    data = strategies.Data(_registry(), series)
    numbers = {**PARAMETERS, "least2": 3, "hold2": 3, "share2": 1.0}
    now = START + 7 * DAY
    changes = ({}, {"pick": "hash"}, {"least": "least2"}, {"hold": "hold2"}, {"share": "share2"})
    books = [copy_reads.book(Context(data, ("A",), numbers, "A", now, history=history),
                             ARGS | change) for change in changes]  # fmt: skip
    assert len({id(b) for b in books}) == len(changes)


def test_routine_needs_the_same_month_in_each_of_the_three_years_before():
    three = {(2017, 3), (2018, 3), (2019, 3)}
    assert copy_reads.routine(three, (2020, 3))
    assert not copy_reads.routine(three, (2020, 4))
    for gone in three:
        assert not copy_reads.routine(three - {gone}, (2020, 3))
    assert copy_reads.month_of("2025-11-09T00:00:00+00:00") == (2025, 11)
    assert copy_reads.counted(-4.0, "all", three, (2020, 3)) == -4.0
    assert copy_reads.counted(-4.0, "purchases", three, (2020, 3)) == 0.0
    assert copy_reads.counted(0.5, "purchases", three, (2020, 3)) == 0.5
    assert copy_reads.counted(0.5, "opportunistic", three, (2020, 3)) == 0.0
    assert copy_reads.counted(0.5, "opportunistic", three, (2020, 4)) == 0.5


def test_skill_and_the_hash():
    record = copy_reads.Record()
    assert record.t() == 0.0
    for r in (0.1, 0.3):
        record.add(r)
    assert record.t() == pytest.approx(0.2 / (math.sqrt(0.02) / math.sqrt(2)))
    flat = copy_reads.Record(2, 0.2, 0.02)
    assert flat.t() == math.inf
    assert copy_reads.Record(2, -0.2, 0.02).t() == -math.inf
    assert copy_reads.Record(2, 0.0, 0.0).t() == 0.0
    assert copy_reads.hashed(7, 0.5) and not copy_reads.hashed(8, 0.5)
    records = {1: copy_reads.Record(3, 0.3, 0.05), 2: copy_reads.Record(3, 0.6, 0.2),
               3: copy_reads.Record(3, -0.3, 0.05), 4: copy_reads.Record(1, 9.0, 81.0)}  # fmt: skip
    assert copy_reads.chosen(records, "skill", 3, 0.5) == {1, 2}
    assert copy_reads.chosen(records, "skill", 3, 0.1) == {1}  # at least one: the best
    best_last = {1: copy_reads.Record(3, 0.3, 0.05), 5: copy_reads.Record(3, 0.9, 0.3)}
    # A skill of exactly 0 is not chosen; a skill between 0 and 1 is.
    zero, small = copy_reads.Record(2, 0.0, 2.0), copy_reads.Record(3, 0.3, 0.33)
    assert zero.t() == 0.0 and 0 < small.t() < 1
    assert copy_reads.chosen({1: zero}, "skill", 2, 1.0) == set()
    assert copy_reads.chosen({1: small}, "skill", 2, 1.0) == {1}
    assert copy_reads.chosen(best_last, "skill", 3, 0.5) == {5}  # by skill, not by CIK
    only_bad = {3: records[3]}
    assert copy_reads.chosen(only_bad, "skill", 3, 1.0) == set()  # a skill above 0 only
    assert copy_reads.chosen(records, "hash", 3, 0.5) == {o for o in (1, 2, 3)
                                                          if copy_reads.hashed(o, 0.5)}  # fmt: skip


def test_copied_parses_and_checks_its_numbers():
    node = {"copied": ARGS}
    assert expr.parse("copied(skill, least, hold, share)") == node
    rule = {"score": node, "sizing": {"weights": "equal", "side": "long"}}
    assert spec.check(rule, PARAMETERS) == rule
    for args, parameters, error in (
        (ARGS | {"pick": "best"}, PARAMETERS, "pick: one of skill, hash"),
        (ARGS | {"trades": "sales"}, PARAMETERS, "trades: one of all, purchases, opportunistic"),
        (ARGS, {**PARAMETERS, "least": 1}, "least: a whole number, at least 2"),
        (ARGS, {**PARAMETERS, "least": 2.5}, "least: a whole number, at least 2"),
        (ARGS, {**PARAMETERS, "hold": 0}, "hold: a whole number, at least 1"),
        (ARGS, {**PARAMETERS, "hold": 1.5}, "hold: a whole number, at least 1"),
        (ARGS, {**PARAMETERS, "share": 0}, "share: above 0 and at most 1"),
        (ARGS, {**PARAMETERS, "share": 1.5}, "share: above 0 and at most 1"),
    ):
        with pytest.raises(spec.SpecError, match=error):
            spec.check({**rule, "score": {"copied": args}}, parameters)
    assert spec.check(rule, {**PARAMETERS, "share": 1, "hold": 1}) == rule
    buys = {"copied": ARGS | {"trades": "purchases"}}
    assert expr.parse("copied(skill, least, hold, share, purchases)") == buys
    assert spec.check({**rule, "score": buys}, PARAMETERS) == {**rule, "score": buys}


def test_a_rule_reads_copied_and_the_strategy_pulls_each_owner_series():
    parameters = {**PARAMETERS, "window": 2, "zero": 0}
    rule = spec.check(expr.compile_rule({
        "score": "price", "when": "sum(copied(skill, least, hold, share), window) > $zero",
        "sizing": {"weights": "equal", "side": "long"}}), parameters)  # fmt: skip
    held = interpret(rule, ("A",), parameters)
    data = strategies.Data(_registry(), {PX: _closes(6), OWNERS: EVENTS})
    assert held(data, START + 5 * DAY + timedelta(hours=21)) == {"A": 1.0}
    early = strategies.Data(_registry(), {PX: _closes(5), OWNERS: EVENTS})
    assert held(early, START + 4 * DAY + timedelta(hours=21)) == {}
    unit = Strategy("s", "s", "d", "weekly", "prelive", ("A",), (), parameters, rule=rule)
    assert OWNERS in own.filed(_registry(), unit)
    assert Source("sec-insiders", "100") not in own.filed(_registry(), unit)
