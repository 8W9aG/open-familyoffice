"""Correlation with the pool in a crash, part S4 of the pool score (#594)."""

import random
import statistics
from datetime import UTC, datetime

import pytest

from open_familyoffice.evaluation import conditions, crash
from open_familyoffice.evaluation.stats.metrics import cvar
from open_familyoffice.evaluation.stats.stress import MODELS, condition_labels
from open_familyoffice.units import Source
from tests.test_stress import _market

N = 400


def _members(seed=1, n=N):
    r = random.Random(seed)
    common = [r.gauss(0, 0.01) for _ in range(n)]
    return [[c + r.gauss(0, 0.005) for c in common], [c + r.gauss(0, 0.01) for c in common]]


def _crasher(base, seed=2):
    """Uncorrelated on average, but falls with the pool on its worst 5% of periods."""
    r = random.Random(seed)
    worst = set(sorted(range(len(base)), key=base.__getitem__)[: len(base) // 20])
    return [2 * p if i in worst else r.gauss(0, 0.01) - 0.6 * p for i, p in enumerate(base)]


# The weights and the pool


def test_the_weights_are_inverse_volatility_and_sum_to_one():
    calm, wild = [1.0, -1.0, 1.0, -1.0], [2.0, -2.0, 2.0, -2.0]
    assert crash.weights([calm, wild]) == pytest.approx([2 / 3, 1 / 3])
    assert crash.pool([calm, wild]) == pytest.approx([4 / 3, -4 / 3, 4 / 3, -4 / 3])


def test_a_member_with_no_spread_has_no_weight():
    with pytest.raises(
        ValueError, match="^a series has no spread, so it has no inverse-volatility weight$"
    ):
        crash.weights([[1.0, -1.0], [0.5, 0.5]])


# The crash correlation


def test_the_crash_correlation_reads_only_the_pool_s_worst_periods():
    pool = [0.0] * 57 + [-0.03, -0.02, -0.01]  # its worst ⌈5% of 60⌉ = 3 are the last
    strategy = [0.01 * (-1) ** i for i in range(57)] + [-0.3, -0.2, -0.1]
    assert crash.crash_correlation(strategy, pool) == pytest.approx(1.0)
    assert crash.crash_correlation([-s for s in strategy], pool) == pytest.approx(-1.0)


def test_a_crash_of_fewer_than_three_periods_is_refused():
    with pytest.raises(ValueError, match="2 periods in the crash: need at least 3"):
        crash.crash_correlation([0.1, 0.2] * 20, [0.1, 0.3] * 20)  # ⌈5% of 40⌉ = 2
    assert crash.crash_correlation([0.1, 0.2, 0.4] * 14, [0.1, 0.3, 0.2] * 14)  # 42: 3


# The report


def test_a_strategy_that_falls_with_the_pool_in_a_crash_is_caught():
    members = _members()
    strategy = _crasher(crash.pool(members))
    out = crash.report(strategy, members, reps=200)
    assert abs(out["pool correlation"].value) < 0.2  # uncorrelated on average
    assert out["pool crash correlation"].value > 0.95  # but not in a crash
    assert out["pool CVaR change"].value < 0  # and it makes the pool's worst periods worse
    assert all(e.se is not None and e.se > 0 for e in out.values())


def test_a_hedge_has_a_negative_crash_correlation_and_eases_the_pool_s_worst_periods():
    members = _members()
    r = random.Random(3)
    hedge = [r.gauss(0, 0.003) - p for p in crash.pool(members)]
    out = crash.report(hedge, members, reps=50)
    assert out["pool crash correlation"].value < -0.5
    assert out["pool CVaR change"].value > 0


def test_the_cvar_change_is_the_joined_pool_s_cvar_minus_the_pool_s():
    members = _members()
    strategy = _crasher(crash.pool(members))
    joined = crash.pool([*members, strategy])
    want = cvar(joined, 0.05) - cvar(crash.pool(members), 0.05)
    assert crash.report(strategy, members, reps=0)["pool CVaR change"].value == want


def test_the_bootstrap_draws_the_same_periods_for_the_strategy_and_the_pool():
    member = _members(n=100)[0]
    out = crash.report(member, [member], reps=50)  # the strategy is the pool's one member
    assert out["pool correlation"].value == pytest.approx(1.0)
    assert out["pool correlation"].se == pytest.approx(0.0, abs=1e-9)  # unpaired: above 0


def test_the_same_seed_gives_the_same_errors_and_another_seed_others():
    members = _members(n=100)
    strategy = _crasher(crash.pool(members))
    first = crash.report(strategy, members, reps=30, seed=4)
    assert crash.report(strategy, members, reps=30, seed=4) == first
    assert crash.report(strategy, members, reps=30, seed=5) != first


def test_a_metric_needs_two_draws_for_an_error():
    members = _members(n=100)
    strategy = _crasher(crash.pool(members))
    assert crash.report(strategy, members, reps=1)["pool correlation"].se is None
    assert crash.report(strategy, members, reps=2)["pool correlation"].se is not None


def test_a_draw_with_no_spread_is_left_out():
    members = [[1.0, -1.0, 1.0, -1.0]]
    strategy = [0.5, -0.4, 0.3, -0.2]
    out = crash.report(strategy, members, reps=300, q=1.0)  # some draws repeat one period
    assert out["pool correlation"].se is not None


def test_a_short_sample_has_no_crash_correlation():
    members = _members(n=40)
    out = crash.report(crash.pool(members)[::-1], members, reps=5)
    assert "pool crash correlation" not in out and "pool correlation" in out


def test_the_correlation_in_each_market_condition():
    members = _members(n=120)
    base = crash.pool(members)
    labels = [0 if i % 3 else 1 for i in range(120)]
    labels[0] = None
    strategy = [p if label == 0 else -p for p, label in zip(base, labels, strict=True)]
    out = crash.report(strategy, members, {"mixture": labels}, reps=20)
    k = conditions.STATES
    assert out[f"pool correlation, mixture condition 1 of {k}"].value == pytest.approx(1.0)
    assert out[f"pool correlation, mixture condition 2 of {k}"].value == pytest.approx(-1.0)
    assert f"pool correlation, mixture condition 3 of {k}" not in out  # no period in it


def test_a_condition_needs_three_periods():
    members = _members(n=60)
    labels = [0] * 54 + [1, 1, 1] + [2, 2, None]
    out = crash.report(crash.pool(members), members, {"Markov": labels}, reps=5)
    assert f"pool correlation, Markov condition 2 of {conditions.STATES}" in out  # 3 periods
    assert f"pool correlation, Markov condition 3 of {conditions.STATES}" not in out  # 2
    with pytest.raises(ValueError, match="^2 periods in condition 2: need 3$"):
        crash._in_condition([0.1] * 60, [0.2] * 60, labels, 2)


def test_the_report_draws_1000_times_from_seed_0_by_default():
    members = _members(n=60)
    strategy = _crasher(crash.pool(members))
    assert crash.report(strategy, members) == crash.report(strategy, members, reps=1000, seed=0)
    assert crash.report(strategy, members) != crash.report(strategy, members, reps=999, seed=0)


@pytest.mark.parametrize(
    ("members", "labelled", "match"),
    [
        ([], None, "^the pool has no members$"),
        ([[0.1, 0.2]], None, "every series must have the strategy's 3 periods"),
        ([[0.1, 0.2, 0.3]], {"mixture": [0, 1]}, "every series must have the strategy's 3"),
    ],
)
def test_a_malformed_pool_is_refused(members, labelled, match):
    with pytest.raises(ValueError, match=match):
        crash.report([0.1, 0.3, 0.2], members, labelled)


def test_a_pool_with_no_spread_is_refused_on_the_whole_sample():
    with pytest.raises(ValueError, match="no spread"):
        crash.report([0.1, 0.3, 0.2], [[0.1, 0.1, 0.1]])


# The labels


def test_the_condition_labels_give_each_model_one_label_per_time():
    r = random.Random(5)
    closes = [100.0]
    for _ in range(conditions.FIRST + 40):
        closes.append(closes[-1] * (1 + r.gauss(0, 0.01)))
    m = _market({"A": closes})
    factor = Source("fred", "BAA10Y")
    lines = [{"time": t.isoformat(), "seen_at": t.isoformat(),
              "values": {"value": 2.0 + (i % 7) * 0.1}} for i, t in enumerate(m.times)]  # fmt: skip
    out = condition_labels(m.times, {factor: lines}, datetime(2030, 1, 1, tzinfo=UTC), [factor])
    assert list(out) == [name for name, _memory in MODELS]
    for labels in out.values():
        assert len(labels) == len(m.times) - 1  # one for each period between times
        found = {label for label in labels if label is not None}
        assert found and found <= set(range(conditions.STATES))
    assert statistics.fmean(label is None for label in out["mixture"]) < 1


def test_each_model_fits_with_its_own_memory(monkeypatch):
    seen = []

    def labels(rows, memory):
        seen.append(memory)
        return [0] * len(rows)

    monkeypatch.setattr(conditions, "labels", labels)
    t0 = datetime(2030, 1, 1, tzinfo=UTC)
    times = [t0.replace(day=d) for d in range(1, 5)]
    factor = Source("fred", "BAA10Y")
    lines = [{"time": t.isoformat(), "seen_at": t.isoformat(), "values": {"value": 1.0 + i}}
             for i, t in enumerate(times)]  # fmt: skip
    condition_labels(times, {factor: lines}, datetime(2031, 1, 1, tzinfo=UTC), [factor])
    assert seen == [memory for _name, memory in MODELS]
