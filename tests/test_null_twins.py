"""The null twins, and the fast climb that they are tested with (scripts/null_twins_*.py, #4823)."""

# Reads data: units, registry/regimes.yaml

import importlib.util
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

from open_familyoffice.pooling import climb_pool
from open_familyoffice.pooling.sleeves import Sleeve, calendar

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses read the module
    spec.loader.exec_module(module)
    return module


model = _load("null_twins_model")

RISK = 0.10 / math.sqrt(365.25)


def sleeve(seed, mean, n=600, every=1, used=0.5, first=0, sd=0.01):
    rng = np.random.default_rng(seed)
    days = tuple((date(2020, 1, 1) + timedelta(days=first + i * every)).isoformat()
                 for i in range(n))  # fmt: skip
    use = rng.uniform(0, 2 * used, n) * (rng.random(n) > 0.2)
    return Sleeve(days, tuple(np.where(use > 0, rng.normal(mean, sd, n), 0.0).tolist()),
                  tuple(use.tolist()), "candidate")  # fmt: skip


def runs():
    """Sleeves of every kind: daily, weekly, short, idle, with high use, and one that is ruined."""
    out = {f"s{i}": sleeve(i, m, used=u) for i, (m, u) in enumerate(
        [(0.002, 0.5), (0.0015, 1.5), (0.001, 0.05), (-0.001, 0.5), (0.0, 3.0)])}  # fmt: skip
    out["weekly"] = sleeve(9, 0.004, n=80, every=7)
    out["short"] = sleeve(10, 0.003, n=200, first=150)
    out["gate"] = sleeve(11, 0.002)
    out["gate@calm"] = Sleeve(out["gate"].days, *[
        tuple(x if i % 3 else 0.0 for i, x in enumerate(xs))
        for xs in (out["gate"].excess, out["gate"].exposures)], "candidate")  # fmt: skip
    return out


def a_calendar(found=None, risk=RISK):
    found = found or runs()
    return climb_pool.calendar_of(found, calendar(found.values()), risk)


# The twins


def test_a_twin_has_no_mean_and_keeps_its_days_use_and_the_size_of_each_return():
    s = sleeve(1, 0.005)
    t = model.twin(s, np.random.default_rng(0))
    x, y, used = np.array(s.excess), np.array(t.excess), np.array(s.exposures)
    assert (t.days, t.exposures, t.label) == (s.days, s.exposures, "null")
    assert (y[used == 0] == 0).all()
    centred = x[used > 0] - x[used > 0].mean()
    assert np.abs(y[used > 0]) == pytest.approx(np.abs(centred))
    turns = np.flatnonzero(np.diff(np.sign(y[used > 0] / centred)))
    assert 5 < len(turns) < 600 / model.BLOCK  # only between blocks


def test_a_twin_changes_sign_only_between_blocks():
    s = Sleeve(tuple(str(i) for i in range(100)), (1.0, 3.0) * 50, (1.0,) * 100, "x")
    signs = np.array(model.twin(s, np.random.default_rng(3), block=10).excess) / ((-1, 1) * 50)
    turns = np.flatnonzero(np.diff(signs)) + 1
    assert len(turns) > 1 and len({t % 10 for t in turns}) == 1


def test_a_sleeve_that_is_never_in_the_market_has_a_twin_of_zeros():
    s = Sleeve(("a", "b"), (0.0, 0.0), (0.0, 0.0), "x")
    assert model.twin(s, np.random.default_rng(0)).excess == (0.0, 0.0)


def test_the_twins_have_their_own_signs_and_their_seed_repeats_them():
    s = sleeve(1, 0.0)
    a, b = model.twins({"a": s, "b": s}, 0), model.twins({"b": s, "a": s}, 0)
    assert a == b and set(a) == {"a~null", "b~null"}
    assert a["a~null"].excess != a["b~null"].excess
    assert model.twins({"a": s}, 1)["a~null"] != model.twins({"a": s}, 0)["a~null"]


# The fast step


