"""Homes bought, let and sold: the taxes of each date, the index and the replay (#1714)."""

from dataclasses import replace
from datetime import date

import numpy as np
import pytest

from open_familyoffice.property import funds, repeat_sales, taxes
from open_familyoffice.property.funds import Fund
from open_familyoffice.property.replay import Homes, Market, Terms, replay

MONTHS = 378
FREE = Terms(empty=0, agent=0, upkeep=0, flat_upkeep=0, service=0, insurance=0, buying=0,
             selling=0, fee=0, margin=0, delay=0)  # fmt: skip


def _duty(price, when, wales=False):
    return round(float(taxes.stamp_duty(np.array([float(price)]), when, wales)[0]), 2)


@pytest.mark.parametrize(
    ("price", "when", "duty"),
    [
        (60_000, date(1995, 1, 15), 0),
        (60_001, date(1995, 1, 15), 600.01),
        (600_000, date(1995, 1, 15), 6_000),
        (600_000, date(1997, 7, 8), 12_000),
        (300_000, date(1997, 7, 8), 4_500),
        (300_000, date(1998, 3, 24), 6_000),
        (600_000, date(1998, 3, 24), 18_000),
        (300_000, date(1999, 3, 16), 7_500),
        (600_000, date(1999, 3, 16), 21_000),
        (300_000, date(2000, 3, 28), 9_000),
        (600_000, date(2000, 3, 28), 24_000),
        (120_000, date(2005, 3, 16), 1_200),
        (120_000, date(2005, 3, 17), 0),
        (125_000, date(2006, 3, 23), 0),
        (175_000, date(2008, 9, 2), 1_750),
        (175_000, date(2008, 9, 3), 0),
        (175_000, date(2010, 1, 1), 1_750),
        (1_500_000, date(2011, 4, 5), 60_000),
        (1_500_000, date(2011, 4, 6), 75_000),
        (3_000_000, date(2012, 3, 22), 210_000),
        (3_000_000, date(2014, 12, 3), 210_000),
        (2_000_000, date(2014, 12, 4), 153_750),
        (300_000, date(2016, 3, 31), 5_000),  # before the surcharge
        (300_000, date(2016, 4, 1), 14_000),  # and after it: 3% of the whole price
        (39_999, date(2016, 4, 1), 0),
        (40_000, date(2016, 4, 1), 1_200),
        (600_000, date(2020, 7, 8), 23_000),
        (600_000, date(2021, 7, 1), 35_500),
        (600_000, date(2021, 10, 1), 38_000),
        (600_000, date(2022, 9, 23), 35_500),
        (300_000, date(2024, 10, 30), 11_500),
        (300_000, date(2024, 10, 31), 17_500),  # the surcharge is 5% from this day
        (300_000, date(2025, 4, 1), 20_000),
    ],
)
def test_stamp_duty_is_that_of_the_day_of_the_purchase(price, when, duty):
    assert _duty(price, when) == duty


def test_wales_has_its_own_duty_from_april_2018():
    assert _duty(260_000, date(2018, 3, 31), wales=True) == _duty(260_000, date(2018, 3, 31))
    # The examples on the Welsh government's page.
    assert _duty(260_000, date(2018, 4, 1), wales=True) == 10_750
    assert _duty(260_000, date(2020, 12, 22), wales=True) == 13_350
    assert _duty(260_000, date(2024, 12, 11), wales=True) == 15_950
    assert _duty(2_000_000, date(2024, 12, 11), wales=True) == 271_200
    assert _duty(39_999, date(2024, 12, 11), wales=True) == 0


def _gains(cost, proceeds, bought, sold, company=False, inflation=0.0):
    """The tax on one sale, with prices that rise by a fraction by April 1998 and by 2017."""
    prices = np.ones(MONTHS)
    prices[taxes.FROZEN :] = 1 + inflation
    # No relief reads the prices after its freeze.
    prices[(taxes.COMPANY_FROZEN if company else taxes.FROZEN) + 1 :] = 100.0
    rate = taxes.monthly(taxes.COMPANY if company else taxes.HOME, MONTHS)
    one = [np.array([x]) for x in (float(cost), float(proceeds))]
    months = [np.array([taxes.number(d)]) for d in (bought, sold)]
    return round(float(taxes.gains_tax(*one, *months, rate, prices, company)[0]), 2)


