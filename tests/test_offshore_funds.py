"""The UK's offshore fund rules (#2746): a non-reporting fund's gain is income."""

# Reads data: units

import re
from datetime import date

import pytest

from open_familyoffice import offshore_funds
from open_familyoffice.costs.matching import FUTURE, SECURITY, Trade, uk_matching
from open_familyoffice.costs.tax import REGIMES, Profile, after_tax, yearly_tax
from open_familyoffice.offshore_funds import FUNDS, OFFSHORE, UNLISTED, Fund, relabelled
from open_familyoffice.units import load

D = date
UK = Profile(0.40, 0.24)


def trade(asset, day, units, price, kind=SECURITY):
    return Trade(asset, day, units, price, 0.0, kind)


def round_trip(asset, bought, sold, gain, units=100.0):
    """A buy of ``units`` at 100 and their sale for ``gain`` more."""
    return [trade(asset, bought, units, 100.0), trade(asset, sold, -units, 100.0 + gain / units)]


# --- the table -------------------------------------------------------------------------


def test_reported_needs_one_period_that_covers_the_whole_holding():
    fund = Fund(((D(2011, 10, 1), D(2015, 12, 31)), (D(2020, 1, 1), None)))
    assert fund.reported(D(2011, 10, 1), D(2015, 12, 31))  # both ends are in it
    assert not fund.reported(D(2011, 9, 30), D(2012, 1, 1))  # bought the day before
    assert not fund.reported(D(2015, 1, 1), D(2016, 1, 1))  # sold the day after it ceased
    assert not fund.reported(D(2014, 1, 1), D(2021, 1, 1))  # a gap between two periods
    assert fund.reported(D(2020, 1, 1), D(2030, 1, 1))  # not ceased
    assert not Fund().reported(D(2020, 1, 1), D(2020, 1, 2))


def check_digit(isin):
    """The last digit that an ISIN's other characters give (ISO 6166, the Luhn sum)."""
    digits = "".join(str(int(c, 36)) for c in isin[:-1])
    doubled = [int(d) * (2 - i % 2) for i, d in enumerate(reversed(digits))]
    return str(-sum(d // 10 + d % 10 for d in doubled) % 10)


def test_every_fund_is_a_registry_ticker_with_its_own_isin():
    assert set(FUNDS) <= set(load().tickers)
    listed = {code: fund.isin for code, fund in FUNDS.items() if fund.reporting}
    assert {code for code, fund in FUNDS.items() if fund.isin} == set(listed)
    assert set(UNLISTED) == set(FUNDS) - set(listed)  # to search HMRC's next list by (#4574)
    isins = listed | UNLISTED
    assert len(set(isins.values())) == len(isins)
    for code, isin in isins.items():
        assert re.fullmatch(r"(US|IE)[0-9A-Z]{9}[0-9]", isin), code
        assert isin[-1] == check_digit(isin), code
    assert FUNDS["GLD"].reporting == ((D(2011, 10, 1), None),)  # HMRC lists SPDR Gold Trust
    assert FUNDS["SPY"].reporting == ()


def test_soxx_is_a_reporting_fund_from_april_2023():  # #4574
    before = round_trip("SOXX", D(2023, 3, 31), D(2024, 6, 3), 1000.0)
    after = round_trip("SOXX", D(2023, 4, 1), D(2024, 6, 3), 1000.0)
    assert [g.kind for g in relabelled(before, uk_matching(before))] == [OFFSHORE]
    assert [g.kind for g in relabelled(after, uk_matching(after))] == [SECURITY]


# A US-listed fund has a name like these. Real estate investment trusts and spin-offs are
# companies, not funds, and carry "Inc." or a spin-off note.
FUND_NAME = re.compile(r"\b(ETF|Fund|Trust|SPDR Gold Shares)\b")
# The US exchanges, and Vanguard, which prices its own mutual funds (VWEHX).
US_VENUES = ("NYSE", "NYSE Arca", "NASDAQ", "Nasdaq", "Cboe BZX", "New York Stock Exchange")


def test_every_us_listed_fund_in_the_registry_has_a_status():
    # A closed-end fund is a company with a fixed number of shares and, for most, no end date.
    # HMRC doesn't take its ordinary shares as an offshore fund (its manual, IFM12244, #4585).
    registry = load()
    closed_end = set(registry.baskets["closed-end-funds"].members)
    # The other funds that sold rights are closed-end too, but not the ETFs that hedge them (#4813).
    closed_end |= {t for t in registry.baskets["rights-offering-funds"].members
                   if any(s.dataset == "sec-edgar" for s in registry.tickers[t].sources)
                   }  # fmt: skip
    # Two real estate companies that sold rights, whose names have the word Trust.
    closed_end |= {"LFT", "CMCT"}
    # Banks are companies too, and some have the word Trust in their names (#4954).
    closed_end |= set(registry.baskets["small-banks"].members)
    assert not closed_end & set(FUNDS)
    funds = {code for code, t in registry.tickers.items()
             if t.tradable and (t.venue in US_VENUES or t.venue.startswith("Vanguard"))
             and FUND_NAME.search(t.name) and "Inc." not in t.name
             and "spin-off" not in t.name}  # fmt: skip
    funds -= closed_end
    assert funds <= set(FUNDS), sorted(funds - set(FUNDS))


# --- which gains are income -----------------------------------------------------------


def test_a_gain_on_a_fund_that_was_never_a_reporting_fund_is_income():
    trades = round_trip("SPY", D(2020, 1, 2), D(2020, 6, 1), 1000.0)
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE]


def test_a_gain_held_wholly_while_the_fund_reported_is_a_capital_gain():
    trades = round_trip("GLD", D(2012, 1, 3), D(2012, 6, 1), 1000.0)
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [SECURITY]


def test_a_holding_bought_before_the_status_is_income_even_when_sold_after():
    trades = round_trip("GLD", D(2011, 9, 30), D(2012, 6, 1), 1000.0)
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE]


