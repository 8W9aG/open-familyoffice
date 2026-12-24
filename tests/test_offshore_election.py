"""The deemed-disposal election when a fund becomes an HMRC reporting fund (#2915)."""

from dataclasses import replace
from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from open_familyoffice.costs.matching import SECURITY, Trade
from open_familyoffice.costs.tax import REGIMES, yearly_tax
from open_familyoffice.evaluation import harness_checks
from open_familyoffice.evaluation.runs import Run
from open_familyoffice.offshore_funds import FUNDS, OFFSHORE, Fund, disposal_days, marks
from open_familyoffice.offshore_funds.election import elections, matched

D = date
DAY = D(2011, 9, 30)  # GLD's disposal date: it became a reporting fund on 2011-10-01
MARK = {("GLD", DAY): 160.0}


def trade(asset, day, units, price, costs=0.0):
    return Trade(asset, day, units, price, costs)


def held_across(sold=170.0):
    """100 GLD bought at 100 before the reporting date, and sold after it."""
    return [trade("GLD", D(2010, 1, 4), 100.0, 100.0), trade("GLD", D(2013, 1, 4), -100.0, sold)]


# --- the disposal dates and the marks ---------------------------------------------------


def test_the_disposal_date_is_the_day_before_each_reporting_period(monkeypatch):
    assert disposal_days("GLD") == [DAY]
    assert disposal_days("SPY") == []
    monkeypatch.setitem(FUNDS, "SPY", Fund(((D(2019, 1, 1), D(2020, 3, 1)),
                                            (D(2021, 3, 1), None))))  # fmt: skip
    assert disposal_days("SPY") == [D(2018, 12, 31), D(2021, 2, 28)]


def test_a_mark_is_the_last_close_on_or_before_the_disposal_date():
    at = lambda *d: datetime(*d, 4, tzinfo=UTC)  # noqa: E731
    closes = {
        "GLD": {at(2011, 10, 3): 159.0, at(2011, 9, 29): 158.0, at(2011, 9, 30): 157.0},
        "AAPL": {at(2011, 9, 30): 380.0},  # not a fund
        "VNM": {at(2011, 6, 1): 20.0},  # its date, 2010-12-31, is before its first close
        "SMH": {at(2011, 12, 18): 30.0, at(2011, 12, 20): 31.0},  # a weekend before its date
    }
    assert marks(closes) == {("GLD", DAY): 157.0, ("SMH", D(2011, 12, 19)): 30.0}


# --- which elections the holder can make -------------------------------------------------


def test_a_holding_across_the_date_with_a_gain_can_elect():
    assert elections(held_across(), MARK) == [("GLD", DAY)]


def test_no_election_without_units_held_at_the_end_of_the_date():
    sold_before = [trade("GLD", D(2010, 1, 4), 100.0, 100.0),
                   trade("GLD", DAY, -100.0, 150.0)]  # fmt: skip
    bought_after = [trade("GLD", D(2011, 10, 3), 100.0, 100.0)]
    assert elections(sold_before, MARK) == []
    assert elections(bought_after, MARK) == []
    assert elections(held_across(), {}) == []


def test_a_residual_within_the_drift_is_not_held():
    trades = [trade("GLD", D(2010, 1, 4), 1e9, 1.0), trade("GLD", D(2010, 2, 1), -(1e9 - 1), 1.0)]
    assert elections(trades, MARK) == []  # 1 unit left is DRIFT times the units bought
    trades[1] = trade("GLD", D(2010, 2, 1), -(1e9 - 2), 1.0)
    assert elections(trades, MARK) == [("GLD", DAY)]  # 2 units are held


def test_no_election_when_the_deemed_disposal_gain_is_not_above_zero():
    assert elections(held_across(), {("GLD", DAY): 100.0}) == []  # a gain of 0 (reg 48(5))
    assert elections(held_across(), {("GLD", DAY): 99.0}) == []  # a loss
    assert elections(held_across(), {("GLD", DAY): 100.01}) == [("GLD", DAY)]


