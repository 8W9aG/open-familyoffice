"""The verdict (#12): the decision rule that the maintainer set on 2026-11-28."""

import random
import statistics
from dataclasses import replace
from datetime import date

import pytest

from open_familyoffice.bootstrap_blocks.gap_test import GapTest, against
from open_familyoffice.evaluation import verdict as v
from open_familyoffice.evaluation.evaluation import Check, Estimate, Evaluation
from open_familyoffice.evaluation.out_of_sample import only_choice_fails
from open_familyoffice.evaluation.stats.metrics import dsr, psr, sharpe_ratio
from open_familyoffice.evaluation.stats.overfitting import Pbo

T = 240


@pytest.fixture(autouse=True)
def pbo_calls(monkeypatch):
    """A stand-in for PBO, whose C(s, s/2) splits are slow: it records each call."""
    calls = []

    def fake(rows, s):
        calls.append((len(rows), s))
        return Pbo(0.25, (-1.0, 1.0), s)

    monkeypatch.setattr(v, "pbo", fake)
    return calls


def world(seed=1, trials=9):
    """A benchmark, noisy copies of it as trials, and a look-ahead oracle as the last row."""
    rng = random.Random(seed)
    bench = [rng.gauss(0.0005, 0.01) for _ in range(T)]
    rows = [[b + rng.gauss(0, 0.005) for b in bench] for _ in range(trials)]
    rows.append([abs(b) + 0.001 for b in bench])  # it knows each period's return in advance
    return bench, rows


def case(rows, bench, selected, **kw):
    variance = statistics.pvariance([sharpe_ratio(r) for r in rows]) if len(rows) > 1 else 0.0
    base = {
        "kind": "strategies", "unit": "x", "at": "2026-11-28T00:00:00+00:00",
        "start": "2020-01-01T00:00:00+00:00", "end": "2020-12-31T00:00:00+00:00", "rows": rows,
        "selected": selected, "variance": variance, "benchmark": bench,
        "excess_after_tax": 0.001, "oracle_caught": True, "reps": 200, "pbo_blocks": 8,
    }  # fmt: skip
    return v.Case(**(base | kw))


def test_the_rule_is_version_18_with_the_maintainers_levels():
    # StepM on alpha (#324), flat runs (#882), no-position runs (#861), and named benchmarks (#961).
    # Statistics over bills (#1562) and the harder of buy-and-hold and reset (#1903). The
    # window after the graph build for a strategy on edges (#2744). Futures without roll gaps
    # for a strategy that trades or reads one (#2836). The Sharpe ratio, not the mean, in the
    # excess check (#2948). Bets, not exposure, for a discrete event run (#3123). A 50% cap on
    # the drawdown of a paper trade (#3118). A tested monthly Sharpe gap at 10% (#3583). Price
    # impact on each fill (#3492). Result-selected portfolio cap (#4253). Hourly futures
    # off-contract filtering and daily-aligned rolls (#4350). Daily rolls that move to a near
    # jump (#4029).
    assert v.PROTOCOL_VERSION == 18 and v.MAX_DRAWDOWN == 0.50 and v.GAP_LEVEL == 0.10
    assert {8} == v.EDGES_ONLY and {10} == v.FUTURES_ONLY and {16} == v.CHOSEN_ONLY
    assert {17} == v.HOURLY_FUTURES_ONLY and {18} == v.MOVING_ONLY
    assert v.applies(False, 10) == 9 and v.applies(False, 10, futures=True) == 10
    assert v.applies(False, 16) == 15 and v.applies(False, 16, chosen=True) == 16
    assert v.applies(False, 17, futures=True) == 15 and v.applies(False, 17, hourly=True) == 15
    assert v.applies(False, 17, futures=True, hourly=True) == 17
    assert v.applies(False, 18) == 15 and v.applies(False, 18, moving=True) == 18
    assert (v.DSR_LEVEL, v.FWER, v.MIN_EXPOSURE, v.MIN_BETS) == (0.95, 0.10, 0.01, 1)
    default = v.Case("strategies", "x", "a", "b", "c", [[0.0]], 0, 0.0, [0.0], 0.0, True)
    assert (default.uses_model, default.block, default.lags, default.seed) == (False, 5, 5, 0)
    assert (default.reps, default.pbo_blocks, default.exposure) == (1000, 16, None)
    assert default.cash_benchmark is False and default.bills == ()
    assert default.sharpe_gap is None and default.gap_test is None and default.times == ()
    assert default.chosen_on is None


