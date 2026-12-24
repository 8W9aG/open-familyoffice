"""The square-root price impact charged on each fill (#699)."""

import math
import statistics
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from open_familyoffice.costs import futures
from open_familyoffice.costs.costs import CHECKED, CostModel
from open_familyoffice.evaluation.harness import Market, simulate
from open_familyoffice.evaluation.stats.stress import VOLUME_DAYS
from open_familyoffice.fees import impact, rolls
from open_familyoffice.fees.impact import Impact, daily

DAY0 = datetime(2024, 1, 1, 21, tzinfo=UTC)
FREE = CostModel("free", lambda _p, _q, _m: 0.0, "https://example.org/", "2026-01-01", CHECKED)
CLOSES = (100.0, 101.0, 100.0, 102.0, 101.0, 103.0)


def _cost(*args):
    """The cost of the rolls in a period, over every fill."""
    return rolls.total(rolls.roll_fills(*args))


def _trade_cost(*args, **kwargs):
    """The cost of both fills of one realized roll."""
    return sum(rolls.leg_costs(*args, **kwargs))


def _days(n):
    return [DAY0 + timedelta(days=d) for d in range(n)]


def _market(closes=CLOSES, volume=1000.0, **extra):
    days = _days(len(closes))
    volumes = {"A": dict.fromkeys(days, volume)} if volume is not None else {}
    return Market(days, {"A": dict(zip(days, closes, strict=True))}, {}, {"A": {}},
                  volumes=volumes, **extra)  # fmt: skip


def _sigma(closes):
    return statistics.stdev([b / a - 1 for a, b in zip(closes, closes[1:], strict=False)])


def test_the_harness_charges_half_the_handbooks_unit_y_from_protocol_15():
    assert impact.Y == 0.5
    m = _market()
    assert Impact(m).share("A", m.times[-1], 4.0) == pytest.approx(
        Impact(m, y=1.0).share("A", m.times[-1], 4.0) / 2
    )


def test_a_quote_adds_nothing_to_the_order_and_counts_nothing():
    m = _market()
    model = Impact(m, y=1.0)
    at = m.times[-1]
    assert model.quote("A", at, 10.0) == pytest.approx(model.share("A", at, 10.0))
    assert model.ordered == {("A", at.date()): 10.0}
    later = model.quote("A", at, 10.0)
    assert later == pytest.approx(model.quote("A", at, 10.0))  # a quote doesn't add to it
    assert later == pytest.approx(_sigma(CLOSES[:-1]) * (20**1.5 - 10**1.5) / (10 * 1000**0.5))
    assert model.ordered == {("A", at.date()): 10.0}
    assert Impact(_market(volume=None), y=1.0).quote("A", at, 10.0) is None
    blank = Impact(_market(volume=None), y=1.0)
    blank.quote("A", at, 10.0)
    assert blank.missing == 0
    assert (model.quote("A", at, 0.0), Impact(m, y=0.0).quote("A", at, 10.0)) == (0.0, 0.0)


def test_add_puts_a_fills_size_in_contracts_into_the_days_order():
    m = _market(multipliers={"A": 10.0})
    model = Impact(m, y=1.0)
    model.add("A", DAY0.date(), -30.0)
    model.add("A", DAY0.date(), 20.0)
    assert model.ordered == {("A", DAY0.date()): 5.0}


def test_daily_sums_a_volume_and_keeps_a_days_last_close():
    hours = {DAY0 + timedelta(hours=h): float(h + 1) for h in (0, 1, 5)}
    assert daily(hours, last=False) == ([DAY0.date(), DAY0.date() + timedelta(days=1)], [3.0, 6.0])
    assert daily(hours, last=True) == ([DAY0.date(), DAY0.date() + timedelta(days=1)], [2.0, 6.0])


def test_a_fill_at_one_percent_of_volume_costs_root_ten_times_one_at_a_tenth():
    m = _market()
    at = m.times[-1]
    big, small = Impact(m, y=1.0).share("A", at, 10.0), Impact(m, y=1.0).share("A", at, 1.0)
    assert big / small == pytest.approx(math.sqrt(10))
    assert big == pytest.approx(_sigma(CLOSES[:-1]) * math.sqrt(10 / 1000))


def test_y_scales_the_impact():
    m = _market()
    one, half = Impact(m, y=1.0), Impact(m, y=0.5)
    assert half.share("A", m.times[-1], 4.0) == pytest.approx(one.share("A", m.times[-1], 4.0) / 2)


def test_y_of_zero_charges_and_counts_nothing():
    model = Impact(_market(volume=None), y=0.0)
    assert model.share("A", DAY0 + timedelta(days=5), 10.0) == 0.0
    assert model.missing == 0
    assert model.ordered == {}


@pytest.mark.parametrize("quantity", [0.0, -1.0])
def test_no_quantity_pays_no_impact(quantity):
    model = Impact(_market(), y=1.0)
    assert model.share("A", DAY0 + timedelta(days=5), quantity) == 0.0
    assert model.ordered == {}


