"""Tests of the measures and study of the paper on ``sports-weekly-afl-credit-dollar-hrp``."""

# Reads data: papers/sports-weekly-afl-credit-dollar-hrp

from __future__ import annotations

import json
import math
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import afl_credit_dollar_measures as am  # noqa: E402
import afl_credit_dollar_records as records  # noqa: E402
import afl_credit_dollar_study as study  # noqa: E402

from open_familyoffice import portfolio_weights  # noqa: E402
from open_familyoffice.evaluation.stats import metrics  # noqa: E402

BILL = 0.0001
DAY = timedelta(days=1)
WINDOW = 20


def _times(n, start=datetime(2012, 1, 2, 4, tzinfo=UTC)):
    return [start + i * DAY for i in range(n)]


def _noise(n, scale, seed, idle=()):
    rng = np.random.default_rng(seed)
    draws = BILL + 0.0004 + scale * rng.standard_normal(n)
    return [BILL if any(a <= i < b for a, b in idle) else float(x) for i, x in enumerate(draws)]


def _sleeves(n):
    """Four sleeves at work on every date, except that credit waits in bills for a while."""
    return {study.LUCK: _noise(n, 0.012, 1), study.RATING: _noise(n, 0.015, 2),
            study.DOLLAR: _noise(n, 0.006, 3),
            study.CREDIT: _noise(n, 0.003, 4, idle=((200, 260),))}  # fmt: skip


@pytest.fixture
def small(monkeypatch):
    """The study's inputs on a short calendar, with a short window."""
    monkeypatch.setattr(study, "WINDOW", WINDOW)
    monkeypatch.setattr(study, "LEAST", 10)
    monkeypatch.setattr(study, "REPS", 49)
    monkeypatch.setattr(study, "COMMON", datetime(2012, 6, 1, tzinfo=UTC))
    n = 420
    return _times(n), [BILL] * n, _sleeves(n)


def test_own_dates_reads_a_zero_as_not_the_sleeves_unless_its_hour_is_there():
    times = [datetime(2020, 1, 1, h, tzinfo=UTC) for h in (0, 4, 5)]
    assert am.own_dates([0.0, 0.0, 0.01], times) == [False, False, True]
    assert am.own_dates([0.0, 0.0, 0.01], times, (4, 5)) == [False, True, True]


def test_own_excess_takes_the_bills_since_the_sleeves_last_date():
    own = [True, False, True, True]
    got = am.own_excess([0.01, 0.0, 0.02, 0.001], [0.001] * 4, own)
    assert got == pytest.approx([0.009, 0.0, 0.02 - (1.001**2 - 1), 0.0])
    assert got[3] == 0.0  # the sleeve earned the bill rate: exactly no position


def test_windowed_is_the_harness_rule_on_past_rows_only():
    ex = {n: [x - BILL for x in s] for n, s in _sleeves(60).items()}
    rule = am.windowed("hrp", ex, WINDOW)
    assert rule(WINDOW - 1) == dict.fromkeys(ex, 0.25)
    want = portfolio_weights.hrp_weights(np.column_stack([x[10:30] for x in ex.values()]))
    assert list(rule(30).values()) == pytest.approx(list(want))


def test_inverse_variance_has_the_harness_fallbacks():
    ex = {"a": [0.01, -0.01] * 5, "b": [0.02, -0.02] * 5, "idle": [0.0] * 10}
    rule = am.inverse_variance(ex, 4)
    assert rule(3) == dict.fromkeys(ex, 1 / 3)
    assert rule(8) == pytest.approx({"a": 0.8, "b": 0.2, "idle": 0.0})
    assert am.inverse_variance({"x": [0.0] * 9, "y": [0.0] * 9}, 4)(8) == {"x": 0.5, "y": 0.5}


