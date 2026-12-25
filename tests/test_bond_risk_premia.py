"""Bond risk premia holds TLT when its fitted forecast beats the 1-year yield (#824)."""

# Reads data: units

import math
from datetime import UTC, datetime, timedelta

from open_familyoffice import units
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.strategies import targets_for
from open_familyoffice.units import Source

START = datetime(2015, 1, 5, 5, tzinfo=UTC)  # a Monday, 00:00 ET
BARS = 1600  # more than 60 samples of 21 bars, plus a year ahead


def _days():
    out, t = [], START
    while len(out) < BARS:
        if t.weekday() < 5:
            out.append(t)
        t += timedelta(days=1)
    return out


def _line(t, values):
    return {"time": t.isoformat(), "values": values,
            "seen_at": (t + timedelta(hours=20)).isoformat()}  # fmt: skip


def _records(registry, last_five):
    """TLT rises in the year after the 5-year yield is high, and falls after it is low."""
    days = _days()
    five = [3.0 + 2.0 * math.sin(2 * math.pi * i / 1000) for i in range(BARS)]
    five[-1] = last_five  # only today's yield: no past sample reads it
    price, prices = 100.0, []
    for i in range(BARS):
        prices.append(price)
        price *= 1 + 0.0004 * (five[max(i - 1, 0)] - 3.0)
    tlt = registry.tickers["TLT"].sources[0]
    out = {tlt: [_line(t, {"Close": p}) for t, p in zip(days, prices, strict=True)]}
    for symbol, level in (("DGS1", 2.0), ("DGS2", 2.5), ("DGS3", 2.8)):
        out[Source("fred", symbol)] = [_line(t, {"value": level}) for t in days]
    out[Source("fred", "DGS5")] = [_line(t, {"value": v}) for t, v in zip(days, five, strict=True)]
    return out


def _held(last_five):
    registry = units.load()
    strategy = registry.strategies["bond-risk-premia"]
    now = _days()[-1] + timedelta(days=1)
    records = _records(registry, last_five)
    return strategy_policy(registry, strategy, records, targets_for(strategy))(now, {})


def test_the_registered_strategy_is_monthly_and_reads_four_yields():
    strategy = units.load().strategies["bond-risk-premia"]
    assert (strategy.horizon, strategy.tickers) == ("monthly", ("TLT",))
    assert [s.symbol for s in strategy.datasets] == ["DGS1", "DGS2", "DGS3", "DGS5"]


def test_it_holds_tlt_only_when_the_forecast_beats_the_one_year_yield():
    assert _held(last_five=6.0) == {"TLT": 1.0}  # a high 5-year yield forecasts a rise
    assert _held(last_five=0.0) == {}  # a low one forecasts a fall: bills
