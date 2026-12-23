"""The report of the matrix-profile study, and the ranks that its gates read (#3782)."""

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import matrix_profile_model as mp  # noqa: E402
import matrix_profile_run as mr  # noqa: E402
import matrix_profile_study as ms  # noqa: E402
import matrix_profile_stumpy as check  # noqa: E402

N = 60


def _times(n=N):
    return [f"{date(2020, 1, 1) + timedelta(days=i)}T00:00:00+00:00" for i in range(n)]


def _saved(seed=1):
    """Saved runs in which M misses the 20 worst periods, and no other gate acts."""
    free = np.random.default_rng(seed).normal(0.001, 0.01, N)
    free[20:40] = -0.02 + 0.03 * (np.arange(20) % 2)
    gated = free.copy()
    gated[20:40] = 0.0
    ranks = {k: [0.5] * N for k in ms.GATES}
    ranks["M"] = [0.95 if 20 <= i < 40 else 0.5 + i / 1000 for i in range(N)]
    ranks["V"] = [i / N for i in range(N)]
    returns = {k: free.tolist() for k in "ADOVS"} | {"M": gated.tolist()}
    base = [ms.sharpe(free.tolist(), [0.0] * N, 365.25), ms.drawdown(free.tolist())]
    return {
        "times": _times(), "bills": [0.0] * N, "returns": returns, "ranks": ranks,
        "gates": {k: {"exposure": 1.0, "random": [base] * 99} for k in ms.GATES},
        "common": {k: [base] * 4 for k in "MV"},
    }  # fmt: skip


def test_strategy_row_scores_a_gate_that_misses_the_losses():
    row = ms.strategy_row("x", _saved())
    good, idle = row["gates"]["M"], row["gates"]["O"]
    assert good["changed"] == 20 and idle["changed"] == 0
    assert good["p"] == good["p drawdown"] == pytest.approx(0.01)
    assert good["minus A"] == pytest.approx(good["gap"]) and good["gap"] > 0
    assert good["gap drawdown"] == pytest.approx(good["drawdown minus A"]) and good["gap"] > 0
    assert good["closed"]["periods"] == 20 and good["open"]["periods"] == 40
    assert good["closed"]["excess"] < 0 < good["closed"]["volatility"]
    assert idle["p"] == 1.0 and idle["closed"] == {"periods": 0, "excess": None, "volatility": None}
    assert row["common"]["M"] == [[0.0, 0.0]] * 4
    assert row["variants"]["A"] == row["variants"]["D"]
    assert math.isnan(row["novelty vs control"]["O"])  # its ranks don't vary


def test_a_gate_with_no_matched_shift_has_no_gap():
    saved = _saved()
    saved["gates"]["M"]["random"] = []
    got = ms.gate_row("M", saved)
    assert got["gap"] is None and got["gap drawdown"] is None and math.isnan(got["p"])


def test_summary_counts_the_strategies():
    out = ms.summary([ms.strategy_row(str(i), _saved(i)) for i in range(3)])
    assert out["M"]["strategies"] == 3
    assert (out["M"]["changed"], out["O"]["changed"]) == (3, 0)
    assert (out["M"]["beat random"], out["O"]["beat random"]) == (3, 0)
    assert out["M"]["beat random on drawdown"] == 3
    assert out["M"]["beat random and D"] <= out["M"]["beat D"]
    assert out["M"]["closed share"] == pytest.approx(1 / 3)
    assert out["M"]["closed"]["excess"] < out["M"]["open"]["excess"]
    assert out["O"]["closed"] is None
    assert out["M"]["common"]["sharpe"] == pytest.approx({"median": 0.0, "p": 0.2})
    assert out["M"]["common"]["drawdown"] == pytest.approx({"median": 0.0, "p": 0.2})
    assert out["O"]["minus A"]["mean"] == 0.0
    assert out["M"]["minus control"]["mean"] == pytest.approx(out["M"]["minus A"]["mean"])
    assert "minus control" not in out["V"] and "common" not in out["O"]


def test_panel_rows_weigh_each_ticker_by_its_own_past_score():
    days = [t[:10] for t in _times(40)]
    one = {
        "analog": [0.5] * 40,
        "random": [1.0] * 40,
        "past": [1.0] * 40,
        "scaled": [0.8] * 40,
        "analog scaled": [0.4] * 40,
    }
    big = {k: [100 * v for v in x] for k, x in one.items()} | {"analog": [100.0] * 40}
    scores = {"SPY 1": {"dates": days, "crps": one, "brier": one},
              "GLD 1": {"dates": days, "crps": big, "brier": big}}  # fmt: skip
    rows = ms.panel_rows(scores)
    got = {
        (r["analog"], r["score"], r["against"]): r["skill"]
        for r in rows
        if r["forecast"] == "analog"
    }
    matched = [r for r in rows if r["forecast"] == "analog scaled"]
    assert {(r["score"], r["against"]) for r in matched} == {("crps", "scaled")}
    assert matched[0]["skill"] == pytest.approx(0.5)
    assert got["SPY", "crps", "past"] == pytest.approx(0.5)
    assert got["GLD", "crps", "scaled"] == pytest.approx(-0.25)
    assert got["panel", "crps", "past"] == pytest.approx(0.25)
    assert ("panel", "brier", "scaled") not in got
    assert {r["horizon"] for r in rows} == {1}


