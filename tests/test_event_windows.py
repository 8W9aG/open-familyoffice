"""The ``during`` operator marks the one bar whose return holds an event (draw-1223004201)."""

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import expr, interpreter, spec
from open_familyoffice.grammar.event_windows import event_window
from open_familyoffice.store import Bar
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
