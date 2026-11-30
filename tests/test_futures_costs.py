"""A futures venue, roll costs, and costs against the Sharpe ratio (#391)."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

import pytest

from open_familyoffice import futures
from open_familyoffice.contracts import Contract
from open_familyoffice.costs import VENUES
from open_familyoffice.harness import Market, Run, simulate
from open_familyoffice.harness_checks import SPEED_LIMIT, speed

IBKR = VENUES["ibkr-us-futures"]
GOLD = Contract(100, ("G", "J", "M", "Q", "V", "Z"), "Yahoo's front month", "provider", "none")


def test_the_futures_venue_charges_0_85_a_contract():
    assert IBKR.fee(2000.0 * 100, 3, False) == pytest.approx(2.55)
    assert IBKR.sourcing == "extract" and IBKR.margin_spread == 0.0
    assert "0.85" in IBKR.notes and "#391" in IBKR.notes


def test_a_fill_of_units_is_charged_as_contracts():
    # 200 ounces of gold at 2,000 a point, 100 ounces a contract: 2 contracts.
    assert futures.fill(IBKR, 2000.0, 200.0, 0.0, 100.0) == pytest.approx(2 * 0.85)
    # Half a 1.0 spread on each of 200 ounces, the same in contracts: 100.
    assert futures.fill(IBKR, 2000.0, 200.0, 1.0, 100.0) == pytest.approx(1.70 + 100.0)
    stock = VENUES["ibkr-us-stocks"]
    assert futures.fill(stock, 50.0, 1000.0, 0.0, 1.0) == stock.charge(50.0, 1000.0)


def test_the_roll_days_are_five_days_before_the_end_of_the_month_before_expiry():
    days = futures.roll_days(GOLD.months, date(2025, 1, 1), date(2025, 6, 30))
    # G (February): 31 January less 5 days. J (April): 31 March. M (June): 31 May.
    assert days == {date(2025, 1, 26), date(2025, 3, 26), date(2025, 5, 26)}
    assert futures.roll_days(("F",), date(2025, 12, 1), date(2026, 1, 31)) == {date(2025, 12, 26)}
    multipliers, rolls = futures.setup({"GC": GOLD}, date(2025, 1, 1), date(2025, 2, 1))
    assert multipliers == {"GC": 100.0} and rolls == {"GC": {date(2025, 1, 26)}}


T0 = datetime(2025, 1, 24, 21, tzinfo=UTC)
DAYS = [T0 + timedelta(days=i) for i in range(5)]


def _market(rolls=True):
    closes = {"GC": dict.fromkeys(DAYS, 2000.0)}
    m = Market(DAYS, closes, {"GC": {}}, {"GC": {}})
    return replace(m, multipliers={"GC": 100.0},
                   rolls={"GC": {date(2025, 1, 26)}} if rolls else {})  # fmt: skip


def test_a_position_held_through_a_roll_pays_two_fills():
    units = {"GC": 50.0}  # half a contract
    m = _market()
    assert futures.roll_cost(IBKR, units, m, DAYS[1], DAYS[2]) == pytest.approx(2 * 0.5 * 0.85)
    assert futures.roll_cost(IBKR, units, m, DAYS[2], DAYS[3]) == 0.0  # no roll in it
    assert futures.roll_cost(IBKR, {}, m, DAYS[1], DAYS[2]) == 0.0  # nothing held
    gone = replace(m, closes={"GC": {d: p for d, p in m.closes["GC"].items() if d != DAYS[1]}})
    assert futures.roll_cost(IBKR, units, gone, DAYS[1], DAYS[2]) == 0.0  # no price then


def test_a_run_holding_a_future_pays_its_fill_and_its_roll():
    rolled = simulate(_market(), lambda _n, _w: {"GC": 1.0}, IBKR, 200_000.0)
    plain = simulate(_market(rolls=False), lambda _n, _w: {"GC": 1.0}, IBKR, 200_000.0)
    # 200,000 buys 100 ounces: one contract, at 0.85, then a roll of two fills.
    assert plain.costs == pytest.approx(0.85)
    assert rolled.costs == pytest.approx(0.85 + 2 * 0.85)


def _run(returns, costs):
    start = datetime(2025, 1, 1, tzinfo=UTC)
    times = tuple((start + timedelta(days=i)).isoformat() for i in range(len(returns)))
    return Run(times, tuple(returns), 0.0, costs, (), False)


def test_speed_is_the_costs_share_of_the_return_before_costs():
    run = _run([0.001, 0.002, 0.0, 0.003] * 63, costs=500.0)
    pace, (check,) = speed(run, 100_000.0)
    cost = 500.0 / 100_000.0
    assert pace["costs' share of the sharpe ratio"].value == pytest.approx(
        cost / (sum(run.returns) + cost)
    )
    assert check.passed and check.reason == (
        "a warning that doesn't change the verdict (#391): its costs take 1% of its Sharpe "
        "ratio before costs, within Carver's limit of a third"
    )
    _, (slow,) = speed(_run([0.001, 0.002, 0.0, 0.003] * 63, costs=200_000.0), 100_000.0)
    assert not slow.passed and "over Carver's limit of a third" in slow.reason
    assert pytest.approx(1 / 3) == SPEED_LIMIT
    # A third exactly is within the limit: 0.25 over 0.5 + 0.25.
    _, (edge,) = speed(_run([0.125, 0.375], costs=0.25), 1.0)
    assert edge.passed and "within Carver's limit" in edge.reason


def test_speed_says_so_when_nothing_is_earned_before_costs_and_skips_a_flat_run():
    pace, (check,) = speed(_run([-0.002, -0.001] * 50, costs=10.0), 100_000.0)
    assert pace == {} and not check.passed
    assert check.reason == ("a warning that doesn't change the verdict (#391): its return "
                            "before costs isn't positive, so its costs take all of its Sharpe "
                            "ratio")  # fmt: skip
    assert speed(_run([0.01], 1.0), 100_000.0) == ({}, ())
    assert speed(_run([0.01, 0.01, 0.01], 1.0), 100_000.0) == ({}, ())


def test_priced_sets_the_multipliers_and_rolls_of_futures_only():
    m = futures.priced(Market(DAYS, {}, {}, {}), {"GC": GOLD, "SPY": None})
    assert m.multipliers == {"GC": 100.0} and m.rolls == {"GC": {date(2025, 1, 26)}}
    # A roll on the run's last day counts.
    assert futures.priced(Market(DAYS[:3], {}, {}, {}), {"GC": GOLD}).rolls == {
        "GC": {date(2025, 1, 26)}
    }