@pytest.mark.parametrize(
    ("bought", "sold", "tax"),
    [
        (date(1998, 5, 1), date(2001, 4, 1), 40),  # two whole years: no taper.
        (date(1998, 5, 1), date(2001, 5, 1), 38),  # three: 95% of the gain.
        (date(1998, 4, 1), date(2001, 4, 1), 38),  # and no more for a home of April 1998.
        (date(1998, 5, 1), date(2007, 5, 1), 26),  # nine: 65%.
        (date(1998, 3, 1), date(2000, 4, 1), 38),  # two, and one for a home held in March 1998.
        (date(1998, 3, 1), date(2008, 3, 1), 24),  # ten or more: 60%.
        (date(1995, 1, 1), date(2008, 3, 1), 24),
        (date(1998, 5, 1), date(2008, 4, 1), 18),
        (date(1998, 5, 1), date(2010, 6, 1), 18),
        (date(1998, 5, 1), date(2010, 7, 1), 28),
        (date(1998, 5, 1), date(2024, 3, 1), 28),  # before April 2024
        (date(1998, 5, 1), date(2024, 4, 1), 24),  # and after it
    ],
)
def test_the_tax_on_a_gain_is_that_of_the_day_of_the_sale(bought, sold, tax):
    assert _gains(100, 200, bought, sold) == tax


def test_inflation_to_april_1998_makes_a_gain_smaller_but_makes_no_loss():
    early = date(1995, 1, 1)
    assert _gains(100, 200, early, date(1998, 3, 1), inflation=0.5) == 40  # prices rise in April
    assert _gains(100, 200, early, date(1999, 4, 1), inflation=0.5) == 20
    assert _gains(100, 120, early, date(1999, 4, 1), inflation=0.5) == 0
    assert _gains(100, 200, early, date(2009, 4, 1), inflation=0.5) == 18  # no relief any more
    assert _gains(200, 100, early, date(2020, 4, 1)) == 0  # a loss


def test_a_company_has_relief_for_inflation_until_2017_and_no_taper():
    early = date(1995, 1, 1)
    assert _gains(100, 200, early, date(2007, 5, 1), company=True) == 30
    assert _gains(100, 200, early, date(2016, 5, 1), company=True, inflation=0.5) == 10
    assert _gains(100, 200, early, date(2023, 5, 1), company=True, inflation=0.5) == 12.5


def test_interest_stops_being_a_cost_from_2017_to_2020():
    rate = taxes.monthly(taxes.INTEREST, MONTHS)
    years = [taxes.number(date(y, 5, 1)) for y in range(2016, 2022)]
    assert rate[years].tolist() == [1.0, 0.75, 0.5, 0.25, 0.0, 0.0]


def test_the_index_finds_the_path_of_the_prices():
    rng = np.random.default_rng(0)
    path = np.cumsum(np.concatenate([[0.0], rng.normal(0.01, 0.02, 59)]))
    bought = rng.integers(0, 59, 40_000)
    sold = bought + 1 + rng.integers(0, 60, 40_000) % (59 - bought)
    held = sold - bought
    noise = rng.normal(0, np.sqrt(0.01 + 0.002 * held))
    found = repeat_sales.build(bought, sold, path[sold] - path[bought] + noise, 60)
    assert found.levels[0] == 1 and found.pairs == 40_000
    assert np.abs(np.log(found.levels) - path).max() < 0.02
    assert found.fixed == pytest.approx(0.01, rel=0.15)
    assert found.drift == pytest.approx(0.002, rel=0.05)


def test_a_pair_with_no_noise_gives_exact_levels():
    path = np.array([0.0, 0.1, 0.3, 0.2])
    bought, sold = np.array([0, 0, 1, 2, 1]), np.array([1, 2, 2, 3, 3])
    found = repeat_sales.build(bought, sold, path[sold] - path[bought], 4)
    assert np.log(found.levels) == pytest.approx(path)
    assert found.drift >= 0 and found.fixed == 1e-6


def test_a_month_with_no_sale_is_refused():
    with pytest.raises(ValueError, match="no home of a pair was sold in month 2"):
        repeat_sales.build(np.array([0, 0]), np.array([1, 3]), np.array([0.1, 0.2]), 4)


