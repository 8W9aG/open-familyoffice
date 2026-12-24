"""The pool score and its greedy selection: parts S2 and S6 (#596)."""

import random
import statistics
from datetime import UTC, datetime

import pytest

from open_familyoffice.evaluation import pool_score
from open_familyoffice.evaluation.harness import Run
from open_familyoffice.evaluation.pool_score import Member, achievable, score, select
from open_familyoffice.evaluation.trials import Ledger

FREE = 1e9  # a cap or a target so loose that it never binds
NOW = datetime(2026, 11, 29, tzinfo=UTC)


def gauss(n, mean, sd, seed):
    """Normal draws, shifted so that their sample mean is exactly ``mean``."""
    r = random.Random(seed)
    xs = [r.gauss(0, sd) for _ in range(n)]
    shift = mean - statistics.fmean(xs)
    return [x + shift for x in xs]


def held(returns, use=None):
    return Member(tuple(returns), tuple(use if use is not None else [1.0] * len(returns)))


def sharpe(returns):
    return statistics.fmean(returns) / statistics.pstdev(returns)


# The achievable return


def test_under_a_risk_bind_the_achievable_return_is_the_target_times_the_sharpe_ratio():
    p = held(gauss(400, 0.001, 0.01, 1))
    assert achievable([p], 0.02, FREE) == pytest.approx(0.02 * sharpe(p.returns))


def test_under_a_capital_bind_it_is_the_cap_over_the_peak_use_times_the_mean():
    p = held(gauss(100, 0.001, 0.01, 2), [0.5] * 50 + [2.0] * 50)
    assert achievable([p], FREE, 3.0) == pytest.approx(3.0 / 2.0 * statistics.fmean(p.returns))


def test_the_tighter_of_the_two_binds():
    p = held(gauss(200, 0.001, 0.01, 3))
    by_risk = achievable([p], 0.01, FREE)
    assert achievable([p], 0.01, 1e-6) < by_risk  # the cap binds first
    assert achievable([p], 0.01, 1e6) == pytest.approx(by_risk)


def test_an_empty_pool_or_one_that_holds_nothing_has_0():
    assert achievable([], 0.01, 1.0) == 0.0
    assert achievable([held([0.01, -0.01], [0.0, 0.0])], 0.01, 1.0) == 0.0


def test_a_pool_whose_returns_cancel_is_scaled_by_the_cap():
    # Two mirror images with the same spread: the pool's return is flat at 0.
    a = held([0.01, -0.01, 0.02, -0.02])
    b = held([-0.01, 0.01, -0.02, 0.02])
    assert achievable([a, b], 0.01, 2.0) == pytest.approx(0.0)


def test_a_member_with_no_spread_is_refused():
    with pytest.raises(ValueError, match="no spread"):
        achievable([held([0.01, 0.01])], 0.01, 1.0)


# The score


def test_at_inverse_volatility_weights_an_uncorrelated_strategy_needs_0_41_of_the_pool_s_sharpe():
    # Same volatility and no correlation: equal weights, so the pool's Sharpe ratio becomes
    # (SR_p + SR_s) / sqrt(2). It rises only if SR_s > (sqrt(2) - 1) SR_p, about 0.414 SR_p.
    n = 2000
    p = gauss(n, 0.002, 0.01, 4)  # SR 0.2
    noise = gauss(n, 0.0, 0.01, 5)
    # Remove the sample correlation, so the threshold is exact.
    beta = statistics.covariance(noise, p) / statistics.variance(p)
    free = [e - beta * (x - 0.002) for e, x in zip(noise, p, strict=True)]
    free = [e * 0.01 / statistics.pstdev(free) for e in free]
    centred = [e - statistics.fmean(free) for e in free]

    def at(sr):
        return held([e + sr * 0.01 for e in centred])

    members = {"p": held(p), "above": at(0.09), "below": at(0.075)}
    assert score("above", ["p"], members, 0.01, FREE) > 0
    assert score("below", ["p"], members, 0.01, FREE) < 0


def test_a_strategy_that_echoes_the_pool_with_a_lower_sharpe_ratio_lowers_the_score():
    n = 600
    p = held(gauss(n, 0.002, 0.01, 6))
    echo = held([0.9 * x + 0.1 * e for x, e in zip(p.returns, gauss(n, -0.001, 0.01, 7),
                                                    strict=True)])  # fmt: skip
    assert score("echo", ["p"], {"p": p, "echo": echo}, 0.01, FREE) < 0


