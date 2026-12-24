"""The ``during`` operator marks the one bar whose return holds an event (draw-1223004201)."""

import time
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.grammar.event_windows import event_window
from open_familyoffice.rules import expr, interpreter, spec
from open_familyoffice.store.store import Bar
from open_familyoffice.strategies import Data
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker

NODE = expr.parse("during(macro-calendar, release.50, day, released)")
ARGS = NODE["during"]
PX, EV = Source("prices", "SPY"), Source("macro-calendar", "release.50")


def _at(day: str, hour: int = 0, minute: int = 0) -> datetime:
    return datetime.fromisoformat(day).replace(hour=hour, minute=minute, tzinfo=UTC)


def _context(bars: list[Bar], events: list[Bar], now: datetime | None, day: float = 24):
    """A reading of SPY's bars and the release's events at ``now``."""
    prices = Dataset("prices", "P", "D", "p", "https://example.org/", "free", ("daily",),
                     "free", "derived")  # fmt: skip
    cal = Dataset("macro-calendar", "M", "D", "p", "https://example.org/", "free", ("daily",),
                  "free", "raw")  # fmt: skip
    ticker = Ticker("SPY", "SPY", "equities", "X", True, "USD", (PX,))
    params = {"day": day, "n": 3}
    rule = {"score": NODE, "sizing": {"weights": "equal", "side": "long"}}
    s = Strategy("s", "S", "D", "daily", "live", ("SPY",), (EV,), parameters=params,
                 rule=spec.check(rule, params))  # fmt: skip
    reg = Registry({"prices": prices, "macro-calendar": cal}, {"SPY": ticker}, {"s": s}, {})
    return interpreter.Context(Data(reg, {PX: bars, EV: events}), ["SPY"], params,
                               ticker="SPY", now=now)  # fmt: skip


def _bars(*days: str) -> list[Bar]:
    return [Bar(_at(d).isoformat(), {"Close": 100.0 + i}) for i, d in enumerate(days)]


def _event(at: datetime, released: float = 1.0) -> Bar:
    return Bar(at.isoformat(), {"released": released})


def _marks(ctx: interpreter.Context, bars: int) -> list[float]:
    """The operator at each bar but the first, oldest first."""
    return [event_window("during", ARGS, ctx, back) for back in range(bars - 2, -1, -1)]


@pytest.mark.parametrize(("days", "event", "marks"), [
    # A release on a Wednesday is on Wednesday's bar.
    (("2024-01-09", "2024-01-10", "2024-01-11"), _at("2024-01-10", 13, 30), [1, 0]),
    # A pair's bars to 2010 are dated Monday to Friday: a Friday release is on Friday's bar.
    (("2010-07-01", "2010-07-02", "2010-07-05"), _at("2010-07-02", 12, 30), [1, 0]),
    # From August 2010 they are dated Sunday to Thursday. A Friday release is on Sunday's bar.
    # That is the first bar whose close comes after the release. Thursday's closes before it.
    (("2024-01-03", "2024-01-04", "2024-01-07", "2024-01-08"), _at("2024-01-05", 13, 30),
     [0, 1, 0]),
])  # fmt: skip
def test_during_marks_the_bar_that_holds_the_event_at_every_offset(days, event, marks):
    bars = _bars(*days)
    # The rule may act a day or a weekend after the newest bar's close: the marks don't move.
    for wait in (1, 3):
        now = _at(days[-1]) + timedelta(days=wait)
        assert _marks(_context(bars, [_event(event)], now), len(bars)) == marks
    assert _marks(_context(bars, [_event(event)], None), len(bars)) == marks
    # A bar keeps its value as the later bars come.
    for n in range(2, len(bars) + 1):
        ctx = _context(bars[:n], [_event(event)], _at(days[n - 1]) + timedelta(days=1))
        assert _marks(ctx, n) == marks[: n - 1]


def test_during_takes_the_close_and_not_the_close_before():
    bars = _bars("2024-01-09", "2024-01-10", "2024-01-11")
    now = _at("2024-01-12")
    second = timedelta(seconds=1)
    close = _at("2024-01-11")  # the close of the bar of 10 January
    assert _marks(_context(bars, [_event(close)], now), 3) == [1, 0]
    assert _marks(_context(bars, [_event(close + second)], now), 3) == [0, 1]
    assert _marks(_context(bars, [_event(_at("2024-01-10") + second)], now), 3) == [1, 0]
    assert _marks(_context(bars, [_event(_at("2024-01-10"))], now), 3) == [0, 0]


