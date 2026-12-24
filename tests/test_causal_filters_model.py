"""The steps and the tests of the causal filter study (#3787)."""

from __future__ import annotations

import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import causal_filters_data as data
import causal_filters_followup as followup
import causal_filters_model as cf
import causal_filters_study as study


def _series(days: int = 700, n: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Stock returns with betas 0.5, 1 and 1.5, and the market's. The last starts late."""
    rng = np.random.default_rng(2)
    market = rng.normal(0.0004, 0.01, size=days)
    y = market[:, None] * np.linspace(0.5, 1.5, n) + rng.normal(0, 0.01, size=(days, n))
    y[:40, -1] = np.nan
    return y, market


def _days(n: int) -> list[date]:
    return [date(2020, 1, 1) + timedelta(days=i) for i in range(n)]


def test_rolling_beta_is_ols_on_the_days_before_each_day():
    y, market = _series()
    x = np.repeat(market[:, None], 3, axis=1)
    fit = cf.rolling_beta(y, x, 63)
    for t, j in ((63, 0), (699, 1), (103, 2)):
        design = np.column_stack([np.ones(63), x[t - 63 : t, j]])
        b, rss, *_ = np.linalg.lstsq(design, y[t - 63 : t, j], rcond=None)
        noise = rss[0] / 61
        assert [fit["intercept"][t, j], fit["slope"][t, j]] == pytest.approx(b)
        assert fit["noise"][t, j] == pytest.approx(noise)
        assert fit["error"][t, j] == pytest.approx(noise * np.linalg.inv(design.T @ design)[1, 1])
    assert np.isnan(fit["slope"][:63]).all() and np.isnan(fit["slope"][:103, 2]).all()


def test_every_model_reads_only_the_days_before_its_forecast():
    y, market = _series()
    x = np.repeat(market[:, None], 3, axis=1)
    late_y, late_x = y.copy(), x.copy()
    late_y[600:] *= 9
    late_x[600:] *= -4
    for drift in (True, False):
        (a, _), (b, _) = (cf.kalman_path(*d, 1.0, drift) for d in ((y, x), (late_y, late_x)))
        np.testing.assert_array_equal(a.coefficients[:601], b.coefficients[:601])
    one, two = (cf.rolling_beta(*d, 252) for d in ((y, x), (late_y, late_x)))
    np.testing.assert_array_equal(one["slope"][:601], two["slope"][:601])


def test_the_filter_finds_the_betas_and_the_intercept_drifts_only_when_asked():
    y, market = _series()
    x = np.repeat(market[:, None], 3, axis=1)
    path, choice = cf.kalman_path(y, x, 1.0, drift_intercept=False)
    assert path.coefficients[-1, :, 1] == pytest.approx([0.5, 1.0, 1.5], abs=0.2)
    assert choice.max() < len(cf.MEMORIES) and choice[0].tolist() == [0, 0, 0]
    y = y + np.linspace(0, 1, len(y))[:, None]
    drifting, _ = cf.kalman_path(y, x, 1.0, drift_intercept=True)
    assert abs(drifting.forecast[-1] - y[-1]).max() < abs(path.forecast[-1] - y[-1]).max()


def test_shrunk_betas_move_each_day_toward_its_mean():
    slope = np.array([[0.0, 1.0, 2.0], [np.nan, 1.0, 2.0], [np.nan, np.nan, 1.0]])
    out, weight = cf.shrunk_betas(slope, np.full((3, 3), 0.1))
    assert out[0] == pytest.approx([0.1, 1.0, 1.9])
    assert weight[0] == pytest.approx(0.9)
    assert np.isnan(out[1, 0]) and 1 < out[1, 1] < out[1, 2] < 2
    assert np.isnan(out[2]).all() and np.isnan(weight[2])


def test_ready_needs_the_burn_in_and_a_value_today():
    y = np.zeros((cf.BURN + 3, 2))
    y[0, 1] = y[-1, 0] = np.nan
    assert cf.ready(y)[-4:].tolist() == [[False, False], [True, False], [True, True], [False, True]]
    before = cf.ready_before(y)
    assert before.shape == y.shape and not before[0].any()
    np.testing.assert_array_equal(before[1:], cf.ready(y)[:-1])


def test_beta_weights_give_each_leg_a_beta_of_one_and_hold_between_rebalances():
    beta = np.array([[0.5, 1.0, 1.5, 2.0], [2.0, 1.5, 1.0, 0.5], [2.0, 1.5, 1.0, 0.5]])
    use = np.ones((3, 4), dtype=bool)
    w = cf.beta_weights(beta, use, np.array([True, False, True]))
    longs, shorts = np.maximum(w[0], 0), -np.minimum(w[0], 0)
    assert longs @ beta[0] == pytest.approx(1.0) and shorts @ beta[0] == pytest.approx(1.0)
    assert longs[0] == pytest.approx(3 * longs[1]) and shorts[3] == pytest.approx(3 * shorts[2])
    assert w[1].tolist() == w[0].tolist() and w[2].tolist() == w[0][::-1].tolist()
    use[0, 0] = use[0, 1] = use[0, 2] = False
    assert not cf.beta_weights(beta, use, np.array([True, False, False])).any()
    low = cf.beta_weights(np.array([[0.01, 1.0]]), np.ones((1, 2), dtype=bool), np.array([True]))
    assert low[0].tolist() == [10.0, -1.0]


def test_pair_weights_enter_at_two_and_leave_at_zero():
    z = np.array([1.9, 2.5, 0.5, -0.1, -2.5, -0.5, 0.5, 3.0, np.nan, 1.0, 3.0, -3.0])
    w = cf.pair_weights(z, np.array([1.0, 1.0, 3.0, 1.0, 3.0, *[1.0] * 7]))
    short, long = [-0.5, 0.5], [0.25, -0.75]
    assert w.tolist() == [[0, 0], short, short, [0, 0], long, long, [0, 0], short, [0, 0], [0, 0],
                          short, [0.5, -0.5]]  # fmt: skip


def test_net_charges_each_trade_and_each_short():
    w = np.array([[1.0, 0.0], [1.0, -0.5], [0.0, 0.0]])
    r = np.array([[0.01, 0.5], [0.02, 0.02], [np.nan, 0.1]])
    assert cf.net(w, r, 0.001, 0.0001) == pytest.approx([0.009, 0.01 - 0.0005 - 0.00005, -0.0015])
    assert cf.net(w, r, 0.0, 0.0) == pytest.approx([0.01, 0.01, 0.0])


def test_variance_weights_fall_with_the_forecast_and_stop_at_the_cap():
    w = cf.variance_weights(np.array([[2.0, 0.1, np.nan]]), np.array([[1.0, 1.0, 1.0]]))
    assert w.tolist() == [[0.5, cf.GROSS, 0.0]]


def _matches(seasons: int = 4) -> list[tuple[str, str, str, str, float]]:
    """A league of 12 teams, whose strengths run from -1 to 1."""
    rng = np.random.default_rng(4)
    strength = np.linspace(-1, 1, 12)
    rows, day = [], date(2000, 1, 1)
    for s in range(seasons):
        for i in range(1, 12):
            for away in (False, True):
                day += timedelta(days=7)
                for h in range(12):
                    a = (h + i) % 12
                    if (h < a) != away:
                        g = 0.3 + strength[h] - strength[a] + rng.normal(0, 1.5)
                        rows.append((f"s{s}", day.isoformat(), f"t{h}", f"t{a}", float(round(g))))
    return rows


def test_goal_forecasts_read_only_the_matches_before_and_shrinkage_helps(monkeypatch):
    monkeypatch.setattr(cf, "BURN", 100)
    rows = _matches()
    out = cf.goal_forecasts(rows, 5)
    assert len(out["raw"]) == len(out["shrunk"]) == len(out["date"]) > 100
    assert min(out["played"]) >= 5
    assert np.mean(out["shrunk"]) < np.mean(out["raw"])
    late = [(*r[:4], r[4] + 9.0) if r[1] > out["date"][50] else r for r in rows]
    n = sum(d <= out["date"][50] for d in out["date"])
    changed = cf.goal_forecasts(late, 5)
    for key in ("raw", "shrunk", "prior"):
        assert changed[key][:n] == out[key][:n]


def test_goal_forecasts_match_the_first_one_by_hand(monkeypatch):
    monkeypatch.setattr(cf, "BURN", 2)
    rows = [("s", f"2000-01-0{i + 1}", *t, g) for i, (*t, g) in enumerate(
        [("a", "b", 3.0), ("b", "a", -1.0), ("a", "b", 4.0), ("a", "b", 1.0)])]  # fmt: skip
    out = cf.goal_forecasts(rows, 3)
    assert out["date"] == ["2000-01-04"] and out["played"] == [3]
    rating, edge = 8 / 3, 2.0
    assert out["raw"] == pytest.approx([(1 - edge - 2 * rating) ** 2])
    noise = np.var([3.0, -1.0, 4.0]) / 3
    weight = (rating**2 - noise) / rating**2
    assert out["shrunk"] == pytest.approx([(1 - edge - 2 * rating * weight) ** 2])
    assert out["prior"] == pytest.approx([3 * noise / (rating**2 - noise)])


def test_forecast_test_scores_only_what_both_models_forecast():
    rng = np.random.default_rng(0)
    old = rng.uniform(1, 2, size=(400, 2))
    new = old - 0.1 + rng.normal(0, 0.05, size=(400, 2))
    new[0] = np.nan
    old[5, 0] = np.nan
    test, years = study.forecast_test("F1", _days(400), new, old)
    assert (test["days"], test["rows"], test["first"]) == (399, 797, "2020-01-02")
    assert test["gain"] == pytest.approx(100 * 0.1 / test["old"], rel=0.05)
    assert test["p"] < 1e-6 and years["years"] == [2020, 2021] and len(years["gain"]) == 2


def test_the_betas_study_reports_its_four_tests():
    y, market = _series(900, 6)
    records, jobs = study.betas(_days(900), y, market, np.zeros(900))
    kinds = [(r["kind"], r["test"]) for r in records]
    assert {("forecast", "F1"), ("forecast", "F2"), ("windows", "F1"), ("memories", "F1")} <= set(
        kinds
    )
    assert kinds.count(("rule", "S1")) == kinds.count(("rule", "S2")) == 2
    assert sum(
        next(r for r in records if r["kind"] == "memories")["share"].values()
    ) == pytest.approx(1)
    assert [j[0] for j in jobs] == ["S1", "S2"]
    assert all(len(j[1]) == len(j[2]) > 300 for j in jobs)


def test_the_pairs_study_holds_a_position_from_the_day_after_its_close(monkeypatch):
    rng = np.random.default_rng(6)
    x = rng.normal(0, 0.01, size=(900, 2))
    gap = np.zeros((900, 2))
    for t in range(1, 900):
        gap[t] = 0.9 * gap[t - 1] + rng.normal(0, 0.01, size=2)
    y = x + np.diff(gap, axis=0, prepend=0)
    y[:5, 0] = np.nan
    seen = {}
    monkeypatch.setattr(study, "arms", lambda *a: (seen.update(a=a), ([], a[0]))[1])
    records, jobs = study.pairs(_days(900), y, x, np.zeros(900))
    assert jobs == ["S3"] and {r["test"] for r in records} == {"F3"}
    _, _, over, new, old = seen["a"]
    assert over.shape == new.shape == old.shape == (900, 4)
    assert not old[: cf.BURN + 1].any() and old.any()
    assert np.abs(old).sum(axis=1).max() <= 1 + 1e-12
    assert study.sharpe(cf.net(old, over, 0.0, 0.0)[cf.BURN :]) > 1  # the gap does revert


def test_the_variance_study_forecasts_the_next_day_and_shares_the_funds(monkeypatch):
    rng = np.random.default_rng(8)
    level = np.zeros((900, 2))
    for t in range(1, 900):
        level[t] = 0.95 * level[t - 1] + rng.normal(0, 0.3, size=2)
    realised = np.exp(level - 9 + rng.normal(0, 0.5, size=(900, 2)))
    realised[:30, 1] = np.nan
    seen = {}
    monkeypatch.setattr(study, "arms", lambda *a: (seen.update(a=a), ([], a[0]))[1])
    records, _ = study.variances(_days(900), realised * 0, realised, np.zeros(900))
    assert records[0]["test"] == "F4" and records[0]["gain"] > 0 and records[0]["days"] == 395
    new = seen["a"][3]
    assert not new[: cf.BURN + 1].any() and new[cf.BURN + 1, 0] > 0 and new[cf.BURN + 1, 1] == 0
    assert new.max() <= cf.GROSS and new[-1].max() <= cf.GROSS / 2


def test_arms_and_the_sharpe_line_compare_the_same_days(monkeypatch):
    monkeypatch.setattr(study, "REPS", 99)
    rng = np.random.default_rng(1)
    r = rng.normal(0.001, 0.01, size=(300, 1))
    new, old = np.ones((300, 1)), np.ones((300, 1))
    new[:10], old[:20] = 0, 0
    new[20:, 0] = np.where(r[20:, 0] > 0, 1.0, 0.5)
    records, job = study.arms("S4", _days(300), r, new, old)
    assert [x["arm"] for x in records] == ["new", "old"]
    assert records[1]["turnover"] == pytest.approx(252 / 280)
    assert records[0]["exposure"] < records[1]["exposure"] == 1.0
    assert records[1]["sharpe"] < records[1]["gross_sharpe"]
    line = study.sharpe_line(job)
    assert (line["days"], line["first"]) == (280, "2020-01-21")
    assert line["difference"] == pytest.approx(records[0]["sharpe"] - records[1]["sharpe"])
    assert line["p"] == pytest.approx(0.01)


def test_the_football_study_scores_each_date_once(monkeypatch):
    monkeypatch.setattr(cf, "BURN", 100)
    test, years, played, shrink = study.football({"X": _matches(), "Y": _matches(5)})
    assert test["rows"] > test["days"] and test["gain"] > 0
    assert sum(played["rows"]) == test["rows"] and len(played["gain"]) == 4
    assert years["years"] == sorted(years["years"]) and shrink["prior"] > 0


def test_the_verdict_corrects_over_every_test():
    records = [{"kind": "forecast", "test": "F1", "p": 0.001}, {"kind": "rule", "test": "S1"},
               {"kind": "sharpe", "test": "S1", "p": 0.04},
               {"kind": "sharpe", "test": "S2", "p": 0.03}]  # fmt: skip
    out = study.verdict(records)
    assert out["holm"] == {"F1": True, "S1": False, "S2": False}


def test_the_followup_scores_other_hedges_spreads_betas_windows_and_priors(monkeypatch):
    monkeypatch.setattr(cf, "BURN", 300)
    rng = np.random.default_rng(6)
    x = rng.normal(0, 0.01, size=(900, 2))
    y = 0.5 * x + rng.normal(0, 0.005, size=(900, 2))
    names, run = data.pair_columns(followup.hedges)
    monkeypatch.setattr(data, "PAIRS", (("A", "B"), ("A", "C")))
    assert names == sorted(names) and len(names) == 22
    r = np.column_stack([y[:, 0], x])
    records, jobs = run(_days(900), {"A": 0, "B": 1, "C": 2}, r, None, np.zeros(900))
    error = records[0]["error"]
    assert jobs == [] and len(error) == 6
    assert error["252-day window on returns"] < error["ratio of 1"]
    assert [(p["spread"], p["delay"]) for p in records if p["kind"] == "pairs"][:3] == [
        ("filter", 1), ("filter", 2), ("21-day window", 1)]  # fmt: skip
    assert records[-1] == {"kind": "halves", "second_from": _days(900)[600].isoformat()}

    y, market = _series(900, 6)
    arms = followup.neutral(_days(900), y, market, np.zeros(900))
    assert [a["beta"] for a in arms] == ["252-day beta", "filter", "shrunk beta"]
    assert all(abs(a["market_beta"]) < 0.3 for a in arms)

    level = np.exp(np.cumsum(rng.normal(0, 0.1, size=(900, 1)), axis=0) - 9)
    qlike = followup.spans(_days(900), level)[0]["qlike"]
    assert list(qlike) == ["har", "5", "10", "22", "66"] and qlike["har"] < qlike["66"]

    monkeypatch.setattr(cf, "BURN", 100)
    prior = followup.priors({"X": _matches()})[0]
    assert max(prior["estimated"], prior["fixed"]) < prior["raw"]
    assert prior["estimated"] != prior["fixed"]