@pytest.mark.parametrize("volume", [None, 0.0])
def test_a_ticker_with_no_volume_pays_no_impact_and_is_counted(volume):
    model = Impact(_market(volume=volume), y=1.0)
    assert model.share("A", DAY0 + timedelta(days=5), 10.0) == 0.0
    assert model.missing == 1
    assert model.ordered == {}


def test_too_few_closes_pay_no_impact():
    model = Impact(_market(), y=1.0)
    assert model.share("A", DAY0 + timedelta(days=2), 10.0) == 0.0  # 2 closes, 1 return
    assert model.missing == 1
    assert model.share("A", DAY0 + timedelta(days=3), 10.0) > 0  # 3 closes, 2 returns
    assert model.missing == 1


def test_a_split_order_in_one_day_pays_what_one_fill_pays():
    m = _market()
    at = m.times[-1]
    whole = Impact(m, y=1.0).share("A", at, 10.0) * 10.0
    split = Impact(m, y=1.0)
    first = split.share("A", at, 4.0) * 4.0
    second = split.share("A", at + timedelta(hours=1), 6.0) * 6.0
    assert second > first * 6 / 4  # the later part of the day's order pays more a unit
    assert first + second == pytest.approx(whole)
    assert split.ordered == {("A", at.date()): 10.0}


def test_each_day_is_charged_alone():
    m = _market()
    model = Impact(m, y=1.0)
    model.share("A", m.times[-2], 10.0)
    assert model.share("A", m.times[-1], 10.0) == Impact(m, y=1.0).share("A", m.times[-1], 10.0)


def test_no_bar_of_the_fills_day_is_read():
    m, moved = _market(), _market(closes=(*CLOSES[:-1], 500.0), volume=1000.0)
    moved.volumes["A"][moved.times[-1]] = 1.0
    assert Impact(m, y=1.0).share("A", m.times[-1], 10.0) == Impact(moved, y=1.0).share(
        "A", moved.times[-1], 10.0
    )


def test_volume_before_the_ticker_reports_is_not_counted():
    m = _market()
    m.volumes["A"].update(dict.fromkeys(m.times[:2], 0.0))  # no report before the third day
    assert Impact(m, y=1.0).share("A", m.times[-1], 10.0) == pytest.approx(
        _sigma(CLOSES[:-1]) * math.sqrt(10 / 1000)
    )


def test_the_window_is_the_last_volume_days():
    n = VOLUME_DAYS + 5
    closes = tuple(100.0 + (d % 2) for d in range(n))
    m = _market(closes=closes)
    m.volumes["A"].update({t: 1e9 for t in m.times[:4]})  # outside the window
    m.closes["A"].update({t: 50.0 for t in m.times[:3]})  # outside the window
    expected = _sigma(closes[n - 1 - VOLUME_DAYS - 1 : n - 1]) * math.sqrt(10 / 1000)
    assert Impact(m, y=1.0).share("A", m.times[-1], 10.0) == pytest.approx(expected)


def test_a_close_at_or_below_zero_starts_no_return():
    closes = (100.0, 0.0, 100.0, 101.0, 100.0, 102.0)
    got = Impact(_market(closes=closes), y=1.0).share("A", DAY0 + timedelta(days=5), 10.0)
    expected = statistics.stdev([-1.0, 0.01, -1 / 101])  # 0 → 100 is left out
    assert got == pytest.approx(expected * math.sqrt(10 / 1000))


def test_a_futures_fill_is_counted_in_contracts():
    m = _market(multipliers={"A": 10.0})
    at = m.times[-1]
    assert Impact(m, y=1.0).share("A", at, 100.0) == pytest.approx(
        Impact(_market(), y=1.0).share("A", at, 10.0)
    )


def test_futures_fill_passes_the_impact_to_the_charge():
    paid = futures.fill(FREE, 50.0, 40.0, 0.0, 10.0, impact=0.01)
    assert paid == pytest.approx(40.0 * 50.0 * 0.01)
    assert futures.fill(FREE, 50.0, 40.0, 0.0, 10.0) == 0.0


def _alternate(_t, weights):
    return {} if weights.get("A") else {"A": 1.0}


def test_a_runs_cost_rises_with_the_impact():
    m = _market(volume=1000.0)
    runs = [simulate(m, _alternate, FREE, 10_000.0, y=y) for y in (0.0, 0.5, 1.0)]
    assert runs[0].costs == 0.0
    assert 0 < runs[1].costs < runs[2].costs
    assert simulate(m, _alternate, FREE, 10_000.0).costs == pytest.approx(runs[1].costs)
    assert [t.costs for t in runs[0].trades] == [0.0] * len(runs[0].trades)
    assert runs[2].trades[-1].costs > 0


