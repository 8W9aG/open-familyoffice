"""The dependency-graph edges that explore strategy draws suggest (#2456)."""

# Reads data: registry/graphs

import importlib.util
import json
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from open_familyoffice.graph.graph import Edge
from open_familyoffice.research import suggested_edges as se
from open_familyoffice.store.store import Store
from open_familyoffice.units import REGISTRY, Source

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "suggested_edges.py"
DAILY = ("daily",)
BUILT = datetime.fromisoformat(se.AS_OF)


def _edge(source="fred/X", target="yahoo-finance/A", q=1e-4, method="granger", lag=1,
          stable=True, held=True):  # fmt: skip
    return Edge(source, target, method, lag, -1, 0.5, 0.1, q / 10, q, "daily", "2000-01-03",
                "2019-12-31", stable, held)  # fmt: skip


def _script():
    spec = importlib.util.spec_from_file_location("suggested_edges_script", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_file_is_in_the_registry_s_graphs_folder():
    assert se.FILE == REGISTRY / "graphs" / "suggested-edges.json"
    assert se.SUGGESTED == ()  # no frequency beats its control (#4088)
    assert se.RULE == ("no frequency: usable granger edges onto a tradable ticker with q <= "
                       "0.001, one lag a pair, at most 3 sources a target, the smallest q "
                       "first")  # fmt: skip


def test_the_tradable_keys_are_the_sources_of_tradable_tickers():
    tickers = {"A": SimpleNamespace(tradable=True, sources=(Source("yahoo-finance", "A"),
                                                            Source("stooq", "A.US"))),
               "B": SimpleNamespace(tradable=False, sources=(Source("fred", "B"),))}  # fmt: skip
    assert se.tradable_keys(SimpleNamespace(tickers=tickers)) == {"yahoo-finance/A", "stooq/A.US"}


def test_choose_keeps_usable_granger_edges_onto_tradables_below_the_q_cut():
    tradable = {"yahoo-finance/A", "yahoo-finance/B"}
    kept = _edge()
    edges = [kept,
             _edge(method="pcmci"),  # PCMCI
             _edge(stable=False),  # not usable
             _edge(held=False),  # not usable
             _edge(q=se.MAX_Q * 1.01),  # above the cut
             _edge(target="fred/Y")]  # not a tradable  # fmt: skip
    assert se.choose(edges, tradable, DAILY) == [kept]
    assert se.choose(edges, tradable) == []  # by default, only the suggested frequencies
    assert se.choose(edges, tradable, ("monthly",)) == []
    assert se.choose([_edge(q=se.MAX_Q)], tradable, DAILY) == [_edge(q=se.MAX_Q)]  # the cut is kept


def test_choose_keeps_the_smallest_q_per_target_up_to_the_cap():
    onto_a = [_edge(source=f"fred/S{i}", q=(i + 1) * 1e-4) for i in range(5)]
    onto_b = [_edge(source="fred/S9", target="yahoo-finance/B", q=9e-4)]
    found = se.choose([*reversed(onto_a), *onto_b], {"yahoo-finance/A", "yahoo-finance/B"}, DAILY)
    assert found == [*onto_a[: se.PER_TARGET], *onto_b]  # by target, then by q
    tie = [_edge(source="fred/Z", lag=2), _edge(source="fred/Z", lag=1), _edge(source="fred/Y")]
    found = [(e.source, e.lag) for e in se.choose(tie, {"yahoo-finance/A"}, DAILY)]
    assert found == [("fred/Y", 1), ("fred/Z", 1)]  # a tie in q goes by source, then lag
    lags = [_edge(lag=1, q=5e-4), _edge(lag=3, q=2e-4), *onto_a[1:]]
    found = [(e.source, e.lag) for e in se.choose(lags, {"yahoo-finance/A"}, DAILY)]
    assert found == [("fred/S1", 1), ("fred/X", 3), ("fred/S2", 1)]  # one lag a pair: its best


def test_write_then_load_and_describe(tmp_path):
    path = tmp_path / "suggested-edges.json"
    assert se.load(path) == {"edges": []}  # no file yet
    se.write(path, BUILT, [_edge(q=3.14e-5)])
    found = se.load(path)
    assert found == {"graph": se.GRAPH, "as_of": se.AS_OF, "rule": se.RULE,
                     "edges": [{"source": "fred/X", "target": "yahoo-finance/A", "lag": 1,
                                "sign": -1, "method": "granger", "frequency": "daily",
                                "q": 3.14e-5}]}  # fmt: skip
    assert path.read_text().endswith("}\n")
    assert se.describe(found["edges"][0], found["graph"], found["as_of"]) == (
        "fred/X -> yahoo-finance/A: lag 1, sign -1, granger, daily, q 3.1e-05; graph "
        "all-2020-01-01, built 2020-01-01"
    )


def test_the_committed_file_follows_the_rule():
    found = se.load()
    assert found["graph"] == se.GRAPH and found["as_of"] == se.AS_OF and found["rule"] == se.RULE
    assert {e["frequency"] for e in found["edges"]} <= set(se.SUGGESTED)
    per_target: dict[str, int] = {}
    pairs = {(e["source"], e["target"]) for e in found["edges"]}
    assert len(pairs) == len(found["edges"])  # one lag a pair
    for e in found["edges"]:
        assert set(e) == set(se.KEYS)
        assert e["method"] == se.METHOD and e["q"] <= se.MAX_Q
        per_target[e["target"]] = per_target.get(e["target"], 0) + 1
    assert max(per_target.values(), default=0) <= se.PER_TARGET


def test_the_script_writes_the_build_s_candidates(tmp_path, monkeypatch, capsys):
    from open_familyoffice import units

    script = _script()
    monkeypatch.setattr(
        units,
        "load",
        lambda: SimpleNamespace(
            tickers={"A": SimpleNamespace(tradable=True, sources=(Source("yahoo-finance", "A"),))}
        ),
    )
    monkeypatch.setattr(se, "SUGGESTED", DAILY)
    out = tmp_path / "out.json"
    with pytest.raises(SystemExit, match="no build of all-2020-01-01"):
        script.main(["--store", str(tmp_path), "--out", str(out)])
    store = Store(tmp_path)
    store.save_graph(se.GRAPH, BUILT, [_edge(), _edge(target="fred/Y")])
    store.save_graph(se.GRAPH, datetime(2021, 1, 1, tzinfo=UTC), [_edge(q=1e-5)])  # later
    script.main(["--store", str(tmp_path), "--out", str(out)])
    found = json.loads(out.read_text())
    assert [e["q"] for e in found["edges"]] == [1e-4]  # the build as of AS_OF, not a later one
    assert capsys.readouterr().out == f"1 edges onto 1 targets, of 2 -> {out}\n"
