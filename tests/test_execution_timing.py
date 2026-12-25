"""Next-close execution: a decision never sees the close it fills at (#1001).

``docs/soundness.md`` (*Execution timing*) states the rule. These tests pin what it rests on,
so a new price dataset can't turn the harness into same-close execution unnoticed.
"""

# Reads data: units

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.data.markets import fetchers
from open_familyoffice.data.markets.actions import known_at
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.schedule import DAILY, HOURLY
from open_familyoffice.units import Source
from tests.test_harness import AT, FREE, _registry, _walk

T = datetime(2025, 3, 3, 14, 30, tzinfo=UTC)


def _closes():
    """Each dataset that a tradable ticker's closes come from: its first source's.

    The harness never fills at a ticker that isn't tradable, such as the FOMC calendar on
    ``macro-calendar``. So its dates may be public at their own time.
    """
    registry = units.load()
    return sorted({t.sources[0].dataset for t in registry.tickers.values() if t.tradable})


@pytest.mark.parametrize("bars", [DAILY, HOURLY])
def test_no_price_dataset_makes_a_bar_public_at_its_own_time(bars):
    delays = fetchers.backfill(bars)
    for dataset in _closes():
        delay = delays.get(dataset)
        # No delay: a line counts from its fetch, which comes after its bar starts.
        assert delay is None or delay > timedelta(0), dataset
    assert "yahoo-finance" in _closes() and "macro-calendar" not in _closes()


def _one(seen, delay):
    """Whether bar T's line is known at T, and just after it becomes public."""
    line = {"time": T.isoformat(), "seen_at": seen.isoformat(), "values": {"Close": 100.0}}
    at_t = known_at([line], T, delay)
    public = min(seen, T + delay) if delay is not None else seen
    after = known_at([line], public + timedelta(seconds=1), delay)
    return at_t, after


@pytest.mark.parametrize(
    ("seen", "delay"),
    [
        (T + timedelta(days=2), fetchers.backfill(DAILY)["yahoo-finance"]),  # a back-filled day
        (T + timedelta(days=2), fetchers.backfill(HOURLY)["yahoo-finance"]),  # an hourly bar
        (T + timedelta(minutes=5), None),  # a live fetch of a dataset with no delay
    ],
)
def test_a_bar_is_not_visible_at_its_own_time_only_after(seen, delay):
    at_t, after = _one(seen, delay)
    assert at_t == [] and len(after) == 1


def test_a_policy_never_sees_the_close_it_fills_at():
    registry, strategy = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(60, 1)}
    newest = []

    def targets(data, now):
        bars = [b for b in data.ticker("AAA") if "Close" in b.values]
        newest.append((now, datetime.fromisoformat(bars[-1].time) if bars else None))
        return {"AAA": 1.0}

    evaluate(registry, records, strategy, targets, AT, Settings(FREE))
    seen = [(now, last) for now, last in newest if last is not None]
    assert len(seen) > 30
    # The bar at now, whose close it fills at, is never seen. The last close it sees is a day back.
    assert all(last < now for now, last in seen)
    assert any(now - last == timedelta(days=1) for now, last in seen)
