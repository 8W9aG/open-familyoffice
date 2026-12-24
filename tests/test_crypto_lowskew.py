"""Tests of the experiments and figures of the paper on ``crypto-low-skewness-quarterly``.

The paper is #2715.
"""

from __future__ import annotations

import math
import statistics
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from scipy.stats import skew

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import crypto_lowskew_experiments as ke  # noqa: E402
import crypto_lowskew_figures as kf  # noqa: E402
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


def _run(returns, *, bills=0.0001, start=T0):
    n = len(returns)
    return Run(times=tuple(t.isoformat() for t in _times(n, start)), returns=tuple(returns),
               turnover=0.01, costs=0.0, trades=(), short=False,
               held=tuple([{"A": 1.0}] * n), bills=tuple([bills] * n))  # fmt: skip


def _noise(seed, n, mean=0.002, sd=0.04):
    return [float(x) for x in np.random.default_rng(seed).normal(mean, sd, n)]


def _runs(n=1600, start=datetime(2018, 7, 1, tzinfo=UTC)):
    names = ("rule-net", "rule-gross", *ke.NULLS)
    return {name: _run(_noise(seed, n), start=start) for seed, name in enumerate(names)}


# --- the measures ---


def test_skewness_is_the_harness_moment_of_the_simple_changes():
    levels = [100.0, 101.0, 99.0, 120.0, 118.0, 119.0]
    changes = [b / a - 1 for a, b in zip(levels[:-1], levels[1:], strict=True)]
    assert ke.skewness(levels) == pytest.approx(float(skew(changes)))
    assert ke.skewness([1.0, 1.0, 1.0, 1.0, 1.0]) is None  # no spread
    assert ke.skewness([1.0, 2.0, 3.0]) is None  # too few changes


def test_scores_take_a_measure_and_skip_coins_it_cannot_score():
    closes = {"A": _series(_walk(0, 10, 0.02)), "B": _series([5.0] * 10)}
    now = T0 + timedelta(days=9)
    got = lm.scores(closes, now, 6, measure=ke.skewness)
    assert set(got) == {"A"}  # B has no spread, so no skewness
    window = [closes["A"][t] for t in _times(7, T0 + timedelta(days=2))]
    assert got["A"] == pytest.approx(ke.skewness(window))
    assert lm.scores(closes, now, 6)["B"] == 0.0  # the default is still the volatility
    held = lm.ranked_policy(closes, 6, 2, measure=ke.skewness)(now, {})
    assert held == {"A": 1.0}


def test_quarter_starts_keep_the_first_time_of_each_quarter():
    times = ["2020-01-30", "2020-02-01", "2020-04-01", "2020-04-02", "2020-08-01", "2020-10-01"]
    assert ke.quarter_starts(times) == [("2020-01", 0), ("2020-04", 2), ("2020-10", 5)]


def test_coin_return_needs_both_closes():
    series = _series([10.0, 11.0, 12.0])
    assert ke.coin_return(series, T0, T0 + timedelta(days=2)) == pytest.approx(0.2)
    assert ke.coin_return(series, T0, T0 + timedelta(days=5)) is None
    assert ke.coin_return(series, T0 - timedelta(days=1), T0) is None


def test_predictive_signs_agree_with_the_source_and_skip_small_quarters():
    coins = [f"C{i}" for i in range(6)]
    skews = [{c: float(i) for i, c in enumerate(coins)}] * 3
    vols = [{c: float(-i) for i, c in enumerate(coins)}] * 3
    order = ([0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 5, 4], [1, 0, 2, 3, 4, 5])
    rets = [{c: float(-k) for c, k in zip(coins, ks, strict=True)} for ks in order]
    small = [{"C0": 1.0, "C1": 2.0}]
    got = ke.predictive([*skews, *small], [*vols, *small], [*rets, *small])
    assert got["quarters"] == 3  # the quarter with two coins is left out
    want = [cm.rank_correlation([-float(i) for i in range(6)], [-float(k) for k in ks])
            for ks in order]  # fmt: skip
    assert got["skew"]["mean"] == pytest.approx(statistics.fmean(want))
    assert 0.8 < got["skew"]["mean"] < 1.0  # low skew, high return, as the source says
    assert got["vol"]["mean"] == pytest.approx(-statistics.fmean(want))
    assert got["skew_vol"] == pytest.approx(-1.0)
    assert ke.predictive(skews[:1], vols[:1], rets[:1]) == {"quarters": 1}


