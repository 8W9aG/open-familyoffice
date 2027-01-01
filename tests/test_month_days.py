"""The month inputs: a bar's place in its calendar month, from the calendar only (#1203)."""

from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from open_familyoffice.costs.pairs import FX
from open_familyoffice.rules import spec
from open_familyoffice.rules.bartime import month_days
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar

END = {"month_end": {"days": "weekdays"}}
START = {"month_start": {"days": "weekdays"}}
P = {"days": 3}
T0 = datetime(2025, 1, 1, tzinfo=UTC)


class Daily:
    """One ticker's daily bars at given dates, after one bar with no close."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, dates):
        self.bars = [Bar(f"{d}T00:00:00+00:00", {"Close": 100.0}) for d in dates]

    def ticker(self, ticker):
        return [Bar("2024-07-01T00:00:00+00:00", {"Volume": 1.0}), *self.bars]


def read(node, dates, back=0):
    spec.node(node, P, "test")
    return value(node, Context(Daily(dates), ("IEF",), P, "IEF"), back)


@pytest.mark.parametrize(
    ("time", "weekdays", "end", "count"),
    [
        # August 2024 ends on a Saturday: Friday 30 is its last weekday.
        ("2024-08-30T00:00:00+00:00", True, True, 1),
        ("2024-08-29T00:00:00+00:00", True, True, 2),
        ("2024-08-26T00:00:00+00:00", True, True, 5),
        ("2024-08-31T00:00:00+00:00", True, True, 0),  # a weekend bar after the last weekday
        ("2024-08-30T00:00:00+00:00", False, True, 2),
        ("2024-08-31T00:00:00+00:00", False, True, 1),
        # Good Friday, 29 March 2024, is an exchange holiday and the month's last weekday.
        # With weekdays it counts as a trading day, so Thursday 28 gives 2, not 1.
        ("2024-03-28T00:00:00+00:00", True, True, 2),
        ("2024-03-29T00:00:00+00:00", True, True, 1),
        # December's end goes over the year.
        ("2024-12-31T00:00:00+00:00", True, True, 1),
        ("2024-12-02T00:00:00+00:00", True, True, 22),
        ("2024-02-28T00:00:00+00:00", False, True, 2),  # a leap year's February
        # June 2024 starts on a Saturday: Monday 3 is its first weekday.
        ("2024-06-01T00:00:00+00:00", True, False, 0),
        ("2024-06-03T00:00:00+00:00", True, False, 1),
        ("2024-06-04T00:00:00+00:00", True, False, 2),
        ("2024-06-01T00:00:00+00:00", False, False, 1),
        ("2024-06-03T00:00:00+00:00", False, False, 3),
        ("2024-06-28T00:00:00+00:00", True, False, 20),
        # The day is the bar's date in UTC: 22:00 in New York on Friday 30 is Saturday in UTC.
        ("2024-08-30T22:00:00-04:00", True, True, 0),
        ("2024-08-30T20:00:00+00:00", True, True, 1),
    ],
)
def test_the_count_reads_the_bar_s_day_and_the_calendar(time, weekdays, end, count):
    assert month_days(time, weekdays=weekdays, end=end) == count


def test_the_inputs_read_each_bar_with_a_close_as_price_does():
    dates = ["2024-08-28", "2024-08-29", "2024-08-30", "2024-09-02"]
    assert [read(END, dates, back) for back in (3, 2, 1, 0)] == [3.0, 2.0, 1.0, 21.0]
    assert [read(START, dates, back) for back in (3, 2, 1, 0)] == [20.0, 21.0, 22.0, 1.0]
    with pytest.raises(Short):
        read(END, dates, 4)  # the bar with no close isn't read


@pytest.mark.parametrize(("op", "days", "market", "counts"), [
    # Yahoo dates a pair's Friday session on the Sunday after it (#4811): here Friday 29 November.
    ("month_end", "weekdays", FX, [1.0, 22.0]),
    ("month_end", "weekdays", "equities", [22.0, 22.0]),
    ("month_end", "all", FX, [31.0, 30.0]),
    ("month_start", "weekdays", FX, [21.0, 1.0]),
    ("month_start", "all", FX, [1.0, 2.0]),
])  # fmt: skip
def test_the_inputs_count_the_days_of_their_own_ticker(op, days, market, counts):
    bars = Daily(["2024-12-01", "2024-12-02"]).bars
    data = SimpleNamespace(
        registry=SimpleNamespace(tickers={"T": SimpleNamespace(market=market)}),
        ticker={"T": bars}.__getitem__)  # fmt: skip
    assert Context(data, ("T",), P, "T").input(op, {"days": days}) == (counts, 2)


def test_one_reading_keeps_each_input_and_day_rule_apart():
    ctx = Context(Daily(["2024-08-30", "2024-08-31"]), ("IEF",), P, "IEF")
    nodes = [END, START, {"month_end": {"days": "all"}}, {"month_start": {"days": "all"}}]
    assert [value(n, ctx) for n in nodes] == [0.0, 22.0, 1.0, 31.0]
    assert [value(n, ctx, 1) for n in nodes] == [1.0, 22.0, 2.0, 30.0]


def test_the_count_never_reads_a_later_bar():
    month = ["2024-08-26", "2024-08-27", "2024-08-28", "2024-08-29", "2024-08-30"]
    whole = [read(END, month, back) for back in range(4, -1, -1)]
    # Each bar reads the same count when the data stops at that bar.
    assert [read(END, month[: i + 1]) for i in range(5)] == whole == [5.0, 4.0, 3.0, 2.0, 1.0]
    # Data that stops in mid-month, or skips a bar, doesn't make its last bar the month's last.
    assert read(END, ["2024-08-26", "2024-08-28"]) == 3.0


def test_a_rule_holds_only_in_the_month_s_last_weekdays():
    rule = {"score": {"price": {}},
            "when": {"le": {"a": END, "b": {"value": {"name": "days"}}}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    spec.check(rule, P)
    targets = interpret(rule, ("IEF",), P)
    assert targets(Daily(["2024-08-26", "2024-08-27"]), T0) == {}  # 4 weekdays left
    assert targets(Daily(["2024-08-27", "2024-08-28"]), T0) == {"IEF": 1.0}  # 3 left
    assert targets(Daily(["2024-08-30", "2024-09-02"]), T0) == {}  # a new month


@pytest.mark.parametrize(
    ("node", "match"),
    [
        ({"month_end": {"days": "trading"}}, r"^test\.month_end\.days: one of all, weekdays$"),
        ({"month_start": {"days": "nyse"}}, r"^test\.month_start\.days: one of all, weekdays$"),
        ({"month_end": None}, r"^test\.month_end: missing field days$"),
        ({"month_start": {}}, r"^test\.month_start: missing field days$"),
        ({"month_end": {"days": 3}}, r"^test\.month_end\.days: give a text$"),
        ({"month_end": {"days": "weekdays", "zone": "UTC"}}, r"^test\.month_end: unknown field"),
    ],
)
def test_the_grammar_refuses_a_bad_month_input(node, match):
    with pytest.raises(spec.SpecError, match=match):
        spec.node(node, P, "test")