def test_the_gain_uses_the_cost_left_in_the_pool_after_earlier_sells_and_costs():
    trades = [
        trade("GLD", D(2010, 1, 4), 100.0, 100.0, costs=50.0),  # 100.5 a unit with its costs
        trade("GLD", D(2010, 6, 1), 100.0, 103.0, costs=50.0),
        trade("GLD", D(2011, 1, 3), -150.0, 200.0, costs=30.0),
    ]
    # The pool's 50 units left cost 50 x 102 = 5,100, so a mark of 102 gives a gain of 0.
    assert elections(trades, {("GLD", DAY): 102.0}) == []
    assert elections(trades, {("GLD", DAY): 102.01}) == [("GLD", DAY)]
    gains = matched(trades, [("GLD", DAY)], {("GLD", DAY): 110.0})
    assert gains[1].amount == pytest.approx(50 * 110.0 - 5100.0)


def test_elections_come_in_date_order_then_by_fund():
    trades = [trade(a, D(2009, 1, 5), 10.0, 1.0) for a in ("SMH", "VNQ", "VNM")]
    found = {("SMH", D(2011, 12, 19)): 2.0, ("VNQ", D(2011, 1, 31)): 2.0,
             ("VNM", D(2010, 12, 31)): 2.0}  # fmt: skip
    assert elections(trades, found) == [("VNM", D(2010, 12, 31)), ("VNQ", D(2011, 1, 31)),
                                        ("SMH", D(2011, 12, 19))]  # fmt: skip


# --- the gains after an election ---------------------------------------------------------


def test_the_deemed_disposal_is_income_and_the_later_gain_is_a_capital_gain():
    trades = [*held_across(), trade("SPY", D(2012, 1, 3), 10.0, 100.0),
              trade("SPY", D(2012, 2, 1), -10.0, 110.0)]  # fmt: skip
    gains = matched(trades, [("GLD", DAY)], MARK)
    assert [(g.asset, g.day, g.kind) for g in gains] == [
        ("GLD", DAY, OFFSHORE), ("SPY", D(2012, 2, 1), OFFSHORE),
        ("GLD", D(2013, 1, 4), SECURITY)]  # fmt: skip
    assert [g.amount for g in gains] == pytest.approx([6000.0, 100.0, 1000.0])


def test_a_holding_still_open_after_the_election_has_only_the_deemed_gain():
    gains = matched(held_across()[:1], [("GLD", DAY)], MARK)
    assert [(g.day, g.kind, g.amount) for g in gains] == [(DAY, OFFSHORE, 6000.0)]


def test_a_sell_on_the_reporting_day_matches_the_deemed_acquisition():
    trades = [trade("GLD", D(2010, 1, 4), 100.0, 100.0), trade("GLD", D(2011, 10, 1), -40.0, 165.0)]
    gains = matched(trades, [("GLD", DAY)], MARK)
    assert [(g.kind, g.amount) for g in gains] == [(OFFSHORE, 6000.0), (SECURITY, 200.0)]


def test_the_deemed_acquisition_falls_on_the_first_reporting_day():
    # A buy and sell on the reporting day match the deemed acquisition (100 @ 160) on that day.
    trades = [
        trade("GLD", D(2010, 1, 4), 100.0, 100.0),
        trade("GLD", D(2011, 10, 1), 100.0, 180.0),
        trade("GLD", D(2011, 10, 1), -100.0, 190.0),
    ]
    gains = matched(trades, [("GLD", DAY)], MARK)
    assert [(g.kind, g.amount) for g in gains] == [(OFFSHORE, 6000.0), (SECURITY, 3000.0)]