def _market(rent=0.0, mortgage=0.0, bills=0.0, growth=0.0):
    """Four cells with a price of 100,000: a house and a flat, in England and in Wales."""
    index = np.tile((1 + growth) ** np.arange(MONTHS), (4, 1))
    return Market(index, 100_000 * index, np.full((4, MONTHS), float(rent)),
                  np.array([False, False, True, True]), np.array([False, True, False, True]),
                  np.full(MONTHS, float(mortgage)), np.full(MONTHS, float(bills)),
                  np.ones(MONTHS))  # fmt: skip


def _home(bought, sold, price=100_000.0, sale=100_000.0, cell=0):
    return Homes(np.array([cell]), np.array([taxes.number(bought)]),
                 np.array([taxes.number(sold)]), np.array([price]), np.array([sale]))  # fmt: skip


def _only(x):
    (value,) = x
    return round(float(value), 2)


BOUGHT, SOLD = date(2012, 5, 1), date(2014, 5, 1)  # no stamp duty at 100,000


def test_a_pair_of_sales_gives_its_own_return():
    found = replay(_market(growth=0.01), _home(BOUGHT, SOLD, sale=150_000), FREE)
    assert _only(found.paid) == 100_000 and _only(found.years) == 2
    assert _only(found.gains_tax) == 14_000 and _only(found.final) == 136_000
    assert _only(found.yearly * 1e4) == round((1.36**0.5 - 1) * 1e4, 2)


def test_the_costs_of_buying_and_selling_reduce_the_gain_and_its_tax():
    terms = replace(FREE, buying=0.01, selling=0.02)
    found = replay(_market(), _home(BOUGHT, SOLD, 200_000.0, 300_000.0), terms)
    assert _only(found.duty) == 2_000 and _only(found.paid) == 204_000
    assert _only(found.gains_tax) == round((294_000 - 204_000) * 0.28, 2)
    assert _only(found.final) == 294_000 - 25_200


def test_a_home_in_wales_pays_the_welsh_duty():
    when = date(2025, 1, 1), date(2026, 1, 1)
    english, welsh = (replay(_market(), _home(*when, 260_000.0, 260_000.0, cell), FREE)
                      for cell in (0, 2))  # fmt: skip
    assert _only(welsh.duty) == 15_950
    assert _only(english.duty) == _duty(260_000, date(2025, 1, 15))


def test_the_rent_is_taxed_after_empty_months_the_agent_and_repairs():
    terms = replace(FREE, empty=0.1, agent=0.2, upkeep=0.012, insurance=0.0024)
    found = replay(_market(rent=1_000), _home(BOUGHT, SOLD), terms)
    assert _only(found.rent) == 24_000
    costs = 24_000 * (0.1 + 0.9 * 0.2) + 100_000 * 0.0144 * 2
    assert _only(found.costs) == costs
    assert _only(found.income_tax) == round((24_000 - costs) * 0.4, 2)
    assert _only(found.final) == round(100_000 + (24_000 - costs) * 0.6, 2)
    none = replay(_market(rent=1_000), _home(BOUGHT, SOLD), FREE)
    assert _only(none.final) == 100_000 + 24_000 * 0.6  # with no costs the owner keeps more


def test_a_flat_pays_a_service_charge_and_no_insurance_of_its_own():
    terms = replace(FREE, upkeep=0.5, insurance=0.5, flat_upkeep=0.006, service=0.012)
    found = replay(_market(), _home(BOUGHT, SOLD, cell=1), terms)
    assert _only(found.costs) == 3_600


def test_the_rent_grows_with_its_path_and_starts_at_the_cell_s_yield():
    market = _market()
    rent = 500.0 + np.arange(MONTHS)
    market = replace(market, rent=np.tile(rent, (4, 1)))
    first = taxes.number(BOUGHT)
    found = replay(market, _home(BOUGHT, SOLD, 200_000.0, 200_000.0), FREE)
    assert _only(found.rent) == 2 * rent[first + 1 : first + 25].sum()


def test_the_repairs_follow_the_home_s_own_value():
    terms = replace(FREE, upkeep=0.12)
    found = replay(_market(growth=0.01), _home(BOUGHT, SOLD, sale=200_000.0), terms)
    value = 100_000 * 2 ** (np.arange(1, 25) / 24)  # a smooth path to its own sale price
    assert _only(found.costs) == round(value.sum() * 0.01, 2)


