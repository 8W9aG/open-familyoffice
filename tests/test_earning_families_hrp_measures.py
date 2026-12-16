"""Tests of the measures and study of the paper on ``futures-monthly-earning-families-hrp``."""

from __future__ import annotations

import math
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import earning_families_hrp_measures as hm  # noqa: E402
import earning_families_hrp_study as study  # noqa: E402

from open_familyoffice import portfolio_weights  # noqa: E402

START = datetime(2005, 12, 1, tzinfo=UTC)
BILL = 0.0001


def _times(n):
    return [START + timedelta(days=i) for i in range(n)]


def _sleeves(n):
    rng = np.random.default_rng(3206)
    a = [BILL if i < 2 else BILL + 0.001 + 0.004 * rng.standard_normal() for i in range(n)]
    b = [BILL if i < 5 else BILL + 0.0005 + 0.01 * rng.standard_normal() for i in range(n)]
    c = [BILL if i % 7 == 0 else BILL + 0.012 * rng.standard_normal() for i in range(n)]
    return {study.BEST: a, "es": b, "pl": c}


def _record(n=120):
    times = _times(n)
    sleeves = _sleeves(n)
    bills = [BILL] * n
    port = [sum(s[i] for s in sleeves.values()) / 3 for i in range(n)]
    bench = [0.002 * math.sin(i) for i in range(n)]
    return {"series": [[t.isoformat(), r, x] for t, r, x in zip(times, port, bench, strict=True)],
            "bills": bills, "members": sleeves,
            "contributions": {study.BEST: 3.0, "es": 1.0, "pl": 1.0},
            "weights": {k: 1 / 3 for k in sleeves},
            "metrics": {"turnover": 0.01, "costs": 1.0, "dsr": 0.9},
            "checks": [{"name": "StepM", "passed": True, "reason": "rejects"}],
            "verdict": "paper trade",
            "factors": {"FF5 + momentum": {"alpha": [0.01, 0.02]}}}  # fmt: skip


def test_in_market_is_true_only_where_the_return_differs_from_the_bill_rate():
    assert hm.in_market([BILL, 0.002, BILL + 1e-13], [BILL] * 3) == [False, True, False]


def test_month_starts_keeps_the_first_date_and_each_new_month():
    times = [datetime(2026, 1, 30, tzinfo=UTC), datetime(2026, 1, 31, tzinfo=UTC),
             datetime(2026, 2, 2, tzinfo=UTC), datetime(2026, 2, 3, tzinfo=UTC),
             datetime(2027, 2, 1, tzinfo=UTC)]  # fmt: skip
    assert hm.month_starts(times) == [0, 2, 4]


def test_static_weights_match_the_harness_rules_and_refuse_an_unknown_rule():
    s = _sleeves(200)
    mat = np.column_stack([s[n] for n in s])
    for rule, fit in (
        ("hrp", portfolio_weights.hrp_weights),
        ("inverse volatility", portfolio_weights.inverse_volatility_weights),
    ):
        got = hm.static_weights(rule, s)
        assert list(got) == list(s)
        assert list(got.values()) == pytest.approx(list(fit(mat)))
        assert sum(got.values()) == pytest.approx(1.0)
    with pytest.raises(ValueError, match="no weighting rule"):
        hm.static_weights("equal", s)


def test_hrp_path_refits_each_month_from_past_returns_of_held_sleeves_only():
    n = 120
    times, s, bills = _times(n), _sleeves(n), [BILL] * n
    path = hm.hrp_path(s, bills, times, 20)
    starts = hm.month_starts(times)
    # Before the first full window, and between month starts, the weights don't change.
    assert all(path[k][i] == 0.0 for k in s for i in range(starts[1]))
    for at, end in zip(starts[1:], [*starts[2:], n], strict=True):
        held = [k for k in s if s[k][at - 1] != BILL]
        want = portfolio_weights.hrp_weights(
            np.column_stack([np.asarray(s[k][at - 20 : at]) for k in held])
        )
        for k, w in zip(held, want, strict=True):
            assert path[k][at:end] == pytest.approx([w] * (end - at))
        for k in set(s) - set(held):
            assert path[k][at:end] == [0.0] * (end - at)