def test_a_look_ahead_oracle_passes_every_statistic_so_only_the_oracle_check_stops_it():
    bench, rows = world()
    caught = v.judge(case(rows, bench, len(rows) - 1))
    assert caught.verdict == "paper trade"  # the statistics alone can't see the leak
    missed = v.judge(case(rows, bench, len(rows) - 1, oracle_caught=False))
    assert missed.verdict == "rejected"
    oracle = missed.checks[0]
    assert (oracle.name, oracle.passed) == ("look-ahead oracle", False)
    assert oracle.reason == "the planted look-ahead oracle was not caught, so the harness may leak"
    assert caught.checks[0].reason == "the harness caught its planted look-ahead oracle"


def test_a_trial_with_no_edge_is_rejected_on_its_dsr():
    bench, rows = world()
    result = v.judge(case(rows, bench, 0))
    assert result.verdict == "rejected"
    check = result.checks[1]
    assert check.name == "deflated Sharpe ratio" and not check.passed
    assert (
        check.reason.startswith("DSR ")
        and "against the level 0.95, over 10 trial(s)" in check.reason
    )


def test_a_candidate_needs_stepm_and_a_positive_excess_to_paper_trade():
    bench, rows = world()
    best = len(rows) - 1
    no_excess = v.judge(case(rows, bench, best, sharpe_gap=0.0,
                             gap_test=GapTest(0.0, 0.01, 12, 2)))  # fmt: skip
    assert no_excess.verdict == "candidate"
    assert no_excess.checks[3].reason == (
        "its monthly Sharpe ratio over the bills beats the benchmark's by 0.0000, one-sided p "
        "0.0100 over 12 month(s), not at most the level 10% with a gap above 0 (#3583); per "
        "period the gap is 0.000000 (#2948), and its mean excess over the benchmark is 0.001000"
    )
    assert not no_excess.checks[3].passed
    assert no_excess.metrics["sharpe gap after tax"].value == 0.0
    assert no_excess.metrics["monthly sharpe gap after tax"].value == 0.0
    assert no_excess.metrics["monthly sharpe gap p-value"].value == 0.01
    # The mean excess and the per-period gap are metrics only (#2948, #3583).
    passed = v.judge(case(rows, bench, best, excess_after_tax=-1.0, sharpe_gap=-1.0,
                          gap_test=GapTest(1e-9, 0.10, 12, 2)))  # fmt: skip
    assert passed.checks[3].passed
    assert "at most the level 10% with a gap above 0" in passed.checks[3].reason
    # A gap above 0 that the test doesn't separate from 0 fails (#3583).
    loose = case(rows, bench, best, gap_test=GapTest(0.5, 0.1001, 12, 2))
    assert not v.judge(loose).checks[3].passed
    paper = v.judge(case(rows, bench, best))
    assert (
        paper.checks[2].reason
        == "StepM on alpha at a family-wise error of 10% rejects it against zero"
    )


def test_stepm_must_reject_the_selected_trial(monkeypatch):
    bench, rows = world()
    best = len(rows) - 1
    seen = {}

    def fake(r, b, alpha, block, lags, *, reps, seed):
        seen.update(rows=r, b=b, alpha=alpha, block=block, lags=lags, reps=reps, seed=seed)
        return [0]  # another trial

    monkeypatch.setattr(v, "stepm", fake)
    result = v.judge(case(rows, bench, best, block=3, lags=2, seed=7))
    assert result.verdict == "candidate"
    assert (
        result.checks[2].reason
        == "StepM on alpha at a family-wise error of 10% does not reject it against zero"
    )
    assert seen.pop("rows") == v.alphas(rows, bench) and seen.pop("b") == [0.0] * T
    assert seen == {"alpha": 0.10, "block": 3, "lags": 2, "reps": 200, "seed": 7}