def test_the_money_arrives_after_the_delay_and_the_home_is_empty_meanwhile():
    now, later = (replay(_market(rent=1_000), _home(BOUGHT, SOLD), replace(FREE, delay=n))
                  for n in (0, 4))  # fmt: skip
    assert _only(now.rent) == 24_000 and _only(later.rent) == 20_000
    assert _only(later.final) == 100_000 + 20_000 * 0.6


def test_a_mortgage_is_paid_from_the_rent_and_back_at_the_sale():
    terms = replace(FREE, loan=0.75, fee=0.01, margin=0.01)
    sold = date(2015, 5, 1)  # 36 months: the rate is fixed twice
    found = replay(_market(rent=1_000, mortgage=0.05), _home(BOUGHT, sold), terms)
    assert _only(found.paid) == 25_000 + 750
    interest = 75_000 * 0.06 * 3 + 750  # with the fee of the second fix
    assert _only(found.interest) == interest
    assert _only(found.income_tax) == round((36_000 - interest - 750) * 0.4, 2)
    assert _only(found.final) == round(25_000 + 36_000 - interest - (35_250 - interest) * 0.4, 2)


def test_the_mortgage_rate_holds_for_two_years():
    market = _market()
    rate = np.full(MONTHS, 0.12)
    first = taxes.number(BOUGHT)
    rate[first + 1 : first + 24], rate[first + 24 :] = 0.5, 0.24  # only months 0 and 24 count
    found = replay(replace(market, mortgage=rate), _home(BOUGHT, date(2015, 5, 1)),
                   replace(FREE, loan=0.5))  # fmt: skip
    assert _only(found.interest) == 50_000 * (0.24 + 0.24)


def test_section_24_taxes_the_rent_before_the_interest():
    terms = replace(FREE, loan=0.5)
    market = _market(rent=1_000, mortgage=0.12)
    before = replay(market, _home(date(2015, 3, 1), date(2016, 3, 1)), terms)
    after = replay(market, _home(date(2021, 3, 1), date(2022, 3, 1)), terms)
    assert _only(before.income_tax) == (12_000 - 6_000) * 0.4
    assert _only(after.income_tax) == 12_000 * 0.4 - 6_000 * 0.2
    company = replay(market, _home(date(2021, 3, 1), date(2022, 3, 1)),
                     replace(terms, company=True))  # fmt: skip
    assert _only(company.income_tax) == round((12_000 - 6_000) * 0.19, 2)


def test_each_tax_year_keeps_its_own_rule_for_the_interest():
    found = replay(_market(rent=1_000, mortgage=0.12), _home(date(2016, 3, 1), date(2018, 3, 1)),
                   replace(FREE, loan=0.5))  # fmt: skip
    # All of the interest of 2016-17 is a cost, though its tax is paid in April 2017.
    assert _only(found.income_tax) == 6_000 * 0.4 + 7_500 * 0.4 - 1_500 * 0.2


def test_a_loss_and_an_unused_credit_carry_to_the_next_years():
    terms = replace(FREE, loan=0.5)
    first, rent = taxes.number(date(2012, 3, 1)), np.zeros(MONTHS)
    rent[first + 13 :] = 1_000.0  # nothing in the first tax year but interest of 6,000
    market = replace(_market(mortgage=0.12), rent=np.tile(rent, (4, 1)))
    found = replay(market, _home(date(2012, 3, 1), date(2014, 3, 1)), terms)
    assert _only(found.rent) == 12_000
    assert _only(found.income_tax) == 0  # 12,000 less twice 6,000
    first, rent = taxes.number(date(2021, 3, 1)), np.zeros(MONTHS)
    rent[first + 13 :] = 1_000.0
    market = replace(_market(mortgage=0.12), rent=np.tile(rent, (4, 1)))
    found = replay(market, _home(date(2021, 3, 1), date(2023, 3, 1)), terms)
    assert _only(found.income_tax) == 12_000 * 0.4 - 12_000 * 0.2


def test_a_credit_is_used_only_once():
    first, rent = taxes.number(date(2021, 3, 1)), np.full(MONTHS, 1_000.0)
    rent[: first + 13] = 250.0
    market = replace(_market(mortgage=0.12), rent=np.tile(rent, (4, 1)))
    found = replay(market, _home(date(2021, 3, 1), date(2023, 3, 1)), replace(FREE, loan=0.5))
    # The interest is 6,000 a year. The first year's profit uses 3,000 of it, the second 9,000.
    assert _only(found.income_tax) == 3_000 * 0.4 - 3_000 * 0.2 + 12_000 * 0.4 - 9_000 * 0.2


