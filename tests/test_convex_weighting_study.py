"""The study of portfolio weightings (scripts/convex_weighting_study.py, #3784)."""

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import convex_weighting_model as cm
import convex_weighting_study as cs

from open_familyoffice import portfolio_weights as pw


def test_by_day_compounds_the_periods_of_a_day_and_takes_off_the_bills():
    times = ["2024-01-01T10:00", "2024-01-01T11:00", "2024-01-02T10:00"]
    days, excess = cm.by_day(times, {"a": [0.1, 0.1, 0.0], "b": [0.01, 0.0, 5e-7]}, [0.01, 0, 0])
    assert days == ("2024-01-01", "2024-01-02")
    assert excess[0] == pytest.approx([0.2, 0.0])
    assert excess[1].tolist() == [0.0, 0.0]  # a rounding of the record is not a return


def record(folder, name, members, days=3, kind="portfolio"):
    times = [f"2024-01-{d + 1:02}T00:00" for d in range(days)]
    (folder / f"{name}.json").write_text(json.dumps({
        kind: name, "members": {m: [0.01] * days for m in members}, "bills": [0.0] * days,
        "series": [[t, 0, 0] for t in times]}))  # fmt: skip


def test_read_books_keeps_one_portfolio_for_each_set_of_strategies(tmp_path):
    record(tmp_path, "b", ["y", "x"])
    record(tmp_path, "a", ["x", "y"])
    record(tmp_path, "one", ["x"])
    record(tmp_path, "s", ["x", "z"], kind="strategy")
    books = cm.read_books(tmp_path)
    assert [b.id for b in books] == ["a"]
    assert books[0].excess.shape == (3, 2)


def test_once_computes_each_window_once():
    calls = []
    solve = cm.once(lambda past: calls.append(1) or past.sum(axis=0))
    assert solve(np.ones((2, 2))).tolist() == [2.0, 2.0]
    assert solve(np.ones((2, 2))).tolist() == [2.0, 2.0]
    assert solve(np.zeros((2, 2))).tolist() == [0.0, 0.0]
    assert len(calls) == 2


def test_buffered_keeps_the_held_weights_only_inside_the_band():
    past = np.ones((3, 2))
    near, far = np.array([0.6, 0.4]), np.array([0.7, 0.3])
    assert cm.buffered(past, near, fit=lambda p: np.full(2, 0.5)) is near
    assert cm.buffered(past, far, fit=lambda p: np.full(2, 0.5)).tolist() == [0.5, 0.5]


def test_shrunk_means_lie_between_the_sample_means_and_the_minimum_variance_mean():
    past = np.random.default_rng(1).normal([0.001, 0.0, -0.001], 0.01, (252, 3))
    cov = pw.ledoit_wolf_cc(past)
    inverse = np.linalg.inv(cov)
    mean = past.mean(axis=0)
    target = inverse.sum(axis=0) @ mean / inverse.sum()
    share = 5 / (5 + 252 * (mean - target) @ inverse @ (mean - target))
    assert 0 < share < 1
    assert cm.shrunk_means(past, cov) == pytest.approx(share * target + (1 - share) * mean)


def test_convex_gives_free_first_weights_then_charges_a_trade():
    past = np.random.default_rng(2).normal(0, [0.01, 0.03], (252, 2))
    make = {"cost": 0.001, "spread_of": pw.ledoit_wolf_cc}
    first = cm.convex(past, np.zeros(2), **make)
    assert first == pytest.approx(pw.shrunk_min_variance_weights(past), abs=1e-6)
    held = np.array([0.6, 0.4])
    assert held[0] <= cm.convex(past, held, **make)[0] < first[0]
    assert cm.convex(past, np.zeros(2), cap=1.5, **make).tolist() == pytest.approx([0.75, 0.25])
    rising = past + [0.0, 0.02]
    assert cm.convex(rising, np.zeros(2), views=True, **make)[1] > 0.5


