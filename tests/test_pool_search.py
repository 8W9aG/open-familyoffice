"""A climb's search, and the deflated Sharpe ratio that counts it (#3485)."""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import replace

import numpy as np
import pytest

from open_familyoffice.betting import betting_portfolios
from open_familyoffice.evaluation.stats.metrics import dsr, psr
from open_familyoffice.evaluation.verdict import Case
from open_familyoffice.pooling import climb_report
from open_familyoffice.pooling.climb_pool import calendar_of, climb, path, scorer
from open_familyoffice.pooling.pool_spec import PoolSpec
from open_familyoffice.pooling.search import Search, deflated, found, joined, per_period
from open_familyoffice.units import SHARED_POOL
from tests.test_betting_portfolios import NOW, _portfolio, _rep
from tests.test_climb_pool import DAYS, RISK, _sleeve, _world

T = [f"2026-01-{k:02d}T00:00:00+00:00" for k in range(1, 32)]


def test_a_search_is_stated_a_year():
    s = found([0.1, 0.2, 0.3], 100.0)
    assert (s.trials, s.mean) == (3, pytest.approx(2.0))
    assert s.variance == pytest.approx(1.0)
    assert found([0.1], 100.0) == Search(1, pytest.approx(1.0), 0.0)
    assert found([], 100.0) == Search(0, 0.0, 0.0)


def test_searches_join_as_if_they_were_one():
    rng = random.Random(0)
    a, b = [rng.gauss(0, 1) for _ in range(5)], [rng.gauss(2, 3) for _ in range(8)]
    one = joined([found(a, 9.0), Search(0, 5.0, 5.0), found(b, 9.0)])
    whole = found([*a, *b], 9.0)
    assert one.trials == 13
    assert (one.mean, one.variance) == (pytest.approx(whole.mean), pytest.approx(whole.variance))
    assert joined([Search(1, 2.0, 0.0)]) == Search(1, 2.0, 0.0)
    assert joined([]) == Search(0, 0.0, 0.0)


def test_a_variance_a_year_is_one_per_period_on_the_calendar():
    daily = per_period(365.25, T)
    assert daily == pytest.approx(1.0)
    assert per_period(365.25, T[::2]) == pytest.approx(2.0)  # half the periods a year
    assert per_period(3.0, T[:1]) == 3.0


def test_the_climb_gives_the_sharpe_ratio_of_each_pool_it_scores():
    cal = calendar_of({"good": _sleeve(0.0008, 0.01, seed=1), "bad": _sleeve(-0.001, 0.01, seed=5)},
                      DAYS, RISK)  # fmt: skip
    seen: list[float] = []
    steps = climb(cal, RISK, 1.0, reps=20, sharpes=seen)
    assert [s.chosen for s in steps] == ["good", None]
    own = {}
    for pool in (("bad",), ("good",), ("good", "bad")):
        excess, _use = path(cal, pool, 1.0)
        own[pool] = excess.mean() / excess.std()
    assert seen == pytest.approx([own["bad",], own["good",], own["good", "bad"]])
    scorer(cal, np.zeros((1, 1), dtype=int), RISK, 1.0, seen)([])
    assert len(seen) == 3  # an empty pool has no spread, so it is no trial


def test_the_report_states_the_search_of_every_cap():
    report = climb_report.run("p", _world(), DAYS, 0.10, (1.0, 3.0), 20, 0, lambda _s: None)
    parts = [Search(**c["search"]) for c in report["climbs"]]
    scored = [sum(len(s.scores) for s in found_) for found_ in report["_steps"].values()]
    assert [p.trials for p in parts] == scored
    assert Search(**report["search"]) == joined(parts)
    first = report["climbs"][0]
    assert set(first["sizes"]) == set(first["members"]) and min(first["sizes"].values()) > 0


def test_a_climbed_pool_s_dsr_counts_its_search():
    rng = random.Random(4)
    returns = [rng.gauss(0.002, 0.01) for _ in T]
    runs = {"a": _rep(T, returns, exposures=[1.0] * 31), "b": _rep(T, [0.0] * 31)}
    plain = replace(_portfolio(SHARED_POOL), pool=PoolSpec())
    spec = PoolSpec(trials=500, variance=2.0)
    one = betting_portfolios.evaluate(plain, runs, "daily", NOW)
    many = betting_portfolios.evaluate(replace(plain, pool=spec), runs, "daily", NOW)
    none = betting_portfolios.evaluate(replace(plain, pool=None), runs, "daily", NOW)
    assert one.metrics["dsr"].value == none.metrics["dsr"].value == pytest.approx(psr(returns))
    assert many.metrics["dsr"].value == pytest.approx(dsr(returns, 500, 2.0 / 365.25))
    assert many.metrics["dsr"].value < one.metrics["dsr"].value
    said = {e: next(c.reason for c in ev.checks if c.name == "deflated Sharpe ratio")
            for e, ev in (("one", one), ("many", many))}  # fmt: skip
    assert "over 1 trial(s)" in said["one"] and "over 500 trial(s)" in said["many"]
    assert statistics.fmean(returns) != 0 and math.isfinite(many.metrics["dsr"].value)


def test_two_trials_are_enough_for_a_variance_and_for_a_search():
    two = found([0.1, 0.3], 100.0)
    assert two.variance == pytest.approx(statistics.variance([1.0, 3.0]))
    ones = joined([found([0.1], 100.0), found([0.3], 100.0)])
    assert (ones.trials, ones.variance) == (2, pytest.approx(two.variance))
    case = Case("portfolios", "p", "t", T[0], T[-1], [[0.0] * 31], 0, 0.0, [], 0.0, True)
    counted = deflated(case, PoolSpec(trials=2, variance=1.0), T)
    assert (counted.trials, counted.variance) == (2, pytest.approx(1 / 365.25))
    assert deflated(case, PoolSpec(trials=1, variance=1.0), T) is case
