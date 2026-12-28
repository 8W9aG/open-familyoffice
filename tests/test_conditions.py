"""Market conditions from public factors, fitted on the past only (#328)."""

import random

import numpy as np
import pytest

from open_familyoffice.evaluation import conditions
from open_familyoffice.evaluation.conditions import Fit, Moves, filtered, fit, labels


def _two_regimes(n=800, seed=1, switch=0.02):
    """Two factors whose mean and spread switch between a calm and a turbulent state."""
    r, state, rows, truth = random.Random(seed), 0, [], []
    for _ in range(n):
        if r.random() < switch:
            state = 1 - state
        calm = state == 0
        rows.append([r.gauss(0.0005 if calm else -0.002, 0.01 if calm else 0.04),
                     r.gauss(20.0 if calm else 35.0, 2.0)])  # fmt: skip
        truth.append(state)
    return rows, truth


@pytest.mark.parametrize("memory", [False, True])
def test_each_model_finds_two_planted_conditions_with_the_calm_one_first(memory):
    rows, truth = _two_regimes()
    model = fit(rows, 2, memory)
    found = filtered(model, rows).argmax(axis=1)
    assert np.mean(found == np.array(truth)) > 0.97
    assert model.means[0][1] == pytest.approx(20.0, abs=0.5)  # condition 0 is the calm one
    assert model.means[1][1] == pytest.approx(35.0, abs=0.5)
    assert (model.log_transitions is not None) == memory


@pytest.mark.parametrize("memory", [False, True])
def test_filtered_probabilities_sum_to_one(memory):
    rows, _ = _two_regimes(200)
    p = filtered(fit(rows, 3, memory), rows)
    assert p.shape == (200, 3)
    assert np.allclose(p.sum(axis=1), 1.0)


def test_the_markov_model_s_memory_steadies_its_labels():
    rows, _ = _two_regimes(600, seed=4)
    flips = {}
    for memory in (False, True):
        found = filtered(fit(rows, 2, memory), rows).argmax(axis=1)
        flips[memory] = int(np.sum(found[1:] != found[:-1]))
    assert flips[True] <= flips[False]


def test_the_markov_model_learns_how_long_a_condition_lasts():
    rows, _ = _two_regimes(1500, seed=2, switch=0.01)
    stay = np.exp(np.diag(fit(rows, 2, True).log_transitions))
    assert all(s > 0.95 for s in stay)


def test_fit_refuses_too_few_conditions_or_periods():
    with pytest.raises(ValueError, match="^k 1: need at least 2 conditions$"):
        fit([[0.0], [1.0]], 1, False)
    with pytest.raises(ValueError, match=r"^2 period\(s\): 3 conditions need at least 3$"):
        fit([[0.0], [1.0]], 3, False)


def test_a_fit_can_start_from_another_model():
    rows, _ = _two_regimes(400)
    first = fit(rows, 2, True)
    again = fit(rows, 2, True, first)
    assert np.allclose(again.means, first.means, rtol=1e-3, atol=1e-4)


def test_em_stops_once_the_gain_is_below_its_share_of_the_log_likelihood(monkeypatch):
    rows, _ = _two_regimes(100)
    scripted = iter([-1000.0, -999.0, -998.9995, -998.0, -997.0])
    calls = []
    real = conditions._expect

    def scripted_expect(model, x):
        gamma, moves, _ = real(model, x)
        calls.append(1)
        return gamma, moves, next(scripted)

    monkeypatch.setattr(conditions, "_expect", scripted_expect)
    fit(rows, 2, False)
    # Gains of 1, then 0.0005: below 1e-6 × 999, so EM stops at the third step.
    assert len(calls) == 3


def test_em_stops_early_when_it_has_converged(monkeypatch):
    rows, _ = _two_regimes(400)
    calls = []
    real = conditions._expect

    def counted(model, x):
        calls.append(1)
        return real(model, x)

    monkeypatch.setattr(conditions, "_expect", counted)
    fit(rows, 2, False)
    assert 1 < len(calls) < conditions.ITERATIONS