def test_alphas_take_out_each_trials_share_of_the_benchmark():
    """A trial that holds 1.5 times the benchmark plus a constant has that constant as alpha."""
    bench = [0.01, -0.02, 0.03, 0.0]
    rows = [[1.5 * b + 0.001 for b in bench], list(bench)]
    levered, same = v.alphas(rows, bench)
    assert levered == pytest.approx([0.001] * 4) and same == pytest.approx([0.0] * 4)
    assert v.alphas([[0.01, 0.03, -0.02]], [0.01, 0.01, 0.01]) == [[0.01, 0.03, -0.02]]
    # With cash=True, beta is fixed at 1 so each period's excess is r - b (#961).
    bills = [0.0001, 0.0002, 0.0003, 0.0004]
    cash_rows = [[b + 0.005 for b in bills], [0.001, 0.002, 0.003, 0.004]]
    assert v.alphas(cash_rows, bills, cash=True) == [
        pytest.approx([0.005] * 4),
        pytest.approx([0.0009, 0.0018, 0.0027, 0.0036]),
    ]
    with pytest.raises(ValueError, match="trial 1 has 2 times and the benchmark 4"):
        v.alphas([bench, [0.01, 0.02]], bench)


def test_cash_benchmark_tests_excess_over_bills_directly_in_stepm(monkeypatch):
    """With cash_benchmark=True, StepM receives r - r_f rather than OLS-regressed alphas."""
    bills = [0.0001 + 0.000001 * i for i in range(T)]
    rng = random.Random(11)
    # A strategy with positive excess over bills that also correlates positively with bills.
    strat = [b + 0.004 + rng.gauss(0, 0.002) for b in bills]
    seen = {}

    def fake(r, b, alpha, block, lags, *, reps, seed):
        seen["rows"] = r
        return [0]

    monkeypatch.setattr(v, "stepm", fake)
    res = v.judge(case([strat], bills, 0, cash_benchmark=True, bills=bills))
    assert res.verdict == "paper trade"
    assert seen["rows"] == [pytest.approx([s - b for s, b in zip(strat, bills, strict=True)])]
    assert seen["rows"] != v.alphas([strat], bills, cash=False)


def test_holding_more_of_the_benchmark_is_not_an_edge():
    """Version 1 picked a trial for holding more of a rising benchmark. Version 2 doesn't."""
    rng = random.Random(3)
    bench = [rng.gauss(0.002, 0.01) for _ in range(T)]
    levered = [1.5 * b + rng.gauss(0, 0.001) for b in bench]
    edge = [b + 0.003 + rng.gauss(0, 0.001) for b in bench]
    rows = [levered, edge]
    assert not v._beats(case(rows, bench, 0))
    assert v._beats(case(rows, bench, 1))
    assert not v._beats(case([list(bench), edge], bench, 0))  # the benchmark itself
    # A benchmark clone among the other trials is left out of StepM, not a crash (#956).
    assert v._beats(case([list(bench), edge], bench, 1))
    assert v._beats(case([list(bench), edge], bench, 1)) == v._beats(case([edge], bench, 0))


def test_the_metrics_are_reported_with_pbo_and_its_spread(pbo_calls):
    bench, rows = world()
    best = len(rows) - 1
    result = v.judge(case(rows, bench, best))
    returns = rows[best]
    variance = statistics.pvariance([sharpe_ratio(r) for r in rows])
    assert result.metrics["dsr"].value == pytest.approx(dsr(returns, len(rows), variance))
    assert result.metrics["psr"].value == pytest.approx(psr(returns))
    assert result.metrics["sharpe"].value == pytest.approx(sharpe_ratio(returns))
    assert result.metrics["excess after tax"].value == 0.001
    assert result.metrics["pbo"] == Estimate(0.25, 1.0)  # the logits' spread
    assert pbo_calls == [(len(rows), 8)]
    assert result.trials == len(rows)
    assert isinstance(result, Evaluation)
    assert Evaluation.from_dict(result.to_dict()) == result


def test_pbo_is_left_out_when_asked_or_with_one_trial():
    bench, rows = world()
    assert "pbo" not in v.judge(case(rows, bench, 0, pbo_blocks=None)).metrics
    one = [rows[-1]]
    result = v.judge(case(one, bench, 0))
    assert "pbo" not in result.metrics
    assert result.metrics["dsr"].value == pytest.approx(psr(one[0]))  # SR₀ is 0 with one trial
    assert "over 1 trial(s)" in result.checks[1].reason


