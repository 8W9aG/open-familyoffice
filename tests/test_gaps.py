"""The input ``gap``: the change across the newest break in a ticker's bars."""

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies
from open_familyoffice.overnight import gaps, reads
from open_familyoffice.rules import spec
from open_familyoffice.rules.interpreter import Context, value
from open_familyoffice.store.store import Bar
from open_familyoffice.units import Dataset, Registry, Source, Ticker

YAHOO = "yahoo-finance"
PX = Source(YAHOO, "A")
HOUR = timedelta(hours=1)
PARAMS = {"hours": 24, "hold": 2, "zero": 0}
NODE = {"gap": {"hours": "hours", "hold": "hold"}}


def _registry():
    """One currency pair with hourly prices."""
    datasets = {YAHOO: Dataset(YAHOO, "N", "d", "p", "u", "free", ("daily", "hourly"), "free",
                               "raw")}  # fmt: skip
    return Registry(datasets, {"A": Ticker("A", "A", "fx", "OTC", True, "USD", (PX,))}, {}, {})


def _bars():
    """Two bars on a Friday, then three after the weekend, and one bar with no close."""
    friday = datetime(2024, 1, 5, 20, tzinfo=UTC)
    sunday = datetime(2024, 1, 7, 23, tzinfo=UTC)
    rows = [(friday, 0.5), (friday + HOUR, 1.0), (sunday, 2.0), (sunday + HOUR, None),
            (sunday + 2 * HOUR, 3.0), (sunday + 3 * HOUR, 4.0)]  # fmt: skip
    return [Bar(t.isoformat(), {} if c is None else {"Close": c}) for t, c in rows]


def _context(bars, parameters=PARAMS):
    """A reading of ticker A on ``bars``."""
    return Context(strategies.Data(_registry(), {PX: bars}), ("A",), parameters, "A")


def test_the_gap_is_the_log_change_across_the_break_for_hold_bars():
    out = reads.read(_context(_bars()), "gap", NODE["gap"])
    # The bars with a close: two before the break, then three after it.
    assert len(out) == 5
    assert math.isnan(out[0]) and math.isnan(out[1])
    assert out[2] == pytest.approx(math.log(2.0)) and out[3] == pytest.approx(math.log(2.0))
    assert math.isnan(out[4])  # the third bar after the break is past the hold


def test_a_break_shorter_than_hours_is_not_a_gap():
    out = gaps.on_bars(_context(_bars(), {**PARAMS, "hours": 60}), NODE["gap"])
    assert all(math.isnan(v) for v in out)


def test_a_reading_on_more_bars_adds_only_the_new_values():
    bars = _bars()
    ctx = _context(bars[:3])
    first = gaps.on_bars(ctx, NODE["gap"])
    assert len(first) == 3
    bars_seen = ctx.data.series[PX]
    bars_seen.extend(_bars()[3:])  # the feed grows in place
    again = gaps.on_bars(ctx, NODE["gap"])
    assert again is first and len(again) == 5
    fresh = gaps.on_bars(_context(_bars()), NODE["gap"])
    assert [round(v, 9) if not math.isnan(v) else None for v in again] == [
        round(v, 9) if not math.isnan(v) else None for v in fresh
    ]


@pytest.mark.parametrize("index", [1, 2])
def test_a_close_of_zero_on_either_side_of_the_break_gives_no_gap(index):
    bars = _bars()
    bars[index] = Bar(bars[index].time, {"Close": 0.0})
    out = gaps.on_bars(_context(bars), NODE["gap"])
    assert math.isnan(out[2]) and math.isnan(out[3])


def test_a_break_after_the_first_bar_is_a_gap():
    out = gaps.on_bars(_context(_bars()[1:]), NODE["gap"])
    assert math.isnan(out[0]) and out[1] == pytest.approx(math.log(2.0))


def test_two_holds_on_one_reading_keep_their_own_values():
    ctx = _context(_bars(), {**PARAMS, "long": 3})
    short = gaps.on_bars(ctx, NODE["gap"])
    longer = gaps.on_bars(ctx, {"hours": "hours", "hold": "long"})
    assert math.isnan(short[4]) and longer[4] == pytest.approx(math.log(2.0))


def test_a_rule_fades_the_gap_by_its_sign():
    ctx = _context(_bars()[:5])
    fade = {"difference": {"a": {"value": {"name": "zero"}}, "b": NODE}}
    assert value(fade, ctx, 0) == pytest.approx(-math.log(2.0))
    assert value(NODE, ctx, 1) == pytest.approx(math.log(2.0))


@pytest.mark.parametrize(
    ("changes", "message"),
    [({"hours": 0}, "hours: hours must be positive"),
     ({"hours": math.inf}, "hours: hours must be positive"),
     ({"hold": 0}, "hold: hold must be a whole number"),
     ({"hold": 1.5}, "hold: hold must be a whole number")],
)  # fmt: skip
def test_the_spec_refuses_a_bad_hours_or_hold(changes, message):
    with pytest.raises(spec.SpecError, match=message):
        spec.node(NODE, {**PARAMS, **changes}, "rule.score")


def test_the_spec_takes_a_good_gap():
    spec.node(NODE, PARAMS, "rule.score")