@pytest.mark.parametrize("pool", [[], ["s1"], ["s1", "weekly", "s4"]])
@pytest.mark.parametrize("budget", [0.4, 1.0, 5.0])
def test_the_paths_are_those_of_the_shared_pool(pool, budget):
    cal = a_calendar()
    g = model.grid(cal)
    left = [j for j, s in enumerate(g.ids) if s not in pool]
    returns, used = model.paths(g, [g.ids.index(s) for s in pool], left, budget)
    for c, j in enumerate(left):
        want, use = climb_pool.path(cal, [*pool, g.ids[j]], budget)
        assert returns[:, c] == pytest.approx(want, abs=1e-12)
        assert used[:, c] == pytest.approx(use, abs=1e-12)


def test_a_ruined_pool_holds_nothing_after_its_ruin():
    days = tuple((date(2020, 1, 1) + timedelta(days=i)).isoformat() for i in range(4))
    cal = a_calendar({"a": Sleeve(days, (0.1, -1.0, 0.2, 0.1), (1.0,) * 4, "x")}, risk=5.0)
    returns, used = model.paths(model.grid(cal), [], [0], 100.0)
    want, use = climb_pool.path(cal, ["a"], 100.0)
    assert returns[:, 0] == pytest.approx(want) and used[:, 0] == pytest.approx(use)
    assert returns[1, 0] == -1.0 and not returns[2:].any() and not used[2:].any()


@pytest.mark.parametrize("cap", [0.5, 1.0, 5.0])
def test_the_climb_is_that_of_the_climb_pool(cap):
    cal = a_calendar()
    want = climb_pool.climb(cal, RISK, cap, reps=40, seed=3)
    g, seen = model.grid(cal), []
    terms = model.Terms(RISK, cap, model.drawn(len(cal.days), 40, 3))
    found = model.climb(g, terms, tick=seen.append)
    assert seen == found and len(found) == len(want) > 2
    for a, b in zip(found, want, strict=True):
        assert (None if a.chosen is None else g.ids[a.chosen]) == b.chosen
        assert tuple(g.ids[j] for j in a.pool) == b.pool
        assert dict(zip((g.ids[j] for j in a.left), a.scores, strict=True)) == pytest.approx(
            {s: e.value for s, e in b.scores.items()}, abs=1e-12)  # fmt: skip
        assert [bool(x) for x in a.able] == [b.low[g.ids[j]] > 0 for j in a.left]


@pytest.mark.parametrize("top", [1, 5, 900])
def test_the_peaks_are_the_highest_use_on_the_days_of_each_draw(top, monkeypatch):
    monkeypatch.setattr(model, "TOP", top)  # with 1, many draws hold none of the top days
    use = np.round(np.random.default_rng(0).random((300, 4)), 2)  # with ties
    hit = model.drawn(300, 30, 0) > 0
    want = [[use[h, c].max() for c in range(4)] for h in hit]
    assert (model.peaks(use, hit) == np.array(want)).all()


@pytest.mark.parametrize("floor", [True, False])
def test_scoring_in_chunks_changes_no_score(floor, monkeypatch):
    cal = a_calendar()
    g, terms = model.grid(cal), model.Terms(RISK, 1.0, model.drawn(len(cal.days), 40, 0))
    left = range(1, len(g.ids))
    whole, draws = model.scored(g, [0], left, terms, floor)
    monkeypatch.setattr(model, "CHUNK", 3)
    again, drawn = model.scored(g, [0], left, terms, floor)
    assert again == pytest.approx(whole, abs=1e-15) and drawn == pytest.approx(draws, abs=1e-15)


def test_a_climb_with_no_floor_takes_any_rise_and_stops_at_its_most_members():
    cal = a_calendar()
    g, terms = model.grid(cal), model.Terms(RISK, 1.0, model.drawn(len(cal.days), 40, 0))
    free = model.climb(g, terms, floor=False)
    assert len(free) >= len(model.climb(g, terms))
    for s in free:
        assert (s.able == (s.scores > 0)).all()
    assert [s.chosen for s in model.climb(g, terms, floor=False, most=2)] == [
        s.chosen for s in free[:2]]  # fmt: skip


