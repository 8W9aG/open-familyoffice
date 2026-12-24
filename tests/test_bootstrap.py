"""Alternative paths: circular-block-bootstrapped drawdown and ruin (#445)."""

import tracemalloc
from datetime import UTC, datetime

import numpy as np
import pytest

from open_familyoffice.costs.costs import VENUES
from open_familyoffice.evaluation.harness import Run, Settings, evaluate
from open_familyoffice.evaluation.stats import bootstrap, stress
from open_familyoffice.evaluation.stats.metrics import max_drawdown
from open_familyoffice.units import Source
from tests.test_harness import _hold, _registry, _walk


def test_rare_large_loss_has_far_worse_five_percent_drawdown_than_realised():
    # Steady +0.5% gains with one rare -25% loss: realised drawdown is 25%, ending wealth > 1.
    returns = [0.005] * 49 + [-0.25] + [0.005] * 50
    realised = max_drawdown(returns)
    assert realised == pytest.approx(0.25)

    alt = bootstrap.alternative_paths(returns)
    assert alt == bootstrap.alternative_paths(returns, seed=0)
    # Resampled paths draw the crash block multiple times: 5% worst drawdown far exceeds 25%.
    assert alt.worst_drawdown > realised * 1.5
    assert alt.worst_drawdown > alt.median_drawdown >= 0.0
    assert alt.below_start > 0.0
    assert alt.ruin > 0.0
    assert alt.ruin_level == bootstrap.RUIN


def test_vectorized_paths_match_manual_circular_draws_and_edge_cases():
    # Compare directly against manual circular block draws and metrics.max_drawdown.
    values = [0.10, -0.20, 0.05, -0.10, 0.08, -0.15]
    starts = np.random.default_rng(0).integers(0, len(values), size=(10, 3))
    dds, ends = [], []
    for row in starts:
        path = [values[(int(s) + k) % len(values)] for s in row for k in range(2)][: len(values)]
        dds.append(max_drawdown(path))
        wealth = 1.0
        for r in path:
            wealth *= 1 + r
        ends.append(wealth)
    got = bootstrap.alternative_paths(values, block=2, reps=10, seed=0, ruin=0.25)
    assert got.median_drawdown == pytest.approx(float(np.quantile(dds, 0.5)))
    assert got.worst_drawdown == pytest.approx(float(np.quantile(dds, 0.95)))
    assert got.below_start == pytest.approx(sum(w < 1.0 for w in ends) / len(ends))
    assert got.ruin == pytest.approx(sum(d > 0.25 for d in dds) / len(dds))

    # All-negative series tests that peak starts at 1.0 and ruin uses strict >.
    losses = [-0.1, -0.1, -0.1, -0.1]
    exact_dd = max_drawdown(losses)
    alt = bootstrap.alternative_paths(losses, reps=20, seed=1, ruin=0.3)
    assert alt.median_drawdown == pytest.approx(exact_dd)
    assert alt.worst_drawdown == pytest.approx(exact_dd)
    assert alt.below_start == 1.0
    assert alt.ruin == 1.0
    assert bootstrap.alternative_paths(losses, reps=20, seed=1, ruin=exact_dd).ruin == 0.0

    # Zero-return series ends at exactly 1.0, so below_start (strict < 1.0) is 0.0.
    flat = bootstrap.alternative_paths([0.0] * 6, reps=20, seed=2)
    assert flat.median_drawdown == 0.0
    assert flat.worst_drawdown == 0.0
    assert flat.below_start == 0.0
    assert flat.ruin == 0.0


def test_block_length_keeps_clustered_losses_together_and_seed_reproduces():
    # Five consecutive -10% losses in a 100-period record stay clustered under block=5.
    clustered = [0.004] * 45 + [-0.10] * 5 + [0.004] * 50
    kept = bootstrap.alternative_paths(clustered, block=5, reps=500, seed=7)
    iid = bootstrap.alternative_paths(clustered, block=1, reps=500, seed=7)
    assert kept.worst_drawdown > iid.worst_drawdown

    # Same seed reproduces identically; a different seed changes the draw.
    assert kept == bootstrap.alternative_paths(clustered, block=5, reps=500, seed=7)
    assert kept != bootstrap.alternative_paths(clustered, block=5, reps=500, seed=8)