def test_a_condition_with_no_weight_keeps_its_parameters():
    x = np.array([[0.0], [1.0], [2.0]])
    before = Fit(np.log([0.5, 0.5]), np.log([[0.9, 0.1], [0.2, 0.8]]),
                 np.array([[1.0], [9.0]]), np.array([[1.0], [4.0]]))  # fmt: skip
    gamma = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0]])
    moves = Moves(np.array([0.0, -np.inf]), np.array([[np.log(0.3), np.log(0.2)],
                                                      [-np.inf, -np.inf]]))  # fmt: skip
    after = conditions._maximise(before, x, gamma, moves, np.array([1e-6]))
    assert after.means[1][0] == 9.0
    assert after.variances[1][0] == 4.0
    assert after.means[0][0] == pytest.approx(1.0)
    assert after.variances[0][0] == pytest.approx(2 / 3)
    assert np.allclose(np.exp(after.log_transitions), [[0.6, 0.4], [0.2, 0.8]])  # row 1 stays
    assert after.weights.tolist() == [0.0, -np.inf]


def test_a_variance_never_falls_below_the_floor():
    x = np.array([[5.0], [5.0], [5.0], [9.0]])
    before = Fit(np.array([0.5, 0.5]), None, np.array([[5.0], [9.0]]),
                 np.array([[1.0], [1.0]]))  # fmt: skip
    gamma = np.array([[1.0, 0.0], [1.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    after = conditions._maximise(before, x, gamma, None, np.array([0.25]))
    assert after.variances.tolist() == [[0.25], [0.25]]
    assert after.weights.tolist() == [0.75, 0.25]


def test_the_conditions_are_sorted_by_their_relative_variance():
    model = Fit(np.array([0.2, 0.8]), np.array([[0.7, 0.3], [0.1, 0.9]]),
                np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([[4.0, 4.0], [1.0, 1.0]]))  # fmt: skip
    out = conditions._sort(model, np.array([1.0, 1.0]))
    assert out.weights.tolist() == [0.8, 0.2]
    assert out.means.tolist() == [[3.0, 4.0], [1.0, 2.0]]
    assert out.log_transitions.tolist() == [[0.9, 0.1], [0.3, 0.7]]
    # The scale decides: relative to its own, the first factor's variance can rank first.
    scaled = conditions._sort(Fit(model.weights, None, model.means,
                                  np.array([[4.0, 1.0], [1.0, 9.0]])),
                              np.array([100.0, 1.0]))  # fmt: skip
    assert scaled.means.tolist() == [[1.0, 2.0], [3.0, 4.0]]


def test_turbulence_is_measured_from_each_factor_s_own_mean():
    x = np.array([[0.0, 100.0], [10.0, 100.1], [0.1, 99.9], [-9.0, 100.0]])
    first = conditions._start(x, 2, False, np.array([1e-6, 1e-6]))
    assert first.means[0].tolist() == pytest.approx([-4.5, 100.0])  # periods 0 and 3


def test_the_first_model_splits_the_periods_by_turbulence():
    x = np.array([[0.0], [10.0], [0.1], [-9.0]])
    first = conditions._start(x, 2, True, np.array([1e-6]))
    assert sorted(first.means[:, 0].tolist()) == pytest.approx([0.05, 0.5])
    assert first.means[0][0] == pytest.approx(0.05)  # the calm half: 0.0 and 0.1
    assert np.allclose(np.exp(first.log_transitions), [[0.9, 0.1], [0.1, 0.9]])
    assert np.exp(first.weights).tolist() == [0.5, 0.5]
    assert conditions._start(x, 2, False, np.array([1e-6])).log_transitions is None
    three = np.exp(conditions._start(x, 3, True, np.array([1e-6])).log_transitions)
    assert np.allclose(three, [[0.9, 0.05, 0.05], [0.05, 0.9, 0.05], [0.05, 0.05, 0.9]])


@pytest.mark.parametrize("memory", [False, True])
def test_a_label_never_changes_when_later_periods_are_added(memory):
    rows, _ = _two_regimes(260)
    whole = labels(rows, memory, k=2, first=100, step=40)
    for cut in (101, 139, 140, 141, 200, 259):
        assert labels(rows[:cut], memory, k=2, first=100, step=40) == whole[:cut]
    assert whole[:100] == [None] * 100
    assert all(label in (0, 1) for label in whole[100:])


def test_labels_follow_the_planted_conditions_out_of_sample():
    rows, truth = _two_regimes(800)
    found = labels(rows, True, k=2, first=200, step=50)
    pairs = [(f, t) for f, t in zip(found, truth, strict=True) if f is not None]
    assert len(pairs) == 600
    assert np.mean([f == t for f, t in pairs]) > 0.97


def test_labels_refit_on_the_periods_before_each_refit_only(monkeypatch):
    seen, models = [], []
    real = conditions.fit

    def spy(rows, k, memory, start=None):
        seen.append((len(rows), memory, start))
        models.append(real(rows, k, memory, start))
        return models[-1]

    monkeypatch.setattr(conditions, "fit", spy)
    rows, _ = _two_regimes(130)
    labels(rows, True, k=2, first=50, step=30)
    assert [(n, memory) for n, memory, _ in seen] == [(50, True), (80, True), (110, True)]
    # The first fit starts afresh, and each refit from the last fit.
    assert [start for _, _, start in seen] == [None, models[0], models[1]]


def _path_sums(model, x):
    """The likelihood, the expected transitions and the first period's posterior, by path."""
    from itertools import product

    k, n = len(model.weights), len(x)
    density = np.exp(conditions._log_densities(model, x))
    weights, transitions = np.exp(model.weights), np.exp(model.log_transitions)
    total, moves, first = 0.0, np.zeros((k, k)), np.zeros(k)
    for path in product(range(k), repeat=n):
        p = weights[path[0]] * density[0, path[0]]
        for t in range(1, n):
            p *= transitions[path[t - 1], path[t]] * density[t, path[t]]
        total += p
        first[path[0]] += p
        for t in range(n - 1):
            moves[path[t], path[t + 1]] += p
    return total, moves / total, first / total


def test_the_e_step_matches_a_sum_over_every_path():
    model = Fit(np.log([0.6, 0.4]), np.log([[0.8, 0.2], [0.3, 0.7]]),
                np.array([[0.0], [3.0]]), np.array([[1.0], [2.0]]))  # fmt: skip
    x = np.array([[0.1], [2.5], [3.4], [-0.4], [0.2]])
    likelihood, expected, first = _path_sums(model, x)
    gamma, moves, loglik = conditions._expect(model, x)
    assert loglik == pytest.approx(np.log(likelihood))
    assert np.exp(moves.sums) == pytest.approx(expected)
    assert np.exp(moves.first) == pytest.approx(first)
    assert gamma[0] == pytest.approx(first)
    assert gamma.sum(axis=1) == pytest.approx(np.ones(5))


def test_a_transition_too_small_for_a_float_is_kept_and_can_grow_again():
    """A plain float holds nothing below about 1e-324, so these moves were exactly 0 (#4620)."""
    model = Fit(np.log([0.5, 0.5]), np.array([[0.0, -900.0], [-900.0, 0.0]]),
                np.array([[0.0], [100.0]]), np.array([[1.0], [1.0]]))  # fmt: skip
    x = np.array([[0.0], [0.0], [100.0], [100.0]])
    gamma, moves, loglik = conditions._expect(model, x)
    # Each path that stays put misses two periods by 100 deviations: a log of about -10,000.
    # So the one likely path moves once, whatever that costs.
    assert gamma.argmax(axis=1).tolist() == [0, 0, 1, 1]
    assert moves.sums[0, 1] == pytest.approx(0.0)
    assert np.isfinite(moves.sums).all()
    assert loglik == pytest.approx(np.log(0.5) - 900 - 2 * np.log(2 * np.pi))
    after = conditions._maximise(model, x, gamma, moves, np.array([1e-6]))
    assert np.exp(after.log_transitions[0]) == pytest.approx([0.5, 0.5])
    assert filtered(model, x)[:, 1] == pytest.approx([0.0, 0.0, 1.0, 1.0])


@pytest.mark.filterwarnings("error")
def test_a_period_far_from_every_reachable_condition_still_has_probabilities():
    """The scaled densities of such a period were 0 where its prior was not, so 0 / 0 (#4620)."""
    model = Fit(np.array([0.0, -np.inf]), np.array([[0.0, -np.inf], [-np.inf, 0.0]]),
                np.array([[0.0], [100.0]]), np.array([[1.0], [1.0]]))  # fmt: skip
    x = np.array([[0.0], [100.0]])
    assert filtered(model, x).tolist() == [[1.0, 0.0], [1.0, 0.0]]
    gamma, _moves, loglik = conditions._expect(model, x)
    assert gamma.tolist() == [[1.0, 0.0], [1.0, 0.0]]
    assert loglik == pytest.approx(-5000 - np.log(2 * np.pi))


@pytest.mark.parametrize("memory", [False, True])
@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_a_fit_that_is_not_finite_raises(memory, bad):
    rows, _ = _two_regimes(60)
    rows[30][1] = bad
    with (
        np.errstate(all="ignore"),
        pytest.raises(ValueError, match="^the fit of 2 conditions on 60 periods is not finite$"),
    ):
        fit(rows, 2, memory)


def test_the_mixture_s_log_likelihood_is_the_sum_of_each_period_s():
    model = Fit(np.array([0.3, 0.7]), None, np.array([[0.0], [3.0]]), np.array([[1.0], [2.0]]))
    x = np.array([[0.1], [2.5], [30.0]])
    density = np.exp(conditions._log_densities(model, x))
    _gamma, moves, loglik = conditions._expect(model, x)
    assert moves is None
    assert loglik == pytest.approx(np.log(density @ model.weights).sum())


def test_labels_refuse_a_bad_step_or_first():
    with pytest.raises(ValueError, match="^step 0: need at least 1$"):
        labels([[0.0]] * 10, False, k=2, first=5, step=0)
    with pytest.raises(ValueError, match="^first 1: a fit of 2 conditions needs at least 2"):
        labels([[0.0]] * 10, False, k=2, first=1, step=1)
    assert labels([[0.0], [1.0], [2.0]], False, k=2, first=2, step=1)[:2] == [None, None]


def test_the_defaults_are_fixed_before_any_run():
    assert (conditions.STATES, conditions.REFIT, conditions.FIRST) == (4, 63, 252)


@pytest.mark.parametrize("memory", [False, True])
def test_each_period_s_probabilities_are_its_last_refit_s_filter_up_to_it(memory):
    rows, _ = _two_regimes(150)
    found = conditions.probabilities(rows, memory, k=2, first=50, step=30)
    assert found[:50] == [None] * 50
    model = None
    for r in range(50, 150, 30):
        model = fit(rows[:r], 2, memory, model)
        end = min(r + 30, 150)
        batch = filtered(model, rows[:end])  # the filter from the first period, never smoothed
        for t in range(r, end):
            assert found[t] == pytest.approx(batch[t], abs=1e-12)
    assert labels(rows, memory, k=2, first=50, step=30)[50:] == [
        int(np.argmax(p)) for p in found[50:]
    ]


def test_an_expanding_run_adds_one_period_at_a_time():
    rows, _ = _two_regimes(80)
    run = conditions.Expanding(True, k=2, first=40, step=20)
    assert run.add(rows[0]) is None and run.model is None
    for row in rows[1:40]:
        run.add(row)
    p = run.add(rows[40])
    assert p is not None and p.sum() == pytest.approx(1.0)
    assert run.rows == rows[:41] and run.probabilities[-1] is p
    assert conditions.MODELS == {"mixture": False, "markov": True}
    assert [s.symbol for s in conditions.FACTORS] == ["VIXCLS", "T10Y2Y"]
