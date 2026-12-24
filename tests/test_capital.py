"""Capital use against the pool: gross exposure, its peak, and the overlap (#595)."""

import random

import pytest

from open_familyoffice import portfolios
from open_familyoffice.costs import capital
from open_familyoffice.evaluation.harness import Run, Settings
from open_familyoffice.portfolios import evaluate_portfolio
from tests.test_harness import AT, FREE
from tests.test_portfolios import TARGETS, _world


def run(held, returns=None):
    returns = returns or [0.01] * len(held)
    return Run(tuple(f"t{i}" for i in range(len(held))), tuple(returns), 0.0, 0.0, (), False,
               tuple(held))  # fmt: skip


ON, OFF = {"A": 1.0}, {}


# Gross exposure and the pool's use


def test_gross_exposure_sums_the_absolute_weights_so_a_short_counts_by_its_size():
    assert capital.gross(run([{"A": 0.6, "B": -0.4}, OFF, {"A": 1.5}])) == [1.0, 0.0, 1.5]


def test_the_pool_s_use_is_the_weighted_sum_on_each_period():
    uses = {"a": [1.0, 0.0, 2.0], "b": [0.0, 1.0, 1.0]}
    assert capital.pool_use(uses, {"a": 0.5, "b": 0.25}) == [0.5, 0.25, 1.25]
    assert capital.pool_use({}, {}) == []


def test_the_pool_s_use_refuses_other_times_or_a_missing_weight():
    with pytest.raises(ValueError, match="^the strategies' uses are on different times$"):
        capital.pool_use({"a": [1.0], "b": [1.0, 2.0]}, {"a": 1.0, "b": 1.0})
    with pytest.raises(ValueError, match="^no weight for b, c$"):
        capital.pool_use({"a": [1.0], "b": [1.0], "c": [0.0]}, {"a": 1.0})


def test_the_peak_of_a_weighted_sum_is_never_above_the_weighted_sum_of_the_peaks():
    r = random.Random(3)
    for _ in range(200):
        uses = {s: [r.random() * 2 for _ in range(20)] for s in "abc"}
        weights = {s: r.random() for s in "abc"}
        peak = max(capital.pool_use(uses, weights))
        assert peak <= sum(weights[s] * max(u) for s, u in uses.items()) + 1e-12


# The overlap


def test_strategies_that_alternate_overlap_0_and_identical_ones_overlap_1():
    on_off, off_on = [1.0, 0.0, 1.0, 0.0], [0.0, 1.0, 0.0, 1.0]
    assert capital.overlap(on_off, [0.5 * u for u in off_on], 0.5) == 0.0
    assert capital.overlap(on_off, [0.5 * u for u in on_off], 0.5) == 1.0


def test_a_part_overlap_is_the_rise_in_the_peak_over_the_strategy_s_own_peak():
    # The others peak at 1.0; the strategy, at weight 0.5 and use 1.0, adds 0.25 there.
    others, strategy = [1.0, 0.2, 0.75], [0.5, 1.0, 1.0]
    assert capital.overlap(strategy, others, 0.5) == pytest.approx((1.25 - 1.0) / 0.5)


def test_the_overlap_refuses_a_bad_weight_a_flat_strategy_or_other_times():
    with pytest.raises(ValueError, match="^the weight is 0, not above 0$"):
        capital.overlap([1.0], [1.0], 0)
    with pytest.raises(
        ValueError, match="^the strategy never holds a position, so it has no overlap$"
    ):
        capital.overlap([0.0, 0.0], [1.0, 1.0], 0.5)
    with pytest.raises(ValueError, match="^1 periods of the strategy against 2$"):
        capital.overlap([1.0], [1.0, 1.0], 0.5)
    with pytest.raises(ValueError, match="^0 periods of the strategy against 0$"):
        capital.overlap([], [], 0.5)


def test_the_return_on_capital_is_the_mean_return_over_the_mean_use():
    assert capital.return_on_capital([0.02, 0.0], [1.0, 0.0]) == pytest.approx(0.01 / 0.5)


# The report


def test_the_report_gives_the_pool_s_peak_and_each_strategy_s_overlap_and_return():
    alone = {"a": run([ON, OFF, ON, OFF] * 5, [0.02, 0.0] * 10),
             "b": run([OFF, ON, OFF, ON] * 5, [0.0, 0.01] * 10)}  # fmt: skip
    out = capital.report(alone, {"a": 0.5, "b": 0.5}, reps=50)
    assert out["capital peak"].value == 0.5
    assert out["capital overlap a"].value == 0.0 and out["capital overlap b"].value == 0.0
    assert out["return on capital a"].value == pytest.approx(0.02)
    assert out["return on capital b"].value == pytest.approx(0.01)
    assert all(e.se >= 0 for e in out.values())


