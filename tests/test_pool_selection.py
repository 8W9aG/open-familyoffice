"""The pools of the strongest and of offsetting strategies (scripts/pool_selection_*.py, #2268)."""

import importlib.util
import json
import math
import sys
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pytest

from open_familyoffice.pooling.sleeves import Sleeve

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module  # dataclasses read the module
    spec.loader.exec_module(module)
    return module


model = _load("pool_selection_model")
script = _load("pool_selection_study")

FIRST, CHOICE, END = date(2010, 1, 1), date(2014, 1, 1), date(2015, 1, 1)


def sleeve(returns, first=FIRST, used=0.5):
    days = tuple((first + timedelta(days=i)).isoformat() for i in range(len(returns)))
    used = [used] * len(returns) if isinstance(used, float) else used
    return Sleeve(days, tuple(returns), tuple(used), "rejected")


def noise(seed, mean, n=1826, sd=0.01):
    x = np.random.default_rng(seed).normal(0, 1, n)
    return list(mean + sd * (x - x.mean()) / x.std())


def a_panel(**runs):
    return model.panel(runs, FIRST, date(2014, 12, 31))


def a_past(ratio, rho, z=None):
    n = len(ratio)
    x = np.random.default_rng(0).normal(size=(model.MIN_WEEKS, n))
    x = np.linalg.qr(x - x.mean(axis=0))[0] @ np.linalg.cholesky(np.array(rho)).T
    return model.Past(tuple("abcdef"[:n]), np.array(ratio), np.array(z or ratio), x * 0.1,
                      np.full(n, 0.5))  # fmt: skip


def test_the_panel_puts_each_return_on_its_day_and_leaves_out_a_run_outside_it():
    p = model.panel({"b": sleeve([0.1, 0.2], date(2010, 1, 3)), "a": sleeve([0.3], FIRST),
                     "old": sleeve([0.4], date(2001, 1, 1))}, FIRST, date(2010, 1, 3))  # fmt: skip
    assert p.ids == ("a", "b")
    assert p.excess.tolist() == [[0.3, 0.0], [0.0, 0.0], [0.0, 0.1]]
    assert p.used.tolist() == [[0.5, 0.0], [0.0, 0.0], [0.0, 0.5]]
    assert p.starts.tolist() == [FIRST.toordinal(), FIRST.toordinal() + 2]


def test_weeks_end_on_the_day_before_the_choice():
    assert model.weekly(np.arange(16.0), 15, 2).tolist() == [sum(range(1, 8)), sum(range(8, 15))]
    with pytest.raises(ValueError, match="need 1 more days"):
        model.weekly(np.arange(16.0), 13, 2)


def test_the_z_score_is_that_of_the_probabilistic_sharpe_ratio():
    from statistics import NormalDist

    from open_familyoffice.evaluation.stats.metrics import psr

    row = noise(1, 0.001, 200)
    assert NormalDist().cdf(model.z_score(row)) == pytest.approx(psr(row))


def test_a_candidate_needs_history_activity_a_recent_period_and_a_gain():
    n = (END - FIRST).days
    idle = [0.5 if i % 100 == 0 else 0.0 for i in range(n)]
    p = a_panel(good=sleeve(noise(1, 0.001)), loses=sleeve(noise(2, -0.001)),
                idle=sleeve(noise(3, 0.001), used=idle),
                short=sleeve(noise(4, 0.001, 900), date(2012, 1, 1)),
                stopped=sleeve(noise(5, 0.001, (CHOICE - FIRST).days - 40)))  # fmt: skip
    seen = model.past(p, CHOICE)
    assert seen.ids == ("good",)
    assert seen.usual.tolist() == [0.5]
    assert seen.recent.shape == (model.MIN_WEEKS, 1)
    assert model.past(p, CHOICE, lambda s: s != "good").ids == ()


def test_a_choice_reads_no_day_from_its_date_on():
    runs = {s: noise(i, 0.0008) for i, s in enumerate("abcd")}
    cut = (CHOICE - FIRST).days
    later = {s: r[:cut] + [-9 * x for x in r[cut:]] for s, r in runs.items()}
    one, two = (model.past(a_panel(**{s: sleeve(r) for s, r in rs.items()}), CHOICE)
                for rs in (runs, later))  # fmt: skip
    assert one.ids == two.ids == tuple("abcd")
    for field in ("ratio", "z", "recent", "usual"):
        assert np.array_equal(getattr(one, field), getattr(two, field))
    changed = dict(runs, a=[*runs["a"][: cut - 1], 1.0, *runs["a"][cut:]])  # the day before
    assert (
        model.past(a_panel(**{s: sleeve(r) for s, r in changed.items()}), CHOICE).z[0] != one.z[0]
    )