def test_a_strategy_that_calls_a_language_model_is_flagged_for_leakage():
    bench, rows = world()
    result = v.judge(case(rows, bench, len(rows) - 1, uses_model=True))
    flag = result.checks[-1]
    assert (flag.name, flag.passed, flag.reason) == ("language model", True, v.LEAKAGE)
    assert "large amount of leakage" in v.LEAKAGE and "run longer" in v.LEAKAGE
    assert result.verdict == "paper trade"
    assert len(v.judge(case(rows, bench, 0)).checks) == 5


@pytest.mark.parametrize("selected", [-1, 10])
def test_a_selected_row_outside_the_trials_is_refused(selected):
    bench, rows = world()
    with pytest.raises(ValueError, match=f"row {selected} is not one of the 10 trials"):
        v.judge(case(rows, bench, selected))


def test_the_dsr_level_is_inclusive(monkeypatch):
    bench, rows = world()
    monkeypatch.setattr(v, "dsr", lambda *a: 0.95)
    assert v.judge(case(rows, bench, len(rows) - 1)).checks[1].passed


def test_the_checks_are_named_in_order():
    bench, rows = world()
    names = [c.name for c in v.judge(case(rows, bench, 0)).checks]
    assert names == [
        "look-ahead oracle",
        "deflated Sharpe ratio",
        "StepM",
        "excess after costs and tax",
        "maximum drawdown",
    ]


def test_a_run_of_one_period_is_flat_and_rejected():
    result = v.judge(case([[0.01]], [0.0], 0))
    assert result.verdict == "rejected"
    assert result.checks[1].reason.startswith("every period returned 0.01, so it has no Sharpe")


def test_a_paper_trade_over_the_drawdown_cap_is_a_candidate(monkeypatch):
    # A unit that passes every other check but the drawdown cap is a candidate (#3118).
    bench, rows = world()
    seen = []

    def gate(returns, benchmark, bills, cap):
        seen.append((list(returns), list(benchmark), list(bills), cap))
        return Check("maximum drawdown", False, "over")

    monkeypatch.setattr(v, "drawdown_check", gate)
    result = v.judge(case(rows, bench, len(rows) - 1, bills=[0.0001] * len(bench)))
    assert [c.passed for c in result.checks[:4]] == [True] * 4
    assert result.checks[4] == Check("maximum drawdown", False, "over")
    assert result.verdict == "candidate"
    assert seen == [(rows[-1], bench, [0.0001] * len(bench), 0.50)]


def test_two_trials_are_deflated_and_get_a_pbo():
    bench, rows = world(trials=1)  # one noisy trial and the oracle
    assert len(rows) == 2
    result = v.judge(case(rows, bench, 0))  # the noisy trial, whose DSR and PSR differ
    variance = statistics.pvariance([sharpe_ratio(r) for r in rows])
    assert result.metrics["dsr"].value == pytest.approx(dsr(rows[0], 2, variance))
    assert result.metrics["dsr"].value != pytest.approx(psr(rows[0]))
    assert "pbo" in result.metrics


def test_a_run_whose_returns_never_vary_is_rejected_not_an_error():
    bench = [0.001 * (i % 3) for i in range(T)]
    for flat in ([0.0] * T, [0.0001] * T):  # nothing held, with no bill rate and with one
        result = v.judge(case([flat], bench, 0))
        assert result.verdict == "rejected"
        assert [c.name for c in result.checks] == ["look-ahead oracle", "returns vary"]
        assert not result.checks[1].passed and f"{flat[0]:.6g}" in result.checks[1].reason
        assert result.metrics == {
            "excess after tax": Estimate(0.001),
            v.PROTOCOL: Estimate(v.PROTOCOL_VERSION),
        }
        when = (result.at, result.start, result.end)
        assert when == ("2026-11-28T00:00:00+00:00", "2020-01-01T00:00:00+00:00",
                        "2020-12-31T00:00:00+00:00")  # fmt: skip
        assert (result.kind, result.unit, result.trials) == ("strategies", "x", 1)
        assert result.checks[0].reason == "the harness caught its planted look-ahead oracle"
        assert result.checks[1].passed is False
        assert result.checks[1].reason.endswith(
            "so it has no Sharpe ratio to test: for example, it held nothing and no bill rate "
            "was known (#882)")  # fmt: skip
    leaky = v.judge(case([[0.0] * T], bench, 0, oracle_caught=False))
    assert not leaky.checks[0].passed and leaky.verdict == "rejected"