def test_hrp_path_gives_zero_to_a_sleeve_that_does_not_vary_and_bills_when_none_is_held():
    n = 70
    times, bills = _times(n), [BILL] * n
    flat = [BILL + 0.001] * n
    moving = [BILL + 0.001 * ((-1) ** i) for i in range(n)]
    path = hm.hrp_path({"flat": flat, "moving": moving}, bills, times, 20)
    assert set(path["flat"]) == {0.0}
    assert path["moving"][-1] == pytest.approx(1.0)
    idle = hm.hrp_path({"idle": [BILL] * n}, bills, times, 20)
    assert set(idle["idle"]) == {0.0}


def test_applied_puts_the_unused_capital_in_bills():
    s = {"a": [0.01, 0.02], "b": [0.03, -0.01]}
    path = {"a": [0.5, 0.0], "b": [0.25, 0.0]}
    assert hm.applied(s, path, [0.001, 0.002]) == pytest.approx(
        [0.5 * 0.01 + 0.25 * 0.03 + 0.25 * 0.001, 0.002]
    )


def test_mean_weights_counts_from_start_and_needs_a_date():
    path = {"a": [1.0, 0.0, 0.5], "b": [0.0, 1.0, 0.5]}
    assert hm.mean_weights(path) == pytest.approx({"a": 0.5, "b": 0.5})
    assert hm.mean_weights(path, 1) == pytest.approx({"a": 0.25, "b": 0.75})
    with pytest.raises(ValueError, match="no date"):
        hm.mean_weights(path, 3)


def test_rows_and_first_trade_read_the_record():
    rec = _record()
    times, returns, bills, bench, sleeves = study.rows(rec)
    assert len(times) == len(returns) == len(bills) == len(bench) == 120
    assert bench[1] == pytest.approx(0.002 * math.sin(1))
    assert study.first_trade(sleeves, bills) == {study.BEST: 2, "es": 5, "pl": 1}


def test_run_lines_give_the_full_and_common_runs_and_the_starts():
    times, returns, bills, bench, sleeves = study.rows(_record())
    lines = study.run_lines(times, returns, bills, bench, sleeves, 5)
    runs = [x for x in lines if x["experiment"] == "run"]
    common = [x for x in lines if x["experiment"] == "common"]
    assert [x["run"] for x in runs] == ["portfolio", study.BEST, "es", "pl", "buy and hold"]
    assert all(x["start"] == times[5].date().isoformat() for x in common)
    year, worst = runs[0]["worst_year"]
    assert worst == min(study.fm.by_year(returns, times).values())
    starts = lines[-1]
    assert starts["first_trade"]["es"] == times[5].date().isoformat()
    assert starts["bills"] == pytest.approx((1 + BILL) ** (120 - 5) - 1)


def test_structure_lines_rebuild_the_weights_and_shares(monkeypatch):
    monkeypatch.setattr(study, "WINDOW", 20)
    rec = _record()
    times, returns, bills, _, sleeves = study.rows(rec)
    lines = study.structure_lines(times, returns, bills, sleeves, rec, 5)
    corr, rebuilt, shares, path = lines
    assert len(corr["pairs"]) == 3
    assert corr["held_together"][f"{study.BEST} | es"] == pytest.approx(1.0)
    assert rebuilt["recorded_mean_weights"] == rec["weights"]
    assert sum(rebuilt["mean_weights_full"].values()) <= 1 + 1e-9
    assert sum(shares["risk"].values()) == pytest.approx(1.0)
    assert sum(shares["return"].values()) == pytest.approx(1.0)
    assert shares["recorded_return"][study.BEST] == pytest.approx(0.6)
    assert path["columns"] == list(sleeves)
    assert [r[0][:7] for r in path["rows"]] == ["2005-12", "2006-01", "2006-02", "2006-03"]


def test_together_counts_dates_where_both_hold():
    assert study._together([0.01, BILL, 0.02, 0.03], [0.01, 0.02, BILL, 0.03],
                           [BILL] * 4) == 0.5  # fmt: skip


