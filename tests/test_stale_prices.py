"""The series whose price is stale, the edges that they mark, and their measurement (#4112)."""

# Reads data: units

import dataclasses
import importlib.util
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np
import pytest

from open_familyoffice import units
from open_familyoffice.graph import edges, graphs
from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.panel import Graph, Member
from open_familyoffice.graph.reliance import Reliance
from open_familyoffice.research import stale_prices, suggested_edges
from open_familyoffice.units import Source

SPY, FUND, HYG = "yahoo-finance/SPY", "yahoo-finance/VWEHX", "yahoo-finance/HYG"
SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "graph_stale_measure.py"


def _script():
    spec = importlib.util.spec_from_file_location("graph_stale_measure", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


ms = _script()


def _edge(source=SPY, target=FUND, method="granger", lag=1, frequency="daily"):
    return Edge(source, target, method, lag, 1, 0.5, 0.1, 1e-5, 1e-4, frequency, "2000-01-03",
                "2019-12-31", True, True)  # fmt: skip


@pytest.mark.parametrize(("target", "frequency", "expected"), [
    (FUND, "daily", True),
    (FUND, "weekly", True),
    (FUND, "monthly", False),
    (FUND, "quarterly", False),
    ("fred/BAA10Y", "daily", True),
    (HYG, "daily", False),
    ("fred/DGS10", "daily", False),
])  # fmt: skip
def test_a_stale_price_makes_only_the_faster_edges_onto_it(target, frequency, expected):
    assert stale_prices.stale(target, frequency) is expected


def test_an_edge_onto_a_stale_price_is_found_and_not_usable():
    edge = _edge()
    assert edge.found and edge.stale_price and not edge.usable
    assert not edge.clock and not edge.late
    assert _edge(method="pcmci", lag=5).stale_price  # the delay lasts for days


def test_an_edge_from_a_stale_price_or_onto_a_traded_one_stays_usable():
    assert _edge(FUND, HYG).usable and not _edge(FUND, HYG).stale_price
    assert _edge(target=HYG).usable
    assert _edge("fred/DGS10", frequency="monthly").usable


@pytest.mark.parametrize(("edge", "words"), [
    (_edge(), "made by the target's stale price (#4112)"),
    (dataclasses.replace(_edge(target=HYG), held=False), "no longer usable"),
])  # fmt: skip
def test_the_verdict_says_why_an_edge_is_not_usable(edge, words):
    relied = (Reliance("all", edge.source, edge.target),)
    (check,) = edges.check(relied, lambda graph, at: (at, [edge]), datetime(2026, 1, 1, tzinfo=UTC))
    assert not check.passed and check.reason.endswith(f"predictive (granger), {words}")


def test_an_edge_onto_a_stale_price_is_a_candidate_only_when_it_is_asked_for():
    some = [_edge()]
    assert suggested_edges.choose(some, {FUND}, ("daily",)) == []
    assert suggested_edges.choose(some, {FUND}, ("daily",), marked=True) == some


def test_each_stale_series_is_a_daily_member_and_each_mutual_fund_is_stale():
    registry = units.load()
    daily = {m.key for m in graphs.graph(registry).members if m.frequency == "daily"}
    assert daily >= stale_prices.STALE
    funds = {f"{s.dataset}/{s.symbol}" for t in registry.tickers.values()
             if "mutual fund" in t.venue.lower() for s in t.sources}  # fmt: skip
    assert funds and funds <= stale_prices.STALE, "a mutual fund's price is a net asset value"


N = 600


def _market(n=N):
    return np.random.default_rng(4112).normal(size=n)


def _late(market, *weights):
    """A series that takes in the market's move with a weight for each number of days late."""
    noise = np.random.default_rng(1).normal(scale=0.3, size=len(market))
    return noise + sum(w * np.concatenate([np.zeros(k), market[: len(market) - k]])
                       for k, w in enumerate(weights))  # fmt: skip


def test_a_price_that_catches_up_over_days_is_stale():
    market = _market()
    got = ms.response(list(_late(market, 0.5, 0.4, 0.3)), list(market))
    assert got["n"] == N - ms.DAYS and got["autocorrelation"] > 0.3
    assert min(got["t_late"][:2]) > 10 and max(map(abs, got["t_late"][2:])) < 3
    assert len(got["t_late"]) == ms.DAYS and ms.is_stale([got])


def test_a_yield_that_falls_as_stocks_rise_can_be_stale_too():
    market = _market()
    got = ms.response(list(_late(market, -0.5, -0.4, -0.3)), list(market))
    assert min(got["t_late"][:2]) > 10 and ms.is_stale([got])


def test_a_response_one_day_late_is_the_hour_of_a_close_and_not_a_stale_price():
    market = _market()
    got = ms.response(list(_late(market, 0.5, 0.4)), list(market))
    assert got["t_late"][0] > 10 and abs(got["t_late"][1]) < ms.CUT
    assert not ms.is_stale([got])


def test_a_window_needs_enough_dates_that_both_series_have():
    market = list(_market(ms.LEAST + ms.DAYS))
    assert ms.response(market[::-1], market)["n"] == ms.LEAST
    assert ms.response([*market[1:], None], market) is None


@pytest.mark.parametrize(("found", "expected"), [
    ([(2.01, 0.01)], True),
    ([(2.0, 0.01)], False),
    ([(2.01, 0.0)], False),
    ([(5.0, 0.3), (1.0, 0.3)], False),  # every window must show it
    ([], False),
])  # fmt: skip
def test_the_rule_reads_the_second_day_and_the_autocorrelation(found, expected):
    windows = [{"n": 500, "autocorrelation": a, "t_late": [0.0, t, 0.0]} for t, a in found]
    assert ms.is_stale(windows) is expected


def test_the_script_names_each_stale_series_that_the_table_lacks(monkeypatch, capsys, tmp_path):
    market = _market(1400)
    series = {"SPY": market, "NEW": _late(market, 0.5, 0.4, 0.3), "FINE": _late(market, 0.5)}
    members = tuple(Member(Source("yahoo-finance", s), "daily") for s in series)
    slow = Member(Source("fred", "GDP"), "quarterly")
    monkeypatch.setattr(ms, "graph", lambda registry: Graph("all", (*members, slow)))
    read = []

    class Pool:
        """Runs each job in this process, so that the test's series are there."""

        def __init__(self, jobs):
            assert jobs == 2

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def map(self, call, jobs):
            read.extend(jobs)
            return [list(series[m.source.symbol][: len(dates)]) for _, m, _, dates in jobs]

    monkeypatch.setattr(ms, "ProcessPoolExecutor", Pool)
    monkeypatch.setattr(ms, "WINDOWS", ((2015, 2017), (2018, 9999), (2030, 2031)))
    monkeypatch.setattr(ms, "STALE", {"yahoo-finance/FINE"})
    argv = [str(tmp_path), "--until", "2020-01-01T00:00:00+00:00", "--jobs", "2"]
    assert ms.main(argv) == 1
    assert read[0][0] == tmp_path and read[0][3][0] == date(2015, 1, 1)
    assert read[0][3][-1] == date(2019, 12, 31)  # the day before the reading
    out, err = capsys.readouterr()
    fine, new = (json.loads(text) for text in out.splitlines())
    assert (fine["series"], fine["stale"]) == ("yahoo-finance/FINE", False)
    assert (new["series"], new["stale"]) == ("yahoo-finance/NEW", True)
    assert set(new["windows"]) == {"2015", "2018"}
    assert "add yahoo-finance/NEW to stale_prices.STALE" in err
    assert "yahoo-finance/FINE is in stale_prices.STALE, and the rule no longer holds" in err
    monkeypatch.setattr(ms, "STALE", {"yahoo-finance/NEW"})
    assert ms.main(argv) == 0


def test_a_series_is_read_as_the_graph_reads_it(monkeypatch, tmp_path):
    bars = [{"time": f"2020-01-0{d}T05:00:00+00:00", "seen_at": "2020-01-09T00:00:00+00:00",
             "values": {"Close": c}} for d, c in ((1, 1.0), (2, np.e), (3, np.e))]  # fmt: skip
    monkeypatch.setattr(ms.Store, "records", lambda self, source: bars)
    member = Member(Source("yahoo-finance", "X"), "daily")
    dates = [date(2020, 1, d) for d in (1, 2, 3)]
    got = ms._read((tmp_path, member, datetime(2020, 2, 1, tzinfo=UTC), dates))
    assert got == [None, pytest.approx(1.0), 0.0]