def test_the_errors_come_from_one_seeded_draw_of_the_same_periods_for_every_strategy():
    r = random.Random(5)
    held = [{"A": r.random()} if r.random() < 0.7 else OFF for _ in range(40)]
    alone = {"a": run(held, [r.gauss(0, 0.01) for _ in held]),
             "b": run(list(reversed(held)), [r.gauss(0, 0.01) for _ in held])}  # fmt: skip
    first = capital.report(alone, {"a": 0.6, "b": 0.4}, reps=100, seed=1)
    assert first == capital.report(alone, {"a": 0.6, "b": 0.4}, reps=100, seed=1)
    other = capital.report(alone, {"a": 0.6, "b": 0.4}, reps=100, seed=2)
    assert other["capital overlap a"].se != first["capital overlap a"].se
    assert first["capital overlap a"].se > 0 and first["return on capital a"].se > 0
    assert first["capital peak"].se > 0


def test_every_error_of_the_report_shares_one_draw(monkeypatch):
    from open_familyoffice.evaluation.stats import metrics

    r = random.Random(5)
    held = [{"A": r.random()} if r.random() < 0.7 else OFF for _ in range(40)]
    alone = {"a": run(held, [r.gauss(0, 0.01) for _ in held]),
             "b": run(list(reversed(held)), [r.gauss(0, 0.01) for _ in held])}  # fmt: skip
    expected = capital.report(alone, {"a": 0.6, "b": 0.4}, reps=100, seed=1)
    drawn, draw = [], metrics.bootstrap_starts

    def counted(*args):
        drawn.append(args)
        return draw(*args)

    monkeypatch.setattr(capital, "bootstrap_starts", counted)
    monkeypatch.setattr(metrics, "bootstrap_starts", counted)
    # Five errors (the peak, and each strategy's overlap and return), one draw (#1748).
    assert capital.report(alone, {"a": 0.6, "b": 0.4}, reps=100, seed=1) == expected
    assert drawn == [(40, capital.BLOCK, 100, 1)]


def test_a_strategy_that_holds_nothing_or_has_no_weight_gets_no_overlap():
    alone = {"a": run([ON, ON]), "flat": run([OFF, OFF]), "none": run([ON, ON])}
    out = capital.report(alone, {"a": 1.0, "flat": 0.5, "none": 0.0}, reps=10)
    assert "capital overlap a" in out
    assert "capital overlap flat" not in out and "capital overlap none" not in out


def test_a_run_with_no_periods_gives_a_peak_of_0_and_no_overlap():
    assert capital.report({"a": run([])}, {"a": 1.0}) == {
        "capital peak": capital.Estimate(0.0, 0.0)
    }


def test_one_period_gives_no_error():
    out = capital.report({"a": run([ON])}, {"a": 1.0})
    assert out["capital peak"].se == 0.0 and out["capital overlap a"].se == 0.0


def test_a_draw_in_which_a_strategy_holds_nothing_counts_as_0(monkeypatch):
    seen = []

    def fake(statistic, n, block, reps, seed, starts):
        # A draw of the flat period twice, then of the part-held period twice.
        seen.append((statistic([1, 1]), statistic([0, 0]), block, reps, seed))
        return 0.0

    monkeypatch.setattr(capital, "bootstrap_se", fake)
    capital.report({"a": run([{"A": 0.4}, OFF], [0.03, 0.0])}, {"a": 1.0})
    assert seen == [
        (0.0, 0.4, 2, 1000, 0),
        (0.0, 1.0, 2, 1000, 0),
        (0.0, pytest.approx(0.075), 2, 1000, 0),
    ]  # the peak, overlap, return


def test_a_portfolio_passes_its_seed_to_the_bootstrap(monkeypatch):
    seen = []
    real = portfolios.use.report

    def spy(alone, weights, reps=1000, seed=0):
        seen.append(seed)
        return real(alone, weights, reps=5, seed=seed)

    monkeypatch.setattr(portfolios.use, "report", spy)
    reg, p, records = _world()
    evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE, seed=7))
    assert seen == [7]


def test_a_portfolio_s_evaluation_reports_its_capital_use():
    reg, p, records = _world()
    e = evaluate_portfolio(reg, records, p, TARGETS, AT, Settings(FREE))
    assert e.metrics["capital peak"].value == pytest.approx(1.0)  # 0.6 and 0.4, each fully in
    assert e.metrics["capital overlap a"].value == pytest.approx(1.0)  # both always in
    assert "return on capital b" in e.metrics