def test_weight_lines_give_the_curve_and_named_mixes():
    times, returns, bills, _, sleeves = study.rows(_record())
    curve, mixes = study.weight_lines(times, returns, bills, sleeves, 5)
    assert [r[0] for r in curve["rows"]] == study.WEIGHTS
    named = {r["mix"]: r for r in mixes["rows"]}
    assert list(named) == ["recorded", "equal", "inverse volatility", "hrp", "hindsight best",
                           "slots alone"]  # fmt: skip
    assert named["slots alone"]["sharpe"] == pytest.approx(curve["rows"][-1][1])
    assert named["equal"]["weights"] == {k: 1 / 3 for k in sleeves}
    assert 0.0 <= named["recorded"]["psr"] <= 1.0


def test_difference_line_compares_the_book_with_the_best_sleeve(monkeypatch):
    monkeypatch.setattr(study, "REPS", 49)
    _, returns, bills, _, sleeves = study.rows(_record())
    line = study.difference_line(returns, bills, sleeves, 5)
    assert line["reps"] == 49
    assert 0.0 <= line["p_hac"] <= 1.0
    assert 0.0 <= line["p_bootstrap"] <= 1.0
    mine = study.fm.excess(returns[5:], bills[5:])
    best = study.fm.excess(sleeves[study.BEST][5:], bills[5:])
    assert line["correlation"] == pytest.approx(study.fm.correlation(mine, best))
    assert line["delta"] == pytest.approx(study.sharpe_test.hac_test(mine, best).delta)


def test_regime_lines_count_the_years_the_book_beats_the_best_sleeve():
    times = [datetime(2006 + i // 2, 6 + i % 2, 1, tzinfo=UTC) for i in range(6)]
    book = [0.05, 0.0, -0.02, 0.0, 0.01, 0.0]
    best = [0.01, 0.0, 0.03, 0.0, -0.01, 0.0]
    (line,) = study.regime_lines(times, book, [0.0] * 6, [0.0] * 6,
                                 {study.BEST: best, "es": [0.0] * 6}, 0)  # fmt: skip
    assert [r[0] for r in line["rows"]] == [2006, 2007, 2008]
    assert line["full_years"] == 2  # the last year is not full
    assert line["book_beats_slots"] == 1
    assert line["book_losing_years"] == 1
    assert line["slots_losing_years"] == 0
    assert line["columns"][-1] == "bills"


def test_length_line_reads_the_full_and_common_sharpe_ratios():
    lines = [
        {"experiment": e, "run": r, "sharpe": s}
        for e, r, s in (
            ("run", "portfolio", 0.5),
            ("run", study.BEST, 1.0),
            ("common", "portfolio", 0.25),
            ("common", study.BEST, 2.0),
        )
    ]
    rows = study.length_line(lines)["rows"]
    assert [r[:3] for r in rows] == [
        ["portfolio", "full", 0.5],
        ["portfolio", "common", 0.25],
        [study.BEST, "full", 1.0],
        [study.BEST, "common", 2.0],
    ]
    assert rows[0][3] == pytest.approx(study.fm.years_needed(0.5))
    assert rows[0][4] == pytest.approx(study.fm.years_needed(0.25))


def test_wealth_line_starts_at_start_and_keeps_month_ends():
    times, returns, bills, _, sleeves = study.rows(_record())
    w = study.wealth_line(times, returns, bills, sleeves, 5)
    assert w["columns"] == ["portfolio", *sleeves, "bills"]
    assert [r[0] for r in w["rows"]] == ["2005-12-31", "2006-01-31", "2006-02-28",
                                         "2006-03-30"]  # fmt: skip
    assert w["rows"][-1][-1] == pytest.approx((1 + BILL) ** 115, abs=1e-5)


def test_record_line_quotes_the_metrics_checks_and_factors():
    line = study.record_line(_record())
    assert line["metrics"] == {"turnover": 0.01, "costs": 1.0}
    assert line["checks"] == {"StepM": [True, "rejects"]}
    assert line["factors"] == {"alpha": [0.01, 0.02]}
    assert study.record_line({**_record(), "factors": {}})["factors"] is None


def test_plain_writes_nan_as_none_and_other_values_as_text():
    assert study._plain(float("nan")) is None
    assert study._plain(np.float32(1.5)) == "1.5"