def test_a_climb_ends_when_no_candidate_is_left():
    cal = a_calendar({"a": sleeve(0, 0.01), "a@calm": sleeve(0, 0.01)})
    terms = model.Terms(RISK, 1.0, model.drawn(len(cal.days), 20, 0))
    assert [s.chosen for s in model.climb(model.grid(cal), terms)] == [0]


# The decoys


def test_the_decoys_are_counted_at_each_step_and_never_admitted():
    found = runs()
    days = calendar(found.values())
    real = model.grid(climb_pool.calendar_of(found, days, RISK))
    terms = model.Terms(RISK, 1.0, model.drawn(len(days), 40, 0))
    steps = model.climb(real, terms)
    good = {"a~null": sleeve(50, 0.01), "b~null": sleeve(51, -0.01)}  # one wins, and one loses
    rows = model.decoys(real, steps, model.grid(climb_pool.calendar_of(good, days, RISK)), terms)
    assert len(rows) == len(steps) and steps[-1].chosen is None
    assert all(r == {"scored": 2, "pass": 1, "beat": 1} for r in rows)
    weak = {"a~null": found["s1"]}  # it passes at the first step, below the strategy chosen
    first = model.decoys(real, steps[:1], model.grid(climb_pool.calendar_of(weak, days, RISK)),
                         terms)  # fmt: skip
    assert first == [{"scored": 1, "pass": 1, "beat": 0}]


# The study

summary = _load("null_twins_summary")
study = _load("null_twins_study")


@pytest.fixture
def inputs(monkeypatch):
    """Five sleeves on 1,900 days, two caps, 20 draws and one date for the rules."""
    monkeypatch.setattr(study, "CAPS", (1.0, 5.0))
    monkeypatch.setattr(study, "REPS", 20)
    monkeypatch.setattr(study, "START", date(2020, 1, 1))
    monkeypatch.setattr(study, "END", date(2025, 1, 31))
    monkeypatch.setattr(study, "DATES", (date(2025, 1, 1),))
    found = {f"s{i}": sleeve(i, m, n=1900) for i, m in enumerate((0.002, 0.001, 0.0005, 0, -0.001))}
    series = {r.id: None for r in study.regimes.read()}  # no test gates a run by one
    return study.Inputs(found, found, calendar(found.values()), series)


def test_the_window_keeps_the_runs_that_span_it():
    long = Sleeve(("2015-06-01", "2016-01-04", "2020-01-01"), (0.1, 0.2, 0.3), (1.0,) * 3, "x")
    late = Sleeve(("2019-01-01", "2020-01-01"), (0.1, 0.2), (1.0,) * 2, "x")
    old = Sleeve(("2014-01-01",), (0.1,), (1.0,), "x")
    kept, days = study.window({"long": long, "late": late, "old": old})
    assert set(kept) == {"long"} and days == ["2016-01-04", "2020-01-01"]


def test_the_check_finds_the_same_climb(inputs):
    (row,) = study.check(inputs)(1)
    assert row["cap"] == 5.0 and row["same"] is True and row["gap"] < 1e-9
    assert row["members"][0] == "s0"


def test_the_twins_are_candidates_with_the_real_strategies_or_alone(inputs):
    rows = study.climbs(inputs, real=True, floor=True)(0)
    assert [r["cap"] for r in rows] == [1.0, 5.0] and rows[0]["members"][0] == "s0"
    assert rows[0]["able"][0][1] >= 1  # the real strategies that pass at the first step
    alone = study.climbs(inputs, real=False, floor=False)(0)
    assert all(model.is_null(m) for r in alone for m in r["members"])
    assert all(real == 0 for r in alone for _, real in r["able"])


def test_the_decoys_leave_the_real_climb_as_it_is(inputs, monkeypatch):
    monkeypatch.setattr(study.regimes, "variants", lambda found, _, by: {
        f"{s}@calm": v for s, v in found.items()})  # fmt: skip
    plain, gated = study.decoyed(inputs, gates=False)(0), study.decoyed(inputs, gates=True)(0)
    assert [r["cap"] for r in plain] == [1.0, 5.0] and [r["cap"] for r in gated] == [1.0]
    assert not any(model.is_null(m) for r in plain + gated for m in r["members"])
    assert plain[0]["steps"][0]["scored"] == 5 and gated[0]["steps"][0]["scored"] == 10