def test_at_work_keeps_an_idle_sleeves_place_and_waits_for_a_new_one():
    ex = {"a": [0.01, -0.01] * 4 + [0.0] * 8, "b": [0.02, -0.02] * 8, "new": [0.0] * 14 + [0.1] * 2}
    work = {n: [x != 0.0 for x in xs] for n, xs in ex.items()}
    rule = am.at_work(ex, work, {"a": 100.0, "b": 100.0, "new": 100.0}, last=4, least=4)
    assert rule(2) == dict.fromkeys(ex, 1 / 3)
    assert rule(16) == pytest.approx({"a": 0.8, "b": 0.2, "new": 0.0})
    halved = am.at_work(ex, work, {"a": 400.0, "b": 100.0, "new": 1.0}, last=4, least=4)
    assert halved(16) == pytest.approx({"a": 0.5, "b": 0.5, "new": 0.0})
    # Two dates at work with no move count, so the variance of "a" halves.
    still = am.at_work(ex, work | {"a": [i < 10 for i in range(16)]},
                       {"a": 100.0, "b": 100.0, "new": 1.0}, last=4, least=4)  # fmt: skip
    assert still(16) == pytest.approx({"a": 8 / 9, "b": 1 / 9, "new": 0.0})


def test_at_work_dates_keep_a_fund_day_with_no_move_and_count_a_betting_sleeves_dates():
    times = [datetime(2013, 6, 27 + d, 4, tzinfo=UTC) for d in range(4)]
    times += [datetime(2013, 7, 1 + d, 4, tzinfo=UTC) for d in range(4)]
    ex = {study.CREDIT: [0.01, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
          study.LUCK: [0.0, 0.02, 0.0, -0.01, 0.0, 0.0, 0.0, 0.0]}  # fmt: skip
    credit = [True, True, False, True, True, True, True, True]
    working, rates = study.at_work_dates(ex, credit, ["2013Q3"], times)
    assert working[study.CREDIT] == [True, True, False, True, False, False, False, False]
    assert working[study.LUCK] == [False, True, False, True, False, False, False, False]
    assert rates == {study.CREDIT: 252.0,
                     study.LUCK: pytest.approx(2 / study.fm.span_years(times))}  # fmt: skip


def test_replay_drifts_between_weekly_rebalances():
    times = [datetime(2024, 1, d, tzinfo=UTC) for d in (1, 2, 8)]  # two ISO weeks
    seen = []

    def rule(i):
        seen.append(i)
        return {"a": 0.5, "b": 0.5}

    got = am.replay({"a": [0.1, 0.0, 0.02], "b": [0.0, 0.1, 0.04]}, times, rule)
    assert seen == got.rebalances == [0, 2]
    assert got.path["a"] == pytest.approx([0.5, 1.1 / 2.1, 0.5])
    assert got.returns == pytest.approx([0.05, 0.1 * 1 / 2.1, 0.03])


def test_zero_spells_join_neighbouring_weeks_and_skip_the_warm_up():
    path = [0.0, 0.0, 0.5, 0.5, 0.0, 0.0, 0.0, 0.4, 0.0]
    assert am.zero_spells(path, [0, 2, 4, 6, 7, 8], 1) == [[4, 7, 2], [8, 9, 1]]


def test_parts_sum_to_the_books_excess_return():
    path = {"a": [0.25, 0.5], "b": [0.75, 0.5]}
    sleeves = {"a": [0.02, 0.01], "b": [0.0, 0.03]}
    got = am.parts(path, sleeves, [0.001, 0.001], [0, 1])
    assert got == pytest.approx({"a": 0.25 * 0.019 + 0.5 * 0.009, "b": -0.75 * 0.001 + 0.5 * 0.029})


def test_monthly_compounds_and_its_sharpe_is_over_the_bills():
    times = [datetime(2024, m, d, tzinfo=UTC) for m, d in ((1, 1), (1, 2), (2, 1), (3, 1))]
    returns = [0.1, 0.1, 0.02, -0.01]
    assert am.monthly(returns, times) == pytest.approx([0.21, 0.02, -0.01])
    x = [0.21 - 0.002001, 0.02 - 0.001, -0.01 - 0.001]
    want = statistics.fmean(x) / statistics.stdev(x) * math.sqrt(12)
    assert am.monthly_sharpe(returns, [0.001] * 4, times) == pytest.approx(want)


def test_replays_leave_each_sleeve_out_in_turn(small):
    times, bills, sleeves = small
    runs = study.replays(times, bills, sleeves)
    assert set(runs) == {"hrp", "inverse variance", "at work", *(f"without {n}" for n in sleeves)}
    for n in sleeves:
        assert n not in runs[f"without {n}"].path
    for run in runs.values():
        sums = [sum(ws) for ws in zip(*run.path.values(), strict=True)]
        assert sums == pytest.approx([1.0] * 420)


def _record(times, bills, sleeves, returns):
    summary = study.fm.summarise(returns, bills, times)
    ex = study.fm.excess(returns, bills)
    rows = zip(times, returns, bills, strict=True)
    return {"series": [[t.isoformat(), r, b] for t, r, b in rows],
            "bills": bills, "members": sleeves, "run": "2026-12-23", "verdict": "paper trade",
            "strategy, net": summary, "metrics": {"dsr": metrics.psr(ex)},
            "weights": dict.fromkeys(sleeves, 0.25),
            "contributions": dict(zip(sleeves, (1.0, 1.0, 2.0, 4.0), strict=True)),
            "checks": [{"name": "StepM", "passed": True, "reason": "rejects"}]}  # fmt: skip


def test_check_line_compares_the_replay_and_refuses_a_changed_record(small):
    times, bills, sleeves = small
    hrp = study.replays(times, bills, sleeves)["hrp"]
    paid = [r - 1e-6 for r in hrp.returns]
    record = _record(times, bills, sleeves, paid)
    line = study.check_line(record, hrp)
    assert line["largest_return_gap"] == pytest.approx(1e-6)
    assert line["moving_cost_a_year"] == pytest.approx(420e-6 / study.fm.span_years(times))
    assert line["checks"] == {"StepM": [True, "rejects"]}
    record["strategy, net"]["sharpe"] += 0.01
    with pytest.raises(SystemExit, match="does not rebuild"):
        study.check_line(record, hrp)


def test_span_lines_leave_out_a_sleeve_that_only_held_bills(small):
    times, bills, sleeves = small
    lines = study.span_lines({"book": sleeves[study.CREDIT], "bills only": bills}, bills, [
        t - 3287 * DAY for t in times])  # fmt: skip
    assert {(x["span"], x["run"]) for x in lines} == {
        ("full", "book"), ("after the warm-up", "book"), ("to 2003", "book"),
        ("from 2004", "book"), ("2004 to 2013", "book")}  # fmt: skip
    assert lines[0]["psr"] == pytest.approx(
        metrics.psr(study.fm.excess(sleeves[study.CREDIT], bills)))  # fmt: skip


def test_share_and_spell_lines_agree_with_the_path(small):
    times, bills, sleeves = small
    hrp = study.replays(times, bills, sleeves)["hrp"]
    shares = study.share_line(hrp, sleeves, bills, times, _record(times, bills, sleeves,
                                                                  hrp.returns))  # fmt: skip
    for span in ("full", "common"):
        for part in ("weight", "return", "risk"):
            assert sum(shares[span][part].values()) == pytest.approx(1.0)
    assert shares["recorded_return"][study.CREDIT] == pytest.approx(0.5)
    assert len(shares["correlations"]) == 6

    line = study.spell_line(hrp, sleeves, bills, times)
    (row,) = line["rows"]
    assert row["mean_weights"][study.CREDIT] == 0.0
    assert row["before"] > 0.0
    assert row["after"] > 0.0
    assert row["book_excess"] == pytest.approx(sum(row["excess"].values()))
    assert times[200].date().isoformat() < row["from"] < row["to"] < times[290].date().isoformat()


def test_start_line_measures_a_new_sleeves_first_weeks_above_the_line(monkeypatch):
    times = _times(28, datetime(2012, 3, 5, 4, tzinfo=UTC))  # four weeks from a Monday
    luck = [w for w in (0.05, 0.4, 0.2, 0.02) for _ in range(7)]
    hrp = am.Replay([], {study.LUCK: luck, study.DOLLAR: [1 - w for w in luck]}, [0, 7, 14, 21])
    sleeves = {study.LUCK: [0.01] * 28, study.DOLLAR: [0.0] * 28}
    span = ("2012-03-01", "2012-04-01")
    monkeypatch.setattr(records, "STARTS", {study.LUCK: span, study.DOLLAR: span})
    got = records.start_line(hrp, sleeves, [0.0] * 28, times)
    assert got["peak"][study.LUCK] == ["2012-03-12", 0.4]
    assert list(got["jumps"]) == [study.LUCK]
    jump = got["jumps"][study.LUCK]
    assert (jump["from"], jump["until"], jump["weeks"]) == ("2012-03-12", "2012-03-26", 2)
    assert jump["excess"][study.LUCK] == pytest.approx(7 * 0.01 * 0.6)


def test_the_span_without_the_jumps_leaves_out_the_measured_weeks():
    lines = [json.loads(x) for x in study.OUT.read_text().splitlines()]
    (starts,) = [x for x in lines if x["experiment"] == "starts"]
    jump = starts["jumps"][study.LUCK]
    assert (jump["from"], jump["until"]) == study.LUCK_JUMP


def test_idle_quarters_allow_two_moves_from_the_position_before():
    times = _times(182, datetime(2021, 1, 1, 4, tzinfo=UTC))
    sleeve = [0.01 if i < 92 else BILL for i in range(182)]  # two moves in April
    assert study.idle_quarters(sleeve, [BILL] * 182, times) == ["2021Q2", "2021Q3"]
    sleeve[92] = 0.01
    assert study.idle_quarters(sleeve, [BILL] * 182, times) == ["2021Q3"]


def test_rule_difference_length_and_path_lines(small):
    times, bills, sleeves = small
    runs = study.replays(times, bills, sleeves)
    returns = runs["hrp"].returns
    lines = study.rule_lines(runs, returns, bills, times)
    named = {(x["run"], x["span"]): x for x in lines if x["experiment"] == "rule"}
    assert len(named) == 8 * 5
    assert named["recorded", "full"]["sharpe"] == named["hrp", "full"]["sharpe"]
    moved = lines[-1]
    assert 0 <= moved["mean_weight_moved"] <= moved["largest_weight_moved"] <= 1

    line = study.difference_line(returns, sleeves, bills, times)
    assert line["full"]["months"] == 14
    assert line["common"]["months"] == 9
    assert 0 <= line["full"]["p_bootstrap"] <= 1

    rows = study.length_line([
        {"experiment": "span", "run": study.CREDIT, "span": "full", "monthly_sharpe": 0.5},
        {"experiment": "span", "run": study.LUCK, "span": "full", "monthly_sharpe": 0.5},
        {"experiment": "span", "run": study.CREDIT, "span": "common", "monthly_sharpe": -0.1},
    ], 1.0)["rows"]  # fmt: skip
    years = study.fm.years_needed
    assert rows == [[study.CREDIT, "full", 0.5, years(0.5), years(0.25)],
                    ["portfolio after tax", "full", 1.0, years(1.0), years(0.5)]]  # fmt: skip

    path, _, wealth, years = study.path_lines(runs["hrp"], returns, sleeves, bills, times)
    assert path["columns"] == list(sleeves)
    assert [r[0][:7] for r in path["rows"]] == sorted({r[0][:7] for r in path["rows"]})
    assert len(wealth["rows"]) == 14
    assert wealth["rows"][-1][-1] == pytest.approx((1 + BILL) ** 420, abs=1e-5)
    assert [r[0] for r in years["rows"]] == [2012, 2013]
    assert sum(years["weights"][0][1:]) == pytest.approx(1.0)


def test_scaled_dsr_is_the_psr_for_one_trial_and_falls_with_more():
    ex = [x - BILL for x in _noise(500, 0.003, 4)]
    one = records.scaled_dsr(ex, [1.0], 252)
    assert one == pytest.approx(metrics.psr(ex))
    ratios = [0.2, 1.0, -0.4]
    want = metrics.dsr(ex, 3, statistics.variance(ratios) / 252)
    assert records.scaled_dsr(ex, ratios, 252) == pytest.approx(want)
    assert want < one


def test_after_tax_reads_the_monthly_gap_of_the_records_check():
    checks = [
        {"name": "StepM", "reason": "x"},
        {
            "name": "excess after costs and tax",
            "reason": "its monthly Sharpe ratio beats the benchmark's by 0.0858, one-sided",
        },
    ]
    assert study.after_tax({"checks": checks}) == pytest.approx(0.0858 * math.sqrt(12))
