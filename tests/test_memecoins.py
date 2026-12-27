"""The fills on pump.fun's curve and pools, and the replay of its rules (#1713)."""

import math
from datetime import UTC, datetime, timedelta

import numpy as np
import pytest

from open_familyoffice.costs import cash
from open_familyoffice.costs.matching import PREDICTION, Payoff
from open_familyoffice.memecoins import curve
from open_familyoffice.memecoins.curve import Reserves
from open_familyoffice.memecoins.replay import Cohort, Rule, evaluate, replay

START = datetime(2026, 8, 9, tzinfo=UTC)
DAY = timedelta(days=1)
ZERO = [{"time": (START - 30 * DAY).isoformat(), "seen_at": (START - 30 * DAY).isoformat(),
         "values": {"value": 3.6}}]  # fmt: skip


def _at(quote=1.0, tokens=1.0, real=0.0, pooled=False):
    return Reserves(*(np.array([float(x)]) for x in (quote, tokens, real)), np.array([pooled]))


def test_the_price_is_a_multiple_of_the_launch_price():
    assert _at(4, 0.5).price == pytest.approx([8])


def test_a_purchase_moves_along_the_constant_product():
    got, cost = curve.buy(_at(), 0.25)
    assert (1 + 0.25) * (1 - got) == pytest.approx([1])
    assert cost == pytest.approx(0.25 * 1.0125 + 1 / 30_000)
    assert curve.buy(_at())[1] == pytest.approx(1.0125 / 60 + 1 / 30_000)


def test_a_curve_refuses_to_sell_its_last_tokens_but_a_pool_does_not():
    low = curve.WITHHELD * 1.001
    assert np.isnan(curve.buy(_at(1 / low, low))[0])
    assert np.isfinite(curve.buy(_at(1 / low, low, pooled=True))[0])
    # A purchase that leaves exactly the withheld tokens is possible.
    first = 2 * curve.WITHHELD
    assert curve.buy(_at(1, first), 1.0)[0] == pytest.approx([curve.WITHHELD])


def test_a_token_that_no_one_else_trades_gives_back_the_purchase_less_fees():
    got, _ = curve.buy(_at(), 0.25)
    assert curve.sell(_at(), got, 0.25) == pytest.approx([0.25 * 0.9875 - 1 / 30_000])


def test_a_curve_can_not_pay_more_than_its_real_quote():
    got, _ = curve.buy(_at(), 0.25)
    rich = _at(100, 1, real=0.5)
    assert curve.sell(rich, got, 0.25) == pytest.approx([0.75 * 0.9875 - 1 / 30_000])
    assert curve.sell(rich, got) == pytest.approx([(0.5 + 1 / 60) * 0.9875 - 1 / 30_000])


def test_a_sale_in_a_pool_pays_its_full_impact_with_no_cap():
    found = curve.sell(_at(4, 0.5, real=0, pooled=True), np.array([0.5]))
    assert found == pytest.approx([2 * 0.9875 - 1 / 30_000])


def test_a_worthless_token_is_kept_and_not_sold_at_a_loss():
    assert curve.sell(_at(1e-9, 1), np.array([1e-6])) == [0]


def _cohort(n, count, marks, sold):
    return Cohort(START + n * DAY, count, marks, sold)


def test_a_day_s_stake_is_a_fixed_part_of_the_bankroll():
    rule = Rule("r", 1, 100)
    found = replay(rule, [_cohort(0, 50, (0.8,), 0.5)], START, START + 3 * DAY, capital=1000)
    # Half the slots are used, so 500 is spent. It is worth 400 at midnight, and gives 250.
    assert found.returns == pytest.approx([-0.1, 750 / 900 - 1, 0])
    assert found.exposures == pytest.approx([400 / 900, 0, 0])
    # A bet would be free of tax in the UK, and a sold token isn't.
    assert found.payoffs == (Payoff((START + DAY).date(), -250, PREDICTION),)
    assert found.times[0] == (START + DAY).isoformat() and len(found.times) == 3
    assert (found.bills, found.bought) == ((), 50)


def test_a_longer_hold_splits_the_bankroll_over_its_days():
    rule = Rule("r", 2, 100)
    cohorts = [_cohort(0, 100, (1.0, 0.5), 2.0), _cohort(1, 100, (1.0, 1.0), 1.0)]
    found = replay(rule, cohorts, START, START + 4 * DAY, capital=1000)
    # 500, then 500 more. On night 2 the first is worth 250, and it sells for 1000 on day 3.
    assert found.returns == pytest.approx([0, -0.25, 1, 0])
    assert found.exposures == pytest.approx([0.5, 1, 500 / 1500, 0])
    assert [p.amount for p in found.payoffs] == pytest.approx([500, 0])


def test_a_day_with_too_many_tokens_spends_no_more_than_the_cash():
    found = replay(Rule("r", 1, 100), [_cohort(0, 400, (1.0,), 1.5)], START, START + 2 * DAY,
                   capital=1000)  # fmt: skip
    assert found.returns == pytest.approx([0, 0.5]) and found.exposures[0] == 1