def test_moving_marks_a_strategy_whose_returns_vary_in_the_window(monkeypatch):
    monkeypatch.setattr(cm, "WINDOW", 3)
    rng = np.random.default_rng(3)
    excess = np.where(rng.random((60, 3)) < 0.7, 0.0, 0.01)
    flags = cm.moving(excess)
    assert not flags[:3].any()
    for day in range(3, 60):
        assert flags[day].tolist() == (np.ptp(excess[day - 3 : day], axis=0) > 0).tolist()


def test_first_day_needs_two_active_strategies():
    assert cm.first_day(np.array([[True, False], [True, True], [True, True]])) == 1
    assert cm.first_day(np.array([[True, False], [False, True]])) is None


def test_follow_reads_only_the_past_drifts_and_counts_the_trades(monkeypatch):
    monkeypatch.setattr(cm, "WINDOW", 2)
    excess = np.array([[0.0, 0.0], [0.1, 0.1], [0.5, 0.0], [0.0, 0.0], [0.0, 0.2]])
    seen = []

    def rule(past, held):
        seen.append((past.copy(), held.copy()))
        return np.array([0.5, 0.5])[: past.shape[1]] / (0.5 * past.shape[1])

    due = np.array([True, True, True, False, True])
    run = cm.follow(excess, cm.moving(excess), due, 2, rule)
    assert seen[0][0].tolist() == excess[:2].tolist()
    assert run.gross == pytest.approx([0.25, 0.0, 0.0])
    # On the last day only the first strategy varied in the window, so it takes all the weight.
    assert len(seen) == 2 and seen[1][1] == pytest.approx([0.6])
    assert run.traded == pytest.approx([0.0, 0.0, 0.8])


def test_follow_holds_equal_weights_when_no_strategy_is_active(monkeypatch):
    monkeypatch.setattr(cm, "WINDOW", 2)
    excess = np.array([[0.0, 0.0], [0.0, 0.0], [0.2, 0.0]])
    run = cm.follow(excess, cm.moving(excess), np.full(3, True), 2, lambda p, h: 1 / 0)
    assert run.gross == pytest.approx([0.1])
    run = cm.follow(excess, cm.moving(excess), np.full(3, True), 2, cm.equal)
    assert run.gross == pytest.approx([0.1])


def test_measured_charges_the_trades():
    run = cm.Run(np.array([0.01, -0.02, 0.03]), np.array([0.0, 1.0, 0.0]))
    m = cm.measured(run, 0.01, 0.5)
    net = np.array([0.01, -0.03, 0.03])
    assert m["sharpe"] == pytest.approx(net.mean() / net.std() * math.sqrt(6))
    assert m["volatility"] == pytest.approx(net.std() * math.sqrt(6))
    assert m["drawdown"] == pytest.approx(0.03)
    assert (m["turnover"], m["cost"]) == (2.0, 0.02)


def test_slack_finds_a_solver_that_stops_early(monkeypatch):
    monkeypatch.setattr(cm, "WINDOW", 50)
    excess = np.random.default_rng(4).normal(0, [0.01, 0.01], (56, 2))
    flags = cm.moving(excess)
    good = cm.slack(excess, flags, 50, pw.shrunk_min_variance_weights, pw.ledoit_wolf_cc)
    assert good["largest"] < 1e-6 and good["above_1pct"] == 0
    bad = cm.slack(excess, flags, 50, lambda p: np.array([1.0, 0.0]), pw.ledoit_wolf_cc)
    assert bad["largest"] > 0.5 and bad["above_1pct"] == 1
    none = cm.slack(excess, np.zeros_like(flags), 50, pw.hrp_weights, pw.ledoit_wolf_cc)
    assert none == {"largest": 0.0, "above_1pct": 0.0}


def test_market_of_groups_the_portfolios():
    names = ("fx-carry", "kalshi-daily", "prediction-hourly", "inverse-volatility")
    assert [cs.market_of(n) for n in names] == ["fx", "prediction", "prediction", "mixed"]


