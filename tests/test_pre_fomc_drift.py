"""The pre-FOMC drift strategy holds SPY on the eve of a scheduled statement only (#820)."""

# Reads data: units

from datetime import date, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.data.macro import fomc
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source

SPY = Source("yahoo-finance", "SPY")
AHEAD = Source("macro-calendar", "fomc.ahead")
PULLED = "2026-11-28T00:00:00+00:00"  # when the tick saw every line: after all of them


def _records(until):
    """SPY's weekday bars, stamped 00:00 ET as Yahoo's are, and the countdown, to ``until``."""
    found = [fomc.Meeting(date(2024, 1, 31), date(2024, 1, 31), True, False, None),
             fomc.Meeting(date(2024, 3, 20), date(2024, 3, 20), True, True, None)]  # fmt: skip
    ahead = fomc.ahead(found, until)
    spy = [{"time": b.time, "values": {"Close": 100.0 + i}, "seen_at": PULLED}
           for i, b in enumerate(ahead)]  # fmt: skip
    countdown = [{"time": b.time, "values": b.values, "seen_at": PULLED} for b in ahead]
    return {SPY: spy, AHEAD: countdown}


def _held(registry, strategy, records, day):
    now = datetime.combine(day, datetime.min.time(), tzinfo=fomc.ET)
    return strategy_policy(registry, strategy, records, targets_for(strategy))(now, {})


def test_the_registered_rule_holds_spy_on_the_eve_only():
    registry = units.load()
    strategy = registry.strategies["pre-fomc-drift"]
    assert strategy.horizon == "daily"
    assert strategy.datasets == (AHEAD,) and strategy.parameters == {"lead": 1}
    records = _records(date(2024, 3, 22))
    held = {d: _held(registry, strategy, records, d)
            for d in (date(2024, 1, 29), date(2024, 1, 30), date(2024, 1, 31),
                      date(2024, 2, 1), date(2024, 3, 19), date(2024, 3, 20))}  # fmt: skip
    assert held == {date(2024, 1, 29): {}, date(2024, 1, 30): {"SPY": 1.0},
                    date(2024, 1, 31): {}, date(2024, 2, 1): {},
                    date(2024, 3, 19): {"SPY": 1.0}, date(2024, 3, 20): {}}  # fmt: skip


def test_the_eve_is_seen_without_tomorrow_s_bar():
    registry = units.load()
    strategy = registry.strategies["pre-fomc-drift"]
    eve = date(2024, 1, 30)
    records = _records(eve)  # nothing after the eve is stored
    assert max(line["time"] for line in records[AHEAD]) < (eve + timedelta(days=1)).isoformat()
    assert _held(registry, strategy, records, eve) == {"SPY": 1.0}
