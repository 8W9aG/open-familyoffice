"""The block operators: a child read at a block's first bar, or its lowest in the block (#2470)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.grammar.periods import block, first_offset
from open_familyoffice.rules import spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.rules.interpreter_context import clock_of
from open_familyoffice.store.store import Bar

P = {"year": 12, "month": 1, "floor": 0.95, "one": 1}
PRICE = {"price": {}}


class Daily:
    """One ticker's daily closes from a first day, after one bar with no close."""

    series: dict = {}  # noqa: RUF012 (a fake's empty feed)

    def __init__(self, first, closes):
        day = datetime.fromisoformat(first).replace(tzinfo=UTC)
        self.bars = [Bar((day + timedelta(days=k)).isoformat(), {"Close": float(c)})
                     for k, c in enumerate(closes)]  # fmt: skip

    def ticker(self, ticker):
        return [Bar("2020-01-01T00:00:00+00:00", {"Volume": 1.0}), *self.bars]


def ctx(first, closes, now=None):
    return Context(Daily(first, closes), ("BTC",), P, "BTC", now=now)


def read(node, first, closes, back=0, now=None):
    spec.node(node, P, "test")
    return value(node, ctx(first, closes, now), back)


def first_of(months):
    return {"period_first": {"of": PRICE, "months": months}}


def test_block_numbers_months_from_january():
    jan = datetime(2024, 1, 1, tzinfo=UTC).timestamp()
    assert block(jan, 12) == 2024
    assert block(jan, 1) == 2024 * 12
    assert block(datetime(2024, 12, 31, 23, tzinfo=UTC).timestamp(), 12) == 2024
    assert block(datetime(2024, 7, 1, tzinfo=UTC).timestamp(), 6) == 2024 * 2 + 1
    assert block(datetime(2024, 6, 30, tzinfo=UTC).timestamp(), 6) == 2024 * 2


def test_the_newest_bar_is_in_the_block_of_now():
    # Bars on 29, 30 and 31 December. The rule acts at 1 January, so the newest bar starts
    # the year's block, and period_first reads it.
    closes = [10, 20, 30]
    now = datetime(2025, 1, 1, tzinfo=UTC)
    assert read(first_of("year"), "2024-12-29", closes, now=now) == 30
    # Read one bar back, 30 December acts at 31 December: its block began before the data.
    assert read(first_of("year"), "2024-12-29", closes, back=1, now=now) == 10


def test_without_now_the_newest_bar_is_in_its_own_block():
    assert read(first_of("year"), "2024-12-29", [10, 20, 30]) == 10


def test_an_older_bar_acts_at_the_next_bar():
    # Bars from 1 to 5 March, read at 3 March, which acts on 4 March. March's block began at
    # 29 February's bar. That bar isn't in the data, so the data's first bar starts the block.
    closes = [1, 2, 3, 4, 5]
    now = datetime(2024, 3, 6, tzinfo=UTC)
    assert first_offset(ctx("2024-03-01", closes, now), 2, 1) == 2
    # Bars from 28 February: 29 February's bar acts on 1 March, so it starts March's block.
    closes = [1, 2, 3, 4]
    now = datetime(2024, 3, 3, tzinfo=UTC)
    assert read(first_of("month"), "2024-02-28", closes, now=now) == 2
    assert read(first_of("month"), "2024-02-28", closes, back=1, now=now) == 2
    assert read(first_of("month"), "2024-02-28", closes, back=2, now=now) == 2
    assert read(first_of("month"), "2024-02-28", closes, back=3, now=now) == 1


def test_period_first_holds_its_value_across_the_year():
    # From 31 December 2023 to 10 March 2024; the rule acts on 11 March.
    closes = list(range(1, 72))
    now = datetime(2024, 3, 11, tzinfo=UTC)
    assert read(first_of("year"), "2023-12-31", closes, now=now) == 1
    assert read(first_of("month"), "2023-12-31", closes, now=now) == 61  # 29 February's close


def test_period_min_is_the_lowest_since_the_block_began():
    # 29 February starts March's block. The month to date falls to 0.9 of it, then recovers.
    closes = [100, 100, 95, 90, 99]  # 28 Feb to 3 Mar
    now = datetime(2024, 3, 4, tzinfo=UTC)
    drop = {"ratio": {"a": PRICE, "b": first_of("month")}}
    low = {"period_min": {"of": drop, "months": "month"}}
    assert read(low, "2024-02-28", closes, now=now) == pytest.approx(0.9)
    stopped = {"gt": {"a": low, "b": {"value": {"name": "floor"}}}}
    assert read(stopped, "2024-02-28", closes, now=now) == 0.0
    # April's block starts at 31 March's bar, which acts on 1 April. So a coin that fell in
    # March is held again in April.
    closes = [100, 100, 100, 90, 91]  # 28 to 31 March, then 1 April
    now = datetime(2024, 4, 2, tzinfo=UTC)
    assert read(low, "2024-03-28", closes, now=now) == pytest.approx(1.0)
    assert read(stopped, "2024-03-28", closes, now=now) == 1.0
    # Read at 31 March's bar, which starts April's block, the fall to 90 isn't in the block.
    assert read(low, "2024-03-28", closes, now=now, back=1) == pytest.approx(1.0)


def test_short_when_the_bar_is_not_there():
    with pytest.raises(Short):
        read(first_of("year"), "2024-01-01", [1, 2], back=2)


def test_short_when_the_child_has_no_value_at_the_first_bar():
    slow = {"period_first": {"of": {"return": {"of": PRICE, "window": "one"}}, "months": "year"}}
    with pytest.raises(Short):
        read(slow, "2024-01-01", [1, 2, 3], now=datetime(2024, 1, 4, tzinfo=UTC))


def test_a_block_reads_the_tickers_bars():
    cpi = {"series": {"dataset": "fred", "symbol": "CPIAUCSL"}}
    assert clock_of({"period_first": {"of": cpi, "months": "year"}}, {}) == "bars"
    assert (
        clock_of({"period_min": {"of": {"value": {"name": "one"}}, "months": "year"}}, {}) == "bars"
    )


@pytest.mark.parametrize("months", [0, 5, 1.5, 24, -1])
def test_months_must_divide_a_year(months):
    with pytest.raises(spec.SpecError, match="divides 12"):
        spec.node({"period_first": {"of": PRICE, "months": "m"}}, {"m": months}, "test")


@pytest.mark.parametrize("months", [1, 2, 3, 4, 6, 12])
def test_months_that_divide_a_year_pass(months):
    spec.node({"period_min": {"of": PRICE, "months": "m"}}, {"m": months}, "test")


def test_a_stop_keeps_the_stopped_share_in_cash():
    # Two coins in the top two: one falls 10% this month, so its share is not held, and the
    # other keeps its half.
    rule = {
        "score": {"value": {"name": "one"}},
        "scale": {"gt": {"a": {"period_min": {"of": {"ratio": {"a": PRICE, "b": first_of("month")}},
                                              "months": "month"}},
                         "b": {"value": {"name": "floor"}}}},
        "sizing": {"weights": "equal", "side": "long", "top": "one"},
    }  # fmt: skip

    class Two:
        series: dict = {}  # noqa: RUF012 (a fake's empty feed)

        def ticker(self, ticker):
            closes = [100, 100, 90, 95] if ticker == "A" else [100, 100, 101, 102]
            return Daily("2024-02-28", closes).ticker(ticker)

    params = {**P, "one": 2}
    spec.check(rule, params)
    out = interpret(rule, ("A", "B"), params)(Two(), datetime(2024, 3, 3, tzinfo=UTC))
    assert out == {"B": pytest.approx(0.5)}
