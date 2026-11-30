"""The risk-free rate: idle cash earns the bill rate, and the excess Sharpe ratio (#461)."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.cash import RISK_FREE, TOLERANCE, bill_returns, check, excess_sharpe
from open_familyoffice.harness import Market, Settings, evaluate, simulate, strategy_policy
from open_familyoffice.metrics import sharpe
from open_familyoffice.store import KNOWN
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


def test_no_series_gives_no_rate():
    assert bill_returns([], _times(3)) == {}


def test_a_rate_public_at_the_very_start_of_a_period_counts_for_it():
    times = _times(2)
    assert bill_returns([_rate(-1, 3.6, times[0])], times) == pytest.approx({times[1]: 3.6 * DAY})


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
    assert e.metrics["sharpe"].value > e.metrics["sharpe, excess"].value
    assert not next(c for c in without.checks if c.name == "risk-free rate").passed
    assert all(RISK_FREE not in s for s in seen)  # the strategy didn't name the rate
    named = replace(strategy, datasets=(RISK_FREE,))
    seen = []
    evaluate(registry, records, named, _half(seen), AT, Settings(FREE))
    assert all(RISK_FREE in s for s in seen)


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
