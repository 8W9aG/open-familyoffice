"""The study of the edges that the draw can suggest, against like edges (#4088)."""

# Reads data: units

import importlib.util
import json
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.graph.graph import Edge
from open_familyoffice.graph.panel import Member

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
Y = "yahoo-finance/"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # a process pool finds the worker's function by its module's name
    spec.loader.exec_module(mod)
    return mod


gd = _module("graph_draw_edges")


def _edge(source="fred/CPI", target=f"{Y}A", lag=1, q=1e-4, sign=1, frequency="monthly",
          method="granger", held=True):  # fmt: skip
    return Edge(source, target, method, lag, sign, 0.5, 0.1, q / 10, q, frequency, "2000-01-31",
                "2019-12-31", True, held)  # fmt: skip


def test_a_stratum_has_the_closing_hours_of_a_daily_edge_only():
    assert gd.stratum(_edge(lag=2)) == ("fred/CPI", 2, "monthly", "")
    assert gd.stratum(_edge(f"{Y}FCX", f"{Y}HG=F", frequency="daily"))[3] == "overlap"
    assert gd.stratum(_edge(f"{Y}HG=F", f"{Y}FCX", frequency="daily"))[3] == "clean"


def test_read_build_keeps_the_latest_granger_edges_onto_tradables(tmp_path):
    old, new = "2019-01-01T00:00:00+00:00", "2020-01-01T00:00:00+00:00"
    keep = _edge()
    rows = [(old, _edge(lag=2)), (new, keep), (new, _edge(method="pcmci")),
            (new, _edge(target="fred/GDP"))]  # fmt: skip
    path = tmp_path / "b.jsonl"
    path.write_text("".join(json.dumps({"as_of": t, **e.to_dict()}) + "\n" for t, e in rows))
    assert gd.read_build(path, {f"{Y}A"}) == (datetime.fromisoformat(new), [keep])


def test_best_keeps_each_pair_s_usable_edge_with_the_smallest_q():
    low, other = _edge(lag=3, q=1e-6), _edge(target=f"{Y}B")
    assert gd.best([other, _edge(), low, _edge(lag=4, q=1e-9, held=False)]) == [low, other]


def test_the_control_has_the_candidates_strata_and_no_discovery(monkeypatch):
    monkeypatch.setattr(gd, "PER_STRATUM", 2)
    like = [_edge(target=f"{Y}{c}", q=0.5) for c in "BCDE"]
    unlike = [_edge(target=f"{Y}F", q=0.05), _edge(lag=2, q=0.5), _edge("fred/IP", q=0.5)]
    found = gd.control([*like, *unlike], [_edge()])
    assert len(found) == 2 and set(found) <= set(like)
    assert found == gd.control([*like, *unlike], [_edge()])  # seeded


@pytest.mark.parametrize(("got", "answer"), [((1, 0.01), True), ((-1, 0.01), False),
                                             ((1, 0.05), False)])  # fmt: skip
def test_an_edge_replicates_with_its_sign_and_a_small_p(got, answer):
    assert gd.replicates(_edge(), got) is answer


def test_the_interval_draws_whole_sources():
    assert gd.interval([[0.5, 0.5], [0.5]]) == (0.5, 0.5)
    low, high = gd.interval([[1.0] * 10, [0.0] * 10])  # two sources: each draw can miss one
    assert (low, high) == (0.0, 1.0)
    low, high = gd.interval([[1.0, 0.0]] * 10)  # the same edges, spread over the sources
    assert low == high == 0.5


def test_compare_weights_the_control_to_the_candidates_strata():
    a, b, lost = _edge(), _edge("fred/IP"), _edge("fred/IP", f"{Y}B")
    bare = _edge("fred/NONE")  # no control edge
    refits = {a: {0: (1, 0.01)}, b: {0: (-1, 0.01)}, lost: {0: None}, bare: {0: (1, 0.01)}}
    base = {gd.stratum(a): [True, False], gd.stratum(b): [False] * 4,
            ("x", 1, "monthly", ""): [True]}  # fmt: skip
    line = gd.compare([a, b, lost, bare], base, refits, 0)
    assert (line["n"], line["left_out"], line["sources"], line["replicated"]) == (2, 2, 2, 1)
    assert (line["rate"], line["control_rate"], line["lift"]) == (0.5, 0.25, 0.25)
    assert (line["same_sign_rate"], line["control_n"]) == (0.5, 6)
    assert (line["low"], line["high"]) == (0.0, 0.5)
    assert gd.compare([lost], base, refits, 0) == {"n": 0, "left_out": 1, "sources": 0}


