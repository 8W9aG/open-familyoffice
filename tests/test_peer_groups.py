"""The ``nav``, ``kin`` and ``within`` operators, and the balanced side (#4585)."""

import time
import warnings
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice.grammar import fund_reads, peer_groups
from open_familyoffice.grammar.peer_groups import book, month_anchor, ranked, week_of
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.rules.interpreter_context import BARS, clock_of
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies.own import filed
from open_familyoffice.units import Source, load
from tests.test_units import _write, root  # noqa: F401  (a fixture)

DAY = timedelta(days=1)
MON = datetime(2024, 1, 1, 14, 30, tzinfo=UTC)  # a Monday
P = {"samples": 3, "least": 3, "span": 1, "two": 2, "fifth": 0.25, "half": 0.5, "weeks": 9,
     "one": 1, "zero": 0}  # fmt: skip
PRICE = {"price": {}}
GAP = {"nav": {"field": "gap"}}


def bars(values, first=MON, days=None):
    """One bar for each value, on each of ``days`` after ``first``."""
    days = range(len(values)) if days is None else days
    return [Bar((first + d * DAY).isoformat(), {"Close": float(v)})
            for d, v in zip(days, values, strict=True)]  # fmt: skip


class Feed:
    """Each ticker's bars, and each fund's net asset values."""

    def __init__(self, closes, navs=None):
        self.closes = closes
        self.series = {
            Source(fund_reads.DATASET, fund_reads.symbol(t)): b for t, b in (navs or {}).items()
        }

    def ticker(self, ticker):
        return self.closes.get(ticker, [])


def read(node, ticker, feed, back=0, history=None, **more):
    parameters = P | more
    spec.node(node, parameters, "test")
    kept = {} if history is None else history
    ctx = Context(feed, tuple(feed.closes), parameters, ticker, history=kept)
    return value(node, ctx, back)


# The net asset value


def test_a_bar_reads_the_value_of_its_own_day():
    feed = Feed({"A": bars([9, 8, 11])}, {"A": bars([10, 10, 10], MON.replace(hour=0))})
    assert [read({"nav": {"field": "value"}}, "A", feed, k) for k in (0, 1, 2)] == [10, 10, 10]
    assert read(GAP, "A", feed, 1) == pytest.approx(np.log(0.8))
    with pytest.raises(Short):
        read(GAP, "A", feed, 3)


def test_a_missing_or_false_value_takes_the_last_true_one():
    # No value on the third day, a value of 0 on the fourth, and one at twice the price after it.
    feed = Feed({"A": bars([10] * 5)}, {"A": bars([11, 12, 0, 20], days=[0, 1, 3, 4])})
    got = [read({"nav": {"field": "value"}}, "A", feed, k) for k in (4, 3, 2, 1, 0)]
    assert got == [11, 12, 12, 12, 12]


def test_a_false_value_gives_no_warning():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        price, nav = fund_reads.matched([0.0] * 3, [1.0, 0.0, 1.0], [0.0], [0.0])
        assert len(price) == len(nav) == 0
        assert len(fund_reads.matched([0.0], [1.0], [0.0], [-1.0])[0]) == 0


def test_a_value_stamped_later_in_the_day_than_the_bar_still_counts():
    price, nav = fund_reads.matched([3600.0], [1.0], [7200.0], [1.1])
    assert (price.tolist(), nav.tolist()) == ([1.0], [1.1])


def test_a_false_value_after_the_first_bar_takes_the_first_one():
    day = fund_reads.DAY
    price, nav = fund_reads.matched([0.0, day], [1.0, 1.1], [0.0, day], [1.0, 9.0])
    assert (price.tolist(), nav.tolist()) == ([1.0, 1.1], [1.0, 1.0])


