"""Tests of the measures and helpers of the paper on ``crypto-low-volatility-monthly`` (#2422)."""

from __future__ import annotations

import math
import random
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import crypto_lowvol_experiments as le  # noqa: E402
import crypto_lowvol_figures as lf  # noqa: E402
import crypto_lowvol_model as lm  # noqa: E402
import cryptovol_model as cm  # noqa: E402

from open_familyoffice.evaluation.harness import Run  # noqa: E402
from open_familyoffice.evaluation.stats.sharpe_test import hac_test  # noqa: E402

T0 = datetime(2016, 1, 1, tzinfo=UTC)


def _times(n, start=T0):
    return [start + timedelta(days=i) for i in range(n)]


def _series(levels, start=T0):
    return dict(zip(_times(len(levels), start), levels, strict=True))


def _walk(seed, n, sd):
    steps = np.random.default_rng(seed).normal(0.0, sd, n)
    return [float(x) for x in 100 * np.cumprod(1 + steps)]


def _run(returns, *, bills=0.0001, start=T0, held=None):
    n = len(returns)
    return Run(times=tuple(t.isoformat() for t in _times(n, start)), returns=tuple(returns),
               turnover=0.01, costs=0.0, trades=(), short=False,
               held=tuple(held or [{"A": 1.0}] * n), bills=tuple([bills] * n))  # fmt: skip


def _noise(seed, n, mean=0.002, sd=0.03):
    return [float(x) for x in np.random.default_rng(seed).normal(mean, sd, n)]


# --- the model ---


def test_trailing_reads_only_the_bars_before_now():
    series = _series([1.0, 2.0, 3.0, 4.0, 5.0])
    times = sorted(series)
    assert lm.trailing(series, times, times[4], 2) == [2.0, 3.0, 4.0]
    assert lm.trailing(series, times, times[3], 2) == [1.0, 2.0, 3.0]
    assert lm.trailing(series, times, times[2], 2) == []  # only two bars before it
    assert lm.trailing(series, times, times[4] + timedelta(hours=1), 4) == [1.0, 2.0, 3.0, 4.0,
                                                                            5.0]  # fmt: skip


def test_volatility_is_the_sample_deviation_of_simple_changes():
    levels = [100.0, 110.0, 99.0, 108.9]
    changes = [0.1, -0.1, 0.1]
    assert lm.volatility(levels) == pytest.approx(statistics.stdev(changes))


def test_scores_rank_only_coins_listed_now_with_a_full_window():
    closes = {"A": _series(_walk(0, 10, 0.01)), "B": _series(_walk(1, 10, 0.05)),
              "C": _series(_walk(2, 4, 0.01), T0 + timedelta(days=6)),
              "D": _series(_walk(3, 6, 0.01))}  # fmt: skip
    now = T0 + timedelta(days=9)
    got = lm.scores(closes, now, 5)
    assert set(got) == {"A", "B"}  # C has too few bars, D has no close at now
    assert got["A"] < got["B"]
    window = [closes["A"][t] for t in _times(6, T0 + timedelta(days=3))]
    assert got["A"] == pytest.approx(lm.volatility(window))


def test_scores_by_dollar_volume_use_the_same_window():
    closes = {"A": _series([1.0, 2.0, 3.0, 4.0]), "B": _series([10.0] * 4)}
    volumes = {"A": _series([5.0, 5.0, 5.0, 5.0]), "B": _series([1.0] * 4)}
    got = lm.scores(closes, T0 + timedelta(days=3), 1, volumes)
    assert got == {"A": pytest.approx((2 * 5 + 3 * 5) / 2), "B": pytest.approx(10.0)}
    missing = lm.scores(closes, T0 + timedelta(days=3), 1, {"B": volumes["B"]})
    assert missing["A"] == 0.0


def test_choose_takes_the_lowest_or_highest_and_breaks_ties_by_name():
    score = {"B": 0.2, "A": 0.2, "C": 0.1, "D": 0.9}
    assert lm.choose(score, 2) == ["C", "A"]
    assert lm.choose(score, 2, lowest=False) == ["D", "A"]
    assert lm.choose({"A": 1.0}, 4) == ["A"]


