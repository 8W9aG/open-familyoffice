"""The release delays of the slower FRED series, and the edges that they mark (#4111)."""

# Reads data: units

import dataclasses
import importlib.util
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from open_familyoffice.graph import edges, graphs
from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.reliance import Reliance
from open_familyoffice.research import releases, suggested_edges
from open_familyoffice.store.store import KNOWN

CPI, SPY = "fred/CPIAUCSL", "yahoo-finance/SPY"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "graph_release_measure.py"


def _script():
    spec = importlib.util.spec_from_file_location("graph_release_measure", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


ms = _script()


def _edge(source=CPI, method="granger", lag=1, frequency="monthly"):
    return Edge(source, SPY, method, lag, 1, 0.5, 0.1, 1e-5, 1e-4, frequency, "2000-01-31",
                "2019-12-31", True, True)  # fmt: skip


@pytest.mark.parametrize(("source", "frequency", "lag", "expected"), [
    (CPI, "monthly", 1, True),
    (CPI, "monthly", 2, False),  # 12.5 days are less than the month between
    (CPI, "quarterly", 1, True),
    ("fred/FEDFUNDS", "monthly", 1, True),  # one day late is late
    ("fred/IR3TIB01JPM156N", "monthly", 2, True),  # 41 days are more than one month
    ("fred/IR3TIB01JPM156N", "monthly", 3, False),
    ("fred/CCSA", "weekly", 2, True),
    ("fred/CCSA", "weekly", 3, False),
    ("fred/CCSA", "monthly", 2, False),
    ("fred/TREAST", "weekly", 1, False),  # out before the week ends
    ("fred/WSHOMCB", "weekly", 1, False),  # the same release as TREAST
    ("fred/NFCINONFINLEVERAGE", "weekly", 1, True),  # the same release as NFCI
    ("fred/NFCINONFINLEVERAGE", "weekly", 2, False),
    ("fred/IPN213111S", "monthly", 1, True),
    ("fred/IPN213111S", "monthly", 2, False),
    ("fred/DRTSCILM", "quarterly", 1, False),
    ("fred/GDP", "quarterly", 1, True),
    ("fred/GDP", "quarterly", 2, False),
    ("fred/DGS10", "monthly", 1, False),  # a daily series
    ("fred/CPIAUCSL", "daily", 1, False),
    (SPY, "monthly", 1, False),
    ("other/CPIAUCSL", "monthly", 1, False),
])  # fmt: skip
def test_a_source_is_late_when_its_release_misses_the_target_s_period(
        source, frequency, lag, expected):  # fmt: skip
    assert releases.late(source, frequency, lag) is expected


def test_a_release_on_the_last_date_before_the_period_is_in_time(monkeypatch):
    monkeypatch.setattr(releases, "DELAYS", {"X": 28.0, "Y": 0.0})
    assert releases.late("fred/X", "monthly", 1) and not releases.late("fred/X", "monthly", 2)
    assert not releases.late("fred/Y", "monthly", 1)


def test_a_late_edge_is_found_and_not_usable():
    edge = _edge()
    assert edge.found and edge.late and not edge.clock and not edge.usable
    timely = _edge("fred/DGS10")
    assert not timely.late and timely.usable


def test_every_granger_lag_reads_the_late_value_and_a_later_pcmci_lag_does_not():
    assert _edge(lag=3).late
    assert _edge(method="pcmci").late
    assert not _edge(method="pcmci", lag=2).late and _edge(method="pcmci", lag=2).usable


@pytest.mark.parametrize(("edge", "words"), [
    (_edge(), "released after the target's period starts (#4111)"),
    (dataclasses.replace(_edge("fred/DGS10"), held=False), "no longer usable"),
])  # fmt: skip
def test_the_verdict_says_why_an_edge_is_not_usable(edge, words):
    relied = (Reliance("all", edge.source, SPY),)
    (check,) = edges.check(relied, lambda graph, at: (at, [edge]), datetime(2026, 1, 1, tzinfo=UTC))
    assert not check.passed and check.reason.endswith(f"predictive (granger), {words}")


def test_a_late_edge_is_a_candidate_only_when_it_is_asked_for():
    late, gone = _edge(), dataclasses.replace(_edge("fred/UNRATE"), held=False)
    clock = dataclasses.replace(_edge("yahoo-finance/EURUSD=X"), frequency="daily")
    some, onto, every = [late, gone, clock], {SPY}, ("monthly", "daily")
    assert suggested_edges.choose(some, onto, every) == []
    assert suggested_edges.choose(some, onto, every, marked=True) == [late]


def test_each_slower_fred_series_has_a_measured_delay():
    slower = {s for s, (frequency, _) in graphs.FRED.items() if frequency != "daily"}
    missing = slower ^ set(releases.DELAYS)
    assert not missing, f"measure with scripts/graph_release_measure.py: {missing}"
    assert set(releases.DAYS) == set(graphs.FREQUENCIES) - {"daily"}


def _line(seen, day, value):
    at = datetime.fromisoformat(f"{seen}T00:00:00+00:00")
    return {"time": f"{day}T00:00:00+00:00", "seen_at": at.isoformat(),
            "values": {"value": value, KNOWN: at.timestamp()}}  # fmt: skip


LINES = [
    _line("2020-01-15", "2019-11-01", 1.0),  # the archive's first copy
    _line("2020-01-15", "2019-12-01", 1.0),
    _line("2020-02-10", "2020-01-01", 1.0),
    _line("2020-06-01", "2020-01-01", 2.0),  # a revision
    _line("2020-03-20", "2020-02-01", 1.0),
    _line("2020-04-01", "2020-03-01", None),  # no value yet
]


def test_the_measurement_takes_each_first_release_after_the_first_copy():
    first = ms.releases(LINES)
    assert [t[:10] for t in first] == ["2020-01-01", "2020-02-01"]
    assert ms.releases([]) == {}


def test_the_measurement_counts_each_date_with_a_new_value_once():
    first = ms.releases(LINES)
    # From 1 February to 10 February, and from 1 March to 20 March. No later month has a value.
    assert ms.delays(first, "monthly", date(2020, 6, 30)) == [9.0, 19.0]
    assert ms.delays(first, "monthly", date(2020, 1, 30)) == []


def test_the_script_prints_a_line_for_each_slower_series(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(ms, "FRED", {"CPIAUCSL": ("monthly", "log"), "GDP": ("quarterly", "log"),
                                     "DGS10": ("daily", "diff")})  # fmt: skip
    monkeypatch.setattr(ms.Store, "records", lambda self, source:
                        LINES if source.symbol == "CPIAUCSL" else [])  # fmt: skip
    ms.main([str(tmp_path)])
    cpi, gdp = (json.loads(text) for text in capsys.readouterr().out.splitlines())
    assert cpi == {"series": "CPIAUCSL", "frequency": "monthly", "n": 2, "median_days": 14.0,
                   "late": 1.0}  # fmt: skip
    assert gdp == {"series": "GDP", "frequency": "quarterly", "n": 0}
