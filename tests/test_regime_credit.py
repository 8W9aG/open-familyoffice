"""The study of credit in the regime model (#4608): its model, its measures and its report."""
# Reads data: docs/analyses/regimes-for-strategies.jsonl

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import regime_credit_measures as cm  # noqa: E402
import regime_credit_model as rm  # noqa: E402
import regime_credit_report as report  # noqa: E402
import regime_credit_study as study  # noqa: E402

from open_familyoffice.evaluation import conditions  # noqa: E402


def _factors(n, seed=1):
    """Two factors that switch between a calm and a wild state every 40 periods."""
    rng = np.random.default_rng(seed)
    wild = (np.arange(n) // 40) % 2
    return rng.normal(size=(n, 2)) * (1 + 2 * wild)[:, None] + wild[:, None]


def test_the_log_space_model_is_the_plain_one_where_nothing_underflows(monkeypatch):
    monkeypatch.setattr(conditions, "FIRST", 100)
    monkeypatch.setattr(conditions, "REFIT", 40)
    monkeypatch.setattr(conditions, "ITERATIONS", 5)
    x = _factors(150)
    mine = rm.probabilities(x)
    plain = conditions.probabilities(x.tolist(), True, conditions.STATES, 100, 40)
    assert mine[:100] == [None] * 100 == plain[:100]
    assert np.allclose(np.array(mine[100:]), np.array(plain[100:]), atol=1e-8)


def test_a_jump_far_out_of_range_keeps_the_log_space_fit_finite():
    x = _factors(120)
    x[60:] += 1e4  # a density of exp(-1e8), which is 0 as a float
    model = rm.fit(x)
    assert np.isfinite(model.means).all() and np.isfinite(model.variances).all()
    assert np.allclose(np.exp(model.moves).sum(axis=1), 1)


def test_log_sum_of_nothing_is_minus_infinity():
    assert rm.log_sum(np.array([-np.inf, -np.inf])) == -np.inf
    assert rm.log_sum(np.log(np.array([1.0, 3.0]))) == pytest.approx(math.log(4))


def test_par_returns_earn_the_carry_and_lose_the_duration():
    flat = cm.par_returns(np.array([5.0, 5.0]))
    assert flat.tolist() == [0.0, pytest.approx(0.05 / 252)]
    up = cm.par_returns(np.array([5.0, 6.0]))[1]
    assert up == pytest.approx(0.05 / 252 - 0.01 * (1 - 1.025**-10) / 0.05)
    assert cm.par_returns(np.array([0.0, 1.0]))[1] == pytest.approx(-0.05, abs=1e-4)


def test_trailing_compounds_the_window_in_percent():
    out = cm.trailing(np.array([0.1, 0.1, -0.5]), 2)
    assert math.isnan(out[0])
    assert out[1:].tolist() == [pytest.approx(21.0), pytest.approx(-45.0)]


def test_by_state_reads_past_blocks_only_and_shrinks_to_their_mean():
    probs = np.array([[1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    out = cm.by_state([probs[: i + 1] for i in range(3)], np.array([1.0, 3.0, 99.0]), warm=2)
    assert np.isnan(out[:2]).all()
    assert out[2] == pytest.approx(2.0)  # state 1 has not come, so it forecasts the mean


def test_by_state_does_not_change_when_a_refit_renumbers_the_conditions():
    probs = np.array([[0.9, 0.1], [0.2, 0.8], [0.7, 0.3]])
    y = np.array([1.0, 3.0, 0.0])
    same = cm.by_state([probs[: i + 1] for i in range(3)], y, warm=2)
    swapped = cm.by_state([probs[:1], probs[:2], probs[:, ::-1]], y, warm=2)
    assert swapped[2] == pytest.approx(same[2])


def test_histories_read_every_block_from_the_model_in_force():
    first, second = np.full((4, 2), 0.1), np.full((6, 2), 0.2)
    got = rm.histories([(2, first), (4, second)], [1, 3, 5])
    assert sorted(got) == [1, 2]  # no model at the first block
    assert np.allclose(got[1], 0.1) and got[1].shape == (2, 2)
    assert np.allclose(got[2], 0.2) and got[2].shape == (3, 2)


def test_plain_refits_agree_with_the_log_space_ones_where_nothing_underflows(monkeypatch):
    monkeypatch.setattr(conditions, "FIRST", 100)
    monkeypatch.setattr(conditions, "REFIT", 40)
    monkeypatch.setattr(conditions, "ITERATIONS", 5)
    x = _factors(150).tolist()
    pairs = list(zip(rm.refits(x), rm.plain_refits(x), strict=True))
    assert [a[0] for a, _ in pairs] == [100, 140]
    assert all(np.allclose(a[1], b[1], atol=1e-8) for a, b in pairs)


def test_regressed_finds_a_line_and_the_mean_of_a_log_normal():
    x = np.arange(1.0, 9.0)[:, None]
    assert cm.regressed(x, 2 * x[:, 0] + 1, warm=4)[7] == pytest.approx(17)
    assert cm.regressed(x, np.exp(x[:, 0]), warm=4, log=True)[7] == pytest.approx(math.exp(8))


def test_qlike_is_zero_for_an_exact_forecast_and_positive_otherwise():
    assert cm.qlike(np.array([2.0, 2.0]), np.array([2.0, 1.0])).tolist() == [
        0.0, pytest.approx(1 - math.log(2))]  # fmt: skip


def test_loss_test_is_positive_when_the_new_model_is_better():
    noise = np.random.default_rng(0).normal(size=200)
    t, p = cm.loss_test(noise + 1, np.zeros(200))
    assert t > 5 and p < 1e-6
    assert cm.loss_test(np.zeros(200), noise + 1)[1] > 0.99
    assert math.isnan(cm.loss_test(np.ones(9), np.ones(9))[0])


def test_rank_p_counts_the_real_factor():
    assert cm.rank_p(1.0, [0.0, 1.0, 2.0]) == pytest.approx(3 / 4)


def test_monthly_compounds_and_leaves_out_months_with_no_period():
    times = ["2020-01-30T00:00", "2020-01-31T00:00", "2020-03-02T00:00", "2021-01-01T00:00"]
    got = cm.monthly(times, np.array([0.1, 0.1, 0.2, 9.0]), np.array([0.0, 0.01, 0.0, 0.0]),
                     {"2020-01": 0, "2020-02": 1, "2020-03": 2})  # fmt: skip
    assert got[0] == pytest.approx(0.20) and math.isnan(got[1])
    assert got[2] == pytest.approx(0.2)


def test_sharpes_skip_missing_months_and_give_bills_zero():
    x = np.array([[0.01, 0.03, np.nan], [0.0, 0.0, 0.0]])
    got = cm.sharpes(x)
    assert got[0] == pytest.approx(0.02 / np.std([0.01, 0.03], ddof=1) * math.sqrt(12))
    assert got[1] == 0


def test_drawdown_counts_a_fall_from_the_start():
    assert cm.drawdown(np.array([-0.5, 0.5])) == pytest.approx(-0.5)


def test_resampled_blocks_are_consecutive_months_round_the_end():
    index = cm.resampled(30, size=12, draws=50)
    assert index.shape == (50, 30)
    assert ((np.diff(index[:, :12], axis=1) % 30) == 1).all()


def test_gap_test_sees_a_real_gap_and_not_an_equal_one():
    rng = np.random.default_rng(2)
    base = rng.normal(0.0, 0.02, size=(4, 240))
    index = cm.resampled(240, draws=200)
    better = cm.gap_test(base + 0.01, base, index)
    assert better["gap"] > 1 and better["p"] < 0.01 and better["low"] > 0
    assert cm.gap_test(base, base, index)["p"] == 1.0
    assert cm.detectable(1.0) == pytest.approx(2.8, abs=0.01)


def test_shift_last_moves_only_the_credit_factor():
    rows = [[0, 10], [1, 11], [2, 12]]
    assert study.shift_last(rows, 1) == [[0, 12], [1, 10], [2, 11]]
    assert study.shift_last(rows, 0) == rows


def test_shifts_stay_a_year_from_the_real_series():
    got = study.shifts(2000, count=50)
    assert len(set(got)) == 50 and min(got) >= 252 and max(got) <= 2000 - 252
    assert got == study.shifts(2000, count=50)


def test_junk_lines_start_when_the_window_is_full_and_keep_the_later_time():
    first = date(2000, 1, 3)
    days = [first + timedelta(days=i) for i in range(study.WINDOW + 1)]
    known = {d: 1000.0 + i for i, d in enumerate(days)}
    lines, released = study.junk_lines(dict.fromkeys(days, 0.001), dict.fromkeys(days, 0.0), known)
    assert len(lines) == 2
    assert lines[0]["values"]["value"] == pytest.approx((1.001**study.WINDOW - 1) * 100)
    last = datetime(days[-1].year, days[-1].month, days[-1].day, tzinfo=UTC).timestamp()
    assert released[last] == known[days[-1]]


def test_the_sample_is_the_studys_strategies_that_saw_2008():
    got = study.sample()
    assert len(got) == 16
    assert "vwehx-lending-standards" in got and not any("crypto" in s for s in got)


def test_blocks_use_only_the_days_after_the_start():
    days = [date(2000, 1, d) for d in range(1, 8)]
    spy = {d: 0.01 * i for i, d in enumerate(days)}
    starts, y = report.blocks(days, spy, {days[1]: 0.5, days[3]: 9.0}, dict.fromkeys(days, 0.0), 2)
    assert starts == [days[0], days[2], days[4]]
    assert y[0].tolist() == [pytest.approx((0.01**2 + 0.02**2) * 126),
                             pytest.approx(1.01 * 1.02 - 1), pytest.approx(0.5)]  # fmt: skip


def test_forecast_rows_prefer_the_model_that_knows_the_state():
    rng = np.random.default_rng(3)
    state = (np.arange(150) // 5) % 2
    y = np.column_stack([np.where(state, 0.09, 0.01) * rng.uniform(0.8, 1.2, 150)] * 3)
    right, blind = np.eye(2)[state], np.full((150, 2), 0.5)
    raw = np.column_stack([np.full(150, 20.0) + rng.normal(size=150), rng.normal(size=150), state])
    single = {"V": blind, "P": right, "placebo-1": blind, "placebo-2": blind}
    probs = {k: [v[: i + 1] for i in range(150)] for k, v in single.items()}
    row = report.forecast_rows(y, probs, raw)[0]
    assert row["target"] == "SPY variance" and row["blocks"] == 150 - cm.WARM
    assert row["p"] < 0.01 and row["placebo p"] == pytest.approx(1 / 3)
    assert row["regression p"] < 0.01
    assert "placebo-1" not in row["loss"] and len(row["placebos"]) == 2


def test_calendar_and_within_cross_a_year():
    months = report.calendar("2007-11", "2008-02")
    assert list(months) == ["2007-11", "2007-12", "2008-01", "2008-02"]
    assert report.within(months, ("2007-12", "2008-01")).tolist() == [False, True, True, False]


def test_gap_rows_and_the_decision(monkeypatch):
    monkeypatch.setattr(cm, "DRAWS", 100)
    months = report.calendar("2005-01", "2024-12")
    base = np.random.default_rng(4).normal(0, 0.02, size=(3, len(months)))
    runs = {"A": base + 0.005}
    for k in study.VARIANTS:
        for name in ("V", "S1", "S2", "V0", "placebo-1", *(f"placebo-{i}" for i in range(2, 31))):
            runs[f"{name} {k}"] = base
        runs[f"P {k}"] = base + (0.01 if k == "B" else 0.0)
    rows = report.gap_rows(runs, months)
    b, c = rows
    assert b["P-V"]["gap"] > 0 and b["higher"] == 3 and len(b["placebos"]) == 30
    assert b["placebo p"] == pytest.approx(1 / 31) and c["placebo p"] == 1
    assert b["cycles"]["2007–2009"] == {"strategies": 3, "gap": pytest.approx(0.12)}
    assert b["cycles"]["1990–1992"] == {"strategies": 0, "gap": None}
    got = report.decision(rows)
    assert got["B"] == {"helps": True, "adopt": True}
    assert got["C"] == {"helps": False, "adopt": False}
    mix = report.mix_row(runs)
    assert mix["P-V B"]["gap"] > 0 and mix["P-V B"]["p"] < 0.05
    assert mix["P-V C"] == {"gap": 0.0, "p": 1.0}
    b["P-A"]["gap"] = -0.1
    assert report.decision(rows)["B"] == {"helps": True, "adopt": False}