def test_a_persistent_premium_outside_widest_keeps_its_true_value():
    day, edge = fund_reads.DAY, float(np.exp(fund_reads.WIDEST))
    # Price climbs to a 100%+ premium while NAV moves smoothly; both bars outside WIDEST count.
    # Start NAV at 10.0 (not 1.0) so v / prev and v * prev differ.
    stamps = [0.0, day, 2 * day]
    price, nav = fund_reads.matched(stamps, [10.0, 20.0, 25.0], stamps, [10.0, 11.0, 11.5])
    assert (price.tolist(), nav.tolist()) == ([10.0, 20.0, 25.0], [10.0, 11.0, 11.5])
    # Exact step boundaries (+WIDEST and -WIDEST) count; anything past them or non-positive doesn't.
    _, nav_up = fund_reads.matched([0.0, day], [1.0, 10.0], [0.0, day], [1.0, edge])
    assert nav_up.tolist() == pytest.approx([1.0, edge])
    _, nav_dn = fund_reads.matched([0.0, day], [1.0, 10.0], [0.0, day], [1.0, 1 / edge])
    assert nav_dn.tolist() == pytest.approx([1.0, 1 / edge])
    _, nav_drop = fund_reads.matched([0.0, day], [1.0, 1.0], [0.0, day], [1.0, 0.2])
    assert nav_drop.tolist() == [1.0, 1.0]
    _, nav_zero = fund_reads.matched([0.0, day], [1.0, 2.0], [0.0, day], [1.0, 0.0])
    assert nav_zero.tolist() == [1.0, 1.0]
    _, nav_neg = fund_reads.matched([0.0, day], [1.0, 2.0], [0.0, day], [1.0, -1.0])
    assert nav_neg.tolist() == [1.0, 1.0]
    _, nav_nan = fund_reads.matched([0.0, day], [1.0, 2.0], [0.0, day], [1.0, float("nan")])
    assert nav_nan.tolist() == [1.0, 1.0]


def test_the_bars_before_the_first_true_value_are_left_out():
    feed = Feed({"A": bars([10, 10, 10])}, {"A": bars([30, 11], days=[1, 2])})
    assert read({"nav": {"field": "value"}}, "A", feed) == 11
    with pytest.raises(Short):
        read({"nav": {"field": "value"}}, "A", feed, 1)
    late = Feed({"A": bars([10, 10])}, {"A": bars([11], days=[1])})
    assert read({"nav": {"field": "value"}}, "A", late) == 11
    with pytest.raises(Short):
        read({"nav": {"field": "value"}}, "A", late, 1)


def test_a_gap_of_exactly_the_widest_counts():
    edge = float(np.exp(fund_reads.WIDEST))
    price, nav = fund_reads.matched([0.0], [1.0], [0.0], [1 / edge])
    assert abs(np.log(price / nav)[0]) == pytest.approx(0.5)
    assert len(fund_reads.matched([0.0], [1.0], [0.0], [0.6])[0]) == 0


@pytest.mark.parametrize("feed", [Feed({"A": bars([10])}), Feed({"A": []}, {"A": bars([10])})])
def test_a_ticker_with_no_values_or_no_bars_has_no_gap(feed):
    with pytest.raises(Short):
        read(GAP, "A", feed)


def test_nav_is_a_bar_input_with_two_fields():
    assert clock_of(GAP, {}) == BARS
    assert expr.parse("nav(gap)") == GAP
    with pytest.raises(spec.SpecError, match=r"^r\.nav\.field: one of value, gap$"):
        spec.node({"nav": {"field": "x"}}, P, "r")


# The group


def test_the_month_s_first_week_end_sets_the_group():
    # Friday 26 January to Monday 12 February 2024, on weekdays.
    first = datetime(2024, 1, 26, tzinfo=UTC)
    days = [d for k in range(18) if (d := first + k * DAY).weekday() < 5]
    stamps = [d.timestamp() for d in days]
    names = [d.strftime("%b%d") for d in days]
    got = {names[i]: names[month_anchor(stamps, i)] for i in range(len(days))}
    assert got["Jan26"] == "Jan26" and got["Jan31"] == "Jan26"
    assert got["Feb01"] == "Feb01"  # no week has ended yet in February
    assert got["Feb02"] == got["Feb05"] == got["Feb12"] == "Feb02"
    # The weeks of the month before don't count.
    more = [datetime(2024, m, d, tzinfo=UTC) for m, d in ((1, 8), (1, 15), (2, 2), (2, 5))]
    assert month_anchor([d.timestamp() for d in more], 3) == 2
    # A bar at the very start of the month belongs to it.
    assert month_anchor([datetime(2024, 1, 31, tzinfo=UTC).timestamp(),
                         datetime(2024, 2, 1, tzinfo=UTC).timestamp()], 1) == 1  # fmt: skip


