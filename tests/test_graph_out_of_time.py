"""Tests for the refit of graph edges after their build (scripts/graph_out_of_time.py, #2437)."""

import importlib.util
import json
import math
import random
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.graphs import NAME, Graph, Member
from open_familyoffice.store.store import Bar, Store
from open_familyoffice.units import Source

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "graph_out_of_time.py"
START = date(2020, 1, 1)
UNTIL = datetime(2023, 1, 1, tzinfo=UTC)


def _module():
    spec = importlib.util.spec_from_file_location("graph_out_of_time", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


oot = _module()


def _edge(source="yahoo-finance/A", target="yahoo-finance/B", method="granger", lag=1, sign=1,
          size=0.5, q=0.01, stable=True, held=True, frequency="daily"):  # fmt: skip
    return Edge(source, target, method, lag, sign, size, 0.1, q / 10, q, frequency,
                "2015-01-01", "2019-01-01", stable, held)  # fmt: skip


def _walks(store, n=700, lead=0.6):
    """Two daily prices from 2020 on: B's return follows A's by a day."""
    r = random.Random(3)
    a, b, ra = [100.0], [50.0], 0.0
    for _ in range(n - 1):
        step = r.gauss(0, 0.01)
        b.append(b[-1] * math.exp(lead * ra + r.gauss(0, 0.005)))
        a.append(a[-1] * math.exp(step))
        ra = step
    days = [d for d in (START + timedelta(days=i) for i in range(2 * n)) if d.weekday() < 5][:n]
    members = []
    for name, values in (("A", a), ("B", b)):
        src = Source("yahoo-finance", name)
        bars = [Bar(f"{d.isoformat()}T04:00:00+00:00", {"Close": v})
                for d, v in zip(days, values, strict=True)]  # fmt: skip
        store.record(src, bars, datetime(2023, 6, 1, tzinfo=UTC))
        members.append(Member(src, "daily"))
    return members


def test_an_edge_is_usable_a_discovery_or_in_the_control():
    assert oot.group(_edge()) == "usable"
    assert oot.group(_edge(held=False)) == "discovery"
    assert oot.group(_edge(q=0.5)) == "control"


def test_pick_keeps_every_discovery_and_samples_each_method_s_rest():
    edges = [_edge(q=0.01), _edge(q=0.05, stable=False), *[_edge(q=0.5, lag=k) for k in range(5)],
             _edge(method="pcmci", q=0.9)]  # fmt: skip
    chosen = oot.pick(edges, 2, seed=1)
    assert edges[0] in chosen and edges[1] in chosen and edges[-1] in chosen
    assert sum(e.q > 0.1 and e.method == "granger" for e in chosen) == 2
    assert oot.pick(edges, 2, seed=1) == chosen  # the seed reproduces it


def test_rates_count_signs_replications_and_the_granger_size_ratio():
    rows = [(_edge(sign=1, size=0.5), {"sign": 1, "p": 0.01, "size": 0.25}),
            (_edge(sign=1, size=0.5), {"sign": -1, "p": 0.01, "size": -0.5}),
            (_edge(sign=1, size=0.5), {"sign": 1, "p": 0.2, "size": 0.5}),
            (_edge(method="pcmci", size=0.2), {"sign": 1, "p": 0.01, "size": 9.0}),
            (_edge(size=0.0), {"sign": 1, "p": 0.5, "size": 1.0})]  # fmt: skip
    got = oot.rates(rows)
    assert (got["n"], got["same_sign"], got["replicated"], got["significant"]) == (5, 4, 2, 3)
    assert got["same_sign_rate"] == 0.8 and got["replicated_rate"] == 0.4
    assert got["median_size_ratio"] == 0.5  # 0.5, -1.0 and 1.0: no pcmci, no size of 0
    empty = oot.rates([])
    assert empty["n"] == 0 and empty["replicated_rate"] is None
    assert empty["median_size_ratio"] is None


def test_a_planted_lead_replicates_after_the_build_and_short_windows_are_skipped(tmp_path):
    store = Store(tmp_path)
    members = _walks(store)
    moved = oot.series_after(store, members, START, UNTIL)
    got = oot.refit(_edge(), moved)
    assert got["sign"] == 1 and got["p"] < 0.01 and got["dates"] > 600
    assert got["size"] == pytest.approx(0.6, abs=0.1)
    assert oot.refit(_edge(target="fred/NONE"), moved) is None  # not a member
    short = oot.series_after(store, members, START, datetime(2020, 1, 15, tzinfo=UTC))
    assert oot.refit(_edge(), short) is None  # too few dates for the lags


def test_kind_and_tradable_keys():
    assert oot.kind(_edge(target="fred/DGS10")) == "yahoo-finance -> fred"
    tickers = {"A": SimpleNamespace(tradable=True, sources=(Source("yahoo-finance", "A"),)),
               "X": SimpleNamespace(tradable=False, sources=(Source("fred", "X"),))}  # fmt: skip
    assert oot.tradable_keys(SimpleNamespace(tickers=tickers)) == {"yahoo-finance/A"}


def test_summarise_writes_each_experiment_and_the_persistence_in_the_latest_build():
    usable, gone = _edge(), _edge(lag=2)
    zero = _edge(source="fred/X", q=0.0, held=False)
    control = _edge(q=0.7, lag=3)
    edges = [usable, gone, zero, control, _edge(method="pcmci", q=0.3)]
    good = {"sign": 1, "p": 0.01, "size": 0.4}
    tested = [(usable, good), (gone, {"sign": -1, "p": 0.3, "size": -0.1}), (zero, good),
              (control, None)]  # fmt: skip
    latest = [_edge(), _edge(lag=2, held=False, sign=-1), _edge(lag=4)]
    lines = oot.summarise(edges, tested, datetime(2020, 1, 1, tzinfo=UTC), UNTIL,
                          {"yahoo-finance/B"}, latest)  # fmt: skip
    first = {(x["experiment"], x["method"], x.get("group"), x.get("low")): x for x in lines}
    build = first["build", "granger", None, None]
    assert (build["edges"], build["discoveries"], build["usable"]) == (4, 3, 2)
    assert build["refit_skipped"] == {"control": 1}
    assert first["replication", "granger", "usable", None]["replicated"] == 1
    assert first["q_bin", "granger", None, 0.0]["n"] == 1  # q of 0 is in the first bin
    assert first["q_bin", "granger", None, 0.001]["n"] == 2
    by = {(x["frequency"], x["group"]): x["n"] for x in lines
          if x["experiment"] == "frequency_group" and x["method"] == "granger"}  # fmt: skip
    assert by == {("daily", "usable"): 2, ("daily", "discovery"): 1, ("daily", "control"): 0}
    kinds = [x for x in lines if x["experiment"] == "usable_kind"]
    assert [x["kind"] for x in kinds] == ["yahoo-finance -> yahoo-finance"]
    assert [x for x in lines if x["experiment"] == "usable_tradable"][0]["n"] == 2
    persisted = first["persistence", "granger", None, None]
    assert persisted == {"experiment": "persistence", "method": "granger", "usable_then": 2,
                         "tested_now": 2, "usable_now": 1, "same_sign_now": 1,
                         "usable_latest": 2}  # fmt: skip
    assert "persistence" not in {x["experiment"] for x in oot.summarise(
        edges, tested, UNTIL, UNTIL, set(), None)}  # fmt: skip


def test_main_refits_a_stored_build_and_refuses_a_store_with_none(tmp_path, monkeypatch):
    store = Store(tmp_path / "store")
    members = _walks(store)
    as_of = datetime(2020, 1, 1, tzinfo=UTC)
    store.save_graph(NAME, as_of, [_edge(), _edge(q=0.8, lag=2), _edge(method="pcmci")])
    latest = tmp_path / "all.jsonl"
    latest.write_text(json.dumps({"as_of": UNTIL.isoformat(), **_edge().to_dict()}) + "\n")
    registry = SimpleNamespace(tickers={})
    monkeypatch.setattr(oot.units, "load", lambda: registry)
    monkeypatch.setattr(oot, "graph", lambda _: Graph(NAME, tuple(members)))
    out = tmp_path / "results.jsonl"
    args = ["--store", str(tmp_path / "store"), "--as-of", as_of.isoformat(),
            "--until", UNTIL.isoformat(), "--out", str(out)]  # fmt: skip
    oot.main([*args, "--latest", str(latest)])
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    use = next(x for x in lines if x["experiment"] == "replication" and x["group"] == "usable"
               and x["method"] == "granger")  # fmt: skip
    assert use["n"] == 1 and use["replicated"] == 1
    assert any(x["experiment"] == "persistence" for x in lines)
    oot.main(args)  # no --latest, and no --until either below
    assert not any(json.loads(x)["experiment"] == "persistence"
                   for x in out.read_text().splitlines())  # fmt: skip
    monkeypatch.setattr(oot, "datetime", SimpleNamespace(
        fromisoformat=datetime.fromisoformat, now=lambda tz: UNTIL))  # fmt: skip
    oot.main(args[:4] + ["--out", str(out)])
    with pytest.raises(SystemExit, match="no build"):
        oot.main(["--store", str(tmp_path / "empty"), "--as-of", as_of.isoformat()])


def test_shared_leaves_out_late_early_ending_and_flat_members_and_cuts_to_shared_dates():
    days = [START + timedelta(days=i) for i in range(800)]
    full = [float(i % 7) for i in range(800)]
    late = [None] * 400 + full[400:]  # starts more than a year into the window
    ends = full[:300] + [None] * 500  # ends more than a year before its end
    flat = [1.0] * 800  # no spread
    near = [None] * 10 + full[10:790] + [None] * 10  # starts and ends within a year
    got, cut, out = oot._shared({"a": full, "late": late, "ends": ends, "flat": flat,
                                 "near": near}, days)  # fmt: skip
    assert sorted(got) == ["a", "near"] and out == ["ends", "flat", "late"]
    assert cut == days[10:790] and got["a"] == full[10:790] and got["near"][0] == 3.0
    assert oot._shared({"a": [None] * 800}, days) == ({}, [], ["a"])
    edge = [None] * 365 + full[365:]  # starts exactly a year in, so it stays
    assert list(oot._shared({"e": edge}, days)[0]) == ["e"]


def test_pcmci_after_refits_the_build_s_pcmci_edges_with_pcmci(tmp_path):
    store = Store(tmp_path)
    members = _walks(store)
    moved = oot.series_after(store, members, START, UNTIL)
    dates = oot.grids(START, UNTIL)
    lead = _edge(method="pcmci")
    back = _edge(source="yahoo-finance/B", target="yahoo-finance/A", method="pcmci", lag=3)
    gone = _edge(target="fred/NONE", method="pcmci")
    edges = [lead, back, gone, _edge()]  # the Granger edge isn't refitted
    found, runs = oot.pcmci_after(edges, moved, dates, jobs=1)
    assert set(found) == {(e.source, e.target, e.lag, e.frequency) for e in edges[:3]}
    got = found[lead.source, lead.target, 1, "daily"]
    assert got["sign"] == 1 and got["p"] < 0.01 and got["size"] > 0.3 and got["dates"] > 600
    assert found[back.source, back.target, 3, "daily"]["p"] > 0.001
    assert found[gone.source, gone.target, 1, "daily"] is None  # not a member after the build
    assert runs == [{"experiment": "pcmci_run", "frequency": "daily", "members": 3, "kept": 2,
                     "left_out": 1, "dates": got["dates"], "first": runs[0]["first"],
                     "last": runs[0]["last"], "ran": True}]  # fmt: skip
    assert runs[0]["first"] <= "2020-01-03" and runs[0]["last"] >= "2022-09-01"


def test_pcmci_after_skips_a_frequency_that_has_too_few_members_or_dates(tmp_path, monkeypatch):
    store = Store(tmp_path)
    members = _walks(store)
    moved = oot.series_after(store, members, START, UNTIL)
    dates = oot.grids(START, UNTIL)
    alone = _edge(target="fred/NONE", method="pcmci")
    found, runs = oot.pcmci_after([alone], moved, dates)
    assert found == {(alone.source, alone.target, 1, "daily"): None}
    assert runs[0]["kept"] == 1 and runs[0]["ran"] is False and runs[0]["dates"] > 600

    def refuse(*_args, **_kwargs):
        raise ValueError("too few dates")

    monkeypatch.setattr(oot, "_mci", refuse)
    found, runs = oot.pcmci_after([_edge(method="pcmci")], moved, dates, jobs=1)
    assert list(found.values()) == [None] and runs[0]["ran"] is False and runs[0]["kept"] == 2
    empty = {k: [None] * len(v) for k, v in moved.items()}
    found, runs = oot.pcmci_after([_edge(method="pcmci")], empty, dates)
    assert runs[0]["dates"] == 0 and runs[0]["first"] is None and runs[0]["last"] is None


def test_main_refits_pcmci_edges_with_pcmci_and_marks_each_line(tmp_path, monkeypatch):
    store = Store(tmp_path / "store")
    members = _walks(store)
    as_of = datetime(2020, 1, 1, tzinfo=UTC)
    store.save_graph(NAME, as_of, [_edge(), _edge(method="pcmci"),
                                   _edge(method="pcmci", q=0.8, lag=2)])  # fmt: skip
    monkeypatch.setattr(oot.units, "load", lambda: SimpleNamespace(tickers={}))
    monkeypatch.setattr(oot, "graph", lambda _: Graph(NAME, tuple(members)))
    out = tmp_path / "results.jsonl"
    drawn, pick = [], oot.pick
    monkeypatch.setattr(oot, "pick", lambda e, n, seed: drawn.append(e) or pick(e, n, seed))
    oot.main(["--store", str(tmp_path / "store"), "--as-of", as_of.isoformat(),
              "--until", UNTIL.isoformat(), "--out", str(out), "--refit", "pcmci"])  # fmt: skip
    assert {e.method for e in drawn[0]} == {"granger", "pcmci"}  # the bivariate refit's draw
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert {(x["build"], x["refit"]) for x in lines} == {("2020-01-01", "pcmci")}
    assert {x["until"] for x in lines} == {UNTIL.isoformat()}  # every line, not only "build"
    assert {x["method"] for x in lines if "method" in x} == {"pcmci"}  # no Granger line
    use = next(x for x in lines if x["experiment"] == "replication" and x["group"] == "usable")
    assert use["n"] == 1 and use["replicated"] == 1
    control = next(x for x in lines if x["experiment"] == "replication"
                   and x["group"] == "control")  # fmt: skip
    assert control["n"] == 1
    assert [x["frequency"] for x in lines if x["experiment"] == "pcmci_run"] == ["daily"]
    oot.main(["--store", str(tmp_path / "store"), "--as-of", as_of.isoformat(),
              "--until", UNTIL.isoformat(), "--out", str(out)])  # fmt: skip
    assert {json.loads(x)["refit"] for x in out.read_text().splitlines()} == {"bivariate"}
    oot.main(["--store", str(tmp_path / "store"), "--as-of", as_of.isoformat(),
              "--until", UNTIL.isoformat(), "--out", str(out), "--refit", "pcmci",
              "--pcmci-scores", "normal"])  # fmt: skip
    scored = [json.loads(x) for x in out.read_text().splitlines()]
    assert {x["scores"] for x in scored} == {"normal"}
    use_scored = next(x for x in scored if x["experiment"] == "replication"
                      and x["group"] == "usable")  # fmt: skip
    assert use_scored["n"] == 1 and use_scored["replicated"] == 1