def test_the_tax_on_a_year_s_rent_is_paid_in_april():
    # 10 months of rent, the tax in April, then 2 more months, with cash at 12% before tax.
    found = replay(_market(rent=1_000, bills=0.12), _home(date(2012, 5, 1), date(2013, 5, 1)),
                   FREE)  # fmt: skip
    grown, account = 1 + 0.01 * 0.6, 0.0
    for month in range(6, 18):  # June 2012 to May 2013
        account *= grown
        if month == 16:  # April 2013
            account -= 10_000 * 0.4
        account += 1_000
    assert _only(found.final) == round(100_000 + account - 2_000 * 0.4, 2)


def test_a_company_s_cash_pays_corporation_tax():
    found = replay(_market(rent=1_000, bills=0.12), _home(date(2018, 5, 1), date(2018, 7, 1)),
                   replace(FREE, company=True))  # fmt: skip
    assert _only(found.final) == round(100_000 + 1_000 * (1 + 0.01 * 0.81) + 1_000 - 380, 2)


def test_each_home_keeps_its_place_whatever_its_hold():
    homes = Homes(np.array([0, 2, 1]), np.array([210, 200, 205]), np.array([222, 260, 211]),
                  np.array([1e5, 2e5, 3e5]), np.array([1.1e5, 3e5, 2.9e5]))  # fmt: skip
    market, terms = _market(rent=800, mortgage=0.04, bills=0.02, growth=0.002), Terms(loan=0.75)
    found = replay(market, homes, terms)
    for n in range(3):
        one = Homes(*(getattr(homes, k)[n : n + 1] for k in ("cell", "bought", "sold", "price",
                                                             "sale")))  # fmt: skip
        alone = replay(market, one, terms)
        for name in ("paid", "final", "years", "duty", "rent", "costs", "interest",
                     "income_tax", "gains_tax"):  # fmt: skip
            assert getattr(found, name)[n] == pytest.approx(getattr(alone, name)[0]), name


def test_an_owner_who_loses_everything_has_a_return_of_minus_one():
    found = replay(_market(), _home(BOUGHT, SOLD, sale=50_000.0), replace(FREE, loan=0.75))
    assert _only(found.final) == -25_000 and _only(found.yearly) == -1


def test_the_terms_of_the_study_don_t_change_unseen():
    assert Terms() == Terms(0.0, False, 1 / 12, 0.144, 0.01, 0.005, 0.01, 0.0015, 0.01, 0.023,
                            0.005, 0.006, 4)  # fmt: skip


def _hold(fund, bought=date(2017, 5, 1), months=2):
    got = funds.hold(fund, np.array([taxes.number(bought)]), months, np.ones(MONTHS))
    return round(float(got[0]), 6)


def _path(value):
    return np.full(MONTHS, float(value))


def test_a_fund_pays_tax_on_its_dividends_and_then_on_its_gain():
    # Two months of 10% growth. The dividend of 1% loses 32.5%, and adds to the cost.
    value, cost = 0.99, 1.0
    for _ in range(2):
        paid = value * 0.01 * 0.675
        value, cost = value * 1.10 + paid, cost + paid
    value *= 0.99
    want = value - (value - cost) * 0.20
    assert _hold(Fund(_path(0.10), _path(0.01), cost=0.01)) == round(want, 6)


def test_a_bond_pays_income_tax_on_its_interest_and_none_on_its_gain():
    got = _hold(Fund(_path(0.10), _path(0.01), interest=True, exempt=True, cost=0.0))
    assert got == round((1.10 + 0.006) ** 2, 6)


def test_a_fund_s_fee_comes_off_each_month():
    got = _hold(Fund(_path(0.0), _path(0.0), exempt=True, cost=0.0, fee=0.12))
    assert got == round(0.99**2, 6)


def test_a_fund_with_no_data_has_no_result():
    growth = _path(0.0)
    growth[taxes.number(date(2017, 7, 1))] = np.nan
    assert np.isnan(_hold(Fund(growth, _path(0.0))))
    assert _hold(Fund(growth, _path(0.0), cost=0.0), months=1) == 1
