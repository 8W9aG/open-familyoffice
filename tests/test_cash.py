"""The risk-free rate: idle cash earns the bill rate, and the excess Sharpe ratio (#461)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs import cash
from open_familyoffice.costs.cash import (
    RISK_FREE,
    TOLERANCE,
    bill_returns,
    check,
    excess_sharpe,
    known_rates,
)
from open_familyoffice.costs.cash import excess as cash_excess
from open_familyoffice.evaluation import harness_checks
from open_familyoffice.evaluation.harness import (
    Market,
    Settings,
    evaluate,
    simulate,
    strategy_policy,
)
from open_familyoffice.evaluation.stats.metrics import (
    lag1,
    min_track_record,
    moments,
    sharpe,
    sharpe_ratio,
)
from open_familyoffice.store.store import KNOWN
from open_familyoffice.store.vintages import MIN_LAGS
from open_familyoffice.tick import needs
from open_familyoffice.units import Dataset, Registry, Source, Strategy, Ticker
from tests.test_harness import AT, FREE, T0, _registry, _walk

DAY = 1 / 100 / 360  # the return of one day at a rate of 1%


def _rate(day, value, known):
    """A DTB3 line for the date T0's date + ``day``, public at ``known``."""
    time = datetime(2020, 1, 1, tzinfo=UTC) + timedelta(days=day)
    return {"time": time.isoformat(), "seen_at": AT.isoformat(),
            "values": {"value": value, KNOWN: known.timestamp()}}  # fmt: skip


def _times(n):
    return [T0 + timedelta(days=i) for i in range(n)]


# The bill rate of each period


def test_each_period_earns_the_rate_known_at_its_start_on_a_360_day_basis():
    early = _rate(-1, 3.6, datetime(2020, 1, 1, tzinfo=UTC))  # public before T0
    later = _rate(1, 7.2, datetime(2020, 1, 3, tzinfo=UTC))  # public after T0 + 1 day
    times = _times(4)
    got = bill_returns([later, early], times)
    assert got == pytest.approx({times[1]: 3.6 * DAY, times[2]: 3.6 * DAY, times[3]: 7.2 * DAY})


def test_a_revision_counts_from_when_it_was_public_and_a_period_before_any_rate_earns_nothing():
    times = _times(3)
    first = _rate(0, 2.0, times[0] + timedelta(hours=1))  # after the first period's start
    revised = _rate(0, 4.0, times[1] + timedelta(hours=1))  # after the second's
    got = bill_returns([first, revised, {"time": first["time"], "seen_at": AT.isoformat(),
                                         "values": {}}], times)  # fmt: skip
    assert times[1] not in got  # no rate was public at T0
    assert got[times[2]] == pytest.approx(2.0 * DAY)  # the revision came after its start
    assert bill_returns([first, revised], [*times, times[2] + timedelta(days=2)])[
        times[2] + timedelta(days=2)
    ] == pytest.approx(4.0 * 2 * DAY)


def test_a_value_public_before_its_own_date_waits_for_its_date():
    times = _times(6)
    now = _rate(-1, 1.0, datetime(2020, 1, 1, tzinfo=UTC))
    ahead = _rate(3, 9.0, datetime(2020, 1, 1, tzinfo=UTC))  # dated 4 January, public now
    got = bill_returns([now, ahead], times)
    assert got[times[1]] == pytest.approx(1.0 * DAY)  # T0 is 1 January: 4 January is ahead
    assert got[times[3]] == pytest.approx(1.0 * DAY)  # the period from 3 January
    assert got[times[4]] == pytest.approx(9.0 * DAY)  # the period from 4 January


def test_a_value_dated_at_a_period_s_start_counts_when_a_later_one_is_public_early():
    early = datetime(2019, 12, 1, tzinfo=UTC)
    lines = [_rate(0, 1.0, early), _rate(3, 9.0, early)]  # day 3's value is public early
    times = [_day(0), _day(1)]
    assert known_rates(lines, times, "fred") == {times[1]: 1.0}  # day 0's, at its very start


