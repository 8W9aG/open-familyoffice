"""Volatility-managed SPY holds less after a volatile month, and never more than 1 (#822)."""

# Reads data: units

import math
import random
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source

SPY = Source("yahoo-finance", "SPY")
START = datetime(2024, 1, 1, 5, tzinfo=UTC)  # 00:00 ET, as a Yahoo daily bar


def _records(vol, days=40, seed=0):
    r, p, lines = random.Random(seed), 100.0, []
    for d in range(days):
        p *= math.exp(r.gauss(0, vol))
        t = START + timedelta(days=d)
        lines.append({"time": t.isoformat(), "values": {"Close": p},
                      "seen_at": (t + timedelta(hours=20)).isoformat()})  # fmt: skip
    return {SPY: lines}


def _share(vol):
    registry = units.load()
    strategy = registry.strategies["volatility-managed-spy"]
    now = START + timedelta(days=40)
    held = strategy_policy(registry, strategy, _records(vol), targets_for(strategy))(now, {})
    return held.get("SPY", 0.0)


def test_the_registered_strategy_is_monthly_with_a_fixed_target():
    strategy = units.load().strategies["volatility-managed-spy"]
    assert (strategy.horizon, strategy.tickers) == ("monthly", ("SPY",))
    assert strategy.parameters == {"window": 21, "target": 0.0256}


def test_it_holds_less_after_a_volatile_month_and_never_more_than_all():
    calm, wild = _share(0.003), _share(0.04)
    assert calm == 1.0  # about 5% a year: under the target, so not scaled up past 1
    annual = 0.04 * math.sqrt(365)  # the records have a bar each day, Saturdays too (#2401)
    assert wild == pytest.approx(0.0256 / annual**2, rel=0.35)  # about 0.1
    assert wild < 0.2