def test_a_month_starts_at_midnight_utc_wherever_the_machine_is(monkeypatch):
    # 31 January at 20:00 UTC is already February in Sydney.
    stamps = [datetime(2024, 1, d, 20, tzinfo=UTC).timestamp() for d in (5, 31)]
    with monkeypatch.context() as m:
        m.setenv("TZ", "Australia/Sydney")
        time.tzset()
        got = month_anchor(stamps, 1)
        late = [datetime(2024, m, d, 20, tzinfo=UTC).timestamp() for m, d in ((1, 31), (2, 5))]
        after = month_anchor(late, 1)
    time.tzset()
    assert (got, after) == (0, 1)


def kin(to=("X", "Y"), of=PRICE):
    return {"kin": {"of": of, "to": [{"ticker": {"id": t}} for t in to], "samples": "samples",
                    "least": "least", "span": "span"}}  # fmt: skip


UP, DOWN = [100, 110, 100, 120, 110], [100, 95, 101, 90, 99]
LEVELS = {"A": [99, 85, 99, 109, 129, 112], "X": [123, 102, 103, 93, 98, 85],
          "Y": [86, 98, 86, 124, 116, 103]}  # fmt: skip


def test_a_ticker_s_group_is_the_node_it_moves_with():
    feed = Feed({"A": bars(UP), "B": bars(DOWN), "X": bars(DOWN), "Y": bars(UP)})
    assert (read(kin(), "A", feed), read(kin(), "B", feed)) == (1.0, 0.0)
    # On a tie, the first node wins.
    assert read(kin(("Y", "Y")), "A", feed) == 0.0


def test_a_group_reads_no_more_changes_than_its_samples():
    # Over the newest three changes A moves as X does. The change before them is Y's.
    feed = Feed({"A": bars([10, 100, 110, 100, 120]), "X": bars([100, 100, 110, 100, 120]),
                 "Y": bars([10, 100, 95, 101, 90])})  # fmt: skip
    assert read(kin(), "A", feed) == 0.0
    assert read(kin(), "A", feed, samples=4) == 1.0


def test_a_group_reads_changes_over_spans_that_do_not_overlap():
    # Over two bars A moves as Y does. Its one-bar changes are those of X.
    a = [100, 130, 110, 130, 100, 130, 120]
    x = [100, 130, 109, 130, 111, 130, 109]
    y = [100, 80, 111, 90, 100, 80, 121]
    feed = Feed({"A": bars(a), "X": bars(x), "Y": bars(y)})
    assert read(kin(), "A", feed, samples=6) == 0.0
    assert read(kin(), "A", feed, span=2) == 1.0


def test_a_group_compares_changes_and_not_levels():
    # A's changes are X's. A's level is close to Y's.
    feed = Feed({"A": bars(LEVELS["A"]), "X": bars(LEVELS["X"]), "Y": bars(LEVELS["Y"])})
    assert read(kin(), "A", feed, samples=5) == 0.0


def test_a_group_reads_no_bar_after_its_week_end():
    # The jump on the next Monday is in A and in Y, but the group was set on Friday.
    days = [0, 1, 2, 3, 4, 7]
    feed = Feed({"A": bars([*UP, 1000], days=days), "X": bars([*UP, 100], days=days),
                 "Y": bars([*DOWN, 1000], days=days)})  # fmt: skip
    assert read(kin(), "A", feed) == 0.0