def test_only_values_dated_ahead_give_no_rate():
    times = [_day(0), _day(1)]
    assert known_rates([_rate(3, 9.0, datetime(2019, 12, 1, tzinfo=UTC))], times, "fred") == {}


def test_no_series_gives_no_rate():
    assert bill_returns([], _times(3)) == {}


def test_a_rate_public_at_the_very_start_of_a_period_counts_for_it():
    times = _times(2)
    assert bill_returns([_rate(-1, 3.6, times[0])], times) == pytest.approx({times[1]: 3.6 * DAY})


# The estimated first release of FRED's back-filled history (#1102, #1130)

VINTAGE = 50  # the series' first vintage: day 50


def _vintaged(later=MIN_LAGS):
    """A rate series as ALFRED has it: days 0 to 4 back-filled in its first vintage on day 50.

    The ``later`` days from day 50 on were each published 2 days after their date. Day 0's
    value is 1, day 1's is 2, and so on. Each later day's value is 100 more than its day.
    """
    old = [_rate(d, d + 1.0, _day(VINTAGE)) for d in range(5)]
    return old + [_rate(d, 100.0 + d, _day(d + 2)) for d in range(VINTAGE, VINTAGE + later)]


def _day(n):
    return datetime(2020, 1, 1, tzinfo=UTC) + timedelta(days=n)


def test_a_fred_rate_from_before_its_first_vintage_counts_from_its_usual_lag():
    times = [_day(n) for n in range(8)]
    got = known_rates(_vintaged(), times, "fred")
    # Day n's value is known 2 days later, the series' usual lag, and not before.
    assert times[1] not in got and times[2] not in got
    assert got == {times[3]: 1.0, times[4]: 2.0, times[5]: 3.0, times[6]: 4.0, times[7]: 5.0}


def test_the_bill_rate_is_read_by_the_same_rule():
    times = [_day(2), _day(3)]
    assert bill_returns(_vintaged(), times) == pytest.approx({times[1]: 1.0 * DAY})


def test_a_revision_of_an_estimated_value_counts_only_from_its_own_vintage():
    revised = _rate(4, 40.0, _day(70))  # day 4's value, revised on day 70
    times = [_day(8), _day(9), _day(71), _day(72)]
    got = known_rates([*_vintaged(), revised], times, "fred")
    assert got[times[1]] == 5.0  # day 4's first release, not the revision
    assert got[times[3]] == 100.0 + VINTAGE + MIN_LAGS - 1  # the latest day by then


@pytest.mark.parametrize(("lines", "dataset"), [(_vintaged(MIN_LAGS - 1), "fred"),
                                                (_vintaged(), "prices")])  # fmt: skip
def test_too_few_lags_or_a_dataset_with_no_estimate_keeps_the_strict_reading(lines, dataset):
    times = [_day(8), _day(9), _day(VINTAGE), _day(VINTAGE + 1)]
    assert known_rates(lines, times, dataset) == {times[3]: 5.0}  # nothing before day 50


# Idle cash in the simulator


def _market(cash):
    times = _times(3)
    closes = {"A": {times[0]: 100.0, times[1]: 110.0, times[2]: 121.0}}
    return Market(times, closes, {"A": {}}, {"A": {}}, cash=cash), times


@pytest.mark.parametrize(
    ("weight", "expected"),
    [(0.0, 0.002), (0.5, 0.5 * 0.1 + 0.5 * 0.002), (1.5, 1.5 * 0.1 - 0.5 * 0.002)],
)
def test_the_uninvested_share_earns_the_bill_rate_and_borrowing_pays_it(weight, expected):
    m, times = _market({})
    m = replace(m, cash={times[1]: 0.002, times[2]: 0.002})
    run = simulate(m, lambda _n, _d: {"A": weight} if weight else {}, FREE, 100_000.0)
    assert run.returns[0] == pytest.approx(expected)
    assert run.bills == (0.002, 0.002)


def test_with_no_known_rate_cash_earns_nothing_and_the_run_has_no_bills():
    m, _ = _market({})
    run = simulate(m, lambda _n, _d: {}, FREE, 100_000.0)
    assert run.returns == (0.0, 0.0) and run.bills == ()