def test_the_strongest_are_the_highest_z_scores_with_ties_to_the_lower_id():
    seen = a_past([0.1, 0.2, 0.3], np.eye(3), z=[2.0, 1.0, 2.0])
    assert model.strongest(seen, 2) == [0, 2]


def test_offsetting_prefers_a_weaker_strategy_with_a_low_correlation():
    rho = [[1.0, 0.95, 0.0], [0.95, 1.0, 0.0], [0.0, 0.0, 1.0]]
    seen = a_past([0.30, 0.29, 0.20], rho)
    assert model.strongest(seen, 2) == [0, 1]
    assert model.offsetting(seen, 2) == [0, 2]


def test_offsetting_stops_when_nothing_raises_the_ratio():
    # With no correlation, a second strategy needs more than 0.41 of the first one's ratio.
    assert model.offsetting(a_past([0.3, 0.05], np.eye(2)), 2) == [0]
    assert model.offsetting(a_past([0.3, 0.2], np.eye(2)), 5) == [0, 1]
    assert model.offsetting(replace(a_past([0.3], np.eye(1)), ids=()), 2) == []


@pytest.mark.parametrize("weights", model.WEIGHTS)
def test_the_sizes_give_the_risk_target_on_the_past(weights):
    from open_familyoffice.portfolio_weights import ledoit_wolf_cc

    seen = a_past([0.3, 0.2, 0.1], np.eye(3))
    seen = replace(seen, recent=seen.recent * np.array([1.0, 2.0, 4.0]))
    size = model.sizes(seen, [0, 2], weights)
    cov = ledoit_wolf_cc(seen.recent[:, [0, 2]])
    assert math.sqrt(size @ cov @ size * model.WEEKS_A_YEAR) == pytest.approx(0.10)
    assert size[0] > size[1]


def test_unknown_weights_raise():
    with pytest.raises(ValueError, match="unknown weights 'equal'"):
        model.sizes(a_past([0.3], np.eye(1)), [0], "equal")


def test_the_capital_is_cut_pro_rata_to_the_cap():
    assert model.capital(np.array([1.0, 0.5]), np.array([0.5, 0.5]), 1.0).tolist() == [0.5, 0.25]
    assert model.capital(np.array([9.0, 1.0]), np.array([1.0, 1.0]), 1.0).tolist() == [0.5, 0.5]


def test_a_pool_held_for_a_year_is_its_member_at_its_size():
    p = a_panel(a=sleeve(noise(1, 0.001)))
    returns, use = model.hold(p, {"a": 0.5}, CHOICE, END, 1.0)
    row = p.excess[(CHOICE - FIRST).days :, 0]
    assert returns == pytest.approx(0.5 * row)
    assert use == pytest.approx(np.full(len(row), 0.25))


def test_the_walk_pays_for_the_capital_it_moves_and_holds_cash_with_no_candidate():
    p = a_panel(a=sleeve(noise(1, 0.001)))
    half = date(2014, 7, 1)
    seen = {CHOICE: model.past(p, CHOICE), half: model.past(p, half, lambda _: False)}
    free, paid = (model.walk(p, seen, END, lambda s, _: range(len(s.ids)), cost=c)
                  for c in (0.0, 0.01))  # fmt: skip
    cut = (half - CHOICE).days
    assert paid.members == {"2014-01-01": ["a"], "2014-07-01": []}
    moved = paid.moved["2014-01-01"]
    assert 0 < moved <= 1.0
    assert paid.moved["2014-07-01"] == pytest.approx(moved)  # it sells what it held
    gap = free.returns - paid.returns
    assert gap[[0, cut]] == pytest.approx([0.01 * moved] * 2)
    assert np.count_nonzero(gap) == 2
    assert not free.returns[cut:].any()