def test_two_elections_of_one_fund_split_its_trades_twice(monkeypatch):
    monkeypatch.setitem(FUNDS, "SPY", Fund(((D(2019, 1, 1), D(2020, 3, 1)),
                                            (D(2021, 3, 1), None))))  # fmt: skip
    first, second = D(2018, 12, 31), D(2021, 2, 28)
    trades = [trade("SPY", D(2018, 1, 2), 10.0, 100.0), trade("SPY", D(2020, 6, 1), 5.0, 140.0),
              trade("SPY", D(2022, 1, 3), -15.0, 200.0)]  # fmt: skip
    prices = {("SPY", first): 120.0, ("SPY", second): 150.0}
    gains = matched(trades, [("SPY", first), ("SPY", second)], prices)
    assert [(g.day, g.kind) for g in gains] == [
        (first, OFFSHORE), (second, OFFSHORE), (D(2022, 1, 3), SECURITY)]  # fmt: skip
    assert [g.amount for g in gains] == pytest.approx([200.0, 15 * 150.0 - 1200.0 - 700.0, 750.0])


# --- the tax ------------------------------------------------------------------------------


def test_the_election_is_made_where_it_lowers_the_tax():
    trades = held_across()
    assert yearly_tax("uk", trades) == {D(2009, 4, 6): 0.0, D(2012, 4, 6): 7000.0 * 0.40}
    # 6,000 of income in 2011/12, and a capital gain of 1,000, under the exemption.
    assert yearly_tax("uk", trades, MARK) == pytest.approx(
        {D(2009, 4, 6): 0.0, D(2011, 4, 6): 6000.0 * 0.40, D(2012, 4, 6): 0.0}
    )


def test_the_election_is_not_made_where_it_raises_the_tax():
    trades = held_across(sold=100.0)  # no gain at the sale, so no tax without the election
    assert yearly_tax("uk", trades, {("GLD", DAY): 200.0}) == yearly_tax("uk", trades)


def test_an_election_that_saves_less_than_nothing_is_not_made():
    # A deemed gain of 1 at 40% costs 0.40. The capital gain left is under the exemption.
    trades = held_across(sold=100.0 + 0.01)
    assert sum(yearly_tax("uk", trades, {("GLD", DAY): 100.01}).values()) == pytest.approx(0.4)
    assert sum(yearly_tax("uk", trades).values()) == pytest.approx(0.4)


def test_only_a_regime_with_an_election_uses_the_marks():
    assert REGIMES["uk"].elects
    assert not any(REGIMES[code].elects for code in ("us", "au", "nz", "ae"))
    assert yearly_tax("us", held_across(), MARK) == yearly_tax("us", held_across())


def test_the_harness_passes_the_runs_marks_to_the_tax():
    trades = held_across()
    times = ("2010-01-04T05:00:00+00:00", "2012-06-01T04:00:00+00:00", "2013-06-03T04:00:00+00:00")
    run = Run(times, (0.0, 0.0, 0.0), 0.0, 0.0, tuple(trades), False)
    settings = SimpleNamespace(regime="uk", capital=10000.0)  # the two fields it reads
    without = harness_checks._tax_drag(run, settings, 0)
    with_marks = harness_checks._tax_drag(replace(run, marks=MARK), settings, 0)
    assert without == pytest.approx(7000.0 * 0.40 / 10000.0)
    assert with_marks == pytest.approx(6000.0 * 0.40 / 10000.0)


def test_drift_after_a_small_unit_buy_is_not_an_election():
    trades = [
        trade("GLD", D(2010, 1, 4), 1.0, 100.0),
        trade("GLD", D(2010, 6, 1), -1.0 + 1e-12, 120.0),
    ]
    assert elections(trades, MARK) == []


def test_two_tax_years_charged_to_the_same_period_sum():
    # Two sells in different tax years before the first period add onto index 0.
    trades = [
        trade("SPY", D(2010, 1, 4), 10.0, 100.0),
        trade("SPY", D(2010, 2, 1), -10.0, 110.0),
        trade("SPY", D(2010, 5, 3), 10.0, 100.0),
        trade("SPY", D(2010, 6, 1), -10.0, 120.0),
    ]
    times = ("2012-06-01T04:00:00+00:00", "2013-06-03T04:00:00+00:00")
    run = Run(times, (0.0, 0.0), 0.0, 0.0, tuple(trades), False)
    settings = SimpleNamespace(regime="uk", capital=10000.0)
    assert harness_checks._tax_shares(run, settings)[0] == pytest.approx(
        (100.0 + 200.0) * 0.40 / 10000.0
    )