def test_the_pool_takes_the_day_of_its_earliest_unit():
    trades = [
        trade("GLD", D(2011, 9, 1), 100.0, 100.0),
        trade("GLD", D(2012, 3, 1), 100.0, 110.0),
        trade("GLD", D(2012, 6, 1), -50.0, 120.0),
        trade("GLD", D(2012, 9, 1), -150.0, 130.0),
    ]
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE, OFFSHORE]


def test_a_position_closed_to_flat_starts_a_new_holding():
    trades = [*round_trip("GLD", D(2011, 9, 1), D(2011, 9, 20), 100.0),
              *round_trip("GLD", D(2012, 1, 3), D(2012, 6, 1), 100.0)]  # fmt: skip
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE, SECURITY]


def test_a_buy_and_sell_on_one_day_from_flat_starts_that_day():
    trades = [
        trade("GLD", D(2011, 9, 1), 10.0, 100.0),
        trade("GLD", D(2011, 9, 2), -10.0, 99.0),
        trade("GLD", D(2012, 1, 3), 10.0, 100.0),
        trade("GLD", D(2012, 1, 3), -10.0, 101.0),
    ]
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [SECURITY, SECURITY]


def test_losses_shares_of_companies_and_futures_are_left_alone():
    trades = [*round_trip("SPY", D(2020, 1, 2), D(2020, 6, 1), -500.0),
              *round_trip("AAPL", D(2020, 1, 2), D(2020, 6, 2), 500.0),
              trade("SPY", D(2020, 1, 6), 1.0, 100.0, FUTURE),
              trade("SPY", D(2020, 2, 6), -1.0, 200.0, FUTURE)]  # fmt: skip
    gains = relabelled(trades, uk_matching(trades))
    assert sorted((g.asset, g.kind, g.amount > 0) for g in gains) == [
        ("AAPL", SECURITY, True), ("SPY", FUTURE, True), ("SPY", SECURITY, False)]  # fmt: skip


