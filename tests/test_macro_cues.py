"""Unit-weighted macro cues hold SPY when the signed cues add up above zero (#827)."""

# Reads data: units

from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source

START = datetime(2015, 1, 5, 5, tzinfo=UTC)
DAILY = 1300  # more than the 1260-bar window


def _line(t, value, field="value"):
    return {"time": t.isoformat(), "values": {field: value},
            "seen_at": (t + timedelta(hours=20)).isoformat()}  # fmt: skip


def _series(last, n, step):
    """A series that wobbles around 1, then ends at ``last``."""
    values = [1.0 + (0.1 if i % 2 else -0.1) for i in range(n - 1)] + [last]
    return [_line(START + i * step, v) for i, v in enumerate(values)]


def _held(slope, credit, vix, unrate):
    registry = units.load()
    strategy = registry.strategies["macro-cues"]
    day, month = timedelta(days=1), timedelta(days=30)
    spy = registry.tickers["SPY"].sources[0]
    now = max(START + DAILY * day, START + 70 * month)  # after the last bar of each
    # SPY trades up to now, or the rule would read it as ended (#1393).
    records = {spy: [_line(START + i * day, 100.0, "Close") for i in range((now - START).days)],
               Source("fred", "T10Y2Y"): _series(slope, DAILY, day),
               Source("fred", "BAA10Y"): _series(credit, DAILY, day),
               Source("fred", "VIXCLS"): _series(vix, DAILY, day),
               Source("fred", "UNRATE"): _series(unrate, 70, month)}  # fmt: skip
    return strategy_policy(registry, strategy, records, targets_for(strategy))(now, {})


def test_the_registered_strategy_reads_four_cues_with_nothing_fitted():
    strategy = units.load().strategies["macro-cues"]
    assert (strategy.horizon, strategy.tickers) == ("monthly", ("SPY",))
    assert [s.symbol for s in strategy.datasets] == ["T10Y2Y", "BAA10Y", "VIXCLS", "UNRATE"]


def test_it_holds_spy_when_the_cues_are_benign_and_bills_when_they_are_not():
    assert _held(slope=2.0, credit=0.0, vix=0.0, unrate=0.0) == {"SPY": 1.0}
    assert _held(slope=0.0, credit=2.0, vix=2.0, unrate=2.0) == {}


def test_one_cue_is_outvoted_by_the_others():
    assert _held(slope=2.0, credit=2.0, vix=2.0, unrate=1.0) == {}  # +z − z − z ≈ −z
    assert _held(slope=1.0, credit=0.0, vix=0.0, unrate=2.0) == {"SPY": 1.0}  # +0 + z + z − z