def test_the_pairs_correlate_over_their_shared_weeks_only():
    n = 1820
    a, c = noise(1, 0.001, n), noise(2, 0.001, n)
    late = 700
    b = [-x for x in a[late:]]
    p = model.panel({"a": sleeve(a), "b": sleeve(b, FIRST + timedelta(days=late)), "c": sleeve(c),
                     "new": sleeve(c[:500], FIRST + timedelta(days=n - 500))},
                    FIRST, FIRST + timedelta(days=n - 1))  # fmt: skip
    rho, shared = model.pairs(p)
    assert rho[0, 1] == pytest.approx(-1.0)
    assert shared[0, 1] == (n - late) // 7
    x = model.weekly(p.excess, n, n // 7)
    assert rho[0, 2] == pytest.approx(np.corrcoef(x[:, 0], x[:, 2])[0, 1])
    assert np.isnan(rho[0, 3])  # under 156 shared weeks
    assert rho == pytest.approx(rho.T, nan_ok=True)


def test_the_map_counts_the_pairs_in_which_both_earn():
    a = noise(1, 0.0, 1820)
    p = model.panel({"a": sleeve([x + 0.001 for x in a]), "b": sleeve([0.001 - x for x in a]),
                     "c": sleeve([x - 0.001 for x in a])},
                    FIRST, FIRST + timedelta(days=1819))  # fmt: skip
    found = script.correlation_map(p, {"a": "x", "b": "y", "c": "x"})
    assert found["all"]["pairs"] == 3
    assert found["earning"] == 2
    assert found["both earn"]["pairs"] == found["both earn"]["below by 1.96 errors"] == 1
    assert found["both earn, one market"]["pairs"] == 0
    assert found["lowest"][0]["a"] == "a" and found["lowest"][0]["b"] == "b"
    assert found["lowest"][0]["rho"] == pytest.approx(-1.0)


def test_random_pools_repeat_and_differ_by_seed_and_date():
    seen = a_past([0.1] * 6, np.eye(6))
    one = script.at_random(1, 3)
    assert one(seen, CHOICE) == script.at_random(1, 3)(seen, CHOICE)
    assert len(set(one(seen, CHOICE))) == 3
    draws = {tuple(script.at_random(i, 3)(seen, d)) for i in range(5) for d in (CHOICE, END)}
    assert len(draws) > 5


def test_spy_is_the_benchmark_over_the_bills_inside_the_dates():
    record = {"series": [["2007-12-31T21:00:00+00:00", 0, 0.5],
                         ["2008-01-02T21:00:00+00:00", 0, 0.03],
                         ["2026-12-14T21:00:00+00:00", 0, 0.5]], "bills": [0, 0.01, 0]}  # fmt: skip
    row = script.spy(record)
    assert row[1] == pytest.approx(0.02)
    assert np.count_nonzero(row) == 1


def test_the_figures_are_over_whole_weeks():
    daily = np.array([5.0, *noise(1, 0.001, 700)])  # the odd day at the start is not in a week
    found = script.figures(daily, np.full(701, 0.5))
    week = np.array(daily[1:]).reshape(100, 7).sum(axis=1)
    assert found["mean"] == pytest.approx(week.mean() * model.WEEKS_A_YEAR)
    assert found["use"] == 0.5
    assert "use" not in script.figures(daily)


def test_the_study_reports_every_pool(monkeypatch):
    dates = (date(2014, 1, 1), date(2015, 1, 1))
    for name, value in {"DATES": dates, "END": date(2016, 1, 1), "KS": (1, 2), "K": 2,
                        "RANDOM_POOLS": 4, "REPS": 19}.items():  # fmt: skip
        monkeypatch.setattr(script, name, value)
    runs = {s: sleeve(noise(i, 0.0008, 2191)) for i, s in enumerate("abcd")}
    p = model.panel(runs, FIRST, date(2015, 12, 31))
    spy = np.array(noise(9, 0.0003, 730))
    found = script.study(p, {"a": "2013-06-30", "b": "2014-06-30"}, dict.fromkeys("abcd", "x"), spy)
    assert set(found["trials"]) == {f"{r}-{k}-{w}" for r in script.RULES for k in (1, 2)
                                    for w in model.WEIGHTS}  # fmt: skip
    assert found["candidates"] == {"2014-01-01": 4, "2015-01-01": 4}
    assert found["published candidates"] == {"2014-01-01": 1, "2015-01-01": 2}
    assert found["dsr"]["strongest"]["trials"] == 8
    assert found["dsr"]["strongest"]["registry"] == 4
    assert found["markets"]["strongest"] == {"x": 4}
    assert set(found["years"]["offsetting"]) == {"2014", "2015"}
    assert 0 <= found["random"]["below"]["strongest"] <= 1
    assert {"strongest", "offsetting", "both"} == set(found["pbo"])
    seen = {d: model.past(p, d) for d in dates}
    walks = (model.walk(p, seen, date(2016, 1, 1), script.choose(r, 2))
             for r in ("offsetting", "strongest"))  # fmt: skip
    ours, theirs = (script.weeks_of(w.returns) for w in walks)
    delta = ours.mean() / ours.std() - theirs.mean() / theirs.std()
    assert found["gap"]["delta"] == pytest.approx(delta * math.sqrt(model.WEEKS_A_YEAR))


def test_the_data_file_has_one_line_a_key_and_reads_back():
    report = {"a": {"b": [1.5, 2]}, "c": None}
    text = script.dumps(report)
    assert json.loads(text) == report
    assert len(text.splitlines()) == len(report) + 2