def test_a_strategy_that_never_holds_anything_gets_a_verdict_through_the_harness():
    from open_familyoffice.costs.cash import RISK_FREE
    from open_familyoffice.evaluation.harness import Settings, evaluate
    from open_familyoffice.units import Source
    from tests.test_harness import AT, FREE, _line, _registry, _walk

    reg, s = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(60, seed=1)}
    nothing = evaluate(reg, records, s, lambda data, now: {}, AT, Settings(FREE))
    assert nothing.verdict == "rejected"  # every return is 0: version 2 stopped here
    assert any(c.name == "returns vary" and not c.passed for c in nothing.checks)
    bills = records | {RISK_FREE: [_line(d, {"value": 4.0}) for d in range(60)]}
    earning = evaluate(reg, bills, s, lambda data, now: {}, AT, Settings(FREE))
    # With a bill rate the returns vary. This is #861's cash-only case. Version 3 called it a
    # candidate. Version 4 rejected it for its position, but the bill rate alone passed its
    # DSR. From version 6 its excess over the bills never varies, so it has no Sharpe ratio
    # to test (#1562).
    assert earning.verdict == "rejected" and "dsr" not in earning.metrics
    vary = next(c for c in earning.checks if c.name == "returns vary")
    assert not vary.passed and "excess over the bills" in vary.reason


def test_mean_gross_is_the_mean_of_the_absolute_weights_held():
    assert v.mean_gross([{"A": 0.5, "B": -0.25}, {}, {"A": 1.5}]) == pytest.approx(0.75)
    assert v.mean_gross([]) == 0.0


def _held(**given):
    """The position check of a case with the given bets or exposure."""
    return v._position(v.Case("strategies", "x", "a", "b", "c", [[0.0]], 0, 0.0, [0.0], 0.0,
                              True, **given))  # fmt: skip


def test_the_position_check_passes_at_the_least_exposure_and_fails_under_it():
    edge = _held(exposure=0.01)
    assert (
        edge.passed and edge.reason == "its mean gross exposure is 1.00%, at least the least of 1%"
    )
    under = _held(exposure=0.0099)
    assert not under.passed and under.reason == (
        "its mean gross exposure is 0.99%, under the least of 1%: it held almost nothing, so its "
        "returns are mostly the bill rate (#861)"
    )
    assert not _held(exposure=0.0).passed


def test_a_case_under_the_least_exposure_is_rejected_whatever_its_statistics():
    rng = random.Random(3)
    rows = [[0.01 + rng.gauss(0, 0.001) for _ in range(250)]]
    case = v.Case("strategies", "x", "a", "b", "c", rows, 0, 0.0, [0.0] * 250, 0.01, True,
                  pbo_blocks=None)  # fmt: skip
    assert v.judge(case).verdict == "paper trade"
    assert v.judge(replace(case, exposure=0.5)).verdict == "paper trade"
    assert v.judge(replace(case, exposure=0.005)).verdict == "rejected"


def test_the_bets_check_passes_at_one_bet_and_fails_with_none():
    edge = _held(bets=1, exposure=0.5)  # the bets, not the exposure (#3123)
    assert edge.passed and edge.name == "position"
    assert edge.reason == (
        "it placed 1 bet(s) or filled order(s), at least the least of 1: a discrete event run "
        "is judged on its bets, not on its mean gross exposure (#3123)"
    )
    none = _held(bets=0, exposure=0.5)
    assert not none.passed
    assert none.reason.startswith("it placed 0 bet(s) or filled order(s), under")


