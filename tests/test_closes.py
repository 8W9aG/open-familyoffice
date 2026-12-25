"""The hours of the daily closes, and the edges that they make (#3882)."""

# Reads data: units

import dataclasses

import pytest

from open_familyoffice import units
from open_familyoffice.graph import graphs
from open_familyoffice.graph.graph import Edge
from open_familyoffice.research import closes

Y = closes.YAHOO


def _edge(source=f"{Y}FCX", target=f"{Y}HG=F", method="granger", lag=1, frequency="daily"):
    return Edge(source, target, method, lag, 1, 0.5, 0.1, 1e-5, 1e-4, frequency, "2000-01-03",
                "2019-12-31", True, True)  # fmt: skip


@pytest.mark.parametrize(("source", "target", "expected"), [
    (f"{Y}FCX", f"{Y}HG=F", True),  # 16:00 after 13:00
    (f"{Y}HG=F", f"{Y}FCX", False),
    (f"{Y}FCX", f"{Y}SPY", False),  # the same hour
    (f"{Y}ES=F", f"{Y}SPY", True),  # 16:15 until October 2020
    (f"{Y}EURUSD=X", f"{Y}SPY", True),  # later from Monday to Thursday
    (f"{Y}SPY", f"{Y}EURUSD=X", True),  # and earlier on a Friday
    (f"{Y}EURUSD=X", f"{Y}USDJPY=X", False),
    (f"{Y}BTC-USD", f"{Y}SPY", True),
    (f"{Y}SPY", f"{Y}BTC-USD", False),
    (f"{Y}BTC-USD", f"{Y}EURUSD=X", True),  # the pair's Friday reading is a day old
    ("fred/DGS10", f"{Y}ZN=F", True),  # 15:30 after 15:00
    (f"{Y}SPY", "fred/DGS10", True),
    ("fred/DGS10", f"{Y}SPY", False),
    ("fred/VIXCLS", f"{Y}SPY", True),
    ("fred/VXVCLS", f"{Y}SPY", True),  # Cboe strikes both indices at 16:15
    ("fred/VXVCLS", "fred/VIXCLS", False),
    ("fred/DEXUSEU", f"{Y}HG=F", False),
    (f"{Y}^IRX", f"{Y}SPY", False),  # an index, not a stock
    (f"{Y}SPY", f"{Y}^IRX", True),
    (f"{Y}SPY", "fred/DCOILWTICO", None),  # its publisher gives no time
    (f"{Y}NEW=F", f"{Y}SPY", None),  # a future that nobody measured
])  # fmt: skip
def test_a_source_that_closes_later_overlaps(source, target, expected):
    assert closes.overlaps(source, target) is expected


def test_a_pair_s_friday_reading_is_the_evening_before():
    assert closes.hours(f"{Y}EURUSD=X") == (20.0, 20.0, 20.0, 20.0, -4.0)
    assert closes.hours(f"{Y}ETH-USD") == (20.0,) * 5
    assert closes.hours(f"{Y}AAPL") == (16.0,) * 5


def test_an_overlapping_edge_is_found_and_not_usable():
    edge = _edge()
    assert edge.found and edge.clock and not edge.usable
    clean = _edge(target=f"{Y}SPY")
    assert clean.found and not clean.clock and clean.usable
    assert not dataclasses.replace(clean, held=False).found


def test_an_unknown_hour_marks_nothing():
    assert not _edge(target="fred/DCOILWTICO").clock


def test_every_granger_lag_reads_the_overlap_and_only_pcmci_s_first_does():
    assert _edge(lag=3).clock
    assert _edge(method="pcmci").clock
    assert not _edge(method="pcmci", lag=2).clock


def test_the_hour_of_a_close_does_not_matter_at_a_slower_frequency():
    assert not _edge(frequency="weekly").clock and _edge(frequency="weekly").usable


def test_each_future_in_the_graph_has_a_measured_hour():
    keys = [m.key for m in graphs.graph(units.load()).members if m.key.endswith(closes.FUTURE)]
    assert keys
    missing = [k for k in keys if closes.hours(k) is None]
    assert not missing, f"measure with scripts/graph_clock_measure.py: {missing}"


def test_each_fred_hour_is_of_a_daily_series_of_the_graph():
    assert all(graphs.FRED[s][0] == "daily" for s in closes.FRED)