def test_during_reads_the_field_and_the_length_of_an_hourly_bar():
    times = [_at("2024-01-10", h) for h in (12, 13, 14)]
    bars = [Bar(t.isoformat(), {"Close": 1.0}) for t in times]
    now = _at("2024-01-10", 15)
    at = _at("2024-01-10", 13, 30)
    assert _marks(_context(bars, [_event(at)], now, day=1), 3) == [1, 0]
    assert _marks(_context(bars, [_event(at, released=0.0)], now, day=1), 3) == [0, 0]
    assert _marks(_context(bars, [], now, day=1), 3) == [0, 0]


def test_the_first_bar_has_no_value_for_during():
    bars = _bars("2024-01-09", "2024-01-10")
    ctx = _context(bars, [_event(_at("2024-01-09", 13, 30))], _at("2024-01-11"))
    with pytest.raises(interpreter.Short):
        event_window("during", ARGS, ctx, 1)
    with pytest.raises(interpreter.Short):
        event_window("during", ARGS, ctx, 2)


def test_a_sum_of_during_pairs_each_event_with_its_own_bar():
    # The bar of the release rose; the bar after it fell. Only the release's bar counts.
    closes = {"2024-01-08": 10.0, "2024-01-09": 9.0, "2024-01-10": 11.0, "2024-01-11": 8.0}
    bars = [Bar(_at(d).isoformat(), {"Close": c}) for d, c in closes.items()]
    ctx = _context(bars, [_event(_at("2024-01-10", 13, 30))], _at("2024-01-12"))
    ctx.parameters.update({"one": 1, "zero": 0})
    move = "during(macro-calendar, release.50, day, released) and return(price, one)"
    assert interpreter.value(expr.parse(f"sum({move} > $zero, n)"), ctx) == 1.0
    assert interpreter.value(expr.parse(f"sum({move} < $zero, n)"), ctx) == 0.0


def test_the_hours_of_during_must_be_positive():
    with pytest.raises(spec.SpecError, match=r"during\.hours: day must be positive"):
        spec.node(NODE, {"day": 0}, "when")


def test_before_and_after_count_from_now_at_the_newest_bar_and_from_an_earlier_bars_time():
    bars = _bars("2024-01-09", "2024-01-10", "2024-01-11")
    event = _event(_at("2024-01-10", 13, 30))
    now = _at("2024-01-12")
    ctx = _context(bars, [event], now)
    # Now is more than 24 hours after the release. The bar of 10 January starts before it.
    assert [event_window("after", ARGS, ctx, back) for back in (0, 1, 2)] == [0, 0, 0]
    assert [event_window("before", ARGS, ctx, back) for back in (0, 1, 2)] == [0, 1, 0]
    early = _context(bars, [event], _at("2024-01-10", 14))
    assert event_window("after", ARGS, early, 0) == 1
    # With no time to act at, the newest bar's own time counts, 10.5 hours after the release.
    bare = _context(bars, [event], None)
    assert [event_window("after", ARGS, bare, back) for back in (0, 1, 2)] == [1, 0, 0]
    assert event_window("before", ARGS, bare, 0) == 0
    with pytest.raises(interpreter.Short):
        event_window("before", ARGS, ctx, 3)


def test_a_bar_with_no_close_is_not_a_bar_for_before():
    bars = _bars("2024-01-09", "2024-01-10")
    bars.append(Bar(_at("2024-01-11").isoformat(), {"Volume": 1.0}))
    ctx = _context(bars, [_event(_at("2024-01-10", 13, 30))], None)
    assert event_window("before", ARGS, ctx, 0) == 1


def test_one_reading_keeps_the_events_of_two_fields_apart():
    bars = _bars("2024-01-09", "2024-01-10")
    ctx = _context(bars, [_event(_at("2024-01-10", 13, 30), released=0.0)], _at("2024-01-11"))
    every = {k: v for k, v in ARGS.items() if k != "field"}
    assert event_window("during", every, ctx, 0) == 1
    assert event_window("during", ARGS, ctx, 0) == 0


def test_during_does_not_read_the_machines_time_zone(monkeypatch):
    # New York's clocks went forward on 10 March 2024, inside this bar of 24 hours.
    with monkeypatch.context() as m:
        m.setenv("TZ", "America/New_York")
        time.tzset()
        ctx = _context(_bars("2024-03-09", "2024-03-10"), [_event(_at("2024-03-10", 23, 30))],
                       _at("2024-03-11"))  # fmt: skip
        got = event_window("during", ARGS, ctx, 0)
    time.tzset()
    assert got == 1
