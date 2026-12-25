"""A window of a pair of bar inputs is read in slices, with the values of one read a bar (#1748)."""

from dataclasses import replace

import pytest

from open_familyoffice.grammar import window_slices
from open_familyoffice.rules import interpreter
from open_familyoffice.rules.interpreter import Context, Short, value
from tests.test_spec import Fake

GLD, SLV, CPI = {"price": {}}, {"ticker": {"id": "SLV"}}, {"series": {"dataset": "fred",
                                                                      "symbol": "CPI"}}  # fmt: skip
SPREAD = {"difference": {"a": {"ratio": {"a": GLD, "b": SLV}},
                         "b": {"ratio": {"a": SLV, "b": GLD}}}}  # fmt: skip
P = {"w": 4}


def _ctx(gld, slv, series=None):
    from open_familyoffice.units import Source

    cpi = {Source("fred", "CPI"): series} if series is not None else None
    return Context(Fake({"GLD": gld, "SLV": slv}, cpi), ("GLD", "SLV"), P, "GLD")


def _per_bar(node, count, ctx, back):
    """The window as the interpreter read it before #1748: one value() call a bar."""
    return [value(node, ctx, back + k) for k in range(count - 1, -1, -1)]


GLD_CLOSES = [180.0, 181.5, 179.25, 183.0, 184.75, 182.5, 186.0, 187.25]
SLV_CLOSES = [22.0, 22.4, 21.9, 23.1, 23.3, 22.8, 23.9, 24.05]


@pytest.mark.parametrize("node", [SPREAD, {"ratio": {"a": GLD, "b": SLV}},
                                  {"difference": {"a": SLV, "b": GLD}},
                                  {"ratio": {"a": GLD, "b": CPI}}])  # fmt: skip
@pytest.mark.parametrize(("count", "back"), [(4, 0), (4, 3), (8, 0), (1, 7)])
def test_a_sliced_window_equals_the_window_read_a_bar_at_a_time(node, count, back):
    ctx = _ctx(GLD_CLOSES, SLV_CLOSES, [3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5])
    assert window_slices.sliceable(node, ctx)
    assert interpreter._window_slice(node, count, ctx, back) == _per_bar(node, count, ctx, back)


def test_a_zscore_of_the_spread_is_unchanged():
    ctx = _ctx(GLD_CLOSES, SLV_CLOSES)
    z = {"zscore": {"of": SPREAD, "window": "w"}}
    xs = _per_bar(SPREAD, 4, ctx, 0)
    mean = sum(xs) / 4
    sd = (sum((x - mean) ** 2 for x in xs) / 3) ** 0.5
    assert value(z, ctx) == pytest.approx((xs[-1] - mean) / sd, rel=1e-12)


@pytest.mark.parametrize(("count", "back"), [(9, 0), (8, 1), (2, 7)])
def test_a_window_longer_than_the_bars_has_no_value(count, back):
    ctx = _ctx(GLD_CLOSES, SLV_CLOSES)
    for read in (interpreter._window_slice, _per_bar):
        with pytest.raises(Short):
            read(SPREAD, count, ctx, back)


def test_a_zero_denominator_anywhere_in_the_window_has_no_value():
    ctx = _ctx(GLD_CLOSES, [22.0, 22.4, 0.0, 23.1, 23.3, 22.8, 23.9, 24.05])
    for read in (interpreter._window_slice, _per_bar):
        with pytest.raises(Short):
            read(SPREAD, 8, ctx, 0)
    # A window after the zero reads as before.
    assert interpreter._window_slice(SPREAD, 5, ctx, 0) == _per_bar(SPREAD, 5, ctx, 0)


def test_a_reading_off_the_bars_is_put_on_them_as_value_does():
    ctx = replace(_ctx(GLD_CLOSES, SLV_CLOSES), on_bars=False)
    assert interpreter._window_slice(SPREAD, 4, ctx, 1) == _per_bar(SPREAD, 4, ctx, 1)
    # A series reads its own values off the bars, and its values on the bars below a bar node.
    node = {"ratio": {"a": GLD, "b": CPI}}
    ctx = replace(_ctx(GLD_CLOSES, SLV_CLOSES, [2.0, 4.0, 5.0]), on_bars=False)
    on_bars = _per_bar(node, 6, ctx, 0)
    assert interpreter._window_slice(node, 6, ctx, 0) == on_bars
    assert on_bars[-1] == GLD_CLOSES[-1] / 5.0


@pytest.mark.parametrize("node", [
    {"ratio": {"a": {"lag": {"of": GLD, "bars": "w"}}, "b": SLV}},  # a lag shifts the offset
    {"ratio": {"a": CPI, "b": CPI}},  # a series-only pair reads the series' own values
    {"ratio": {"a": GLD, "b": {"regime": {"model": "m"}}}},  # regime reads through its model
    {"ratio": {"a": GLD, "b": {"calm": {"model": "m"}}}},  # and so does calm
    {"ratio": {"a": GLD, "b": {"value": {"name": "w"}}}},  # a number has no clock
])  # fmt: skip
def test_other_children_are_read_a_bar_at_a_time(node):
    assert not window_slices.sliceable(node, _ctx(GLD_CLOSES, SLV_CLOSES))


def test_a_lagged_ratio_still_reads_through_value():
    ctx = _ctx(GLD_CLOSES, SLV_CLOSES)
    node = {"ratio": {"a": {"lag": {"of": GLD, "bars": "w"}}, "b": SLV}}
    assert interpreter._window_slice(node, 3, ctx, 0) == [
        GLD_CLOSES[3 - k] / SLV_CLOSES[7 - k] for k in range(2, -1, -1)
    ]