def test_bases_groups_the_refits_that_ran():
    a, b = _edge(), _edge(target=f"{Y}B")
    assert gd.bases([a, b], {a: {1: (1, 0.01)}, b: {1: None}}, 1) == {gd.stratum(a): [True]}


def test_groups_split_at_the_draw_s_cut_and_put_the_frequencies_in_order():
    edges = [_edge(q=gd.MAX_Q), _edge(q=gd.MAX_Q * 1.01), _edge(f"{Y}HG=F", frequency="daily")]
    assert list(gd.groups(edges).items()) == [
        (("strong", "monthly", ""), [edges[0]]), (("strong", "daily", "clean"), [edges[2]]),
        (("weak", "monthly", ""), [edges[1]])]  # fmt: skip


def _member(key, frequency="monthly"):
    dataset, symbol = key.split("/")
    return Member(SimpleNamespace(dataset=dataset, symbol=symbol, key=key), frequency, "diff")


def test_delays_take_the_first_release_of_each_recent_value(monkeypatch):
    def at(*day):
        return datetime(*day, tzinfo=UTC).timestamp()

    lines = [(at(2020, 2, 11), "2020-01-01", {"value": 1.0, gd.KNOWN: 1}),
             (at(2020, 6, 1), "2020-01-01", {"value": 2.0, gd.KNOWN: 1}),  # a revision
             (at(2020, 3, 14), "2020-02-01", {"value": 1.0, gd.KNOWN: 1}),
             (at(2010, 9, 1), "2010-01-01", {"value": 1.0, gd.KNOWN: 1})]  # fmt: skip
    monkeypatch.setattr(gd, "known_times", lambda records: [
        (t, {"time": f"{d}T00:00:00+00:00", "values": v}) for t, d, v in records])  # fmt: skip
    store = SimpleNamespace(records=lambda source: lines if source.symbol == "CPI" else [])
    members = [_member("fred/CPI"), _member("fred/IP"), _member("fred/OTHER")]
    assert gd.delays(store, members, {"fred/CPI", "fred/IP"}) == [
        {"experiment": "delay", "source": "fred/CPI", "frequency": "monthly", "n": 2,
         "median_days": 11.5}]  # fmt: skip


def test_the_study_finds_a_real_lead_and_loses_an_overlap(tmp_path, monkeypatch, capsys):
    """REAL leads A by two months, so the extra month keeps it. OVER leads B by one month only."""
    rng = np.random.default_rng(3)
    n = 84
    real, over, noise = rng.normal(size=(3, n))
    values = {"fred/REAL": real, "fred/OVER": over,
              f"{Y}A": np.r_[0, 0, real[:-2]] + 0.3 * noise,
              f"{Y}B": np.r_[0, over[:-1]] + 0.3 * noise,
              f"{Y}C": rng.normal(size=n)}  # fmt: skip
    members = [_member(k) for k in values]
    monkeypatch.setattr(gd, "graph", lambda registry: SimpleNamespace(members=members))
    monkeypatch.setattr(gd, "tradable_keys", lambda registry: {f"{Y}{c}" for c in "ABC"})
    monkeypatch.setattr(gd.units, "load", lambda: None)
    monkeypatch.setattr(gd, "events", lambda store, m, until: m.key)
    monkeypatch.setattr(gd, "changes", lambda key, dates, how: list(values[key])[: len(dates)])
    monkeypatch.setattr(gd, "delays", lambda *a: [{"experiment": "delay"}])
    edges = [
        _edge("fred/REAL", lag=2),
        _edge("fred/OVER", f"{Y}B"),
        _edge("fred/REAL", f"{Y}C", lag=2, q=0.5),
        _edge("fred/OVER", f"{Y}C", q=0.5),
    ]
    build, out = tmp_path / "b.jsonl", tmp_path / "new" / "r.jsonl"
    build.write_text("".join(json.dumps({"as_of": "2013-01-01T00:00:00+00:00", **e.to_dict()})
                             + "\n" for e in edges))  # fmt: skip
    gd.main(["--store", str(tmp_path), "--build", str(build), "2020-01-01T00:00:00+00:00",
             "--jobs", "1", "--out", str(out)])  # fmt: skip
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    got = {(x["source"], x["shift"]): x["rate"] for x in lines if x["experiment"] == "source"}
    assert got == {("fred/REAL", 0): 1.0, ("fred/REAL", 1): 1.0, ("fred/OVER", 0): 1.0,
                   ("fred/OVER", 1): 0.0}  # fmt: skip
    (whole,) = [x for x in lines if x["experiment"] == "pairs" and x["shift"] == 0]
    assert (whole["build"], whole["until"], whole["n"]) == ("2013-01-01", "2020-01-01", 2)
    assert {"experiment": "delay"} in lines
    assert lines[-1]["experiment"] == "run" and lines[-1]["seed"] == gd.SEED
    assert "[3/3] refit 2 candidates and 2 control edges" in capsys.readouterr().err