@pytest.mark.parametrize("chunk", [1, 7, 20])
def test_the_batch_size_never_changes_the_paths(monkeypatch, chunk):
    # 20 paths in batches of 1, of 7 (the last one is short) and of 20, against one batch (#3568).
    values = [0.10, -0.20, 0.05, -0.10, 0.08, -0.15, 0.02]
    whole = bootstrap.alternative_paths(values, block=2, reps=20, seed=3, ruin=0.25)
    monkeypatch.setattr(bootstrap, "CHUNK", chunk)
    assert bootstrap.alternative_paths(values, block=2, reps=20, seed=3, ruin=0.25) == whole


def test_each_path_is_evaluated_once(monkeypatch):
    rows = []
    cumprod = np.cumprod

    def counted(values, axis):
        rows.append(len(values))
        return cumprod(values, axis=axis)

    monkeypatch.setattr(bootstrap, "CHUNK", 8)
    monkeypatch.setattr(bootstrap.np, "cumprod", counted)
    bootstrap.alternative_paths([0.10, -0.20, 0.05], reps=20)
    assert rows == [8, 8, 4]


def test_below_start_reads_the_end_of_each_path():
    # Each path is the whole series from some start, so it ends at 0.9 × 0.9 × 1.5 > 1. A path
    # that starts with both losses is below 1 after two periods, but not at its end.
    paths = bootstrap.alternative_paths([-0.1, -0.1, 0.5], block=3, reps=50)
    assert paths.below_start == 0.0


def test_a_long_series_never_holds_every_path_at_once():
    # One array of all the paths is reps × n × 8 bytes. The deploy ran out of memory on it (#3568).
    n, reps = 2_000, 10 * bootstrap.CHUNK
    tracemalloc.start()
    try:
        bootstrap.alternative_paths([0.001, -0.001] * (n // 2), reps=reps)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < reps * n * 8


def test_alternative_paths_validates_bounds_and_handles_minimal_inputs():
    tiny = bootstrap.alternative_paths([0.05, -0.10], block=2, reps=2, seed=0)
    assert 0.0 <= tiny.median_drawdown <= tiny.worst_drawdown <= 1.0
    one_block = bootstrap.alternative_paths([0.05, -0.10], block=1, reps=2, seed=0)
    assert 0.0 <= one_block.below_start <= 1.0

    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.alternative_paths([0.01])
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.alternative_paths([0.01, -0.02], block=0)
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.alternative_paths([0.01, -0.02], block=3)
    with pytest.raises(ValueError, match="need n ≥ 2"):
        bootstrap.alternative_paths([0.01, -0.02], reps=1)
    with pytest.raises(ValueError, match="ruin"):
        bootstrap.alternative_paths([0.01, -0.02], ruin=0.0)
    with pytest.raises(ValueError, match="ruin"):
        bootstrap.alternative_paths([0.01, -0.02], ruin=1.0)


def test_evaluate_records_alternative_path_metrics_without_changing_verdict():
    short_run = Run(("2022-01-01",), (0.01,), 0.0, 0.0, (), False)
    assert stress._alternative_paths(short_run, 0) == {}
    two_run = Run(("2022-01-01", "2022-01-02"), (0.01, -0.02), 0.0, 0.0, (), False)
    assert len(stress._alternative_paths(two_run, 0)) == 4
    reg, s = _registry(["AAA"])
    e = evaluate(
        reg,
        {Source("prices", "AAA"): _walk(80, seed=4)},
        s,
        _hold,
        datetime(2022, 6, 1, tzinfo=UTC),
        Settings(VENUES["ibkr-us-stocks"], seed=3),
    )
    alt = bootstrap.alternative_paths([row[1] for row in e.series], seed=3)
    assert e.metrics["paths: median drawdown"].value == pytest.approx(alt.median_drawdown)
    assert e.metrics["paths: 5% worst drawdown"].value == pytest.approx(alt.worst_drawdown)
    assert e.metrics["paths: below start"].value == pytest.approx(alt.below_start)
    assert e.metrics["paths: ruin (50%)"].value == pytest.approx(alt.ruin)
    # The metrics are reported only; no check is added for them.
    assert not any("path" in c.name.lower() or "ruin" in c.name.lower() for c in e.checks)
