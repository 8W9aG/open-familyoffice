"""Annual gross profit after a company's full cost of sales (#1886)."""

import pytest

from open_familyoffice.data.filings import gross_profit as gp
from open_familyoffice.data.filings import xbrl

YEAR_2023 = ("2023-01-01", "2023-12-31")
SGA = "SellingGeneralAndAdministrativeExpense"


def _document(*filings):
    """A company-facts file from ``(start, end, filed, {concept: value})``, with form 10-K."""
    concepts = {}
    for start, end, filed, facts, *form in filings:
        for concept, value in facts.items():
            fact = {"start": start, "end": end, "filed": filed, "val": value}
            fact["form"] = form[0] if form else "10-K"
            concepts.setdefault(concept, {"units": {"USD": []}})["units"]["USD"].append(fact)
    return {"facts": {"us-gaap": concepts}}


def test_the_filed_gross_profit_wins_over_revenue_less_cost():
    # Philip Morris's revenue of 2016 held excise tax, so the subtraction is too large.
    facts = {"GrossProfit": 17.3, "Revenues": 75.0, "CostOfGoodsAndServicesSold": 9.4}
    assert gp.gross_profit(facts) == 17.3


def test_medical_costs_are_a_cost_of_sales():
    # UnitedHealth's 10-K for 2025, in billions.
    unh = {
        "Revenues": 447.6,
        "CostOfGoodsAndServicesSold": 50.7,
        "PolicyholderBenefitsAndClaimsIncurredNet": 314.0,
        SGA: 59.6,
        "OperatingIncomeLoss": 19.0,
    }
    assert gp.gross_profit(unh) == 82.9


def test_the_benefits_are_their_total_or_the_sum_of_their_two_parts():
    # Cigna's 10-K for 2016 gives the parts: health care and other.
    parts = {
        "CostOfGoodsSold": 2.0,
        "PolicyholderBenefitsAndClaimsIncurredHealthCare": 18.0,
        "PolicyholderBenefitsAndClaimsIncurredOther": 5.0,
    }
    assert gp.cost(parts) == 25.0
    assert gp.cost(parts | {"PolicyholderBenefitsAndClaimsIncurredNet": 20.0}) == 25.0
    assert gp.cost(parts | {"PolicyholderBenefitsAndClaimsIncurredNet": 30.0}) == 32.0


def test_goods_and_services_add_and_the_largest_total_counts():
    assert gp.cost({"CostOfGoodsSold": 4.0, "CostOfServices": 14.0}) == 18.0
    assert gp.cost({"CostOfGoodsSold": 4.0}) == 4.0
    # Services alone are no cost of sales: the goods have another tag, or none.
    assert gp.cost({"CostOfServices": 14.0}) is None
    # Caterpillar since its 10-K for 2024: a small part under the first concept (#3209).
    assert gp.cost({"CostOfGoodsAndServicesSold": 0.05, "CostOfRevenue": 44.8}) == 44.8
    assert gp.cost({"CostOfGoodsAndServicesSold": 20.0, "CostOfGoodsSold": 9.0,
                    "CostOfServices": 10.0}) == 20.0  # fmt: skip


@pytest.mark.parametrize(
    ("facts", "total"),
    [
        ({}, 0.0),
        ({SGA: 9.0, "SellingAndMarketingExpense": 4.0, "GeneralAndAdministrativeExpense": 3.0},
         9.0),
        ({"SellingAndMarketingExpense": 4.0, "GeneralAndAdministrativeExpense": 3.0}, 7.0),
        ({"MarketingExpense": 4.0, "MarketingAndAdvertisingExpense": 5.0}, 4.0),
        ({"ResearchAndDevelopmentExpense": 5.0, "ResearchAndDevelopmentInProcess": 6.0}, 11.0),
        ({"DepreciationDepletionAndAmortization": 3.0, "AmortizationOfIntangibleAssets": 1.0},
         3.0),
        ({"Depreciation": 1.0, "AmortizationOfIntangibleAssets": 2.0}, 2.0),
        ({"AssetImpairmentCharges": 8.0, "GoodwillImpairmentLoss": 3.0,
          "ImpairmentOfIntangibleAssetsExcludingGoodwill": 2.0}, 8.0),
        ({"GoodwillImpairmentLoss": 3.0,
          "ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill": 2.0}, 5.0),
        ({"GoodwillAndIntangibleAssetImpairment": 6.0}, 6.0),
        ({"RestructuringCosts": 2.0, SGA: 1.0}, 3.0),
    ],
)  # fmt: skip
def test_overhead_counts_each_line_once(facts, total):
    assert gp.overhead(facts) == total


# FedEx's 10-K for 2019. Only its bought transport is a cost of sales. Its wages, fuel and rent
# have their own tags.
FEDEX = {"Revenues": 69.7, "CostOfGoodsAndServicesSold": 16.7, "DepreciationAndAmortization": 3.4}


@pytest.mark.parametrize(
    "income",
    [
        {"OperatingIncomeLoss": 4.5},
        {"CostsAndExpenses": 65.2},
        {xbrl.FIELDS["pretax_income"][0][0]: 0.7},
        {xbrl.FIELDS["pretax_income"][0][1]: 0.7},
    ],
)
def test_a_partial_cost_gives_no_gross_profit(income):
    assert gp.gross_profit(FEDEX | income) is None