def test_a_run_keeps_a_group_for_each_ticker_and_each_node(monkeypatch):
    feed = Feed({"A": bars(UP), "B": bars(DOWN), "X": bars(DOWN), "Y": bars(UP)})
    kept = {}
    one, two = kin(), kin(("Y", "X"))
    assert [read(n, t, feed, history=kept) for n in (one, two) for t in "AB"] == [1, 0, 0, 1]
    # The next reading takes the group that is kept, and doesn't read the bars again.
    monkeypatch.setattr(peer_groups, "_changes", None)
    assert [read(n, t, feed, history=kept) for n in (one, two) for t in "AB"] == [1, 0, 0, 1]


@pytest.mark.filterwarnings("error")
def test_a_node_with_too_few_or_flat_changes_is_not_a_group():
    feed = Feed({"A": bars(UP), "X": bars(UP[2:], MON + 2 * DAY), "Y": bars(DOWN),
                 "Z": bars([5] * 5)})  # fmt: skip
    assert read(kin(("X", "Z", "Y")), "A", feed) == 2.0
    with pytest.raises(Short):
        read(kin(("X", "Z")), "A", feed)
    with pytest.raises(Short):  # a flat ticker follows nothing
        read(kin(("Y",)), "Z", feed)
    with pytest.raises(Short):
        read(kin(), "A", Feed({"A": [], "X": bars(UP), "Y": bars(UP)}))


def test_a_group_holds_through_its_month_and_reads_no_later_bar():
    # Up to Sunday 7 January, A follows X. After it, A follows Y.
    x = [100, 110, 100, 120, 110, 120, 110, 100, 101, 100, 101, 100]
    y = [100, 100, 101, 100, 101, 100, 101, 100, 110, 100, 120, 100]
    a = x[:7] + [v * 1.1 for v in y[7:]]
    feed = Feed({"A": bars(a), "X": bars(x), "Y": bars(y)})
    assert read(kin(), "A", feed) == 0.0
    assert read(kin(), "A", feed, 5) == 0.0


@pytest.mark.parametrize(
    ("change", "why"),
    [
        ({"samples": 2.5}, r"kin\.samples: a whole number, at least 1"),
        ({"span": 0}, r"kin\.span: a whole number, at least 1"),
        ({"least": 0.5}, r"kin\.least: a whole number, at least 1"),
        ({"least": 2}, r"kin\.least: at least 3, and at most samples"),
        ({"least": 4}, r"kin\.least: at least 3, and at most samples"),
    ],
)
def test_kin_checks_its_numbers(change, why):
    with pytest.raises(spec.SpecError, match=rf"^r\.{why}$"):
        spec.node(kin(), P | change, "r")


# The ranks and the book


def test_ranks_count_only_large_groups_and_ties_share_a_rank():
    values = {"A": (1.0, 0.0), "B": (1.0, 0.0), "C": (2.0, 0.0), "D": (9.0, 1.0), "E": (5.0, 2.0),
              "F": (4.0, 2.0)}  # fmt: skip
    assert ranked(values, 2) == [
        ("A", 0.5, 0.0, 0.6), ("B", 0.5, 0.0, 0.6), ("C", 1.0, 0.0, 0.6),
        ("E", 1.0, 2.0, 0.4), ("F", 0.5, 2.0, 0.4)]  # fmt: skip
    assert ranked(values, 4) == []


def week(*percentiles, group=0.0, share=1.0):
    return [(t, p, group, share) for t, p in zip("ABCD", percentiles, strict=True)]


def test_the_book_opens_at_the_tails_and_closes_past_the_middle():
    opened = week(0.2, 0.4, 0.6, 1.0)
    assert book([opened], 0.2, 0.5) == {"A": 1.0, "D": -1.0}
    # At the middle itself, both stay. Past it, both close.
    assert book([opened, week(0.5, 0.2, 0.9, 0.5)], 0.2, 0.5) == {
        "A": 0.5, "B": 0.5, "C": -0.5, "D": -0.5}  # fmt: skip
    assert book([opened, week(0.6, 0.2, 0.9, 0.4)], 0.2, 0.5) == {"B": 1.0, "C": -1.0}
    # At exactly the upper line, a side doesn't open.
    assert book([week(0.3, 0.4, 0.6, 0.8)], 0.2, 0.5) == {}
    assert book([], 0.2, 0.5) == {}