def test_planted_cases_are_found():
    new = ms.planted_novelty(1, 8.0)
    assert new["first"] == 1.0
    assert new["later"] < 0.5  # the new state is its own match by then
    quiet = ms.planted_novelty(1, 0.0)
    assert quiet["before"] < 0.2
    assert ms.planted_analog(1, 1.0) > 0.02


def test_planted_reports_each_case(monkeypatch):
    monkeypatch.setattr(
        ms, "planted_novelty", lambda _s, jump: {"before": 0.0, "first": jump, "later": 0.0}
    )
    monkeypatch.setattr(ms, "planted_analog", lambda _s, size: size - 0.1)
    rows = ms.planted(2)
    assert [r["first"] for r in rows if r["planted"] == "novelty"] == [0.0, 2.0, 4.0, 8.0]
    assert [r["positive"] for r in rows if r["planted"] == "analog"] == [0.0, 1.0, 1.0, 1.0]


def test_the_ranks_of_both_gates_start_together():
    rng = np.random.default_rng(2)
    lines = np.column_stack([np.exp(rng.normal(3, 0.2, 600)), rng.normal(size=600)])
    pairs = np.array(mr.market_rows(lines))
    own = mr.own_ranks(rng.normal(0, 0.01, 600))
    for ranks in (pairs, own):
        assert np.isnan(ranks[: 2 * mp.FIRST]).all() and np.isfinite(ranks[2 * mp.FIRST :]).all()


def test_largest_gap_from_a_left_profile():
    x = np.random.default_rng(5).normal(size=400).cumsum()
    m = mp.WINDOW
    left = np.full(len(x), np.nan)
    for t in range(2 * m, len(x)):
        now = x[t - m + 1 : t + 1]
        left[t] = min(np.linalg.norm(x[j - m + 1 : j + 1] - now) for j in range(m - 1, t - m + 1))
    assert check.largest_gap(x, left) < 1e-8
    left[300] *= 2
    assert check.largest_gap(x, left) == pytest.approx(0.5)


def test_closed_by_year_leaves_out_the_days_with_no_rank():
    ranks = [(math.nan, math.nan), (0.95, 0.5), (0.5, 0.5), (0.99, 0.91)]
    assert ms.closed_by_year([1992, 1992, 1992, 1993], ranks) == [
        {"year": 1992, "days": 2, "M": 0.5, "V": 0.0},
        {"year": 1993, "days": 1, "M": 1.0, "V": 1.0},
    ]


def test_states_at_reads_the_rows_that_read_at_reads():
    nan = (math.nan, math.nan)
    late = [nan, (0.3, 0.4), (0.5, 0.6), (0.7, 0.8)]
    sets = [(-math.inf, np.array([1.0, 3.0]), [nan, (0.1, 0.2)]),
            (5.0, np.array([1.0, 3.0, 5.0, 6.0]), late)]  # fmt: skip
    where = mr.places([0.0, 3.0, 5.0, 9.0], sets)
    assert where == [(0, -1), (0, 1), (1, 2), (1, 3)]
    plain, moved = mr.states_at(where, sets), mr.states_at(where, sets, 1)
    np.testing.assert_array_equal(plain["M"], [math.nan, 0.1, 0.5, 0.7])
    np.testing.assert_array_equal(plain["V"], [math.nan, 0.2, 0.6, 0.8])
    np.testing.assert_array_equal(moved["M"], [math.nan, 0.1, 0.3, 0.5])


def test_saved_row_reads_a_run_or_says_why_there_is_none(tmp_path):
    (tmp_path / "good.json").write_text(json.dumps(_saved()))
    (tmp_path / "short.json").write_text('{"error": "3 periods to score"}')
    assert ms.saved_row(tmp_path / "good.json")["gates"]["M"]["changed"] == 20
    assert ms.saved_row(tmp_path / "short.json") == {
        "strategy": "short", "error": "3 periods to score"}  # fmt: skip
    assert ms.saved_row(tmp_path / "none.json") == {"strategy": "none", "error": "no run"}
