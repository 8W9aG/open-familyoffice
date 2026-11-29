"""Time-series momentum goes long what rose and short what fell, at equal risk (#823)."""

import math
import random
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import units
from open_familyoffice.harness import strategy_policy
from open_familyoffice.strategies import targets_for

START = datetime(2023, 1, 2, tzinfo=UTC)  # a Monday
DAYS = 420
DRIFT = {"SPY": 0.003, "TLT": -0.003, "GC": 0.003, "CL": -0.003, "EURUSD": 0.002,
         "BTC-USD": 0.01}  # fmt: skip
VOL = {"SPY": 0.01, "TLT": 0.01, "GC": 0.01, "CL": 0.01, "EURUSD": 0.005, "BTC-USD": 0.04}


def _records(registry):
    out = {}
    for i, (ticker, drift) in enumerate(DRIFT.items()):
        r, p, lines = random.Random(i), 100.0, []
        for d in range(DAYS):
            t = START + timedelta(days=d)
            if ticker != "BTC-USD" and t.weekday() >= 5:
                continue  # only the coin trades at the weekend
            p *= math.exp(drift + r.gauss(0, VOL[ticker]))
            lines.append({"time": t.isoformat(), "values": {"Close": p},
                          "seen_at": (t + timedelta(hours=20)).isoformat()})  # fmt: skip
        out[registry.tickers[ticker].sources[0]] = lines
    return out


def test_it_is_long_what_rose_short_what_fell_and_smaller_where_risk_is_higher():
    registry = units.load()
    strategy = registry.strategies["time-series-momentum"]
    assert (strategy.horizon, strategy.status) == ("monthly", "prelive")
    now = START + timedelta(days=DAYS + 2)
    held = strategy_policy(registry, strategy, _records(registry), targets_for(strategy))(now, {})
    assert set(held) == set(DRIFT)
    assert {t for t, w in held.items() if w > 0} == {"SPY", "GC", "EURUSD", "BTC-USD"}
    assert {t for t, w in held.items() if w < 0} == {"TLT", "CL"}
    assert sum(abs(w) for w in held.values()) == pytest.approx(1.0)
    assert abs(held["BTC-USD"]) < abs(held["SPY"]) < abs(held["EURUSD"])  # inverse to risk