def test_a_ticker_that_leaves_the_ranks_leaves_the_book():
    opened = week(0.2, 0.4, 0.6, 1.0)
    back = week(0.4, 0.2, 0.9, 0.6)
    assert set(book([opened, opened[1:3], back], 0.2, 0.5)) == {"B", "C"}


def test_each_group_has_its_share_of_each_side():
    ranks = week(0.2, 0.2, 1.0, 1.0, share=0.75) + [("E", 0.1, 1.0, 0.25), ("F", 1.0, 1.0, 0.25)]
    assert book([ranks], 0.2, 0.5) == {
        "A": 0.375, "B": 0.375, "C": -0.375, "D": -0.375, "E": 0.25, "F": -0.25}  # fmt: skip


WITHIN = {"within": {"of": PRICE, "by": {"value": {"name": "zero"}}, "least": "two",
                     "open": "fifth", "close": "half", "weeks": "weeks"}}  # fmt: skip


def weekly(*closes):
    """One bar on each Friday, and one on each Monday before it that must not count."""
    out = []
    for k, close in enumerate(closes):
        out += bars([50, close], MON + 7 * k * DAY, [0, 4])
    return out


# Week 1 buys A, the lowest of four, and sells D short. In week 2, A is at the middle and stays.
# D falls to the bottom, so its short closes and it is bought.
BOOK = {"A": weekly(1, 2), "B": weekly(2, 3), "C": weekly(3, 4), "D": weekly(4, 1)}


def test_within_plays_each_week_s_last_bar():
    feed = Feed(BOOK)
    got = {t: read(WITHIN, t, feed) for t in BOOK}
    assert got == {"A": 0.5, "B": 0.0, "C": -1.0, "D": 0.5}
    # With one week only, nothing is held from the week before.
    got = {t: read(WITHIN, t, feed, weeks=1) for t in BOOK}
    assert got == {"A": 0.0, "B": 0.0, "C": -1.0, "D": 1.0}
    with pytest.raises(Short):
        read(WITHIN, "A", feed, 1)


def test_within_leaves_out_a_ticker_with_no_bar_value_or_group_that_week():
    odd = {"E": weekly(1), "F": [], "G": bars([float("nan")] * 12)}
    feed = Feed(BOOK | odd)
    got = {t: read(WITHIN, t, feed) for t in feed.closes}
    # In week 1, E ties with A, so neither is in the lowest quarter. In week 2, E has no bar.
    assert got["E"] == got["F"] == got["G"] == 0.0
    assert (got["A"], got["D"]) == (0.0, 1.0)
    # A ticker that is left out doesn't hide the ones after it.
    first = Feed(odd | BOOK)
    assert {t: read(WITHIN, t, first) for t in feed.closes} == got
    of = {"within": {**WITHIN["within"], "of": {"nav": {"field": "value"}}}}
    funds = Feed({"H": weekly(1, 1)} | BOOK, BOOK)  # H has no net asset value
    assert [read(of, t, funds) for t in "HABCD"] == [0.0, 0.5, 0.0, -1.0, 0.5]
    by = {"within": {**WITHIN["within"], "by": GAP}}  # no ticker has a value, so none has a group
    assert read(by, "A", feed) == 0.0


def test_within_ranks_a_ticker_on_its_first_bar():
    feed = Feed({t: bars([k]) for k, t in enumerate("ABCD", 1)})
    assert [read(WITHIN, t, feed) for t in "ABCD"] == [1.0, 0.0, 0.0, -1.0]


def test_the_ticker_with_the_most_bars_gives_the_weeks():
    new = {"N": bars([float("nan")], MON + 7 * DAY)}  # it starts in week 2, with no value
    rule = {"score": WITHIN, "sizing": {"weights": "score", "side": "balanced"}}
    for closes in (new | BOOK, BOOK | new):
        got = interpret(rule, tuple(closes), P)(Feed(closes), MON + 14 * DAY)
        assert got == {"A": 0.25, "C": -0.5, "D": 0.25}


