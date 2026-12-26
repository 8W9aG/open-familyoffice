"""A window of sums and counts has the values of one read a bar (#3923)."""

import random
from datetime import timedelta

import pytest
from test_spec import Fake

from open_familyoffice.grammar import count_windows
from open_familyoffice.rules import expr
from open_familyoffice.rules.feed import Bar
from open_familyoffice.rules.interpreter import Context, Short, value

P = {"one": 1, "three": 3, "zero": 0, "low": 9, "high": 15, "month": 8, "open": 1,
     "close": 0, "hold": 12, "half": 0.5, "lead": 0.2,
     "long": 70}  # fmt: skip
HOUR = "clock(America/New_York)"
UP = f"sum({HOUR} >= $low and {HOUR} < $high and return(price, one) > $zero, month)"
DOWN = f"sum({HOUR} >= $low and {HOUR} < $high and return(price, one) < $zero, month)"
LEAN = f"difference({UP}, {DOWN})"
# Volume in rising bars less volume in falling bars, over all volume. A bar with no trades is 0.
SIGNED = ("ratio(sum(ratio(volume, difference($one, ratio(return(price, one) < $zero, $half))),"
          " month), sum(volume, month))")  # fmt: skip
READ = [
    LEAN, UP, "price", "return(price, three)", "difference(price, return(price, one))",
    "sum(return(price, one) >= $zero or price <= $low, three)", "price > $low",
    "sum($one > $zero and price > $low, three)", "difference(price(weekdays), price)",
    "sum(sum(price > $low, three) > $one, month)", "sum(price, three)", "ratio(price, price)",
    "volume", "volume(quote)", "sum(volume, month)", SIGNED, "sum(sum(volume, three), month)",
    "sum(ratio(volume(quote), price), three)", "sum($half, three)",
]  # fmt: skip
OTHER = ["lag(price, one)", "sum(lag(price, one), three)", "ratio(price, lag(price, one))",
         "mean(price, three)",
         "difference(price, lag(price, one))", "sum(price > lag(price, one), three)",
         "sum(price > $low and price > lag(price, one), three)",
         "return(lag(price, one), one)"]  # fmt: skip


class Traded(Fake):
    """Bars with a volume. No sum of these volumes is exact in binary, and some are 0."""

    def ticker(self, ticker):
        draw = random.Random(7)
        return [Bar(b.time, {**b.values, "Volume": draw.choice([0.0, 0.1, 0.7, 12.3, 1e9 / 3])})
                for b in super().ticker(ticker)]  # fmt: skip


def _ctx(closes):
    return Context(Traded({"A": closes}, step=timedelta(hours=1)), ("A",), P, "A", on_bars=True)


def _closes(n, seed=1):
    draw = random.Random(seed)
    return [draw.choice([7.0, 8.5, 9.0, 9.5, 11.0, 13.25]) for _ in range(n)]


def _per_bar(node, count, ctx, back):
    """Each value from one value() call a bar, up to the first bar that has none."""
    out = []
    for k in range(count):
        try:
            out.append(value(node, ctx, back + k))
        except Short:
            break
    return out


@pytest.mark.parametrize("text", READ)
@pytest.mark.parametrize(("bars", "count", "back"), [(90, 20, 0), (90, 20, 5), (90, 1, 3),
                                                     (24, 40, 0), (24, 40, 4), (3, 9, 0),
                                                     (9, 9, 0), (2, 5, 2)])  # fmt: skip
def test_a_window_equals_one_read_a_bar_and_ends_where_the_bars_do(text, bars, count, back):
    node, ctx = expr.parse(text), _ctx(_closes(bars))
    got = count_windows.newest(node, count, ctx, back)
    assert got == _per_bar(node, count, ctx, back)
    assert all(type(x) is float for x in got)


def test_the_lean_moves_in_the_test_data():
    seen = count_windows.newest(expr.parse(LEAN), 60, _ctx(_closes(90)), 0)
    assert min(seen) < 0 < max(seen)