def test_a_discrete_event_run_is_judged_on_its_bets_not_its_exposure():
    # #3123: a betting run holds little of its bankroll, so its exposure is under 1%.
    rng = random.Random(3)
    rows = [[0.01 + rng.gauss(0, 0.001) for _ in range(250)]]
    case = v.Case("strategies", "x", "a", "b", "c", rows, 0, 0.0, [0.0] * 250, 0.01, True,
                  pbo_blocks=None, exposure=0.005)  # fmt: skip
    assert v.judge(case).verdict == "rejected"
    placed = v.judge(replace(case, bets=1530))
    assert placed.verdict == "paper trade"
    reason = _held(bets=1530).reason
    assert [c.reason for c in placed.checks if c.name == "position"] == [reason]
    assert v.judge(replace(case, bets=0)).verdict == "rejected"
    # Bets with no exposure measured are still checked.
    alone = v.judge(replace(case, exposure=None, bets=0))
    assert [c.passed for c in alone.checks if c.name == "position"] == [False]


def _bills_and_noise():
    """A year of bills, and a run that earns them plus noise with no mean (#1534, #1562)."""
    noise = random.Random(7)
    bills = [0.0002 + 0.00001 * (k % 5) for k in range(250)]
    return [b + noise.gauss(0.0, 0.0003) for b in bills], bills


def test_stepm_tests_the_excess_over_cash_with_a_cash_benchmark():
    run, bills = _bills_and_noise()
    e = v.judge(case([run], bills, 0, cash_benchmark=True))
    assert {c.name: c.passed for c in e.checks}["StepM"] is False  # no excess: not picked


def test_the_psr_is_over_the_excess_not_the_raw_returns():
    run, bills = _bills_and_noise()
    raw = v.judge(case([run], bills, 0, cash_benchmark=True))
    assert raw.metrics["psr"].value > 0.99  # no bills given: the bill rate looks like skill
    e = v.judge(case([run], bills, 0, cash_benchmark=True, bills=bills))
    assert e.metrics["psr"].value == pytest.approx(0.5, abs=0.3)  # bills alone aren't a skill
    dsr = {c.name: c for c in e.checks}["deflated Sharpe ratio"]
    assert not dsr.passed and e.verdict == "rejected"


def test_the_dsr_is_over_the_excess_with_many_trials():
    run, bills = _bills_and_noise()
    noise = random.Random(11)
    rows = [[b + noise.gauss(0.0, 0.0003) for b in bills] for _ in range(3)] + [run]
    raw = v.judge(case(rows, bills, 3, cash_benchmark=True))
    e = v.judge(case(rows, bills, 3, cash_benchmark=True, bills=bills))
    assert raw.metrics["dsr"].value > e.metrics["dsr"].value
    assert e.metrics["dsr"].value < v.DSR_LEVEL
    excess = [v.over_bills(r, bills) for r in rows]
    assert e.metrics["pbo"] == v.judge(case(excess, [0.0] * 250, 3, pbo_blocks=8)).metrics["pbo"]


def test_a_run_that_earned_only_the_bills_is_rejected_as_flat():
    _, bills = _bills_and_noise()
    e = v.judge(case([list(bills)], bills, 0, cash_benchmark=True, bills=bills))
    assert e.verdict == "rejected"
    assert [c.name for c in e.checks] == ["look-ahead oracle", "returns vary"]
    assert e.checks[1].reason == (
        "every period returned the bill rate plus 0, so its excess over the bills has no "
        "Sharpe ratio to test (#1562)"
    )
    near = [b + 1e-13 * (k % 2) for k, b in enumerate(bills)]  # float error only
    assert v.judge(case([near], bills, 0, bills=bills)).verdict == "rejected"


def test_an_alpha_with_two_values_can_still_beat_zero():
    _, bills = _bills_and_noise()
    run = [b + (0.01 if k % 2 else 0.03) for k, b in enumerate(bills)]  # alpha 0.01 or 0.03
    e = v.judge(case([run], bills, 0, cash_benchmark=True, bills=bills))
    assert {c.name: c.passed for c in e.checks}["StepM"] is True


def test_over_bills_takes_each_bill_off_and_checks_the_lengths():
    assert v.over_bills([0.3, 0.5], [0.1, 0.2]) == pytest.approx([0.2, 0.3])
    assert v.over_bills([0.3, 0.5], ()) == [0.3, 0.5]
    with pytest.raises(ValueError, match="the row has 2 times and the bills 1"):
        v.over_bills([0.3, 0.5], [0.1])


