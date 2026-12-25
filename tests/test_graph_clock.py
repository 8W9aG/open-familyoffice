"""The measurement of the closes' hours, and the count and refit of the edges (#3882)."""

# Reads data: units

import importlib.util
import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from open_familyoffice.graph.graph import Edge

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
Y = "yahoo-finance/"


def _module(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # a process pool finds the worker's function by its module's name
    spec.loader.exec_module(mod)
    return mod


ms = _module("graph_clock_measure")
gc = _module("graph_clock")


def _edge(source=f"{Y}FCX", target=f"{Y}HG=F", method="granger", lag=1, q=1e-4, sign=1,
          held=True):  # fmt: skip
    return Edge(source, target, method, lag, sign, 0.5, 0.1, q / 10, q, "daily", "2000-01-03",
                "2019-12-31", True, held)  # fmt: skip


def _write(path, bars):
    path.write_text("".join(json.dumps({"time": t.isoformat(), "values": v}) + "\n"
                            for t, v in bars))  # fmt: skip


def test_measure_finds_the_hour_at_which_the_daily_close_is_taken(tmp_path):
    rng = np.random.default_rng(1)
    start, price = datetime(2025, 1, 1, tzinfo=UTC), 100.0
    hourly, daily = [], []
    for k in range(24 * 300):
        at = start + timedelta(hours=k)
        price *= float(np.exp(rng.normal(0, 0.01)))
        hourly.append((at, {"Close": price}))
        local = at.astimezone(ms.NEW_YORK)
        if local.hour == 12:  # the bar from 12:00 ends at 13:00
            stamp = datetime(local.year, local.month, local.day, 5, tzinfo=UTC)
            daily.append((stamp, {"Close": price}))
    _write(tmp_path / "HG%3DF@hourly.jsonl", hourly)
    _write(tmp_path / "HG%3DF.jsonl", daily)
    _write(tmp_path / "LONE@hourly.jsonl", hourly)  # no daily file: left out
    out = tmp_path / "out.jsonl"
    ms.main([str(tmp_path), "--out", str(out)])
    (line,) = [json.loads(x) for x in out.read_text().splitlines()]
    assert line["symbol"] == "HG=F" and line["experiment"] == "close" and len(line["hours"]) == 3
    best = line["hours"][0]
    assert (best["hour"], best["rank"], best["gap_bp"]) == (13, 1.0, 0.0)
    assert line["hours"][1]["hour"] in (12, 14) and line["hours"][1]["rank"] < 0.99


def test_closes_keep_the_last_line_of_a_time_and_no_empty_or_zero_close(tmp_path):
    t = datetime(2025, 1, 1, tzinfo=UTC)
    _write(tmp_path / "a", [(t, {"Close": 1.0}), (t, {"Close": 2.0}),
                            (t + timedelta(days=1), {"Close": 0.0}),
                            (t + timedelta(days=2), {})])  # fmt: skip
    assert ms.closes(tmp_path / "a") == {t: 2.0}


def test_too_few_shared_days_give_no_match():
    days = {date(2025, 1, 1) + timedelta(days=i): 1.0 + i for i in range(ms.MIN_DAYS - 1)}
    assert ms.match(days, days) is None


@pytest.mark.parametrize(("key", "expected"), [
    ("fred/DGS10", "FRED"), (f"{Y}HG=F", "future"), (f"{Y}EURUSD=X", "currency"),
    (f"{Y}BTC-USD", "coin"), (f"{Y}^IRX", "index"), (f"{Y}BRK-B", "stock"),
])  # fmt: skip
def test_kind(key, expected):
    assert gc.kind(key) == expected


def test_counts_split_the_edges_by_method_group_lag_and_kind():
    edges = [_edge(), _edge(lag=2), _edge(held=False), _edge(target=f"{Y}SPY"),
             _edge(target="fred/DCOILWTICO"), _edge(method="pcmci", lag=2)]  # fmt: skip
    lines = gc.counts(edges)

    def one(**keys):
        (line,) = [x for x in lines if all(x.get(k) == v for k, v in keys.items())]
        return line

    top = one(experiment="group", method="granger", group="overlap")
    assert (top["tested"], top["discoveries"], top["found"], top["pairs"]) == (3, 3, 2, 1)
    assert top["marked"] == 2
    assert one(experiment="group", method="granger", group="clean")["marked"] == 0
    assert one(experiment="group", method="granger", group="unknown")["tested"] == 1
    assert one(experiment="lag", method="granger", group="overlap", lag=1)["found"] == 1
    assert one(experiment="lag", method="pcmci", group="overlap", lag=2)["marked"] == 0
    assert one(experiment="kind", method="granger", source="stock", target="future")["found"] == 2


def _moved(n=1500):
    """A stock whose last hours reach the future's change on the next day, and one that leads it."""
    rng = np.random.default_rng(2)
    early, late, own = rng.normal(size=(3, n))
    lead = rng.normal(size=n)
    stock = early + late
    future = early + np.r_[0.0, late[:-1]] + 0.5 * np.r_[0.0, 0.0, lead[:-2]] + 0.1 * own
    return {f"{Y}FCX": list(stock), f"{Y}LEAD": list(lead), f"{Y}HG=F": list(future)}


def test_the_extra_day_takes_the_overlap_away_and_leaves_a_real_lead():
    moved = _moved()
    sign, p = gc.refit(_edge(), moved, 0)
    assert sign == 1 and p < 1e-10
    assert gc.refit(_edge(), moved, 1)[1] > 0.01
    sign, p = gc.refit(_edge(source=f"{Y}LEAD"), moved, 1)
    assert sign == 1 and p < 1e-10


def test_a_refit_reads_the_shared_dates_and_the_first_share_of_them(monkeypatch):
    seen = []
    monkeypatch.setattr(gc, "_fit", lambda c, e, lag: seen.append((list(c), list(e))) or (1, 0, 0))
    n = gc.MIN_ROWS + 1
    moved = {f"{Y}FCX": [None, *range(1, n)], f"{Y}HG=F": [float(-i) for i in range(n)]}
    gc.refit(_edge(), moved, 1, 0.8)
    ((cause, effect),) = seen
    assert cause == list(range(1, 80)) and effect == [float(-i) for i in range(2, 81)]
    assert gc.refit(_edge(), {k: v[:-1] for k, v in moved.items()}, 0) is None  # too few


def test_choose_takes_each_pair_s_smallest_p_and_a_control(monkeypatch):
    monkeypatch.setattr(gc, "CONTROL", 2)
    best = _edge(lag=2, q=1e-6)
    weak = [_edge(target=f"{Y}S{i}", q=0.5) for i in range(5)]
    edges = [_edge(), best, _edge(q=0.5), _edge(held=False, lag=3), *weak]
    chosen = gc.choose(edges)
    assert chosen[0] == best and len(chosen) == 3
    assert all(e in weak for e in chosen[1:]) and gc.choose(edges) == chosen


def test_summarise_gives_the_rate_of_each_group_and_of_its_strong_edges():
    def refits(sign, p):
        return {f"{w}+{s}": (sign, p) for w in ("fit", "after") for s in gc.SHIFTS}

    none = {k: None for k in refits(1, 0.0)}
    rows = [(_edge(), refits(1, 0.01)), (_edge(q=0.05), refits(-1, 0.01)),
            (_edge(q=0.05), refits(1, 0.2)), (_edge(), none),
            (_edge(target=f"{Y}SPY", q=0.9), refits(1, 0.01))]  # fmt: skip
    lines = gc.summarise(rows)
    at = {(x["experiment"], x["group"], x["window"], x["shift"]): x for x in lines}
    whole = at["refit", "overlap", "after", 1]
    assert (whole["n"], whole["kept"], whole["rate"]) == (3, 1, 0.3333)
    assert at["refit_strong", "overlap", "fit", 0]["n"] == 1
    assert at["refit", "control", "fit", 0]["rate"] == 1.0
    assert at["refit_strong", "control", "fit", 0]["rate"] is None
    assert at["refit_kind", "overlap", "fit", 0]["target"] == "future"
    sides = {x["side"]: x["n"] for x in lines if x["experiment"] == "refit_side"
             and (x["group"], x["window"], x["shift"]) == ("overlap", "after", 0)}  # fmt: skip
    assert sides == {"FRED or index": 0, "traded price": 3}


def test_the_command_counts_refits_and_writes_no_value(tmp_path, monkeypatch):
    build, joint, hours, out = (tmp_path / n for n in ("b", "p", "h", "o"))
    old = _edge().to_dict() | {"as_of": "2019-12-01T00:00:00+00:00"}
    new = {"as_of": "2020-01-01T00:00:00+00:00"}
    weekly = _edge().to_dict() | new | {"frequency": "weekly"}
    build.write_text("".join(json.dumps(x) + "\n" for x in (old, _edge().to_dict() | new, weekly)))
    joint.write_text(json.dumps(_edge(method="pcmci").to_dict() | new) + "\n")
    hours.write_text(json.dumps({"experiment": "close", "symbol": "HG=F", "hours": []}) + "\n")
    members = [SimpleNamespace(key=k, transform="log") for k in _moved()]
    monkeypatch.setattr(gc, "graph", lambda registry: SimpleNamespace(members=members))
    monkeypatch.setattr(gc, "events", lambda store, member, as_of: member.key)
    monkeypatch.setattr(gc, "changes", lambda key, days, transform: _moved()[key])

    class Pool:  # in this process, as the worker would do it
        def __init__(self, jobs, initializer, initargs):
            initializer(*initargs)

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def map(self, work, items, chunksize):
            return map(work, items)

    monkeypatch.setattr(gc, "ProcessPoolExecutor", Pool)
    gc.main(["--build", str(build), "--pcmci", str(joint), "--store", str(tmp_path), "--closes",
             str(hours), "--until", "2026-12-11T00:00:00+00:00", "--out", str(out)])  # fmt: skip
    lines = [json.loads(x) for x in out.read_text().splitlines()]
    assert lines[0]["experiment"] == "close"
    assert (lines[-1]["edges"], lines[-1]["pcmci"], lines[-1]["refit"]) == (1, 1, 1)
    refit = {(x["window"], x["shift"]): x["kept"] for x in lines if x["experiment"] == "refit"}
    assert refit["fit", 0] == 1 and refit["after", 1] == 0