def test_a_parameter_has_a_value_at_every_bar():
    assert count_windows.newest(expr.parse("$three"), 4, _ctx([1.0]), 2) == [3.0] * 4


@pytest.mark.parametrize("text", OTHER)
def test_a_node_that_arrays_would_not_read_exactly_is_left_to_the_caller(text):
    assert count_windows.newest(expr.parse(text), 5, _ctx(_closes(90)), 0) == []


def test_a_return_from_zero_is_left_to_the_caller():
    closes = [*_closes(20), 0.0, *_closes(4)]
    node, ctx = expr.parse("return(price, one)"), _ctx(closes)
    assert count_windows.newest(node, 10, ctx, 0) == []
    # The window that starts after the zero reads as before.
    assert count_windows.newest(node, 3, ctx, 0) == _per_bar(node, 3, ctx, 0)


def test_a_ratio_over_zero_is_left_to_the_caller():
    node, ctx = expr.parse("ratio($one, price)"), _ctx([*_closes(20), 0.0, *_closes(4)])
    assert count_windows.newest(node, 10, ctx, 0) == []
    assert count_windows.newest(node, 4, ctx, 0) == _per_bar(node, 4, ctx, 0)


def _state(text, ctx):
    try:
        return value(expr.parse(text), ctx)
    except Short:
        return None


@pytest.mark.parametrize("child", [f"{LEAN}, open, close, hold", f"{SIGNED}, lead, close, hold",
                                   f"{LEAN}, high, close, long"])  # fmt: skip
@pytest.mark.parametrize("seed", range(12))
def test_a_band_over_windows_is_unchanged(seed, child, monkeypatch):
    text = f"band({child})"
    contexts = [_ctx(_closes(n, seed)) for n in (5, 12, 40, 47, 90)]
    fast = [_state(text, ctx) for ctx in contexts]
    monkeypatch.setattr("open_familyoffice.sizing.band.newest", lambda *_: [])
    assert fast == [_state(text, ctx) for ctx in contexts]


def test_a_band_reads_the_bars_once(monkeypatch):
    reads = []
    monkeypatch.setattr("open_familyoffice.rules.interpreter._windowed", lambda *a: reads.append(a))
    ctx = _ctx([9.0 + 0.1 * i for i in range(90)])
    assert value(expr.parse(f"band({UP}, open, close, hold)"), ctx) in (0.0, 1.0)
    assert reads == []


def _asked(monkeypatch, closes, answer=count_windows.newest):
    """The (count, back) of each block that a band of 70 bars asks for."""
    asked = []

    def newest(node, count, ctx, back):
        asked.append((count, back))
        return answer(node, count, ctx, back)

    monkeypatch.setattr("open_familyoffice.sizing.band.newest", newest)
    return asked, _state("band(difference(price, $low), high, close, long)", _ctx(closes))


def test_a_band_stops_at_the_block_that_decides(monkeypatch):
    assert _asked(monkeypatch, [10.0] * 80 + [9.0]) == ([(16, 0)], 0.0)


def test_a_band_doubles_its_blocks_up_to_the_window(monkeypatch):
    asked, state = _asked(monkeypatch, [10.0] * 90)
    assert asked == [(16, 0), (16, 16), (32, 32), (6, 64)]
    assert state == 0.0


def test_a_band_finds_the_opening_in_a_later_block(monkeypatch):
    asked, state = _asked(monkeypatch, [*[10.0] * 50, 99.0, *[10.0] * 39])
    assert asked == [(16, 0), (16, 16), (32, 32)]
    assert state == 1.0


def test_a_band_asks_no_more_after_a_short_block(monkeypatch):
    asked, state = _asked(monkeypatch, [10.0] * 90, lambda *_: [])
    assert asked == [(16, 0)]
    assert state == 0.0
