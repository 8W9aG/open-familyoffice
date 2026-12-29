"""The ``volume`` input: a ticker's traded volume, in units or at the close (#3749)."""

import math
from datetime import UTC, datetime

import pytest

from open_familyoffice import strategies
from open_familyoffice.rules import expr, spec
from open_familyoffice.rules.interpreter import Context, Short, interpret, value
from open_familyoffice.store.store import Bar
from tests.test_overnight import PX, _registry

SIZING = {"weights": "equal", "side": "long"}


def _bars():
    """Four days of A: one with no close, one with no volume."""
    return [Bar("2024-01-02T05:00:00+00:00", {"Close": 2.0, "Volume": 10.0}),
            Bar("2024-01-03T05:00:00+00:00", {"Volume": 5.0}),  # no close: not a bar of price
            Bar("2024-01-04T05:00:00+00:00", {"Close": 3.0}),  # no volume
            Bar("2024-01-05T05:00:00+00:00", {"Close": 4.0, "Volume": 7.0})]  # fmt: skip


def _context(bars, parameters=None):
    """A reading of A's bars."""
    return Context(strategies.Data(_registry(), {PX["A"]: bars}), ("A",), parameters or {}, "A")


def test_volume_reads_each_bar_with_a_close_in_units_or_at_the_close():
    ctx = _context(_bars())
    assert value({"volume": {}}, ctx) == 7.0
    assert value({"volume": None}, ctx, 2) == 10.0  # the bar with no close is left out
    assert math.isnan(value({"volume": {"units": "traded"}}, ctx, 1))  # no volume: NaN
    assert value({"volume": {"units": "quote"}}, ctx) == 28.0  # 7 units at a close of 4
    assert value({"volume": {"units": "quote"}}, ctx, 2) == 20.0
    assert value({"volume": {}}, ctx) == 7.0  # the units' own cache, not the quote's
    with pytest.raises(Short):
        value({"volume": {}}, ctx, 3)  # only three bars have a close


def test_volume_lines_up_with_price_bar_for_bar():
    ctx = _context(_bars(), parameters={"two": 2})
    lagged = {"lag": {"of": {"volume": {"units": "quote"}}, "bars": "two"}}
    ratio = {"ratio": {"a": lagged, "b": {"lag": {"of": {"price": {}}, "bars": "two"}}}}
    assert value(ratio, ctx) == pytest.approx(10.0)  # 20 at a close of 2: 10 units


@pytest.mark.parametrize("op", ["median", "min", "max"])
def test_an_order_statistic_of_a_window_with_a_missing_volume_has_no_number(op):
    ctx = _context(_bars(), parameters={"n": 3, "one": 1})
    assert math.isnan(value({op: {"of": {"volume": {}}, "window": "n"}}, ctx))
    assert value({op: {"of": {"volume": {}}, "window": "one"}}, ctx) == 7.0  # no NaN in it


@pytest.mark.parametrize("op", ["median", "min", "max"])
def test_an_order_statistic_has_no_number_wherever_the_missing_volume_falls(op):
    # Sorted as they are, 1, 2 and NaN would give a median of 2, a min of 1 and a max of 2.
    volumes = [{"Volume": 1.0}, {"Volume": 2.0}, {}]
    bars = [Bar(f"2024-01-0{d}T05:00:00+00:00", {"Close": 2.0, **v})
            for d, v in enumerate(volumes, 2)]  # fmt: skip
    ctx = _context(bars, parameters={"n": 3})
    assert math.isnan(value({op: {"of": {"volume": {}}, "window": "n"}}, ctx))


def test_an_order_statistic_of_whole_numbers_is_unchanged():
    ctx = _context(_bars(), parameters={"n": 3})
    assert value({"median": {"of": {"price": {}}, "window": "n"}}, ctx) == 3.0
    assert value({"min": {"of": {"price": {}}, "window": "n"}}, ctx) == 2.0
    assert value({"max": {"of": {"price": {}}, "window": "n"}}, ctx) == 4.0


def test_the_grammar_takes_volume_with_its_units_and_refuses_others():
    rule = {"score": {"volume": {"units": "quote"}}, "sizing": SIZING}
    spec.check(rule, {})
    spec.check({"score": {"volume": {}}, "sizing": SIZING}, {})
    with pytest.raises(spec.SpecError, match="^rule.score.volume.units: one of traded, quote$"):
        spec.check({"score": {"volume": {"units": "coins"}}, "sizing": SIZING}, {})
    parsed = expr.parse("median(volume(quote), n) >= $floor")
    assert parsed["ge"]["a"] == {"median": {"of": {"volume": {"units": "quote"}}, "window": "n"}}


def test_a_liquidity_floor_holds_only_the_ticker_that_trades_enough():
    liquid = [Bar(f"2024-01-0{d}T05:00:00+00:00", {"Close": 10.0, "Volume": 100.0})
              for d in range(2, 6)]  # fmt: skip
    thin = [Bar(f"2024-01-0{d}T05:00:00+00:00", {"Close": 10.0, "Volume": 1.0})
            for d in range(2, 6)]  # fmt: skip
    rule = {"score": {"value": {"name": "one"}},
            "when": {"ge": {"a": {"median": {"of": {"volume": {"units": "quote"}}, "window": "n"}},
                            "b": {"value": {"name": "floor"}}}},
            "sizing": SIZING}  # fmt: skip
    parameters = {"one": 1, "n": 3, "floor": 500}
    spec.check(rule, parameters)
    targets = interpret(rule, ("A", "B"), parameters)
    data = strategies.Data(_registry(), {PX["A"]: liquid, PX["B"]: thin})
    assert targets(data, datetime(2024, 1, 6, tzinfo=UTC)) == {"A": 1.0}