def test_a_ticker_benchmarks_alpha_is_over_the_bills():
    # r = b_f + 1.5·(m − b_f): no alpha over the bills, but a raw alpha from the bills
    rng = random.Random(5)
    bills = [0.0002 + 0.0001 * (k % 7) for k in range(250)]
    market = [b + rng.gauss(0.0003, 0.01) for b in bills]
    run = [b + 1.5 * (m - b) for m, b in zip(market, bills, strict=True)]
    over = v.alphas([run], market, bills=bills)[0]
    assert max(abs(a) for a in over) < 1e-12
    assert max(abs(a) for a in v.alphas([run], market)[0]) > 1e-5
    # A cash benchmark is the bills, so the bills change nothing there
    assert v.alphas([run], bills, cash=True, bills=bills) == v.alphas([run], bills, cash=True)


def test_a_levered_twin_gets_the_same_excess_check_as_its_rule():
    # #2948: a rule and its twin at twice the size over the bills have the same Sharpe ratio.
    # So they get the same result from the check, though the twin's mean excess is larger.
    bills = [0.0001] * T
    rng = random.Random(3)
    noise = [rng.gauss(0, 0.5) for _ in range(T)]  # the test needs a spread to studentize
    swing = [(1 if k % 2 else -1) + n - statistics.fmean(noise) for k, n in enumerate(noise)]
    bench = [b + 0.0006 + 0.01 * s for b, s in zip(bills, swing, strict=True)]  # SR 0.06
    rule = [b + 0.0003 + 0.002 * s for b, s in zip(bills, swing, strict=True)]  # SR 0.15
    twin = [b + 2 * (r - b) for r, b in zip(rule, bills, strict=True)]
    assert statistics.fmean(twin) > statistics.fmean(rule)
    gaps = [v.sharpe_gap(case([r], bench, 0, bills=bills)) for r in (rule, twin)]
    assert gaps[0] == pytest.approx(gaps[1])
    assert gaps[0] > 0  # a smaller mean than the benchmark's, at a higher Sharpe ratio
    assert statistics.fmean(rule) < statistics.fmean(bench)
    # The monthly test is on the Sharpe ratios too, so it gives both the same p-value (#3583).
    tests = [v.gap(case([r], bench, 0, bills=bills)) for r in (rule, twin)]
    assert tests[0].gap == pytest.approx(tests[1].gap) and tests[0].gap > 0
    assert tests[0].p_value == pytest.approx(tests[1].p_value)
    checks = [v.judge(case([r], bench, 0, bills=bills)).checks[3].passed for r in (rule, twin)]
    assert checks[0] == checks[1]


def test_with_no_test_given_the_verdict_tests_the_row_by_its_times_months():
    # #3583: a case whose harness gave no test is tested before tax, by its times' months.
    bench, rows = world()
    times = [f"2020-{1 + k // 20:02d}-{1 + k % 20:02d}" for k in range(T)]  # 12 months of 20
    given = case(rows, bench, 0, times=times, seed=4)
    assert v.gap(given) == against(times, rows[0], bench, (), 4)
    assert v.gap(given).months == 12
    # With no times, each period is its own month.
    assert v.gap(case(rows, bench, 0, seed=4)).months == T
    assert v.gap(case(rows, bench, 0, gap_test=GapTest(9.0, 0.5, 1, 1))).gap == 9.0


def test_against_the_bills_the_gap_is_the_rules_own_sharpe_ratio():
    # The cash benchmark's excess over the bills never varies, so its Sharpe ratio is 0.
    bills = [0.0001 * (1 + k % 3) for k in range(T)]
    rule = [b + (0.002 if k % 2 else -0.001) for k, b in enumerate(bills)]
    gap = v.sharpe_gap(case([rule], bills, 0, bills=bills))
    over = [r - b for r, b in zip(rule, bills, strict=True)]
    assert gap == pytest.approx(statistics.fmean(over) / statistics.stdev(over))
    assert v.sharpe_gap(case([rule], bills, 0, bills=bills, sharpe_gap=-0.5)) == -0.5


