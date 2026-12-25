"""Tests for the in-market figures' exit costs (#4221)."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs.costs import CostModel
from open_familyoffice.evaluation import in_market as im
from open_familyoffice.evaluation.evaluation import Estimate
from open_familyoffice.evaluation.exposure_benchmark import (
    NULL_P,
    NULL_PCT,
    exposure_null,
    report,
)
from open_familyoffice.evaluation.harness import Market, Settings, simulate
from open_familyoffice.phases import source_keys
from open_familyoffice.site.labels import FLAT

RATE = 0.001  # the fee of a fill, as a share of its value
FEE = CostModel("fee", lambda p, q, _m: RATE * p * q, "https://example.org/", "2026-01-01",
                "direct")  # fmt: skip


def _market(n: int) -> Market:
    """A flat price for ``n`` days, so every return is a cost."""
    times = [datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i) for i in range(n)]
    return Market(tuple(times), {"AAA": dict.fromkeys(times, 100.0)}, {}, {"AAA": {}})


def _run(days: set[int], n: int = 8):
    """A run that holds the whole book in AAA on ``days`` only."""
    m = _market(n)
    held = {m.times[i] for i in days}
    return simulate(m, lambda now, _w: {"AAA": 1.0} if now in held else {}, FEE, 10_000.0)


def test_a_one_period_spell_pays_its_entry_and_its_exit():
    run = _run({2})
    assert run.returns[2] < 0 and run.returns[3] < 0  # the exit falls on the day after
    found = im.report(run, run)
    assert found[im.IN_PERIODS].value == 1.0
    # The spell's return is the whole change in wealth from before it to after its exit.
    wealth = math.prod(1 + r for r in run.returns)
    assert found[im.IN_RETURN].value == pytest.approx(wealth - 1, rel=1e-12)
    assert found[im.IN_RETURN].value == pytest.approx(-2 * RATE, rel=0.01)
    assert found[im.IN_BENCH_RETURN].value == pytest.approx(run.returns[2])  # as it was


def test_each_spell_pays_one_exit_in_its_last_period():
    run = _run({1, 2, 4})
    exposures = [sum(h.values()) for h in run.held]
    paid = im.with_exits(run.returns, exposures, run.drags)
    changed = [i for i, (a, b) in enumerate(zip(paid, run.returns, strict=True)) if a != b]
    assert changed == [2, 4]
    assert paid[2] == pytest.approx(run.returns[2] - run.drags[3] * (1 + run.returns[2]))


def test_a_spell_that_is_open_at_the_end_pays_no_exit():
    run = _run({5, 6})  # 8 times give 7 periods, so period 6 is the last
    exposures = [sum(h.values()) for h in run.held]
    assert exposures[-1] > 0
    assert im.with_exits(run.returns, exposures, run.drags) == list(run.returns)


def test_a_cost_between_held_periods_stays_where_it_is():
    assert im.with_exits([0.01, 0.02], [1.0, 0.5], [0.0, 0.003]) == [0.01, 0.02]
    assert im.with_exits([0.01, 0.02], [0.0, 0.0], [0.0, 0.003]) == [0.01, 0.02]


def test_no_costs_leave_the_returns_as_they_are():
    assert im.with_exits((0.01, 0.0), [1.0, 0.0], ()) == [0.01, 0.0]


def test_the_pool_check_fails_when_the_exits_take_the_edge():
    # Before its exits, the rule earns about 5 bps a held day. Each exit costs 10 bps.
    exposures = [1.0, 0.0] * 20
    returns = [0.0004 + 0.0002 * (i % 4 == 0) if i % 2 == 0 else -0.001 for i in range(40)]
    drags = [0.0, 0.001] * 20
    null = {NULL_P: Estimate(0.01)}
    half = im.in_market(returns, [0.0] * 40, exposures)
    whole = im.in_market(returns, [0.0] * 40, exposures, (), drags)
    assert im.pool_candidate(True, half | null).passed is True
    assert im.pool_candidate(True, whole | null).passed is False
    assert whole[im.IN_PERIODS] == half[im.IN_PERIODS]
    assert whole[im.IN_RETURN].value == pytest.approx(half[im.IN_RETURN].value - 0.001, rel=1e-3)
    assert whole[im.IN_EXCESS].value < 0 < half[im.IN_EXCESS].value


def test_a_run_that_never_held_has_no_figures():
    run = _run(set())
    assert im.report(run, run) == {}


def test_a_change_to_the_in_market_figures_keeps_the_cached_simulations():
    assert "evaluation/in_market.py" in source_keys.JUDGING


def test_two_periods_are_enough_for_the_sharpe_ratios():
    found = im.in_market([0.01, 0.03], [-0.03, -0.01], [1.0, 1.0])
    assert {im.IN_SHARPE, im.IN_PSR, im.IN_BENCH_SHARPE, im.IN_SHARPE_DIFF} <= found.keys()
    assert found[im.IN_BENCH_SHARPE].value < 0  # both of its returns are losses


def test_a_benchmark_with_only_rounding_noise_has_no_sharpe_ratio():
    found = im.in_market([0.01, 0.03], [0.0, FLAT], [1.0, 1.0])
    assert im.IN_SHARPE in found and im.IN_BENCH_SHARPE not in found


def test_the_exposure_null_is_drawn_with_the_settings_seed():
    m, days = _market(40), {3, 9, 17, 26}
    closes = {t: 100.0 * (1 + 0.01 * math.sin(i)) for i, t in enumerate(m.times)}
    m = Market(m.times, {"AAA": closes}, {}, {"AAA": {}})
    held = {m.times[i] for i in days}
    run = simulate(m, lambda now, _w: {"AAA": 1.0} if now in held else {}, FEE, 10_000.0)
    base = simulate(m, lambda _now, w: w or {"AAA": 1.0}, FEE, 10_000.0)
    found = report(run, m, Settings(FEE, seed=7), benchmark=base, excess=False)
    exposures = [sum(h.values()) for h in run.held]
    want = exposure_null(run.returns, base.returns, exposures, run.bills, seed=7)
    assert (found[NULL_PCT].value, found[NULL_P].value) == want
    assert not found.keys() & {im.IN_RETURN, im.IN_PSR}  # the judge phase adds them


def test_the_pool_check_s_text_names_what_is_missing_or_the_result():
    few = im.pool_candidate(True, {im.IN_PERIODS: Estimate(5.0)}).reason
    names = ", ".join((im.IN_RETURN, im.IN_PSR, NULL_P))
    assert few == f"not enough in-market data to judge (missing {names})"
    figures = {im.IN_PERIODS: Estimate(5.0), im.IN_RETURN: Estimate(-0.01),
               im.IN_PSR: Estimate(0.2), NULL_P: Estimate(0.5)}  # fmt: skip
    assert im.pool_candidate(True, figures).reason.startswith("does not qualify for the shared")