def test_windows_read_only_the_members_and_frequencies_that_the_edges_need(monkeypatch):
    seen = []
    monkeypatch.setattr(gd, "events", lambda store, m, until: seen.append(m.key) or [])
    monkeypatch.setattr(gd, "changes", lambda found, dates, how: [None] * len(dates))
    members = [_member("fred/CPI"), _member(f"{Y}A", "daily"), _member("fred/IP")]
    got = gd.windows(None, members, [_edge()], date(2020, 1, 1),
                     datetime(2020, 5, 1, tzinfo=UTC))  # fmt: skip
    assert got == {"monthly": {"fred/CPI": [None] * 4, f"{Y}A": [None] * 4}}
    assert seen == ["fred/CPI", f"{Y}A"]


def test_the_report_leaves_out_the_fund_and_caps_the_edges_as_the_draw_does():
    daily = [_edge(f"{Y}S{i}", t, q=1e-6 * (i + 1), frequency="daily")
             for t in (gd.NAV, f"{Y}A") for i in range(4)]  # fmt: skip
    weak = _edge(f"{Y}S0", f"{Y}B", q=0.05, frequency="daily")
    against = [_edge(f"{Y}S{i}", f"{Y}C", q=0.5, frequency="daily") for i in range(4)]
    refits = {e: {0: (1, 0.01 if e.target == gd.NAV else 0.5), 1: (1, 0.5)}
              for e in [*daily, weak, *against]}  # fmt: skip
    built = datetime(2013, 1, 1, tzinfo=UTC)
    until = datetime(2020, 1, 1, tzinfo=UTC)
    lines = gd.report(gd.Tested(built, until, [*daily, weak], against, refits))
    got = {(x["experiment"], x["strength"], x["shift"]): (x["n"], x["rate"]) for x in lines}
    assert got == {("pairs", "strong", 0): (8, 0.5), ("pairs", "strong", 1): (8, 0.0),
                   ("listed", "strong", 0): (6, 0.5), ("listed", "strong", 1): (6, 0.0),
                   ("pairs_no_nav", "strong", 0): (4, 0.0), ("pairs_no_nav", "strong", 1): (4, 0.0),
                   ("listed_no_nav", "strong", 0): (3, 0.0),
                   ("listed_no_nav", "strong", 1): (3, 0.0),
                   ("nav", "strong", 0): (4, 1.0), ("nav", "strong", 1): (4, 0.0),
                   ("kind", "strong", 0): (4, 0.0), ("kind", "strong", 1): (4, 0.0),
                   ("pairs", "weak", 0): (1, 0.0), ("pairs", "weak", 1): (1, 0.0),
                   ("pairs_no_nav", "weak", 0): (1, 0.0),
                   ("pairs_no_nav", "weak", 1): (1, 0.0)}  # fmt: skip
    (one,) = [x for x in lines if x["experiment"] == "kind" and x["shift"] == 0]
    assert (one["source"], one["target"]) == ("stock", "stock")


def test_the_fund_was_the_registry_s_only_mutual_fund():
    from open_familyoffice import units

    later = {"SHRIX", "CBYYX", "CMNIX", "ARBIX"}  # they joined after the study (#4813)
    funds = [t for t in units.load().tickers.values() if "mutual fund" in t.venue
             and t.id not in later]  # fmt: skip
    assert [f"{s.dataset}/{s.symbol}" for t in funds for s in t.sources] == [gd.NAV]