def test_within_reads_each_week_s_own_groups():
    # The net asset value is the group: one of four tickers in week 1, two of two in week 2.
    closes = {"A": weekly(10, 11), "B": weekly(11, 12), "C": weekly(12, 13), "D": weekly(13, 10)}
    navs = {"A": weekly(10, 10), "B": weekly(10, 10), "C": weekly(10, 11), "D": weekly(10, 11)}
    by = {"within": {**WITHIN["within"], "by": {"nav": {"field": "value"}}}}
    feed = Feed(closes, navs)
    # A and D stay from week 1, in which each was at the end of the group of four.
    assert [read(by, t, feed) for t in "ABCD"] == [0.5, -0.5, -0.25, -0.25]


def test_a_run_gives_what_a_fresh_reading_gives():
    rule = {"score": WITHIN, "sizing": {"weights": "score", "side": "balanced"}}
    spec.check(rule, P)
    run = interpret(rule, tuple("ABCD"), P)
    rng = np.random.default_rng(0)
    full = {t: bars(rng.random(60) + 1) for t in "ABCD"}
    held = {t: [] for t in "ABCD"}
    for k in range(60):
        for t, xs in held.items():
            xs.append(full[t][k])
        now = MON + (k + 1) * DAY
        fresh = Feed({t: list(xs) for t, xs in held.items()})
        assert run(Feed(held), now) == interpret(rule, tuple("ABCD"), P)(fresh, now)


@pytest.mark.parametrize(
    ("change", "why"),
    [
        ({"two": 0}, r"\.least: a whole number, at least 1"),
        ({"weeks": 1.5}, r"\.weeks: a whole number, at least 1"),
        ({"fifth": 0}, ": open must be above 0 and below close, which is below 1"),
        ({"fifth": 0.5}, ": open must be above 0 and below close, which is below 1"),
        ({"half": 1}, ": open must be above 0 and below close, which is below 1"),
    ],
)
def test_within_checks_its_numbers(change, why):
    with pytest.raises(spec.SpecError, match=rf"^r\.within{why}$"):
        spec.node(WITHIN, P | change, "r")


def test_a_balanced_book_gives_each_side_half_however_many_it_holds():
    rule = {"score": WITHIN, "sizing": {"weights": "score", "side": "balanced"}}
    got = interpret(rule, tuple("ABCD"), P)(Feed(BOOK), MON + 14 * DAY)
    assert got == {"A": 0.25, "C": -0.5, "D": 0.25}


def test_weeks_start_on_monday():
    assert week_of(MON.timestamp()) == week_of((MON + 6 * DAY).timestamp())
    assert week_of(MON.timestamp()) == week_of((MON - DAY).timestamp()) + 1
    assert peer_groups.MONDAY == 3


def test_a_rule_that_reads_nav_pulls_each_fund_s_series(root):  # noqa: F811 (the fixture)
    _write(root, "datasets", "yahoo-finance", "name: Y\ndescription: D\nprovider: P\n"
           "url: https://example.com/\naccess: free\nsurvivorship: biased\npublish: derived\n"
           "frequencies: [daily]\n")  # fmt: skip
    _write(root, "tickers", "PDI", "name: PDI\nmarket: equities\nvenue: NYSE\nregulated: true\n"
           "currency: USD\nsources:\n  - dataset: yahoo-finance\n    symbol: PDI\n"
           "borrow: {percent: 3, source: 'https://e.com/', checked: 2026-12-27}\n")  # fmt: skip
    for name, score in (("gap", "nav(gap)"), ("plain", "price")):
        _write(root, "strategies", name, "name: N\ndescription: D\nhorizon: weekly\n"
               f"status: prelive\ntickers: [PDI]\nrule:\n  score: {score}\n"
               "  sizing: {weights: equal, side: long}\n")  # fmt: skip
    registry = load(root)
    assert registry.tickers["PDI"].borrow.rate == 0.03
    want = [Source("yahoo-finance", "XPDIX")]
    assert filed(registry, registry.strategies["gap"]) == want
    assert filed(registry, registry.strategies["plain"]) == []