# The excess Sharpe ratio and the check


def test_the_excess_sharpe_ratio_is_over_the_bill_returns():
    returns, bills = [0.01, 0.03, 0.02], [0.001, 0.002, 0.001]
    want = sharpe([r - b for r, b in zip(returns, bills, strict=True)])
    assert excess_sharpe(returns, bills) == want
    assert excess_sharpe(returns, []) == sharpe(returns)  # a run with no rate
    with pytest.raises(ValueError, match="at least 2 returns"):
        excess_sharpe([0.01], [0.0])


def test_the_excess_is_over_each_period_s_bill_and_needs_one_for_each_return():
    assert cash_excess([0.03, 0.01], [0.01, 0.02]) == pytest.approx([0.02, -0.01])
    assert cash_excess([0.03, 0.01], []) == [0.03, 0.01]
    with pytest.raises(ValueError):
        cash_excess([0.03, 0.01], [0.01])
    with pytest.raises(ValueError, match="shorter"):
        excess_sharpe([0.01, 0.02], [0.0])  # the bills must be on the same times
    assert excess_sharpe([0.002, 0.003], [0.002, 0.003 - TOLERANCE / 2]).value == 0.0


def test_the_check_says_whether_idle_cash_earned_the_rate():
    assert check((0.0, 0.0)).passed  # a rate of 0 is still a known rate
    assert check((0.0,)).reason == (
        "a warning that doesn't change the verdict (#461): "
        "idle cash earns FRED's three-month bill rate (DTB3)"
    )
    missing = check(())
    assert not missing.passed and missing.reason == (
        "a warning that doesn't change the verdict (#461): idle cash earns nothing, because "
        "DTB3 isn't in the store"
    )
    assert missing.name == "risk-free rate"


# Through the harness and the tick


def _half(seen):
    def targets(data, now):
        seen.append(set(data.series))
        return {"AAA": 0.5}

    return targets


def test_a_strategy_in_cash_earns_the_bill_rate_and_its_excess_sharpe_is_reported():
    registry, strategy = _registry(["AAA"])
    rates = [_rate(d - 1, 5.0 + d / 100, datetime(2020, 1, 1, tzinfo=UTC) + timedelta(days=d))
             for d in range(300)]  # fmt: skip
    records = {Source("prices", "AAA"): _walk(300, 1), RISK_FREE: rates}
    seen = []
    e = evaluate(registry, records, strategy, _half(seen), AT, Settings(FREE))
    without = evaluate(registry, {Source("prices", "AAA"): _walk(300, 1)}, strategy,
                       _half([]), AT, Settings(FREE))  # fmt: skip
    flag = next(c for c in e.checks if c.name == "risk-free rate")
    assert flag.passed and "sharpe, excess" in e.metrics
    assert {"mean return", "growth rate"} <= set(e.metrics)  # each evaluation's (#451)
    returns = [r[1] for r in e.series]
    assert e.metrics["growth rate"] == harness_checks.averages(returns)["growth rate"]
    assert e.metrics["sharpe"].value > e.metrics["sharpe, excess"].value
    # ρ̂₁ and the Ljung–Box p-value of the excess over the bills, beside the ratio (#2745).
    over = cash_excess(returns, e.bills)
    assert e.metrics["autocorrelation"].value == pytest.approx(lag1(over))
    assert 0.0 <= e.metrics["ljung-box p"].value <= 1.0
    rho = lag1(returns)
    assert e.metrics["min track record"].value == pytest.approx(
        min_track_record(sharpe_ratio(returns), *moments(returns), rho=rho)
    )
    assert not next(c for c in without.checks if c.name == "risk-free rate").passed
    assert all(RISK_FREE not in s for s in seen)  # the strategy didn't name the rate
    named = replace(strategy, datasets=(RISK_FREE,))
    seen = []
    evaluate(registry, records, named, _half(seen), AT, Settings(FREE))
    assert all(RISK_FREE in s for s in seen)