def test_under_a_capital_bind_a_strategy_that_alternates_beats_one_that_peaks_with_the_pool():
    n = 200
    on_even = [1.0 if t % 2 == 0 else 0.0 for t in range(n)]
    on_odd = [1.0 - u for u in on_even]
    p = held(gauss(n, 0.001, 0.01, 7), on_even)
    returns = gauss(n, 0.001, 0.01, 8)
    members = {"p": p, "alternates": held(returns, on_odd), "together": held(returns, on_even)}
    assert score("alternates", ["p"], members, FREE, 1.0) > score("together", ["p"], members,
                                                                   FREE, 1.0)  # fmt: skip


def test_the_first_score_is_the_strategy_s_own_achievable_return():
    a = held(gauss(100, 0.001, 0.01, 9))
    assert score("a", [], {"a": a}, 0.01, FREE) == achievable([a], 0.01, FREE)


# The selection


def world(n=300):
    return {"p": held(gauss(n, 0.002, 0.01, 10)),
            "good": held(gauss(n, 0.002, 0.01, 11)),
            "bad": held(gauss(n, -0.002, 0.01, 12))}  # fmt: skip


def test_the_selection_adds_the_strategies_that_raise_the_score_and_stops_at_the_rest():
    steps = select(world(), [], 0.01, FREE, reps=100)
    assert [s.chosen for s in steps] == ["good", "p", None] or \
        [s.chosen for s in steps] == ["p", "good", None]  # fmt: skip
    last = steps[-1]
    assert last.pool in (("good", "p"), ("p", "good")) and set(last.scores) == {"bad"}
    assert last.scores["bad"].value < 0 and last.low["bad"] <= 0
    assert all(e.se is None or e.se > 0 for s in steps for e in s.scores.values())


def test_every_strategy_joins_when_each_adds():
    members = {k: v for k, v in world().items() if k != "bad"}
    steps = select(members, [], 0.01, FREE, reps=100)
    assert [s.chosen is not None for s in steps] == [True, True]


def test_the_selection_starts_from_a_given_pool_and_is_repeatable_with_its_seed():
    first = select(world(), ["p"], 0.01, FREE, reps=50, seed=3)
    assert first[0].pool == ("p",) and set(first[0].scores) == {"good", "bad"}
    assert first == select(world(), ["p"], 0.01, FREE, reps=50, seed=3)
    assert select(world(), ["p"], 0.01, FREE, reps=50) == select(world(), ["p"], 0.01, FREE,
                                                                  reps=50, seed=0)  # fmt: skip
    other = select(world(), ["p"], 0.01, FREE, reps=50, seed=4)
    assert other[0].scores["good"].se != first[0].scores["good"].se


def _fixed(ties):
    """A tie function that ignores the pool: each candidate's fixed values, or None."""
    return lambda _pool, s: ties.get(s)


def test_near_identical_strategies_tie_and_the_tie_goes_to_the_lower_crash_correlation():
    n = 300
    base = gauss(n, 0.003, 0.01, 13)
    twin = [x + e for x, e in zip(base, gauss(n, 0.0, 1e-5, 14), strict=True)]
    members = {"a": held(base), "b": held(twin)}
    leader = max(members, key=lambda s: score(s, [], members, 0.01, FREE))
    other = "b" if leader == "a" else "a"
    ties = {leader: (0.5, 0.0), other: (0.1, 0.9)}
    assert select(members, [], 0.01, FREE, reps=100, ties=_fixed(ties))[0].chosen == other
    # Then the down beta, then the id.
    ties = {leader: (0.1, 0.5), other: (0.1, 0.2)}
    assert select(members, [], 0.01, FREE, reps=100, ties=_fixed(ties))[0].chosen == other
    assert select(members, [], 0.01, FREE, reps=100, ties=_fixed({}))[0].chosen == "a"
    assert select(members, [], 0.01, FREE, reps=100)[0].chosen == "a"


def test_a_clear_leader_is_chosen_whatever_the_tie_breaks():
    members = {"strong": held(gauss(300, 0.004, 0.01, 15)),
               "weak": held(gauss(300, 0.0015, 0.01, 16))}  # fmt: skip
    ties = {"strong": (0.9, 0.9), "weak": (0.0, 0.0)}
    assert select(members, [], 0.01, FREE, reps=200, ties=_fixed(ties))[0].chosen == "strong"


def test_a_draw_with_no_spread_is_left_out_of_that_candidate_s_draws(monkeypatch):
    members = {"a": held([0.01, 0.01, 0.01, 0.03]), "b": held(gauss(4, 0.01, 0.01, 17))}
    draws = iter([[0, 1, 2, 0], [0, 1, 2, 3]])  # the first draw gives "a" no spread
    monkeypatch.setattr(pool_score, "stationary", lambda n, q, rng: next(draws))
    step = select(members, [], 0.01, FREE, reps=2)[0]
    assert step.scores["a"].se is None  # one draw left
    assert step.scores["b"].se is not None


