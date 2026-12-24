"""Tests for the daily PCMCI count analysis (scripts/graph_pcmci_counts.py, #2754)."""

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.graph.graph import MISSING, Edge

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "graph_pcmci_counts.py"


def _module():
    spec = importlib.util.spec_from_file_location("graph_pcmci_counts", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gc = _module()


def _edge(source="yahoo-finance/A", target="fred/B", method="pcmci", lag=1, q=0.01,
          stable=True, frequency="daily"):  # fmt: skip
    return Edge(source, target, method, lag, 1, 0.2, 0.1, q / 10, q, frequency,
                "2015-01-01", "2019-01-01", stable, True)  # fmt: skip


def test_kind_tells_fred_from_market():
    assert gc.kind("fred/DGS10") == "fred"
    assert gc.kind("yahoo-finance/SPY") == "market"


def test_normal_scores_keep_missing_values_and_order():
    data = np.array([[3.0, MISSING], [1.0, 2.0], [2.0, 5.0], [10.0, 1.0]])
    out = gc.normal_scores(data)
    assert out[0, 1] == MISSING
    assert list(np.argsort(out[:, 0])) == [1, 2, 0, 3]
    # Ranks over n + 1: the middle of three values maps to the median, 0.
    assert out[1, 1] == pytest.approx(0.0)
    assert out[3, 1] == pytest.approx(-out[2, 1])


def test_scaled_divides_by_the_variance_before():
    column = np.ones(gc.WARMUP + 3)
    column[gc.WARMUP + 1] = 4.0
    data = np.column_stack([column, np.full(len(column), MISSING)])
    out = gc.scaled(data)
    assert (out[: gc.WARMUP, 0] == MISSING).all()
    assert out[gc.WARMUP, 0] == pytest.approx(1.0)
    assert out[gc.WARMUP + 1, 0] == pytest.approx(4.0)  # the variance before is still 1
    after = gc.EWMA + (1 - gc.EWMA) * 16.0
    assert out[gc.WARMUP + 2, 0] == pytest.approx(1 / np.sqrt(after))
    assert (out[:, 1] == MISSING).all()  # too few changes to seed a variance


def test_scaled_skips_a_zero_variance():
    data = np.zeros((gc.WARMUP + 2, 1))
    assert (gc.scaled(data) == MISSING).all()


def test_without_crisis_sets_only_the_crisis_missing():
    times = ["2008-08-29", "2008-09-01", "2009-06-30T00:00:00", "2009-07-01"]
    out = gc.without_crisis(np.ones((4, 2)), times)
    assert (out[[1, 2]] == MISSING).all()
    assert (out[[0, 3]] == 1.0).all()
    custom = gc.without_crisis(
        np.ones((4, 2)),
        ["2020-02-28", "2020-03-02", "2020-06-30", "2020-07-01"],
        ("2020-03-01", "2020-06-30"),
    )
    assert (custom[[1, 2]] == MISSING).all()
    assert (custom[[0, 3]] == 1.0).all()


def test_variants_apply_their_transforms():
    data, times = np.array([[1.0], [2.0], [3.0]]), ["2001-01-01", "2001-01-02", "2001-01-03"]
    assert gc.VARIANTS["as-built"](data, times) is data
    assert gc.VARIANTS["normal-scores"](data, times)[1, 0] == pytest.approx(0.0)
    assert (gc.VARIANTS["volatility"](data, times) == MISSING).all()
    assert (gc.VARIANTS["without-crisis"](data, times) == data).all()


def test_inflation_is_one_for_independent_noise_and_above_for_shared_volatility():
    rng = np.random.default_rng(1)
    calm = rng.standard_normal((20_000, 2))
    assert np.allclose(gc.inflation(calm), 1.0, atol=0.1)
    vol = np.exp(np.repeat(rng.standard_normal(200), 100))[:, None]  # shared, slow volatility
    clustered = rng.standard_normal((20_000, 2)) * vol
    kappa = gc.inflation(clustered)
    assert kappa.shape == (2,)
    assert (kappa > 2).all()


def test_discoveries_count_daily_pcmci_by_kind_and_member():
    edges = [_edge(), _edge(q=0.5), _edge(source="fred/C", target="yahoo-finance/A", lag=2,
                                          stable=False),
             _edge(method="granger"), _edge(frequency="monthly")]  # fmt: skip
    kinds, members = gc.discoveries(edges)
    assert kinds["edges"] == 3
    assert kinds["discoveries"] == 2
    assert kinds["usable"] == 1
    assert kinds["by_kind"] == {"fred->market": 1, "market->fred": 1}
    assert kinds["tested_by_kind"] == {"fred->market": 1, "market->fred": 2}
    assert kinds["by_lag"] == {"1": 1, "2": 1}
    assert kinds["discoveries_daily_q"] == 3  # p = 0.001, 0.05, 0.001: all pass BH at 0.10
    assert members["top"][0] == {"member": "yahoo-finance/A", "discoveries": 2}
    assert members["share_top"] == 1.0


def test_discoveries_of_a_build_without_daily_pcmci():
    kinds, members = gc.discoveries([_edge(method="granger")])
    assert kinds["discoveries"] == kinds["discoveries_daily_q"] == 0
    assert members == {"experiment": "members", "top": [], "share_top": 0.0}


def test_facts_describe_the_fit():
    rng = np.random.default_rng(2)
    data = rng.standard_normal((300, 3))
    data[10, 0] = 50.0  # one extreme change
    names = ["yahoo-finance/A", "yahoo-finance/B", "fred/C"]
    times = [f"t{i}" for i in range(300)]
    line = gc.facts(names, times, data, 250)
    assert line["members"] == 3 and line["dates"] == 300 and line["fit"] == 250
    assert line["first"] == "t0" and line["last_fit"] == "t249"
    assert line["complete_rows"] == 250 and line["missing_share"] == 0.0
    assert line["kinds"] == {"market": 2, "fred": 1}
    assert line["heaviest"][0]["member"] == "yahoo-finance/A"
    assert line["heaviest"][0]["extreme"] == 1
    assert line["extreme_changes"] >= 1
    assert line["kappa_median"] > 0 and line["kappa_median_scores"] > 0


def test_facts_skip_kappa_with_missing_values():
    data = np.random.default_rng(3).standard_normal((100, 2))
    data[5, 1] = MISSING
    line = gc.facts(["a", "b"], [str(i) for i in range(100)], data, 80)
    assert line["missing_share"] > 0
    assert np.isnan(line["kappa_median"])


def test_rerun_counts_discoveries_and_parents(monkeypatch):
    names = ["yahoo-finance/A", "fred/B"]
    seen = {}

    def fake(data, got, lags, **kw):
        seen["data"], seen["kw"] = data, kw
        p = np.ones((2, 2, lags + 1))
        p[0, 1, 1] = 1e-9  # A -> B at lag 1
        return {"p_matrix": p}, {0: [], 1: [(0, -1), (1, -1)]}

    monkeypatch.setattr(gc.pcmci_parallel, "run_mci", fake)
    fit = np.arange(8.0).reshape(4, 2)
    line = gc.rerun(names, fit, ["2001-01-0" + str(i) for i in range(1, 5)], "as-built")
    assert seen["data"] is fit and seen["kw"]["jobs"] == -1
    assert line["links"] == 2 * gc.LAGS
    assert line["discoveries"] == 1
    assert line["by_kind"] == {"market->fred": 1}
    assert line["parents_mean"] == 1.0 and line["parents_none"] == 1 and line["parents_max"] == 2
    assert line["top"][0]["discoveries"] == 1


def test_main_writes_lines(monkeypatch, tmp_path):
    as_of = datetime(2013, 1, 1, tzinfo=UTC)
    edges = [_edge(), _edge(method="granger")]

    class FakeStore:
        def __init__(self, root):
            self.root = root

        def graph(self, name, when):
            return (as_of, edges) if when == as_of else (None, [])

    got = {}

    def fake_panel(store, when, screen):
        got["screen"] = screen
        return ["yahoo-finance/A", "fred/B"], ["t0", "t1", "t2"], np.zeros((3, 2)), 2

    monkeypatch.setattr(gc, "Store", FakeStore)
    monkeypatch.setattr(gc, "panel", fake_panel)
    monkeypatch.setattr(gc, "facts", lambda *a: {"experiment": "panel"})
    line = {"experiment": "rerun", "discoveries": 1, "parents_mean": 1.0}
    monkeypatch.setattr(gc, "rerun",
                        lambda n, f, t, v, crisis=gc.CRISIS: {**line, "variant": v,
                                                              "crisis": list(crisis)})  # fmt: skip
    out = tmp_path / "r.jsonl"
    gc.main(["--store", str(tmp_path), "--as-of", as_of.isoformat(), "--variants", "as-built",
             "--crisis", "2020-03-01", "2020-06-30", "--out", str(out)])  # fmt: skip
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert [x["experiment"] for x in lines] == ["kinds", "members", "panel", "rerun"]
    assert all(x["build"] == "2013-01-01" for x in lines)
    assert lines[-1]["crisis"] == ["2020-03-01", "2020-06-30"]
    assert got["screen"] == [edges[1]]
    with pytest.raises(SystemExit):
        gc.main(["--store", str(tmp_path), "--as-of", "2014-01-01T00:00:00+00:00",
                 "--out", str(out)])  # fmt: skip


def test_panel_rebuilds_the_daily_run(monkeypatch):
    daily = [SimpleNamespace(key=k, frequency="daily", transform="log") for k in ("a", "b", "c")]
    slow = SimpleNamespace(key="m", frequency="monthly", transform="log")
    monkeypatch.setattr(gc.units, "load", lambda: None)
    monkeypatch.setattr(gc, "graph", lambda registry: SimpleNamespace(members=[*daily, slow]))
    start = datetime(1990, 1, 1, tzinfo=UTC).timestamp()
    monkeypatch.setattr(gc, "events", lambda store, m, as_of: [(start, "", 1.0)])
    rng = np.random.default_rng(4)

    def fake_changes(found, days, transform):
        return list(rng.standard_normal(len(days)))

    flat = {"c"}

    def fake_window(read, days):
        return {k: ([0.0] * len(days) if k in flat else v) for k, v in read.items()}, days, {}

    monkeypatch.setattr(gc, "changes", fake_changes)
    monkeypatch.setattr(gc, "_window", fake_window)
    screen = [_edge(source="a", target="b", method="granger"),
              _edge(source="b", target="c", method="granger")]  # fmt: skip
    names, times, data, cut = gc.panel(None, datetime(1992, 1, 1, tzinfo=UTC), screen)
    assert names == ["a", "b"]  # c has no spread, and m isn't daily
    assert data.shape == (len(times), 2)
    assert 0 < cut < len(times)