def test_fractional_drift_still_closes_the_holding():
    units = 0.1 + 0.2  # 0.30000000000000004: a sale of 0.3 leaves a sliver
    trades = [trade("GLD", D(2011, 9, 1), units, 100.0), trade("GLD", D(2011, 9, 2), -0.3, 101.0),
              *round_trip("GLD", D(2012, 1, 3), D(2012, 6, 1), 100.0)]  # fmt: skip
    gains = relabelled(trades, uk_matching(trades))
    assert gains[-1].kind == SECURITY


# --- the tax -----------------------------------------------------------------------------


def test_an_offshore_income_gain_is_taxed_as_income_with_no_exemption():
    trades = round_trip("SPY", D(2020, 1, 2), D(2020, 6, 1), 2000.0)
    result = after_tax("uk", trades, [], D(2020, 6, 1))
    assert result.tax == pytest.approx(2000.0 * 0.40)  # under the exemption, still taxed
    assert any("offshore income gain" in n for n in result.notes)


def test_a_reporting_funds_gain_takes_the_gains_rate_over_the_exemption():
    trades = round_trip("GLD", D(2012, 1, 3), D(2012, 6, 1), 5000.0)
    result = after_tax("uk", trades, [], D(2012, 6, 1))
    assert result.tax == pytest.approx((5000.0 - 3000.0) * 0.24)
    assert not any("offshore income gain" in n for n in result.notes)


def test_capital_losses_do_not_offset_an_offshore_income_gain():
    trades = [*round_trip("SPY", D(2020, 4, 7), D(2020, 6, 1), 2000.0),
              *round_trip("AAPL", D(2020, 4, 7), D(2020, 6, 1), -5000.0)]  # fmt: skip
    result = after_tax("uk", trades, [], D(2020, 6, 1), profile=UK, carried=1000.0)
    assert result.tax == pytest.approx(800.0)
    assert result.carried == pytest.approx(6000.0)  # the year's loss joins those carried in


def test_a_loss_on_a_non_reporting_fund_is_a_capital_loss():
    trades = [*round_trip("SPY", D(2020, 4, 7), D(2020, 6, 1), -2000.0),
              *round_trip("AAPL", D(2020, 4, 7), D(2020, 6, 1), 9000.0)]  # fmt: skip
    result = after_tax("uk", trades, [], D(2020, 6, 1))
    assert result.tax == pytest.approx((9000.0 - 2000.0 - 3000.0) * 0.24)


def test_capital_gains_and_offshore_income_gains_add():
    trades = [*round_trip("SPY", D(2020, 4, 7), D(2020, 6, 1), 1000.0),
              *round_trip("AAPL", D(2020, 4, 7), D(2020, 6, 1), 10000.0)]  # fmt: skip
    result = after_tax("uk", trades, [], D(2020, 6, 1))
    assert result.tax == pytest.approx(1000.0 * 0.40 + 7000.0 * 0.24)


def test_yearly_tax_applies_the_rule_and_other_regimes_do_not():
    trades = round_trip("SPY", D(2020, 4, 7), D(2020, 6, 1), 2000.0)
    assert yearly_tax("uk", trades) == {D(2020, 4, 6): pytest.approx(800.0)}
    assert yearly_tax("us", trades) == {D(2020, 1, 1): pytest.approx(2000.0 * 0.32)}


def test_the_uk_regime_cites_the_list_and_the_law():
    assert offshore_funds.HMRC_LIST in REGIMES["uk"].sources
    assert set(offshore_funds.LAW) <= set(REGIMES["uk"].sources)


OFFSHORE_NOTE = (
    "A gain on a fund that was not an HMRC reporting fund for the whole holding is an "
    "offshore income gain, taxed as income."
)


def test_the_notes_name_the_offshore_income_gain_exactly():
    trades = round_trip("SPY", D(2020, 4, 7), D(2020, 6, 1), 2000.0)
    assert after_tax("uk", trades, [], D(2020, 6, 1)).notes == (
        "Bets and spread bets are exempt.",
        OFFSHORE_NOTE,
    )