def test_a_candidate_with_no_draw_has_no_quantile_and_doesn_t_join():
    members = {"a": held([0.01, 0.03])}
    step = select(members, [], 0.01, FREE, reps=0)[0]
    assert step.low["a"] is None and step.chosen is None


def test_the_selection_refuses_other_periods_or_an_unknown_start():
    with pytest.raises(ValueError, match="^every member's series must be on the same periods$"):
        select({"a": held([0.01, 0.02]), "b": held([0.01, 0.02, 0.03])}, [], 0.01, 1.0)
    with pytest.raises(ValueError, match="same periods"):
        select({"a": Member((0.01, 0.02), (1.0,))}, [], 0.01, 1.0)
    with pytest.raises(ValueError, match="^the start pool has unknown members: x, y$"):
        select({"a": held([0.01, 0.02])}, ["y", "x"], 0.01, 1.0)
    assert select({}, [], 0.01, 1.0) == []


# The helpers


def test_one_score_beats_another_in_at_least_95_percent_of_the_shared_draws():
    a = [1.0] * 19 + [0.0]
    assert pool_score._beats(a, [0.5] * 20)  # 19 of 20: exactly 95%
    assert not pool_score._beats([1.0] * 18 + [0.0] * 2, [0.5] * 20)
    assert pool_score._beats([1.0, None], [0.5, 2.0])  # only the shared draw counts
    assert not pool_score._beats([None], [1.0])
    assert not pool_score._beats([1.0], [1.0])  # equal isn't above


def test_the_quantile_is_the_value_at_the_share_s_rank_rounded_down():
    values = list(range(100, 0, -1))
    assert pool_score._quantile(values, 0.05) == 6
    assert pool_score._quantile(values, 0.0) == 1
    assert pool_score._quantile(values, 1.0) == 100
    assert pool_score._quantile([3.0], 0.05) == 3.0


def test_a_member_from_a_run_is_its_excess_returns_and_gross_exposure():
    run = Run(("t0", "t1"), (0.02, -0.01), 0.0, 0.0, (), True, ({"A": 1.5, "B": -0.5}, {}),
              (0.001, 0.001))  # fmt: skip
    found = pool_score.member(run)
    assert found.returns == pytest.approx((0.019, -0.011)) and found.use == (2.0, 0.0)
    raw = Run(("t0",), (0.02,), 0.0, 0.0, (), False, ({"A": 1.0},))
    assert pool_score.member(raw) == Member((0.02,), (1.0,))
    short = Run(("t0", "t1"), (0.02, 0.01), 0.0, 0.0, (), False, ({}, {}), (0.001,))
    with pytest.raises(ValueError):  # bills on other periods
        pool_score.member(short)


# The ledger


def test_each_candidate_at_each_step_is_a_trial_of_the_pool(tmp_path):
    steps = select(world(), [], 0.01, FREE, reps=50)
    trials = pool_score.record(Ledger(tmp_path), "macro", steps, NOW, agent="t")
    assert len(trials) == 3 + 2 + 1 and {t.family for t in trials} == {"pool-macro"}
    chosen = [t.choices["candidate"] for t in trials if t.choices["chosen"]]
    assert chosen == [s.chosen for s in steps if s.chosen]
    lows = [step.low[c] for step in steps for c in sorted(step.scores)]
    assert [t.choices["low"] for t in trials] == lows
    assert [t.choices["step"] for t in trials] == [0, 0, 0, 1, 1, 2]
    assert Ledger(tmp_path).count("pool-macro") == 6 and {t.agent for t in trials} == {"t"}


def test_a_candidate_with_no_quantile_is_recorded_without_one(tmp_path):
    steps = select({"a": held([0.01, 0.03])}, [], 0.01, FREE, reps=0)
    (trial,) = pool_score.record(Ledger(tmp_path), "p", steps, NOW)
    assert "low" not in trial.choices and trial.choices["chosen"] is False


def test_the_selection_draws_1000_times_by_default(monkeypatch):
    calls = []

    def fake(n, q, rng):
        calls.append(q)
        return list(range(n))

    monkeypatch.setattr(pool_score, "stationary", fake)
    select({"a": held([0.01, 0.03, 0.02])}, [], 0.01, FREE)
    assert len(calls) == 1000 and set(calls) == {pool_score.Q}


def test_series_with_no_periods_draw_nothing():
    import statistics as stats

    members = {"a": Member((), ()), "b": Member((), ())}
    with pytest.raises(stats.StatisticsError):  # no draws are made, so the score is what fails
        select(members, [], 0.01, FREE, reps=3)