def test_idle_cash_earns_the_bill_rate():
    found = replay(Rule("r", 1, 100), [_cohort(0, 50, (1.0,), 1.0)], START, START + 3 * DAY, ZERO,
                   capital=1000)  # fmt: skip
    assert len(found.bills) == 3 and found.bills[0] > 0
    assert found.returns[0] == pytest.approx(found.bills[0] / 2)
    assert found.returns[2] == pytest.approx(found.bills[2])


@pytest.mark.parametrize(
    ("cohort", "problem"),
    [
        (_cohort(0, 1, (1.0, 1.0), 1.0), r"^2026-08-09: 2 mark\(s\), not 1$"),
        (_cohort(-1, 1, (1.0,), 1.0), "^2026-08-08: bought or sold outside the replay$"),
        (_cohort(2, 1, (1.0,), 1.0), "^2026-08-11: bought or sold outside the replay$"),
    ],
)
def test_a_cohort_that_does_not_fit_the_replay_is_refused(cohort, problem):
    with pytest.raises(ValueError, match=problem):
        replay(Rule("r", 1, 100), [cohort], START, START + 3 * DAY)


def test_a_cohort_may_be_sold_on_the_last_day():
    found = replay(Rule("r", 1, 100), [_cohort(1, 100, (1.0,), 1.1)], START, START + 3 * DAY)
    assert found.returns == pytest.approx([0, 0, 0.1])


def _run(rule, sold):
    cohorts = [_cohort(n, 100, (1.0,), sold + 0.001 * (n % 3)) for n in range(40)]
    return replay(rule, cohorts, START, START + 45 * DAY, ZERO)


def test_the_judge_gets_every_rule_as_a_trial(monkeypatch):
    seen = {}

    def judge(case):
        seen["case"] = case
        return "judged"

    monkeypatch.setattr("open_familyoffice.memecoins.replay.judge", judge)
    rules = [Rule("good", 1, 100), Rule("bad", 1, 100)]
    runs = [_run(rules[0], 1.01), _run(rules[1], 0.9)]
    end = START + 45 * DAY
    assert evaluate(rules, runs, 1, end, True, seed=3) == "judged"
    case = seen["case"]
    assert (case.kind, case.unit, case.at, case.seed) == ("strategies", "bad", end.isoformat(), 3)
    assert (case.start, case.end) == (runs[1].times[0], runs[1].times[-1])
    assert case.rows == [list(r.returns) for r in runs] and case.selected == 1
    assert case.variance > 0 and case.oracle_caught is True and case.cash_benchmark is True
    assert case.benchmark == case.bills == runs[1].bills and case.times == runs[1].times
    assert case.exposure == pytest.approx(sum(runs[1].exposures) / 45)
    assert case.bets == 4000 and case.excess_after_tax < 0 and case.sharpe_gap < 0
    assert case.gap_test is not None
    evaluate(rules[:1], runs[:1], 0, end, False)
    assert seen["case"].variance == 0 and seen["case"].oracle_caught is False
    assert seen["case"].seed == 0


def test_the_tax_and_the_gap_read_the_judged_run(monkeypatch):
    seen = {}
    home = "open_familyoffice.memecoins.replay."
    monkeypatch.setattr(home + "after_tax_cash", lambda *a: seen.update(tax=a) or (0.1, 0.2))
    monkeypatch.setattr(home + "cash_gap_test", lambda *a: seen.update(gap=a) or "gap")
    monkeypatch.setattr(home + "judge", lambda case: case)
    rules = [Rule("a", 1, 100), Rule("b", 1, 100)]
    runs = [_run(rules[0], 1.01), _run(rules[1], 0.9)]
    case = evaluate(rules, runs, 1, START + 45 * DAY, True, 500, "us", 7)
    run = runs[1]
    assert seen["tax"] == (run.times, run.returns, run.bills, run.payoffs, "us", 500)
    assert seen["gap"] == (*seen["tax"], 7)
    assert (case.excess_after_tax, case.sharpe_gap, case.gap_test) == (0.1, 0.2, "gap")
    sharpes = [cash.excess_sharpe(r.returns, r.bills).value for r in runs]
    assert case.variance == pytest.approx((sharpes[0] - sharpes[1]) ** 2 / 2, rel=1e-12)


def test_a_run_with_no_bill_rate_is_judged_against_zero(monkeypatch):
    rule = Rule("loses", 1, 100)
    cohorts = [_cohort(n, 100, (1.0,), 0.9 + 0.001 * (n % 3)) for n in range(40)]
    run = replay(rule, cohorts, START, START + 45 * DAY)
    found = evaluate([rule], [run], 0, START + 45 * DAY, True)
    assert found.verdict == "rejected" and found.unit == "loses"
    assert all(math.isfinite(m.value) for m in found.metrics.values())
    monkeypatch.setattr("open_familyoffice.memecoins.replay.judge", lambda case: case)
    assert evaluate([rule], [run], 0, START + 45 * DAY, True).benchmark == (0.0,) * 45