def test_after_keeps_the_quarters_after_the_split():
    starts = [datetime(2021, 10, 1, tzinfo=UTC), datetime(2022, 1, 1, tzinfo=UTC)]
    assert ke._after(starts, ["a", "b"], [1, 2]) == (["b"], [2])


def test_quarterly_compounds_each_calendar_quarter():
    times = ["2020-03-31", "2020-04-01", "2020-06-30", "2020-07-01"]
    got = ke.quarterly(times, [0.1, 0.1, 0.1, -0.5])
    assert [q for q, _ in got] == ["2020-01", "2020-04", "2020-07"]
    assert got[1][1] == pytest.approx(0.21)


# --- the experiments' pure parts ---


def test_record_line_adds_the_split_metrics_and_betas():
    checks = [{"name": "dsr", "passed": True, "reason": "ok"},
              {"name": "bad tick", "passed": True, "reason": "x"}]  # fmt: skip
    metrics = {"dsr": 0.99, "turnover": 0.01, "excess over competitor": 1e-4,
               "beta, benchmark": 1.0, "beta, market": 1.05, "beta, market down": 1.2,
               "beta, market up": 0.9, "costs": 75.0}  # fmt: skip
    rec = {"verdict": "paper trade", "metrics": metrics, "run": "2026-12-11T16:57:14",
           "fingerprint": "f", "start": "2016-01-02T00:00", "end": "2026-12-10T00:00",
           "periods": 10, "strategy, net": {"sharpe": 0.8}, "buy and hold": {"sharpe": 0.9},
           "1/N": {"sharpe": 0.6},
           "out of sample": {"before": {"sharpe": 1.3}, "after": {"sharpe": 0.04}},
           "factors": {"Carhart": {}, "FF5 + momentum": {}}, "checks": checks}  # fmt: skip
    got = ke.record_line(rec)
    assert got["split"] == ke.SPLIT
    assert got["metrics"]["beta, market down"] == 1.2
    assert got["metrics"]["excess over competitor"] == 1e-4
    assert got["bad_ticks"] == 1


def test_period_lines_split_at_the_choice_and_the_source():
    runs = _runs()
    lines = ke.period_lines(runs, "2018-10-01")
    labels = [x["period"] for x in lines]
    assert labels[:4] == ["before choice", "with choice", "to source", "after source"]
    assert labels[4:] == ["2018", "2019", "2020", "2021", "2022"]
    first = lines[0]
    cut = lm.window_slice(runs["rule-net"].times, "2018-07-01", "2018-09-30")
    assert first["periods"] == cut.stop - cut.start
    assert first["calm-net"]["excess_sharpe"] == pytest.approx(
        cm.risk(runs["calm-net"].returns[cut], runs["calm-net"].bills[cut], dd_se=False)[
            "excess_sharpe"
        ]
    )
    no_before = ke.period_lines(runs, "2018-07-01")
    assert no_before[0]["period"] == "with choice"


def test_quarterly_line_gaps_each_null():
    runs = _runs()
    got = ke.quarterly_line(runs)
    own = dict(ke.quarterly(runs["rule-net"].times, runs["rule-net"].returns))
    other = dict(ke.quarterly(runs["equal-net"].times, runs["equal-net"].returns))
    gaps = [own[q] - other[q] for q in own]
    assert got["equal-net"]["whole"]["mean"] == pytest.approx(statistics.fmean(gaps))
    assert got["equal-net"]["quarters"] == len(gaps)
    assert got["equal-net"]["wins"] == sum(g > 0 for g in gaps)
    before = [own[q] - other[q] for q in own if q <= "2021-12"]
    assert got["equal-net"]["before"]["n"] == len(before)
    assert set(got) == {"experiment", *ke.NULLS}


def test_length_line_uses_the_gap_over_one_over_n():
    runs = _runs()
    got = ke.length_line(runs)
    rule, eq = runs["rule-net"], runs["equal-net"]
    exc = [r - b for r, b in zip(rule.returns, rule.bills, strict=True)]
    exe = [r - b for r, b in zip(eq.returns, eq.bills, strict=True)]
    assert got["gap"] == pytest.approx(hac_test(exc, exe).delta * math.sqrt(cm.ANN))
    assert got["years"] == pytest.approx(cm.paper_trade_years(got["sharpe"]))
    assert got["years_gap_after"] == pytest.approx(cm.paper_trade_years(got["gap_after"]))