def test_a_run_counts_the_fills_with_no_impact():
    m = _market(volume=None)
    run = simulate(m, _alternate, FREE, 10_000.0, y=1.0)
    assert run.costs == 0.0
    assert run.unimpacted == len(run.trades) > 0
    assert simulate(m, _alternate, FREE, 10_000.0, y=0.0).unimpacted == 0


def test_a_window_of_days_with_no_trade_pays_no_impact():
    closes = tuple(100.0 + (d % 2) for d in range(VOLUME_DAYS + 3))
    m = _market(closes=closes, volume=0.0)
    m.volumes["A"][m.times[0]] = 1000.0  # it reports from the first day, then nothing trades
    model = Impact(m, y=1.0)
    assert model.share("A", m.times[3], 10.0) > 0  # the first day is in the window
    assert model.share("A", m.times[-1], 10.0) == 0.0
    assert model.missing == 1


def test_an_hourly_tickers_volume_is_the_days_sum():
    m = _market()
    for t in m.times:
        m.volumes["A"][t - timedelta(hours=1)] = 3000.0  # an earlier bar on the same day
    assert Impact(m, y=1.0).share("A", m.times[-1], 40.0) == pytest.approx(
        _sigma(CLOSES[:-1]) * math.sqrt(40 / 4000)
    )


def test_a_flat_ticker_pays_nothing_and_adds_nothing_to_the_order():
    m = _market(closes=(100.0,) * 6)
    model = Impact(m, y=1.0)
    assert model.share("A", m.times[-1], 10.0) == 0.0
    assert model.ordered == {} and model.missing == 0


def test_both_fills_of_an_estimated_roll_pay_the_days_order():
    m = _market(multipliers={"A": 10.0}, rolls={"A": {(DAY0 + timedelta(days=5)).date()}})
    start, end = m.times[-2], m.times[-1]
    model = Impact(m, y=1.0)
    paid = _cost(FREE, {"A": -40.0}, m, start, end, model)
    alone = Impact(m, y=1.0)
    legs = alone.share("A", start, 40.0), alone.share("A", start, 40.0)
    assert legs[1] > legs[0] > 0  # the second leg adds to the day's order
    assert paid == pytest.approx(40.0 * CLOSES[-2] * sum(legs))
    assert model.ordered == {("A", start.date()): 8.0}  # 80 points, 8 contracts
    assert _cost(FREE, {"A": 40.0}, m, start, end) == 0.0  # no impact given


def test_both_fills_of_a_realized_roll_pay_the_days_order_at_its_bar():
    days = _days(len(CLOSES))
    roll = futures.Roll(days[-1], "AF", "AG", 90.0, 95.0)
    m = _market(multipliers={"A": 10.0}, roll_events={"A": {days[-1]: roll}})
    model = Impact(m, y=1.0)
    paid = _cost(FREE, {"A": 40.0}, m, days[-2], days[-1], model)
    alone = Impact(m, y=1.0)
    exit_, entry = alone.share("A", days[-1], 40.0), alone.share("A", days[-1], 40.0)
    assert paid == pytest.approx(40.0 * (90.0 * exit_ + 95.0 * entry))
    assert model.ordered == {("A", days[-1].date()): 8.0}
    assert _trade_cost(FREE, 40.0, roll, 0.0, 10.0) == 0.0
    assert _trade_cost(FREE, 40.0, roll, 0.0, 10.0, (0.01, 0.02)) == pytest.approx(
        40.0 * (90.0 * 0.01 + 95.0 * 0.02)
    )


def test_two_realized_rolls_in_one_period_add_up():
    days = _days(len(CLOSES))
    roll = futures.Roll(days[-1], "F", "G", 90.0, 95.0)
    both = ("A", "B")
    m = Market(days, {t: dict(zip(days, CLOSES, strict=True)) for t in both}, {},
               {t: {} for t in both}, volumes={t: dict.fromkeys(days, 1000.0) for t in both},
               multipliers=dict.fromkeys(both, 10.0),
               roll_events={t: {days[-1]: roll} for t in both})  # fmt: skip

    def paid(units):
        return _cost(FREE, units, m, days[-2], days[-1], Impact(m, y=1.0))

    one = paid({"A": 40.0})
    assert one > 0
    assert paid({"A": 40.0, "B": 40.0}) == pytest.approx(2 * one)


def test_a_run_pays_impact_on_its_rolls():
    rolled = {"A": {d.date() for d in _days(len(CLOSES))[2:]}}
    m = _market(multipliers={"A": 10.0}, rolls=rolled)
    kept = simulate(m, lambda _t, _w: {"A": 1.0}, FREE, 10_000.0, y=1.0)
    still = simulate(replace(m, rolls={}), lambda _t, _w: {"A": 1.0}, FREE, 10_000.0, y=1.0)
    assert kept.costs > still.costs == 0.0  # its one buy came before 3 closes were known
