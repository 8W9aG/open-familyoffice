"""The ``comps`` and ``log`` operators: a ticker's value against its nearest peers (#2533)."""

import math

import pytest

from open_familyoffice.grammar.comps import nearest, standardised
from open_familyoffice.rules import spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.rules.interpreter_context import BARS, clock_of
from open_familyoffice.store.store import Bar

P = {"k": 2, "one": 1, "floor": 5, "half": 0.5, "zero": 0, "holdings": 1}
PRICE = {"price": {}}
BEFORE = {"lag": {"of": PRICE, "bars": "one"}}


class Feed:
    """Each ticker's closes, one bar a day."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, closes):
        self.closes = closes

    def ticker(self, ticker):
        return [Bar(f"2024-01-0{k + 1}T00:00:00+00:00", {"Close": float(c)})
                for k, c in enumerate(self.closes[ticker])]  # fmt: skip


# The newest close is "of". The close before is the one ratio that picks the comps.
CLOSES = {"A": [1, 10], "B": [2, 20], "C": [3, 60], "D": [50, 7], "E": [51, 9]}


def comps(**more):
    return {"comps": {"of": PRICE, "by": [BEFORE], "k": "k", **more}}


def read(node, ticker, closes=CLOSES, back=0, parameters=P):
    spec.node(node, parameters, "test")
    return value(node, Context(Feed(closes), tuple(closes), parameters, ticker), back)


def test_a_ticker_is_measured_against_the_mean_of_its_nearest_peers():
    # A's comps are B and C, which closed near it the day before: 10 - (20 + 60) / 2.
    assert read(comps(), "A") == -30
    # D's comps are E, then C: of the rest, C's close of 3 the day before is the nearest.
    assert read(comps(), "D") == 7 - (9 + 60) / 2


def test_among_limits_the_pool_and_a_ticker_outside_it_has_no_value():
    # Only the tickers that closed above 5 the day before: D and E, too few for k = 2.
    above = {"gt": {"a": BEFORE, "b": {"value": {"name": "floor"}}}}
    with pytest.raises(Short):
        read(comps(among=above), "D")
    # With k = 1 the pool of D and E is enough, though A, the first ticker, is outside it.
    assert read(comps(among=above, k="one"), "D") == 7 - 9
    below = {"not": {"of": above}}
    assert read(comps(among=below), "B") == 20 - (10 + 60) / 2
    with pytest.raises(Short):
        read(comps(among=below), "D")


def test_a_ticker_with_no_of_value_is_left_out_of_the_pool():
    # B has one close only, so its ratio of closes has no value: the pool is A, C, D and E.
    closes = {**CLOSES, "B": [20]}
    node = {"comps": {"of": {"ratio": {"a": PRICE, "b": BEFORE}}, "by": [PRICE], "k": "k"}}
    with pytest.raises(Short):
        read(node, "B", closes)
    # A's ratio is 10 and its comps by close are D (7) and E (9): their ratios are 0.14 and 0.18.
    assert read(node, "A", closes) == pytest.approx(10 - (7 / 50 + 9 / 51) / 2)


def test_a_missing_on_value_counts_as_the_mean():
    # The second ratio is B's close two days before, which no ticker has: all zero.
    node = {"comps": {"of": PRICE, "by": [BEFORE, {"lag": {"of": PRICE, "bars": "k"}}], "k": "k"}}
    assert read(node, "A") == read(comps(), "A")


def test_the_pool_must_be_larger_than_k():
    with pytest.raises(Short):
        read(comps(), "A", {t: CLOSES[t] for t in "AB"})


def test_an_older_reading_reads_the_cross_section_of_its_time():
    closes = {t: [*c, 1] for t, c in CLOSES.items()}
    # A new day's closes are all 1. One bar back, the reading is the one of the day before.
    assert read(comps(), "A", closes, back=1) == read(comps(), "A")


def test_the_cross_section_is_worked_out_once_a_reading():
    node = comps()
    spec.node(node, P, "test")
    ctx = Context(Feed(CLOSES), tuple(CLOSES), P, "A")
    value(node, ctx, 0)
    [(key, found)] = [(k, v) for k, v in ctx.arrays.items() if k[0] == "comps"]
    ctx.arrays[key] = {**found, "A": 99.0}
    assert value(node, ctx, 0) == 99


def test_the_rule_holds_the_ticker_most_below_its_comps():
    rule = spec.check({
        "score": {"difference": {"a": {"value": {"name": "zero"}}, "b": comps()}},
        "sizing": {"weights": "equal", "side": "long", "top": "holdings"},
    }, P)  # fmt: skip
    targets = interpret(rule, tuple(CLOSES), P)
    assert targets(Feed(CLOSES), None) == {"A": 1.0}


def test_two_comps_nodes_in_one_reading_keep_their_own_cross_sections():
    other = {"comps": {"of": BEFORE, "by": [BEFORE], "k": "k"}}
    ctx = Context(Feed(CLOSES), tuple(CLOSES), P, "A")
    assert value(comps(), ctx, 0) == -30
    # A's comps are B and C again, and their closes the day before were 2 and 3.
    assert value(other, ctx, 0) == 1 - (2 + 3) / 2


def test_the_clock_of_comps_reads_its_among_too():
    fixed = {"value": {"name": "one"}}
    node = {"comps": {"of": fixed, "by": [fixed], "k": "k", "among": PRICE}}
    assert clock_of(node, {}) == BARS
    assert clock_of({"comps": {"of": fixed, "by": [fixed], "k": "k"}}, {}) == ""


def test_log_is_the_natural_log_with_no_value_at_zero_or_below():
    assert read({"log": {"of": PRICE}}, "B") == pytest.approx(math.log(20))
    assert read({"log": {"of": {"value": {"name": "half"}}}}, "A") == pytest.approx(math.log(0.5))
    with pytest.raises(Short):
        read({"log": {"of": {"value": {"name": "zero"}}}}, "A")
    with pytest.raises(Short):
        read({"log": {"of": {"difference": {"a": {"value": {"name": "zero"}}, "b": PRICE}}}}, "A")


@pytest.mark.parametrize("k", [0, 1.5])
def test_k_is_a_whole_number_of_at_least_one(k):
    with pytest.raises(spec.SpecError, match=r"comps\.k"):
        spec.node(comps(), {**P, "k": k}, "test")


def test_comps_needs_of_on_and_k():
    with pytest.raises(spec.SpecError, match="missing field"):
        spec.node({"comps": {"of": PRICE, "k": "k"}}, P, "test")
    with pytest.raises(spec.SpecError, match="list of nodes"):
        spec.node({"comps": {"of": PRICE, "by": [], "k": "k"}}, P, "test")


def test_standardised_clips_and_puts_a_missing_value_at_zero():
    assert standardised([[1.0, None], [3.0, 5.0]]) == [[-1.0, 0.0], [1.0, 0.0]]
    assert standardised([[0.0]] * 99 + [[1.0]], clip=2.0)[-1] == [2.0]
    assert standardised([]) == []
    assert standardised([[2.0], [2.0]]) == [[0.0], [0.0]]


def test_nearest_leaves_out_the_target_and_breaks_ties_by_row():
    z = [[0.0], [1.0], [-1.0], [5.0]]
    assert nearest(z, 0, range(4), 2) == [1, 2]
    assert nearest(z, 3, range(4), 1) == [1]
    assert nearest(z, 0, [0, 3], 5) == [3]