def test_the_verdict_counts_the_periods_before_the_first_bill_rate():
    registry, strategy = _registry(["AAA"])
    rates = [_rate(d - 1, 5.0, datetime(2020, 1, 1, tzinfo=UTC) + timedelta(days=d))
             for d in range(150, 300)]  # the rate's series starts after the run  # fmt: skip
    records = {Source("prices", "AAA"): _walk(300, 1), RISK_FREE: rates}
    e = evaluate(registry, records, strategy, _half([]), AT, Settings(FREE))
    flag = next(c for c in e.checks if c.name == "risk-free rate")
    assert flag.passed and "from its first known rate: the first" in flag.reason


def test_the_tick_pulls_the_bill_rate_daily_while_a_strategy_is_active_and_fred_is_registered():
    fred = Dataset("fred", "FRED", "D", "p", "https://example.org/", "key", ("daily",), "free",
                   "raw")  # fmt: skip
    registry, _ = _registry(["AAA"])
    with_fred = Registry({**registry.datasets, "fred": fred}, registry.tickers,
                         registry.strategies, {})  # fmt: skip
    assert needs(with_fred)[RISK_FREE, "daily"] == "daily"
    assert (RISK_FREE, "daily") not in needs(registry)
    resting = {k: replace(s, status="retired") for k, s in registry.strategies.items()}
    assert needs(Registry(with_fred.datasets, registry.tickers, resting, {}), []) == {}  # no graphs


def test_a_ticker_that_reads_the_bill_rate_still_sees_it():
    registry, _ = _registry(["AAA"])
    bill = Ticker("BILL", "Bills", "bonds", "X", True, "USD", (RISK_FREE,))
    s = Strategy("s", "S", "D", "daily", "prelive", ("AAA", "BILL"), ())
    registry = Registry(registry.datasets, {**registry.tickers, "BILL": bill}, {"s": s}, {})
    seen = []
    policy = strategy_policy(registry, s, {Source("prices", "AAA"): _walk(5, 2), RISK_FREE: []},
                             _half(seen))  # fmt: skip
    policy(AT, {})
    assert seen == [{Source("prices", "AAA"), RISK_FREE}]


def test_the_bad_tick_threshold_reaches_the_quality_checks():
    registry, strategy = _registry(["AAA"])
    records = {Source("prices", "AAA"): _walk(300, 1)}

    def flagged(sigmas):
        e = evaluate(registry, records, strategy, _half([]), AT,
                     Settings(FREE, bad_tick_sigmas=sigmas))  # fmt: skip
        return [c for c in e.checks if c.name == "bad tick"]

    assert flagged(0.1) and not flagged(1e9)  # each move is over 0.1σ, none over 10⁹σ


# The periods with no known bill rate (#1190)


def test_gaps_count_the_periods_before_the_first_rate_and_after_it():
    from open_familyoffice.costs import cash

    t = _times(6)
    ends = t[1:]
    assert cash.gaps({e: 0.001 for e in ends}, ends) == (0, 0)  # no gap
    assert cash.gaps({e: 0.001 for e in ends[2:]}, ends) == (2, 0)  # the series starts later
    assert cash.gaps({ends[0]: 0.001, ends[1]: 0.0, ends[4]: 0.001}, ends) == (
        0,
        2,
    )  # 0.0 is a rate
    assert cash.gaps({ends[1]: 0.001, ends[3]: 0.001}, ends) == (1, 2)  # both kinds
    assert cash.gaps({}, ends) == (0, 0)  # no rate at all: the check says so on its own


def test_the_check_fails_on_a_gap_after_the_first_rate_and_passes_a_late_start():
    from open_familyoffice.costs import cash

    lead = "a warning that doesn't change the verdict (#461): "
    whole = cash.check((0.001, 0.001))
    assert (
        whole.passed
        and whole.reason == lead + "idle cash earns FRED's three-month bill rate (DTB3)"
    )
    late = cash.check((0.0, 0.001), (1, 0))
    assert late.passed and late.reason.endswith(
        "(DTB3), from its first known rate: the first 1 period(s) earn nothing"
    )
    gap = cash.check((0.001, 0.0, 0.001), (0, 1))
    assert not gap.passed and gap.reason == lead + (
        "idle cash earns DTB3, but 1 period(s) after its first known rate have none, "
        "and earn nothing"
    )
    none = cash.check(())
    assert not none.passed and none.reason.endswith("because DTB3 isn't in the store")