def test_only_the_choice_fails_when_every_other_gate_passes():
    names = ("oracle", "dsr", "stepm", "excess", "drawdown", "position")

    def fails(verdict="candidate", bad=(), choice=False):
        checks = [(n, n not in bad) for n in names]
        return only_choice_fails(verdict, [*checks, ("member selection", choice), ("clv", False)])

    assert fails()
    assert not fails(choice=True) and not fails("paper trade") and not fails("rejected")
    assert not any(fails(bad=(n,)) for n in ("stepm", "excess", "drawdown"))
    assert not only_choice_fails("candidate", [(n, True) for n in names])  # no date is set

    # It agrees with the judge: the same case without the date is a paper trade.
    bench, rows = world()
    times = [f"{2020 + k // 240}-{(k % 240) // 20 + 1:02d}-{(k % 20) + 1:02d}" for k in range(T)]
    good = case(rows, bench, len(rows) - 1, times=times, bills=[0.0001] * T)
    found = v.judge(replace(good, chosen_on=date(2020, 12, 20)))
    assert v.judge(good).verdict == "paper trade" and found.verdict == "candidate"
    assert only_choice_fails(found.verdict, [(c.name, c.passed) for c in found.checks])


def test_chosen_by_results_caps_paper_trade_until_post_choice_returns_pass():
    bench, rows = world()
    times = [f"{2020 + k // 240}-{(k % 240) // 20 + 1:02d}-{(k % 20) + 1:02d}" for k in range(T)]
    bills = [0.0001] * T
    good = case(rows, bench, len(rows) - 1, times=times, bills=bills)
    assert v.judge(good).verdict == "paper trade"

    # With 0 or 1 periods after the choice date, the verdict is capped at candidate.
    for day, count in ((date(2020, 12, 20), 0), (date(2020, 12, 19), 1)):
        capped = v.judge(replace(good, chosen_on=day))
        assert capped.verdict == "candidate"
        sel = [c for c in capped.checks if c.name == "member selection"][0]
        assert sel.passed is False
        assert sel.reason == (
            f"only {count} period(s) end after the choice on {day}, so it can't be paper traded "
            "on the results that chose its members (#4253)"
        )

    # With a short post-choice slice that doesn't earn paper trade on its own, it stays candidate.
    short = v.judge(replace(good, chosen_on=date(2020, 12, 10)))
    assert short.verdict == "candidate"
    sel = [c for c in short.checks if c.name == "member selection"][0]
    assert not sel.passed and 'not "paper trade"' in sel.reason

    # A rejected full-sample portfolio stays rejected even when chosen_on is set.
    bad = v.judge(case(rows, bench, 0, times=times, chosen_on=date(2020, 12, 20)))
    assert bad.verdict == "rejected"

    # When post-choice returns themselves pass paper-trade checks, paper trade is allowed.
    after_all = v.judge(replace(good, chosen_on=date(2019, 12, 31)))
    assert after_all.verdict == "paper trade"
    sel = [c for c in after_all.checks if c.name == "member selection"][0]
    assert sel.passed
    assert sel.reason == (
        f"its {T:,} periods after the choice on 2019-12-31 pass the paper-trade checks "
        "on their own (#4253)"
    )

    # Post-choice slicing without bills also works cleanly.
    no_bills = v.judge(case(rows, bench, len(rows) - 1, times=times, chosen_on=date(2019, 12, 31)))
    assert no_bills.verdict == "paper trade"

    # Direct check of member_selection's post-choice Case slicing and exact boundary at 2 periods.
    from types import SimpleNamespace

    from open_familyoffice.evaluation.out_of_sample import member_selection

    seen = []
    edge = replace(
        good,
        chosen_on=date(2020, 12, 18),  # exactly 2 periods after: Dec 19 and Dec 20
        gap_test=GapTest(1.0, 0.001, 12, 1),
        sharpe_gap=0.5,
        exposure=0.8,
        bets=10,
        block=5,
        lags=5,
    )
    chk = member_selection(edge, lambda c: seen.append(c) or SimpleNamespace(verdict="candidate"))
    assert not chk.passed
    assert chk.reason == (
        'its 2 periods after the choice on 2020-12-18 are "candidate", not "paper trade", '
        "so it can't be paper traded on the results that chose its members (#4253)"
    )
    (post,) = seen
    assert len(post.times) == 2 and len(post.bills) == 2 and post.bills == bills[-2:]
    assert post.gap_test is None and post.sharpe_gap is None
    assert post.exposure is None and post.bets is None and post.pbo_blocks is None
    assert post.chosen_on is None and post.block == 2 and post.lags == 1
