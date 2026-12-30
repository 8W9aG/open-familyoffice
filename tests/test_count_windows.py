"""A window of sums and counts has the values of one read a bar (#3923)."""

import random
from dataclasses import replace
from datetime import timedelta

import pytest
from test_spec import Fake

from open_familyoffice.grammar import count_windows
from open_familyoffice.rules import expr
from open_familyoffice.rules.feed import Bar
from open_familyoffice.rules.interpreter import Context, Short, value
from open_familyoffice.sizing import band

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
    closes = [_closes(n, seed) for n in (5, 12, 40, 47, 90)]
    fast = [_state(text, _ctx(xs)) for xs in closes]
    monkeypatch.setattr("open_familyoffice.sizing.band.newest", lambda *_: [])
    assert fast == [_state(text, _ctx(xs)) for xs in closes]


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


@pytest.mark.parametrize(
    "child",
    [
        f"{LEAN}, open, close, hold",
        f"{SIGNED}, lead, close, hold",
        "difference(price, $low), three, open, long",
        "difference(price, lag(price, one)), one, close, hold",
    ],
)
@pytest.mark.parametrize("seed", range(6))
def test_one_reading_gives_a_band_the_same_state_at_each_offset_as_its_own_reading(child, seed):
    closes, node = _closes(140, seed), expr.parse(f"band({child})")
    ctx = _ctx(closes)  # one reading, whose offsets share the signal's values
    offsets = [*range(70, -1, -1), 40, 30, 7]
    states = [value(node, ctx, back) for back in offsets]
    assert states == [value(node, _ctx(closes), back) for back in offsets]
    assert len(set(states)) > 1


def test_a_window_over_a_band_asks_for_each_value_once(monkeypatch):
    asked = []

    def newest(node, count, ctx, back):
        asked.append((count, back))
        return count_windows.newest(node, count, ctx, back)

    monkeypatch.setattr("open_familyoffice.sizing.band.newest", newest)
    text = "sum(band(difference(price, $low), high, close, long), three)"
    # The oldest offset closes at its first bar, so its block is the only one of 16 bars.
    assert _state(text, _ctx([10.0] * 80 + [9.0, 9.0, 9.0])) == 0.0
    assert asked == [(16, 2), (1, 1), (1, 0)]


def test_a_band_reads_a_value_once_when_arrays_cannot_read_it(monkeypatch):
    reads = []

    def read(node, ctx, back):
        reads.append(back)
        return value(node, ctx, back)

    [(_, args)] = expr.parse("band(difference(price, lag(price, one)), high, close, long)").items()
    ctx = _ctx([float(i) for i in range(90)])
    assert [band.state(args, ctx, back, read) for back in (1, 0)] == [0.0, 0.0]
    assert reads == [*range(1, 71), 0]


def test_two_tickers_and_two_bands_do_not_share_a_signal():
    ctx = Context(Traded({"A": [20.0] * 5, "B": [1.0] * 5}, step=timedelta(hours=1)), ("A", "B"), P,
                  "A", on_bars=True)  # fmt: skip
    up, down = (expr.parse(f"band(difference({x}), one, close, three)")
                for x in ("price, $low", "$low, price"))  # fmt: skip
    other = replace(ctx, ticker="B")
    assert other.arrays is ctx.arrays
    assert [value(n, c) for n in (up, down) for c in (ctx, other)] == [1.0, -1.0, -1.0, 1.0]


def test_a_band_on_its_own_clock_does_not_share_a_signal_with_one_on_the_bars():
    ctx = _ctx([20.0] * 5)
    [(_, args)] = expr.parse("band(price, one, close, three)").items()
    own = replace(ctx, on_bars=False)
    earlier = replace(ctx, asof=0.0)
    signals = {id(ctx): 5.0, id(own): -5.0, id(earlier): 0.0}
    read = lambda node, c, back: signals[id(c)]  # noqa: E731
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("open_familyoffice.sizing.band.newest", lambda *_: [])
        assert [band.state(args, c, 0, read) for c in (ctx, own, earlier)] == [1.0, -1.0, 0.0]


OWN, A, B = (f"return({x}, one)" for x in ("price", "ticker(A)", "ticker(B)"))
BEAT = f"sum({HOUR} >= $low and {HOUR} < $high and ({OWN} > {A} or {OWN} > {B}), month)"
BEHIND = f"sum({HOUR} >= $low and {HOUR} < $high and ({OWN} < {A} or {OWN} < {B}), month)"
VERSUS = f"difference({BEAT}, {BEHIND})"


class Later(Traded):
    """Two tickers whose closes differ. B lists 30 bars after A."""

    def ticker(self, ticker):
        return super().ticker(ticker)[30 if ticker == "B" else 0 :]


def _versus(ticker, bars=90):
    closes = {"A": _closes(bars), "B": _closes(bars, 2)}
    return Context(Later(closes, step=timedelta(hours=1)), ("A", "B"), P, ticker, on_bars=True)


@pytest.mark.parametrize("ticker", ["A", "B"])
@pytest.mark.parametrize("text", ["ticker(B)", "ratio(price, ticker(B))", VERSUS])
@pytest.mark.parametrize(("count", "back"), [(20, 0), (20, 5), (90, 0), (90, 4), (5, 58)])
def test_a_window_of_another_ticker_equals_one_read_a_bar(ticker, text, count, back):
    node, ctx = expr.parse(text), _versus(ticker)
    got = count_windows.newest(node, count, ctx, back)
    assert got == _per_bar(node, count, ctx, back)
    # The values stop where B's bars start, also on the bars of A.
    longest = 60 if text != VERSUS else 52
    assert len(got) == max(0, min(count, longest - back))


def test_a_ticker_that_has_not_listed_is_left_to_the_caller():
    node = expr.parse("ticker(B)")
    assert count_windows.newest(node, 5, _versus("A", bars=30), 0) == []


@pytest.mark.parametrize("seed", range(6))
def test_a_band_against_another_ticker_is_unchanged(seed, monkeypatch):
    node = expr.parse(f"band({VERSUS}, open, close, hold)")
    closes = {"A": _closes(140, seed), "B": _closes(140, seed + 50)}
    ctx = {t: Context(Later(closes, step=timedelta(hours=1)), ("A", "B"), P, t, on_bars=True)
           for t in closes}  # fmt: skip
    fast = {t: [value(node, c, back) for back in range(60)] for t, c in ctx.items()}
    # A rise of one against the other is a fall of the other against the one.
    assert fast["A"] == [-x for x in fast["B"]]
    assert len(set(fast["A"])) > 1
    monkeypatch.setattr("open_familyoffice.sizing.band.newest", lambda *_: [])
    fresh = replace(ctx["A"], arrays={}, cache={}, history={})
    assert fast["A"] == [value(node, fresh, back) for back in range(60)]