def test_compared_gives_each_market_one_vote():
    found = cs.compared({"fx-a": 1.0, "fx-b": 3.0, "bonds-a": 4.0, "bonds-b": -4.0})
    assert found["by_market"] == {"bonds": 0.0, "fx": 2.0}
    assert (found["mean"], found["median"], found["gains"]) == (1.0, 2.0, 0.75)
    assert found["t"] == pytest.approx(1.0)
    assert cs.compared({"fx-a": 1.0})["t"] == 0.0


def test_study_and_summary_run_every_rule_on_a_book(monkeypatch):
    monkeypatch.setattr(cm, "WINDOW", 20)
    days = tuple(str(np.datetime64("2024-01-01") + i) for i in range(70))
    excess = np.random.default_rng(5).normal(0.001, [0.01, 0.02], (70, 2))
    assert cs.study(cm.Book("fx-flat", days, np.zeros((70, 2)))) == []
    lines = cs.study(cm.Book("fx-a", days, excess))
    assert lines[-1]["rule"] == "solver"
    runs = {(x["rebalance"], x["rule"], x["cost_rate"], x["factor"]) for x in lines[:-1]}
    assert len(runs) == len(lines) - 1 == 2 * (6 * 3 + 3 + 4)
    [packed] = cs.packed(lines)
    main = packed["daily"]
    assert packed["solver"].keys() == {"largest", "above_1pct"}
    assert packed["monthly"].keys() == main.keys() == {rule for _, rule, _, _ in runs}
    assert main["min_variance_cost"]["turnover"] < main["shrunk_min_variance"]["turnover"]
    # A cost of nothing gives the registry's own minimum variance.
    exact, registry = main["min_variance_exact"], main["shrunk_min_variance"]
    assert exact["sharpe"] == pytest.approx(registry["sharpe"], abs=1e-4)
    out = cs.summary(lines)
    assert len(out) == len(runs)
    mine = next(x for x in out if x["summary"] == "hrp" and x["cost_rate"] == cs.COST)
    gap = main["hrp"]["sharpe"] - main["equal"]["sharpe"]
    assert mine["over_equal"]["mean"] == pytest.approx(gap)
    assert "over_equal" not in next(x for x in out if x["summary"] == "equal")


def test_main_writes_the_summaries_the_main_runs_and_the_solver_checks(tmp_path, monkeypatch):
    record(tmp_path, "fx-a", ["x", "y"])
    span = {"strategies": 2, "start": "2024-01-01", "end": "2024-01-03"}
    lines = [{"portfolio": "fx-a", "rule": "solver", "largest": 0.123456789, "above_1pct": 0.0,
              **span},
             *({"portfolio": "fx-a", "rebalance": "daily", "rule": rule, "cost_rate": cost,
                "factor": 1.0, **span, **dict.fromkeys(cs.MEASURES, 1.0)}
               for rule in ("equal", "inverse_volatility", "shrunk_min_variance")
               for cost in cs.COSTS)]  # fmt: skip

    class Done:
        def __init__(self, _jobs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def submit(self, fn, book):
            assert (fn, book.id) == (cs.study, "fx-a")
            return self

        def result(self):
            return lines

    monkeypatch.setattr(cs, "ProcessPoolExecutor", Done)
    monkeypatch.setattr(cs, "as_completed", list)
    out = tmp_path / "out" / "x.jsonl"
    out.parent.mkdir()
    cs.main(["--records", str(tmp_path), "--out", str(out)])
    wrote = [json.loads(x) for x in out.read_text().splitlines()]
    assert [x["summary"] for x in wrote[:-1]].count("equal") == 3  # one a cost
    assert wrote[-1]["portfolio"] == "fx-a" and wrote[-1]["solver"]["largest"] == 0.12346
    assert wrote[-1]["daily"]["equal"] == dict.fromkeys(cs.MEASURES, 1.0)