def test_a_net_gain_under_one_keeps_the_losses_carried_in():
    trades = round_trip("AAPL", D(2020, 4, 7), D(2020, 6, 1), 0.5)
    result = after_tax("uk", trades, [], D(2020, 6, 1), carried=100.0)
    assert (result.tax, result.carried) == (0.0, 100.0)
    assert len(result.notes) == 2  # the gain is above 0, so the contracts' note is there


def test_carried_losses_are_not_used_below_the_exemption():
    trades = round_trip("AAPL", D(2020, 4, 7), D(2020, 6, 1), 1000.0)
    result = after_tax("uk", trades, [], D(2020, 6, 1), carried=500.0)
    assert (result.tax, result.carried) == (0.0, 500.0)


def test_a_gain_of_zero_is_not_an_offshore_income_gain():
    trades = round_trip("SPY", D(2020, 1, 2), D(2020, 6, 1), 0.0)
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [SECURITY]


def test_a_gain_under_one_is_still_an_offshore_income_gain():
    trades = round_trip("SPY", D(2020, 1, 2), D(2020, 6, 1), 0.5)
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE]


def test_a_sale_after_the_status_ceased_is_income(monkeypatch):
    monkeypatch.setitem(FUNDS, "SPY", Fund(((D(2019, 1, 1), D(2020, 3, 1)),)))
    inside = round_trip("SPY", D(2019, 6, 3), D(2020, 2, 3), 100.0)
    after = round_trip("SPY", D(2019, 6, 3), D(2020, 6, 1), 100.0)
    assert [g.kind for g in relabelled(inside, uk_matching(inside))] == [SECURITY]
    assert [g.kind for g in relabelled(after, uk_matching(after))] == [OFFSHORE]


def test_a_residual_at_the_drift_bound_counts_as_flat():
    # 1e9 units less 1 sold leaves 1 unit, which is DRIFT times the units held exactly.
    trades = [
        trade("GLD", D(2011, 9, 1), 1e9, 1.0),
        trade("GLD", D(2011, 9, 2), -(1e9 - 1), 1.1),
        trade("GLD", D(2012, 1, 3), 10.0, 1.0),
        trade("GLD", D(2012, 6, 1), -11.0, 1.2),
    ]
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE, SECURITY]


def test_a_tiny_buy_and_sell_on_one_day_after_a_drift_residual_has_a_start():
    # This copies crude-overnight-uso on 2024-04-29 (#2807). A sell over by drift leaves -4e-13
    # units. The next day's trades are too small to change that sum.
    trades = [
        trade("USO", D(2024, 4, 26), 1.0, 80.0),
        trade("USO", D(2024, 4, 26), -(1.0 + 4e-13), 79.0),
        trade("USO", D(2024, 4, 29), 2.4e-29, 79.0),
        trade("USO", D(2024, 4, 29), -2.48e-29, 80.0),
    ]
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [SECURITY, OFFSHORE]


def test_a_sell_too_small_to_change_the_units_held_has_a_start():
    trades = [
        trade("GLD", D(2011, 9, 1), 100.0, 100.0),
        trade("GLD", D(2012, 3, 1), -1e-20, 110.0),
        trade("GLD", D(2012, 6, 1), -100.0, 120.0),
    ]
    assert [g.kind for g in relabelled(trades, uk_matching(trades))] == [OFFSHORE, OFFSHORE]


def test_a_drift_residual_does_not_carry_into_the_next_holding():
    # Without the reset, -4e-13 units would absorb the 1e-20 units bought on 2011-09-05. Then
    # that holding would seem to start on its sale, after GLD became a reporting fund.
    trades = [
        trade("GLD", D(2011, 9, 1), 1.0, 100.0),
        trade("GLD", D(2011, 9, 2), -(1.0 + 4e-13), 99.0),
        trade("GLD", D(2011, 9, 5), 1e-20, 100.0),
        trade("GLD", D(2011, 11, 1), -1e-20, 110.0),
        *round_trip("GLD", D(2012, 1, 3), D(2012, 6, 1), 100.0),
    ]
    kinds = [g.kind for g in relabelled(trades, uk_matching(trades))]
    assert kinds == [SECURITY, OFFSHORE, SECURITY]
