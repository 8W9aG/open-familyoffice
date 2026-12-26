"""Tests for the paper on metrics before and after a source's date (#4412)."""

import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import spearmanr

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))

import metric_trial_measures as measures  # noqa: E402
import metric_trial_ranks as ranks  # noqa: E402
import metric_trial_study as study  # noqa: E402

from open_familyoffice.costs.matching import Trade  # noqa: E402
from open_familyoffice.evaluation.runs import Run  # noqa: E402

START = datetime(2020, 1, 1, tzinfo=UTC)


def _times(n):
    return [START + timedelta(days=i) for i in range(n)]


def _run(n=100, trades=(), held=None, returns=None):
    returns = returns or [0.01 if i % 2 else -0.008 for i in range(n)]
    return Run(tuple(t.isoformat() for t in _times(n)), tuple(returns), 0.0, 0.0, tuple(trades),
               False, held=tuple(held or [{"A": 1.0}] * n), drags=(0.001,) * n)  # fmt: skip


def _record(n=100, **more):
    run = _run(n)
    series = [[t, r, 0.0] for t, r in zip(run.times, run.returns, strict=True)]
    return {"strategy": "x", "run": START.isoformat(), "series": series, "bills": [0.0] * n,
            "exposures": [1.0] * (n // 2) + [0.0] * (n - n // 2), **more}  # fmt: skip


def test_ratios_over_the_bills_are_none_when_they_have_no_value():
    assert measures.sharpe_over_bills([0.01], 252) is None
    assert measures.sharpe_over_bills([0.0, 0.0, 0.0], 252) is None
    assert measures.sortino_over_bills([0.01, 0.02], 252) is None
    assert measures.sharpe_over_bills([0.02, -0.01, 0.02, 0.01], 252) > 0
    assert measures.sortino_over_bills([0.02, -0.01, 0.02, 0.01], 252) > 0


def test_spells_end_at_an_exit_and_at_a_change_of_sign():
    held = [{"A": 1.0}, {"A": 0.5}, {"A": -1.0}, {"A": 0.0}, {"B": 1.0}]
    # A is long for 2 days, short for 1, and B is long for the last day.
    assert measures.spell_days(held, _times(5)) == pytest.approx(4 / 3)
    assert measures.spell_days([{}, {}], _times(2)) is None
    assert measures.spell_days([{"A": 1.0}], _times(1)) is None


def test_traded_share_is_of_the_wealth_as_the_day_began_and_stops_at_the_split():
    trades = [Trade("A", date(2020, 1, 1), 10.0, 5.0), Trade("A", date(2020, 1, 2), -10.0, 5.0),
              Trade("A", date(2020, 1, 3), 10.0, 5.0)]  # fmt: skip
    run = _run(3, trades, returns=[1.0, 0.0, 0.0])
    assert measures.traded_share(run, 100.0, date(2020, 1, 2)) == pytest.approx(0.5 + 0.25)
    ruined = _run(3, trades, returns=[-1.0, 0.0, 0.0])
    assert measures.traded_share(ruined, 100.0, date(2020, 1, 3)) == pytest.approx(0.5)


def test_trading_is_none_without_a_run_or_a_length():
    assert measures.trading(None, 1.0, 5, date(2020, 1, 5), 1.0) == measures.NO_TRADING
    assert measures.trading(_run(), 1.0, 5, date(2020, 1, 5), 0.0) == measures.NO_TRADING
    got = measures.trading(_run(), 1.0, 50, date(2020, 2, 19), 0.5)
    assert got["cost_drag"] == pytest.approx(0.1)
    assert got["holding_days"] == pytest.approx(50)
    assert got["turnover"] == 0.0


def test_sides_read_only_their_own_periods():
    record = _record()
    got = measures.sides(record, date(2020, 2, 19), _run(), 1.0)
    assert got["split"] == "2020-02-19"
    assert got["metrics"]["time_in_market"] == 1.0  # the empty periods all come after the split
    assert got["raw_sharpe"] == pytest.approx(got["metrics"]["sharpe"])  # the bills are 0
    assert got["gross_sharpe_after"] > got["after"]["sharpe"]
    later = json.loads(json.dumps(record))
    for row in later["series"][50:]:
        row[1] = -row[1]
    changed = measures.sides(later, date(2020, 2, 19), None, 0.0)
    assert changed["metrics"]["drawdown"] == got["metrics"]["drawdown"]
    assert changed["after"]["sharpe"] == pytest.approx(-got["after"]["sharpe"])
    assert changed["gross_sharpe_after"] is None


def test_sides_need_enough_periods_and_a_ratio_on_each_side():
    assert measures.sides(_record(), date(2020, 1, 10), None, 0.0) is None
    flat = _record()
    for row in flat["series"][:50]:
        row[1] = 0.0
    assert measures.sides(flat, date(2020, 2, 19), None, 0.0) is None


def test_simulation_refuses_a_missing_run_and_one_of_other_periods(monkeypatch):
    record = _record()
    cached = {"run": None}
    monkeypatch.setattr(measures.simulated, "load", lambda *_: cached["run"])
    assert measures.simulation(record) == (None, 0.0)
    for n, found in ((100, True), (99, False)):
        cached["run"] = SimpleNamespace(simulated=SimpleNamespace(run=_run(n)),
                                        settings=SimpleNamespace(capital=5.0))  # fmt: skip
        run, capital = measures.simulation(record)
        assert (run is not None, capital) == (found, 5.0 if found else 0.0)


def test_measure_keeps_only_a_record_that_can_be_split(tmp_path, monkeypatch):
    monkeypatch.setattr(measures.simulated, "load", lambda *_: None)
    unit = {"id": "x", "family": "f", "market": "fx", "horizon": "daily",
            "published": "2020-03-01"}  # fmt: skip
    path = tmp_path / "x.json"
    assert measures.measure(unit, tmp_path) is None  # no record
    for found in (None, {"too short": True}, {"too short": False, "split": "2020-01-05"}):
        path.write_text(json.dumps(_record(**{measures.SECTION: found})))
        assert measures.measure(unit, tmp_path) is None
    end = {"too short": False, "split": "2020-02-19", "at": "sample end"}
    path.write_text(json.dumps(_record(**{measures.SECTION: end})))
    got = measures.measure(unit, tmp_path)
    assert (got["family"], got["simulated"]) == ("f", False)
    assert (got["split"], got["publication"]["split"]) == ("2020-02-19", "2020-03-01")
    assert measures.measure({**unit, "published": None}, tmp_path)["publication"] is None
    path.write_text(json.dumps(_record(**{measures.SECTION: {**end, "at": "publication"}})))
    assert measures.measure(unit, tmp_path)["publication"]["split"] == "2020-02-19"


def _units(n=240, seed=1, link=0.0):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        metrics = {m: float(rng.normal(1.0)) for m in ranks.METRICS}
        after = {"sharpe": float(link * metrics["sharpe"] + rng.normal()),
                 "drawdown": float(rng.uniform())}  # fmt: skip
        out.append({"market": f"m{i % 6}", "horizon": f"h{i % 5}", "family": f"f{i // 2}",
                    "metrics": metrics, "after": after, "raw_sharpe": metrics["sharpe"] + 1,
                    "gross_sharpe_after": after["sharpe"] + 1 if i else None,
                    "years_before": 2.0 + i % 3, "years_after": 5.0, "simulated": True,
                    "at": "publication",
                    "publication": {"after": after} if i else None})  # fmt: skip
    return out


def test_correlations_are_spearman_s_with_each_side_turned_to_high_is_good():
    units = _units()
    units[3]["metrics"]["turnover"] = None
    got = ranks.correlations(ranks.table(units))
    for k, metric in enumerate(ranks.METRICS):
        kept = [u for u in units if u["metrics"][metric] is not None]
        for j, outcome in enumerate(ranks.OUTCOMES):
            want = spearmanr([u["metrics"][metric] for u in kept],
                             [u["after"][outcome] for u in kept])[0]  # fmt: skip
            assert got[k, j] == pytest.approx(
                want * ranks.METRICS[metric] * ranks.OUTCOMES[outcome]
            )


def test_ranks_inside_markets_ignore_a_gap_between_markets():
    units = _units()
    for u in units:
        shift = 50.0 * int(u["market"][1:])
        u["metrics"]["sharpe"] += shift
        u["after"]["sharpe"] += shift
    t = ranks.table(units)
    assert ranks.correlations(t)[0, 0] > 0.9
    assert abs(ranks.correlations(t, within=True)[0, 0]) < 0.25


def test_ranks_inside_markets_leave_out_small_and_flat_markets():
    units = _units(48)
    small = ranks.table(units[: ranks.LEAST * 6 - 6])
    assert np.isnan(ranks.correlations(small, within=True)).all()
    for u in units:
        if u["market"] == "m0":
            u["metrics"]["time_in_market"] = 1.0
    rows, _ = ranks.products(ranks.table(units), 3, within=True)
    assert len(rows) == 40


def test_group_shares_average_to_the_correlation():
    t = ranks.table(_units(link=0.5))
    got = ranks.shares(t, 0)
    assert got.shape == (7, 30)
    assert got.mean(axis=1) == pytest.approx(ranks.correlations(t)[:, 0])


def test_adjusted_p_values_find_a_planted_link_on_either_side_and_no_other():
    for link in (1.5, -1.5):
        p = ranks.adjusted(ranks.shares(ranks.table(_units(link=link)), 0), reps=499)
        assert p[0] <= 0.05
        assert min(p[1:]) > 0.05
    # The p-value is the least level at which StepM rejects.
    rows = ranks.shares(ranks.table(_units(link=0.25)), 0)
    both = np.vstack([rows, -rows]).tolist()
    p = ranks.adjusted(rows, reps=499)[0]
    zero = [0.0] * rows.shape[1]
    at, under = (ranks.stepm(both, zero, x, 1, 0, reps=499, seed=ranks.SEED)
                 for x in (p, p - 0.001))  # fmt: skip
    assert 0 in at and 0 not in under


def test_intervals_hold_the_correlation_and_the_screen_s_difference():
    t = ranks.table(_units(link=1.0))
    low, high = ranks.intervals(t, reps=200)
    point = ranks.three(t)
    assert low.shape == (3, 7, 2)
    assert low[0, 0, 0] < point[0, 0, 0] < high[0, 0, 0]
    assert low[0, 0, 0] > 0
    assert point[2] == pytest.approx(point[1] - point[0])


def test_a_group_s_part_of_the_variance():
    group = np.repeat(np.arange(50), 20)
    rng = np.random.default_rng(0)
    noise = rng.normal(size=1000)
    assert ranks.group_part(noise, group) < 0.05
    shared = rng.normal(size=50)[group]
    assert ranks.group_part(shared + noise, group) == pytest.approx(0.5, abs=0.12)


def test_the_checks_choose_their_strategies():
    units = _units(9)
    assert len(study.at_publication(units)) == 8
    assert {u["years_before"] for u in study.long_splits(units)} == {3.0, 4.0}
    gross = study.before_costs(units)
    assert len(gross) == 8
    assert study.with_costs(units) == units[1:]
    assert gross[0]["after"]["sharpe"] == pytest.approx(units[1]["after"]["sharpe"] + 1)
    assert gross[0]["after"]["drawdown"] == units[1]["after"]["drawdown"]
    assert ranks.table(units, screen="raw_sharpe").passed.sum() >= ranks.table(units).passed.sum()


def test_fifths_rise_with_a_planted_link():
    lines = study.fifths(_units(link=2.0))
    first = next(x for x in lines if x["pool"] == "all" and x["metric"] == "sharpe")
    assert first["median_after"] == sorted(first["median_after"])


def test_cuts_leave_out_the_weakest_strategies():
    units = _units(60)
    every, some, fewer = study.cuts(units)
    assert every["units"] == 60
    assert fewer["units"] == sum(u["metrics"]["sharpe"] >= 0 for u in units) < some["units"]
    before, after = ([u[side]["sharpe"] for u in units] for side in ("metrics", "after"))
    assert every["sharpe_r2"] == pytest.approx(np.corrcoef(before, after)[0, 1] ** 2)
    assert every["sharpe_rho"] == pytest.approx(spearmanr(before, after)[0])
    want = spearmanr([u["metrics"]["drawdown"] for u in units], after)[0]
    assert every["drawdown_rho"] == pytest.approx(-want)


def test_calibration_counts_the_nulls_that_stepm_rejects(monkeypatch):
    answers = iter([[], [1], [], [2, 3]])
    monkeypatch.setattr(study, "stepm", lambda *_a, **_k: next(answers))
    got = study.calibration(_units(), "all", nulls=4, reps=2)
    assert (got["rejected"], got["nulls"], got["pool"]) == (0.5, 4, "all")
    monkeypatch.undo()
    assert 0 <= study.calibration(_units(), "screen", nulls=2, reps=19)["rejected"] <= 1


def _verdict_lines(main, other, within):
    out = []
    for pool in ("all", "screen"):
        for outcome in ranks.OUTCOMES:
            for metric in ranks.METRICS:
                key = {"pool": pool, "outcome": outcome, "metric": metric}
                for check, grouping in (*(("main", g) for g in ranks.GROUPINGS),
                                        ("within market", ranks.MAIN)):  # fmt: skip
                    row = {"rho": 0.3, "low": 0.1, "high": 0.5, "p_adjusted": 0.01}
                    if check == "within market":
                        row |= within
                    else:
                        row |= main if grouping == ranks.MAIN else other
                    out.append({"check": check, "grouping": grouping, **key, **row})
    return out


@pytest.mark.parametrize(("main", "other", "within", "holds"), [
    ({}, {}, {}, True),
    ({"p_adjusted": 0.06}, {}, {}, False),
    ({}, {"low": -0.1}, {}, False),
    ({}, {}, {"rho": -0.1}, False),
])  # fmt: skip
def test_a_metric_holds_up_only_when_every_part_of_the_rule_does(main, other, within, holds):
    got = study.verdicts(_verdict_lines(main, other, within))
    assert len(got) == 28
    assert {x["holds"] for x in got} == {holds}


def test_run_gives_json_lines_for_every_check():
    lines = study.run(_units(), jobs=2, reps=19, nulls=2)
    json.dumps(lines)
    counts = [x["experiment"] for x in lines]
    assert (counts.count("sample"), counts.count("calibration")) == (1, 2)
    assert counts.count("correlation") == 9 * 3 * 2 * 7
    assert lines[0]["all"]["units"] == 240
    assert all(x["p_adjusted"] is None for x in lines
               if x["experiment"] == "correlation" and x["check"] == "within market")  # fmt: skip


def test_the_catalogue_reads_each_strategy_that_is_not_passive(monkeypatch):
    dated = SimpleNamespace(published=date(2020, 3, 1))
    strategies = [SimpleNamespace(id="a", family=None, horizon="daily", source=dated),
                  SimpleNamespace(id="b", family="a", horizon="weekly", source=None)]  # fmt: skip
    monkeypatch.setattr(measures, "researched", lambda _: strategies)
    monkeypatch.setattr(measures, "markets_of", lambda _, s: {"fx", "bonds"})
    assert measures.catalogue(None) == [
        {"id": "a", "family": "a", "market": "bonds+fx", "horizon": "daily",
         "published": "2020-03-01"},
        {"id": "b", "family": "a", "market": "bonds+fx", "horizon": "weekly",
         "published": None}]  # fmt: skip


class _Inline:
    """A process pool that runs each task at once, in this process."""

    def __init__(self, _jobs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def map(self, work, items, chunksize):
        assert chunksize > 0
        return map(work, items)

    def submit(self, work, *args):
        return SimpleNamespace(result=lambda: work(*args))


def test_the_scripts_write_a_line_for_each_strategy_and_each_result(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["metric_trial_measures.py", "--jobs", "1"])
    monkeypatch.setattr(measures, "PAPER", tmp_path / "paper")
    monkeypatch.setattr(measures, "MEASURES", tmp_path / "paper" / "results-units.jsonl")
    monkeypatch.setattr(measures.units, "load", lambda: None)
    units = _units()
    monkeypatch.setattr(measures, "catalogue", lambda _: [*units, None])
    monkeypatch.setattr(measures, "measure", lambda u: u)  # None: no record that can be split
    monkeypatch.setattr(measures, "ProcessPoolExecutor", _Inline)
    measures.main()
    assert "240 strategies, 240 with a simulation" in capsys.readouterr().out
    monkeypatch.setattr(study, "PAPER", tmp_path / "paper")
    monkeypatch.setattr(study, "UNITS", measures.MEASURES)
    monkeypatch.setattr(study, "ProcessPoolExecutor", _Inline)
    run = study.run
    monkeypatch.setattr(study, "run", lambda found: run(found, reps=9, nulls=1))
    study.main()
    lines = [json.loads(x) for x in (tmp_path / "paper" / "results.jsonl").read_text().splitlines()]
    assert lines[0]["all"]["units"] == 240
    tested = [x for x in lines if x["experiment"] == "correlation" and x["pool"] == "difference"]
    assert tested
    assert {x["p_adjusted"] for x in tested} == {None}