def test_a_run_records_its_gaps():
    m, times = _market({})
    gapped = replace(m, cash={times[1]: 0.002})  # the last period has no rate
    run = simulate(gapped, lambda _n, _d: {"A": 0.5}, FREE, 100.0)
    assert run.bill_gaps == (0, 1) and run.bills == (0.002, 0.0)
    late = simulate(replace(m, cash={times[2]: 0.002}), lambda _n, _d: {"A": 0.5}, FREE, 100.0)
    assert late.bill_gaps == (1, 0)
    assert simulate(m, lambda _n, _d: {"A": 0.5}, FREE, 100.0).bill_gaps == (0, 0)


def test_vol_targeted_scales_the_excess_down_and_keeps_the_bills():
    # k = σ(benchmark − bills) / σ(returns − bills) = 0.05 / 0.1 (#3118).
    k, rows = cash.vol_targeted([0.11, -0.09], [0.06, -0.04], [0.01, 0.01])
    assert k == pytest.approx(0.5)
    assert rows == pytest.approx([0.06, -0.04])


def test_vol_targeted_never_levers_up():
    k, rows = cash.vol_targeted([0.02, -0.02], [0.2, -0.2], [])
    assert (k, rows) == (1.0, [0.02, -0.02])


def test_vol_targeted_has_no_target_when_either_excess_is_flat():
    assert cash.vol_targeted([0.02, -0.02], [0.01, 0.01], [0.01, 0.01]) is None
    assert cash.vol_targeted([0.01, 0.01], [0.02, -0.02], [0.01, 0.01]) is None


def test_a_drawdown_at_the_cap_passes():
    check = cash.drawdown_check([0.1, -0.5, 0.2], [0.0, 0.0, 0.0], [], 0.5)
    assert check == cash.Check(
        "maximum drawdown", True, "its maximum drawdown is 50.0%, at or under the cap of 50% "
        "(#3118)"
    )  # fmt: skip


def test_a_drawdown_over_the_cap_passes_once_vol_targeted():
    # The run falls 60%; at 0.25 times its exposure it falls 15%.
    check = cash.drawdown_check([0.4, -0.6], [0.1, -0.15], [], 0.5)
    assert check == cash.Check(
        "maximum drawdown", True, "its maximum drawdown is 60.0%, over the cap of 50%; at 0.25 "
        "times its exposure, vol-targeted to the benchmark's volatility, it is 15.0% (#3118)"
    )  # fmt: skip


def test_a_drawdown_over_the_cap_fails_when_still_over_once_vol_targeted():
    check = cash.drawdown_check([0.4, -0.6], [0.4, -0.6], [], 0.5)
    assert not check.passed
    assert check.reason.endswith("at 1.00 times its exposure, vol-targeted to the benchmark's "
                                 "volatility, it is 60.0% (#3118)")  # fmt: skip


def test_a_drawdown_over_the_cap_fails_with_no_volatility_to_target():
    check = cash.drawdown_check([0.4, -0.6], [0.01, 0.01], [0.01, 0.01], 0.5)
    assert check == cash.Check(
        "maximum drawdown", False, "its maximum drawdown is 60.0%, over the cap of 50%, and the "
        "benchmark's excess over the bills doesn't vary, so there is no volatility to target "
        "(#3118)"
    )  # fmt: skip


def test_vol_targeted_takes_the_benchmark_over_the_bills():
    # The benchmark is the bills plus 0.05, then minus 0.05: over them, its spread is 0.05.
    k, _ = cash.vol_targeted([0.11, -0.07], [0.06, -0.02], [0.01, 0.03])
    assert k == pytest.approx(0.5)