def test_a_filing_with_no_income_cannot_show_a_partial_cost():
    assert gp.gross_profit(FEDEX) == 53.0


def test_operating_income_comes_before_the_total_costs_and_the_income_before_tax():
    facts = {"Revenues": 100.0, "CostOfRevenue": 20.0}
    pretax = xbrl.FIELDS["pretax_income"][0][0]
    # 100 - 70 - 20 leaves 10 unexplained, which is not over 20. The other two would leave 80.
    assert gp.gross_profit(facts | {"OperatingIncomeLoss": 70.0, "CostsAndExpenses": 100.0,
                                    pretax: 0.0}) == 80.0  # fmt: skip
    assert gp.gross_profit(facts | {"CostsAndExpenses": 30.0, pretax: 0.0}) == 80.0


def test_unexplained_costs_equal_to_the_cost_of_sales_are_not_partial():
    facts = {"Revenues": 100.0, "CostOfRevenue": 20.0, SGA: 10.0}
    assert gp.gross_profit(facts | {"OperatingIncomeLoss": 50.0}) == 80.0
    assert gp.gross_profit(facts | {"OperatingIncomeLoss": 49.0}) is None


def test_a_filing_with_no_revenue_or_no_cost_has_no_gross_profit():
    assert gp.gross_profit({"CostOfRevenue": 13.0}) is None
    assert gp.gross_profit({"Revenues": 30.0}) is None
    # The rounding takes off the noise of the subtraction.
    assert gp.gross_profit({"Revenues": 0.3, "CostOfRevenue": 0.1}) == 0.2
    assert gp.gross_profit({"Revenues": 2.0000004, "CostOfRevenue": 1.0}) == 1.0


def test_revenue_and_cost_come_from_one_filing_and_one_year():
    document = _document(
        ("2022-01-01", "2022-12-31", "2023-02-01", {"Revenues": 10.0, "CostOfRevenue": 4.0}),
        # The next filing restates the year, and gives a year with no cost.
        ("2022-01-01", "2022-12-31", "2024-02-01", {"Revenues": 11.0, "CostOfRevenue": 4.0}),
        (*YEAR_2023, "2024-02-01", {"Revenues": 12.0}),
    )
    assert xbrl.series(document, "gross_profit") == [
        ("2022-12-31", "2023-02-01", 6.0),
        ("2022-12-31", "2024-02-01", 7.0),
    ]
    assert xbrl.series(document, "gross_profit_complete") == [
        ("2022-12-31", "2023-02-01", 1.0),
        ("2023-12-31", "2024-02-01", 0.0),
    ]


def test_a_later_filing_with_only_revenue_keeps_the_earlier_answer():
    whole = {"Revenues": 10.0, "CostOfRevenue": 4.0}
    document = _document((*YEAR_2023, "2024-02-01", whole),
                         (*YEAR_2023, "2025-02-01", {"Revenues": 10.0}))  # fmt: skip
    assert xbrl.series(document, "gross_profit_complete") == [("2023-12-31", "2024-02-01", 1.0)]


def test_a_later_filing_can_show_that_a_cost_is_partial_or_give_the_missing_one():
    whole = {"Revenues": 100.0, "CostOfRevenue": 20.0}
    document = _document(
        (*YEAR_2023, "2024-02-01", {"Revenues": 100.0}),
        (*YEAR_2023, "2024-03-01", whole),
        (*YEAR_2023, "2025-02-01", whole | {"OperatingIncomeLoss": 5.0}),
    )
    assert xbrl.series(document, "gross_profit_complete") == [
        ("2023-12-31", "2024-02-01", 0.0),
        ("2023-12-31", "2024-03-01", 1.0),
        ("2023-12-31", "2025-02-01", 0.0),
    ]


def test_only_a_filed_gross_profit_is_an_answer_too():
    document = _document((*YEAR_2023, "2024-02-01", {"GrossProfit": 3.0}),
                         (*YEAR_2023, "2025-02-01", {"Revenues": 9.0}))  # fmt: skip
    assert xbrl.series(document, "gross_profit") == [("2023-12-31", "2024-02-01", 3.0)]
    assert xbrl.series(document, "gross_profit_complete") == [("2023-12-31", "2024-02-01", 1.0)]


def test_quarters_proxies_earlier_filings_and_years_with_no_sales_are_left_out():
    whole = {"Revenues": 10.0, "CostOfRevenue": 4.0}
    document = _document(
        ("2023-10-01", "2023-12-31", "2024-02-01", {"Revenues": 3.0, "CostOfRevenue": 1.0}),
        (*YEAR_2023, "2024-02-01", whole),
        (*YEAR_2023, "2024-04-01", {"Revenues": 99.0, "CostOfRevenue": 1.0}, "DEF 14A"),
        ("2022-01-01", "2022-12-31", "2024-02-01", {"OperatingIncomeLoss": 2.0}),
    )
    assert xbrl.series(document, "gross_profit") == [("2023-12-31", "2024-02-01", 6.0)]
    assert xbrl.series(document, "gross_profit_complete") == [("2023-12-31", "2024-02-01", 1.0)]
    assert xbrl.series(document, "gross_profit", "2024-02-02") == []


def test_both_fields_are_names_that_a_symbol_may_use():
    assert xbrl.DERIVED == ("gross_profit", "gross_profit_complete")
    assert set(xbrl.DERIVED) <= set(xbrl.NAMES)