def test_ranked_policy_holds_equal_shares_or_bills():
    closes = {c: _series(_walk(i, 10, 0.01 * (i + 1))) for i, c in enumerate("ABC")}
    policy = lm.ranked_policy(closes, 5, 2)
    assert policy(T0 + timedelta(days=9), {}) == {"A": 0.5, "B": 0.5}
    assert lm.ranked_policy(closes, 5, 2, lowest=False)(T0 + timedelta(days=9), {}) == {
        "C": 0.5, "B": 0.5}  # fmt: skip
    assert policy(T0 + timedelta(days=2), {}) == {}  # no coin has a full window


def test_random_policy_draws_from_the_rankable_coins():
    closes = {c: _series(_walk(i, 10, 0.01)) for i, c in enumerate("ABCDEF")}
    rng = random.Random(0)
    policy = lm.random_policy(closes, 5, 3, rng)
    seen = set()
    for _ in range(50):
        got = policy(T0 + timedelta(days=9), {})
        assert len(got) == 3 and all(w == pytest.approx(1 / 3) for w in got.values())
        seen |= set(got)
    assert seen == set("ABCDEF")
    small = lm.random_policy({"A": closes["A"]}, 5, 3, rng)
    assert small(T0 + timedelta(days=9), {}) == {"A": 1.0}  # fewer than top: hold them all
    assert small(T0, {}) == {}


def test_fixed_policy_holds_the_coins_listed_now():
    closes = {"A": _series([1.0] * 5), "B": _series([1.0] * 2, T0 + timedelta(days=3))}
    policy = lm.fixed_policy(["A", "B"], closes)
    assert policy(T0, {}) == {"A": 1.0}
    assert policy(T0 + timedelta(days=3), {}) == {"A": 0.5, "B": 0.5}
    assert policy(T0 + timedelta(days=30), {}) == {}


def test_months_holdings_counts_and_overlap():
    times = ["2020-01-30", "2020-01-31", "2020-02-01", "2020-02-02", "2020-03-01"]
    assert lm.months(times) == [("2020-01", 0), ("2020-02", 2), ("2020-03", 4)]
    held = [{"A": 0.5, "B": 0.5}, {}, {"A": 1.0, "C": 0.0}, {}, {"B": 1.0}]
    rows = lm.holdings(times, held)
    assert rows == [{"month": "2020-01", "coins": ["A", "B"]},
                    {"month": "2020-02", "coins": ["A"]},
                    {"month": "2020-03", "coins": ["B"]}]  # fmt: skip
    assert lm.counts(rows) == {"A": 2, "B": 2}
    assert list(lm.counts([{"coins": ["Z"]}, {"coins": ["Z", "A"]}])) == ["Z", "A"]
    other = [{"coins": ["A"]}, {"coins": ["B"]}, {"coins": []}]
    assert lm.overlap(rows, other) == pytest.approx((0.5 + 0 + 0) / 3)
    assert lm.overlap([{"coins": []}, {"coins": ["A"]}], [{"coins": []}, {"coins": ["A"]}]) == 1


def test_monthly_returns_mean_t_percentile_and_slice():
    times = ["2020-01-30", "2020-01-31", "2020-02-01"]
    got = lm.monthly_returns(times, [0.1, 0.1, -0.5])
    assert got[0] == ("2020-01", pytest.approx(0.21))
    assert got[1] == ("2020-02", pytest.approx(-0.5))
    stats = lm.mean_t([1.0, 2.0, 3.0])
    assert stats == {"mean": 2.0, "t": pytest.approx(2.0 / (1.0 / math.sqrt(3))), "n": 3}
    assert lm.percentile(2.0, [1.0, 2.0, 3.0, 4.0]) == 0.5
    assert lm.window_slice(times, "2020-01-31", "2020-12-31") == slice(1, 3)
    assert lm.window_slice(times, "2021-01-01", "2021-12-31") == slice(0, 0)


# --- the experiments' pure parts ---


def _runs():
    n = 1200
    held = [{"A": 0.5, "B": 0.5} if i % 2 else {"A": 0.5, "C": 0.5} for i in range(n)]
    start = datetime(2018, 7, 1, tzinfo=UTC)
    names = ("rule-net", "rule-gross", *le.NULLS)
    return {name: _run(_noise(seed, n, sd=0.04), start=start, held=held)
            for seed, name in enumerate(names)}  # fmt: skip