def test_holding_lines_rank_each_quarter_and_count_the_overlaps():
    n = 200
    coins = (*ke.LARGE, "X", "Y")
    closes = {c: _series(_walk(i, n, 0.01 * (i + 1))) for i, c in enumerate(coins)}
    sister = SimpleNamespace(parameters={"lookback": 20})
    lab = SimpleNamespace(m=SimpleNamespace(closes=closes),
                          unit=SimpleNamespace(parameters={"window": 20, "top": 2}),
                          registry=SimpleNamespace(strategies={ke.SISTER: sister}))  # fmt: skip
    times = [t.isoformat() for t in _times(n)]
    lines = ke.holding_lines({"rule-net": SimpleNamespace(times=times)}, lab)
    quarters = [x for x in lines if x["experiment"] == "quarter"]
    assert [x["quarter"] for x in quarters] == ["2016-01", "2016-04", "2016-07"]
    assert quarters[0]["held"] == [] and quarters[0]["skewness"] == {}
    second = quarters[1]
    assert set(second["skewness"]) == set(coins)
    assert second["held"] == sorted(lm.choose(second["skewness"], 2))
    start = datetime.fromisoformat(times[ke.quarter_starts(times)[1][1]])
    end = datetime.fromisoformat(times[ke.quarter_starts(times)[2][1]])
    assert second["next"]["X"] == pytest.approx(closes["X"][end] / closes["X"][start] - 1,
                                                abs=1e-6)  # fmt: skip
    assert quarters[-1]["next"] == {}  # the last quarter has no next one
    got = lines[-1]
    assert got["experiment"] == "holdings" and got["quarters"] == 3
    assert (got["choice_quarters"], got["first_choice"]) == (2, "2016-04")
    assert sum(got["counts"].values()) == 4
    assert 0.0 <= got["overlap_calm"] <= 1.0 and 0.0 <= got["overlap_sister"] <= 1.0
    assert got["predictive"]["quarters"] == 1  # only one quarter has a next return


# --- the figures ---


def _lines():
    quarters = [{"experiment": "quarter", "quarter": q, "held": ["BTC-USD"],
                 "skewness": {"BTC-USD": -0.5, "ETH-USD": 1.5},
                 "volatility": {"BTC-USD": 0.03, "ETH-USD": 0.05}}
                for q in ("2017-01", "2017-04", "2018-01", "2018-10")]  # fmt: skip
    curve = [["2016-01-02", 1.0, 0.0], ["2017-02-02", 3.0, 0.0], ["2018-02-02", 2.0, -0.33]]
    runs = [{"experiment": "run", "name": n, "excess_sharpe": 0.8, "max_dd": 0.9}
            for n in ke.CURVES]  # fmt: skip
    draws = [0.1 * i for i in range(10)]
    return [*quarters, *runs,
            {"experiment": "holdings", "quarters": 4, "first_choice": "2018-10",
             "btc_held": 4, "counts": {"ETH-USD": 1, "BTC-USD": 4}},
            {"experiment": "curves", **{n: curve for n in ke.CURVES}},
            {"experiment": "random", "draws": 10, "sharpe": 0.8, "percentile": 0.9,
             "sharpe_later": 0.5, "percentile_later": 0.6, "from": "2018-10-01",
             "whole": {"p50": 0.5}, "later": {"p50": 0.4}, "draws_whole": draws,
             "draws_later": draws}]  # fmt: skip


def test_frames_keep_each_january_and_the_last_quarter():
    lines = _lines()
    assert [f["quarter"] for f in kf.frames(lines)] == ["2017-01", "2018-01", "2018-10"]
    assert [f["quarter"] for f in kf.frames(lines[:3])] == ["2017-01", "2018-01"]


def test_figures_draw_from_the_results():
    lines = _lines()
    wealth = kf.wealth(lines)
    assert "grew 1 to 2" in wealth and "<svg" in wealth
    ranking = kf.ranking(lines)
    assert "the rule held 2 coins" in ranking and "bitcoin in only 4 of 4" in ranking
    assert "@keyframes r0" in ranking and "prefers-reduced-motion" in ranking
    placebo = kf.placebo(lines)
    assert "60% of" in placebo and "rule 0.80" in placebo