def test_the_rules_choose_among_the_strategies_and_their_twins(inputs):
    (row,) = study.ruled(inputs)(0)
    assert row["date"] == "2025-01-01" and 0 < row["nulls"] < row["candidates"]
    assert len(row["strongest"]) == row["candidates"] and sum(row["strongest"]) == row["nulls"]
    assert row["strongest"][0] == 0 and 0 < len(row["offsetting"]) <= row["candidates"]


def test_an_arm_goes_on_where_it_stopped(tmp_path, inputs, monkeypatch):
    calls = []
    monkeypatch.setitem(study.ARMS, "only", lambda _: lambda s: calls.append(s) or [{"cap": 1}])
    study.run(tmp_path, "only", range(2), inputs)
    study.run(tmp_path, "only", range(3), inputs)
    study.run(tmp_path, "only", range(3), inputs)
    assert calls == [0, 1, 2]
    assert study.rows_of(tmp_path, "only") == [{"seed": s, "cap": 1} for s in range(3)]
    assert study.rows_of(tmp_path, "rules") == []


def test_the_summary_counts_the_nulls_at_each_step():
    rows = [{"members": ["a", "b~null"], "able": [[2, 4], [1, 1]]},
            {"members": ["a~null"], "able": [[4, 6], [0, 0]]}]  # fmt: skip
    got = summary.admitted(rows)
    assert got["share"] == pytest.approx(2 / 3) and got["steps"] == [[2, 1], [1, 1]]
    assert got["members"]["mean"] == 1.5 and got["nulls"]["any"] == 1.0
    assert got["able at the first step"] == [3.0, 5.0]
    none = summary.admitted([{"members": [], "able": [[0, 0]]}] * 2)
    assert none["share"] == 0.0 and none["steps"] == []


def test_the_summary_of_the_rules_takes_each_pool_s_first_members():
    row = {"date": "2020-01-01", "candidates": 10, "nulls": 4,
           "strongest": [0] * 5 + [1] * 5, "offsetting": [1, 0]}  # fmt: skip
    got = summary.shares([{**row, "seed": 0}, {**row, "seed": 1}])
    assert got["strongest"]["5"]["mean"] == 0.0 and got["strongest"]["10"]["mean"] == 0.5
    assert got["offsetting"]["20"]["mean"] == 0.5 and got["candidates"]["mean"] == 0.4


def test_the_command_prepares_runs_and_reports(tmp_path, inputs, monkeypatch, capsys):
    import json

    work, out = tmp_path / "work", tmp_path / "out.json"
    monkeypatch.setattr(study, "OUT", out)
    monkeypatch.setattr(study, "prepare", lambda _: inputs)
    study.main(["--work", str(work), "prepare"])
    study.main(["--work", str(work), "report"])
    assert "planted" not in json.loads(out.read_text())  # no arm has run
    for arm in ("only", "decoys", "rules"):
        study.main(["--work", str(work), "run", arm, "--seeds", "2"])
    study.main(["--work", str(work), "report", "--store", str(tmp_path / "store")])
    got = json.loads(out.read_text())
    assert set(got["only"]) == set(got["decoys"]) == {"1", "5"} and got["rules"]["seeds"] == 2
    assert got["decoys"]["1"]["steps"][0]["scored"] == 5
    assert "4 trials" in capsys.readouterr().out
    trials = study.record(tmp_path / "other", work, study.datetime.now(study.UTC))
    assert trials == 4


def test_the_inputs_come_from_the_records_and_the_shared_cache(tmp_path, monkeypatch):
    found = {"a": sleeve(0, 0.001, n=2500)}
    monkeypatch.setattr(study.sleeves, "load", lambda folder, ids: (found, ["b"]))
    monkeypatch.setattr(
        study.regimes,
        "points",
        lambda bars: study.regimes.Points((1.0, 2.0), (1.0, 2.0), (1.0, 2.0)),
    )
    monkeypatch.setattr(study, "SINCE", "2020-01-01")
    got = study.prepare(tmp_path)
    assert got.found == got.kept == found and len(got.days) == 2500
    assert set(got.series) == {r.id for r in study.regimes.read()}