def test_excess_subtracts_the_bills():
    run = _run([0.01, 0.02], bills=0.001)
    assert le.excess(run) == pytest.approx([0.009, 0.019])


def test_run_lines_measure_each_run_and_test_each_null():
    runs = _runs()
    lines = le.run_lines(runs)
    named = [x for x in lines if x["experiment"] == "run"]
    assert [x["name"] for x in named] == list(runs)
    assert named[0]["excess_sharpe"] == pytest.approx(
        cm.risk(runs["rule-net"].returns, runs["rule-net"].bills)["excess_sharpe"]
    )
    diffs = [x for x in lines if x["experiment"] == "difference"]
    assert [x["null"] for x in diffs] == list(le.NULLS)
    want = hac_test(le.excess(runs["rule-net"]), le.excess(runs["btc-hold"]))
    got = next(x for x in diffs if x["null"] == "btc-hold")
    assert got["delta"] == pytest.approx(want.delta * math.sqrt(cm.ANN))
    assert got["p"] == pytest.approx(want.p_value)


def test_period_lines_cover_the_splits_and_each_year():
    runs = _runs()
    lines = le.period_lines(runs)
    labels = [x["period"] for x in lines]
    assert labels[:4] == ["before choice", "with choice", "to source end", "after source end"]
    assert labels[4:] == ["2018", "2019", "2020", "2021"]
    first = lines[0]
    cut = lm.window_slice(runs["rule-net"].times, "2018-07-01", "2019-02-28")
    assert first["periods"] == cut.stop - cut.start
    assert first["rule-net"]["excess_sharpe"] == pytest.approx(
        cm.risk(runs["rule-net"].returns[cut], runs["rule-net"].bills[cut], dd_se=False)[
            "excess_sharpe"
        ]
    )
    assert set(first) >= {"rule-net", *le.NULLS}


def test_source_line_splits_at_the_source_sample():
    runs = _runs()
    got = le.source_line(runs)
    rows = lm.monthly_returns(runs["rule-net"].times, runs["rule-net"].returns)
    inside = [r for m, r in rows if m <= "2021-06"]
    assert got["rule-net"]["inside"]["n"] == len(inside)
    assert got["rule-net"]["inside"]["mean"] == pytest.approx(statistics.fmean(inside))
    assert got["rule-net"]["after"]["n"] == len(rows) - len(inside)
    logs = [math.log1p(r) for r in inside]
    assert got["rule-net"]["inside_log"]["mean"] == pytest.approx(statistics.fmean(logs))


def test_cost_length_and_curve_lines():
    runs = _runs()
    cost = le.cost_line(runs)
    assert cost["experiment"] == "costs"
    assert cost == {"experiment": "costs", **cm.cost_share(runs["rule-gross"].returns,
                                                           runs["rule-net"].returns)}  # fmt: skip
    length = le.length_line(runs)
    assert length["years"] == pytest.approx(cm.paper_trade_years(length["sharpe"]))
    assert length["years_after"] == pytest.approx(cm.paper_trade_years(length["sharpe_after"]))
    assert length["years_gap"] == pytest.approx(cm.paper_trade_years(length["gap_after"]))
    curves = le.curve_line(runs)
    assert set(curves) == {"experiment", *le.CURVES}
    assert curves["rule-net"][0][0] == "2018-07-01"


def test_quantiles_by_nearest_rank():
    got = le.quantiles([float(x) for x in range(100)])
    assert got == {"p05": 5.0, "p50": 50.0, "p95": 95.0, "mean": 49.5}


def test_record_line_keeps_the_verdict_and_counts_bad_ticks():
    checks = [{"name": "dsr", "passed": True, "reason": "ok", "extra": 1},
              {"name": "bad tick", "passed": True, "reason": "x"}]  # fmt: skip
    rec = {"verdict": "paper trade", "metrics": {"dsr": 0.99, "turnover": 0.01},
           "run": "2026-12-09T20:01:03", "fingerprint": "f", "start": "2016-02-02T00:00",
           "end": "2026-12-08T00:00", "periods": 10, "strategy, net": {"sharpe": 1.0},
           "buy and hold": {"sharpe": 0.9}, "1/N": {"sharpe": 0.6},
           "out of sample": {"before": {"sharpe": 1.5}, "after": {"sharpe": 0.6}},
           "factors": {"Carhart": {"alpha": [0.8, 0.2]}, "FF5 + momentum": {"alpha": [0.8, 0.2]}},
           "checks": checks}  # fmt: skip
    got = le.record_line(rec)
    assert got["checks"] == [{"name": "dsr", "passed": True, "reason": "ok"}]
    assert got["bad_ticks"] == 1
    assert (got["run"], got["start"], got["split"]) == ("2026-12-09", "2016-02-02", le.SPLIT)
    assert got["after"] == {"sharpe": 0.6}


