"""Graham's defensive criteria, scored on each stock's own filings (#828)."""

# Reads data: units

from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice import strategies, tick, units
from open_familyoffice.evaluation.harness import strategy_policy
from open_familyoffice.strategies import INDEX, XBRL, filed, reads, targets_for
from open_familyoffice.units import Source

NOW = datetime(2026, 6, 1, tzinfo=UTC)
GOOD = {"revenue": [5e9], "current_assets": [4e9], "current_liabilities": [1e9],
        "long_term_debt": [2e9], "eps_diluted": [1.0 + 0.1 * y for y in range(12)],
        "dividends_per_share": [0.5] * 12}  # fmt: skip


def _line(t, values):
    return {"time": t.isoformat(), "values": values,
            "seen_at": (t + timedelta(days=60)).isoformat()}  # fmt: skip


def _records(registry, company, price):
    """A stock's price and its filings, one value a year to 2025."""
    ticker = registry.tickers[company]
    cik = next(s.symbol for s in ticker.sources if s.dataset == XBRL)
    out = {ticker.sources[0]: [_line(NOW - timedelta(days=d), {"Close": price})
                               for d in range(5, 0, -1)]}  # fmt: skip
    for field, values in GOOD.items():
        years = range(2026 - len(values), 2026)
        out[Source(XBRL, f"{cik}.{field}")] = [
            _line(datetime(y, 12, 31, tzinfo=UTC) - timedelta(days=120), {"value": v})
            for y, v in zip(years, values, strict=True)]  # fmt: skip
    return out


def _held(changes, price=20.0, member=1.0, age=None):
    registry = units.load()
    strategy = registry.strategies["graham-defensive"]
    records = {registry.tickers[t].sources[0]: [] for t in strategy.tickers}
    records.update(_records(registry, "MSFT", price))
    # MSFT's S&P 100 membership, as the index's history gives it (#865).
    joined = datetime(2010, 1, 1, tzinfo=UTC)
    records[Source(INDEX, "sp100.MSFT")] = [_line(joined, {"member": member})]
    cik = next(s.symbol for s in registry.tickers["MSFT"].sources if s.dataset == XBRL)
    if age is not None:  # every field but the assets ends this many days before them (#5136)
        last = NOW - timedelta(days=100)
        for source, lines in records.items():
            for n, line in enumerate(reversed(lines) if source.dataset == XBRL else ()):
                line.update(_line(last - timedelta(days=age + 365 * n), line["values"]))
        records[Source(XBRL, f"{cik}.assets")] = [_line(last, {"value": 1e10})]
    for field, values in changes.items():
        lines = records[Source(XBRL, f"{cik}.{field}")]
        for line, v in zip(lines[-len(values) :], values, strict=True):
            line["values"] = {"value": v}
    return strategy_policy(registry, strategy, records, targets_for(strategy))(NOW, {})


def test_a_stock_that_passes_every_test_is_held():
    assert _held({}) == {"MSFT": 1.0}  # P/E 20 / 2.0 = 10, under 15


@pytest.mark.parametrize(("age", "held"), [(365, {"MSFT": 1.0}), (456, {"MSFT": 1.0}), (457, {})])
def test_a_stock_whose_fields_ended_long_before_its_assets_is_not_held(age, held):
    assert _held({}, age=age) == held


def test_a_stock_that_is_not_a_member_then_is_not_held():
    assert _held({}, member=0.0) == {}


@pytest.mark.parametrize(
    ("changes", "price"),
    [
        ({"revenue": [5e8]}, 20.0),  # too small
        ({"current_liabilities": [3e9]}, 20.0),  # a current ratio under 2
        ({"long_term_debt": [4e9]}, 20.0),  # more debt than net current assets
        ({"eps_diluted": [-0.1, 1.9, 2.0, 2.1]}, 20.0),  # a loss within 10 years
        ({"dividends_per_share": [0.0, 0.5, 0.5]}, 20.0),  # a year with no dividend
        ({"eps_diluted": [1.0] * 12}, 10.0),  # no growth
        ({}, 40.0),  # P/E 20: too dear
    ],
)
def test_a_stock_that_fails_any_test_is_not_held(changes, price):
    assert _held(changes, price) == {}


def test_the_strategy_reads_each_field_of_each_ticker_and_the_tick_pulls_no_bare_cik():
    registry = units.load()
    strategy = registry.strategies["graham-defensive"]
    assert len(strategy.tickers) == 101 + 39 + 17 and strategy.horizon == "quarterly"  # #890, #1352
    series = filed(registry, strategy)
    assert Source(XBRL, "320193.eps_diluted") in series
    # The second CIK of XOM (#2531), ten more tickers (#2558) and MRK (#4329) reads seven again.
    # One of the seven fields of a CIK is assets, which date the others (#5136).
    assert len(series) == 157 * 8 + 12 * 7
    assert Source(INDEX, "sp100.AAPL") in series and Source(INDEX, "sp100.BRK.B") in series
    assert reads(registry, strategy)[0] == registry.tickers[strategy.tickers[0]].sources[0]
    needed = tick.needs(registry, graphs=[])
    assert (Source(XBRL, "320193.revenue"), "daily") in needed  # a quarterly strategy: daily
    assert not any(src == Source(XBRL, "320193") for src, _ in needed)  # a CIK is no series
    assert (Source(INDEX, "sp100.AAPL"), "daily") in needed
    assert not any(src == Source(INDEX, "AAPL") for src, _ in needed)


def test_a_ticker_with_no_filings_source_reads_none():
    registry = units.load()
    data = strategies.Data(registry, {})
    assert data.filed("SPY", "revenue") == [] and data.filed("MSFT", "revenue") == []
    plain = registry.strategies["pre-fomc-drift"]
    assert filed(registry, plain) == []