# --- the figures ---


def _lines():
    months = [{"experiment": "month", "month": m, "held": ["BTC-USD"],
               "volatility": {"BTC-USD": 0.03, "ETH-USD": 0.05}}
              for m in ("2017-01", "2017-02", "2018-01", "2018-05")]  # fmt: skip
    curve = [["2016-02-02", 1.0, 0.0], ["2017-02-02", 3.0, 0.0], ["2018-02-02", 2.0, -0.33]]
    runs = [{"experiment": "run", "name": n, "excess_sharpe": 1.0, "max_dd": 0.8}
            for n in ("rule-net", "btc-hold", "large-net", "equal-net")]  # fmt: skip
    draws = [0.1 * i for i in range(10)]
    return [*months, *runs,
            {"experiment": "holdings", "months": 4, "first_choice": "2019-03",
             "counts": {"ETH-USD": 1, "BTC-USD": 4, "LTC-USD": 0}},
            {"experiment": "curves", **{n: curve for n in le.CURVES}},
            {"experiment": "random", "draws": 10, "sharpe": 1.2, "percentile": 1.0,
             "sharpe_later": 0.5, "percentile_later": 0.6, "whole": {"p50": 0.5},
             "later": {"p50": 0.4}, "draws_whole": draws, "draws_later": draws}]  # fmt: skip


def test_frames_keep_each_january_and_the_last_month():
    lines = _lines()
    assert [f["month"] for f in lf.frames(lines)] == ["2017-01", "2018-01", "2018-05"]
    assert [f["month"] for f in lf.frames(lines[:3])] == ["2017-01", "2018-01"]


def test_figures_draw_from_the_results():
    lines = _lines()
    wealth = lf.wealth(lines)
    assert "grew 1 to 2" in wealth and "<svg" in wealth
    ranking = lf.ranking(lines)
    assert "held bitcoin in all 4 months, ether in 1" in ranking
    assert "@keyframes r0" in ranking and "prefers-reduced-motion" in ranking
    placebo = lf.placebo(lines)
    assert "60% of" in placebo and "rule 1.20" in placebo


def test_holding_lines_rank_each_month_and_count_the_overlaps():
    from types import SimpleNamespace

    n = 70
    closes = {c: _series(_walk(i, n, 0.01 * (i + 1))) for i, c in enumerate(le.LARGE + ("X",))}
    volumes = {c: _series([1.0 + i] * n) for i, c in enumerate(closes)}
    lab = SimpleNamespace(m=SimpleNamespace(closes=closes, volumes=volumes),
                          unit=SimpleNamespace(parameters={"window": 5, "top": 2}))  # fmt: skip
    times = [t.isoformat() for t in _times(n)]
    runs = {"rule-net": SimpleNamespace(times=times)}
    lines = le.holding_lines(runs, lab)
    months = [x for x in lines if x["experiment"] == "month"]
    assert [x["month"] for x in months] == ["2016-01", "2016-02", "2016-03"]
    assert months[0]["held"] == [] and months[0]["volatility"] == {}
    assert months[1]["held"] == ["BTC-USD", "ETH-USD"]  # the two calmest walks
    assert set(months[1]["volatility"]) == set(closes)
    got = lines[-1]
    assert got["experiment"] == "holdings" and got["months"] == 3
    assert got["counts"] == {"BTC-USD": 2, "ETH-USD": 2}
    assert (got["choice_months"], got["first_choice"]) == (2, "2016-02")
    assert got["overlap_large"] == 1.0
    assert got["overlap_volume"] == 0.0  # the most traded two are LTC and X
    assert got["all_large_held"] == 0
