"""The us-gaap concepts that carry each field of ``sec-xbrl`` (#473, #5132).

:mod:`xbrl` reads a company-facts file by these lists. A company can change the concept that it
tags, so a field has more than one.
"""

from __future__ import annotations

# Each field has the us-gaap concepts that carry it, in order of preference. Its flag is True
# for a flow over a period, such as revenue, and False for a balance at one date. A concept
# with a "+" is a sum, which a filing gives only when it gives every part (SUM, #5132).
FIELDS: dict[str, tuple[tuple[str, ...], bool]] = {
    "revenue": (
        ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"),
        True,
    ),  # fmt: skip
    "current_assets": (("AssetsCurrent",), False),
    "current_liabilities": (("LiabilitiesCurrent",), False),
    # The later concepts hold leases too, or the part due within a year (STAND_INS, #5132).
    "long_term_debt": (
        (
            "LongTermDebtNoncurrent",
            "LongTermDebt",
            "LongTermDebtAndCapitalLeaseObligations",
            "LongTermNotesAndLoans",
            "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
        ),
        False,
    ),  # fmt: skip
    "equity": (
        (
            "StockholdersEquity",
            "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
        ),
        False,
    ),  # fmt: skip
    "eps_diluted": (("EarningsPerShareDiluted", "EarningsPerShareBasic"), True),
    # Many payers, such as Coca-Cola, tag only the dividends paid for the year, not those declared.
    "dividends_per_share": (
        ("CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid"),
        True,
    ),  # fmt: skip
    # The quality score's inputs (#589), and the magic formula's net fixed assets (#518).
    "assets": (("Assets",), False),
    # The first cost that a filing tags, which can be a part of it: gross_profit has the whole.
    "cogs": (("CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold"), True),
    "net_income": (("NetIncomeLoss", "ProfitLoss"), True),
    "depreciation": (
        (
            "DepreciationDepletionAndAmortization",
            "DepreciationAndAmortization",
            "DepreciationAmortizationAndAccretionNet",
            "Depreciation",
        ),
        True,
    ),  # fmt: skip
    "operating_cash_flow": (
        (
            "NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
        ),
        True,
    ),  # fmt: skip
    # The later concepts are the whole capital spending of a few filers, such as Lilly, APA and
    # Verizon. In a filing that tags one of the first two, they are a small part (#5132).
    "capex": (
        (
            "PaymentsToAcquirePropertyPlantAndEquipment",
            "PaymentsToAcquireProductiveAssets",
            "PaymentsToAcquireOtherPropertyPlantAndEquipment",
            "PaymentsToExploreAndDevelopOilAndGasProperties",
            "PaymentsToAcquireOtherProductiveAssets",
        ),
        True,
    ),  # fmt: skip
    # Cash and short-term investments is their sum: few filers tag the total (#589).
    "short_term_investments": (
        (
            "ShortTermInvestments",
            "MarketableSecuritiesCurrent",
            "AvailableForSaleSecuritiesDebtSecuritiesCurrent",
            "AvailableForSaleSecuritiesCurrent",
            "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent",
            "OtherShortTermInvestments",
        ),
        False,
    ),  # fmt: skip
    # The first is the balance sheet's cash. The others stand in for it (STAND_INS, #2782).
    "cash": (
        (
            "CashAndCashEquivalentsAtCarryingValue",
            "CashAndCashEquivalentsAtCarryingValueIncludingDiscontinuedOperations",
            "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
            "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalentsIncludingDisposalGroupAndDiscontinuedOperations",
            "Cash",
        ),
        False,
    ),  # fmt: skip
    # Commercial paper and the long-term debt due within a year make the total. The second can
    # stand alone, but not the first: it is about a quarter of the total (#5132).
    "short_term_debt": (
        (
            "DebtCurrent",
            "ShortTermBorrowings",
            "CommercialPaper+LongTermDebtAndCapitalLeaseObligationsCurrent",
            "CommercialPaper+LongTermDebtCurrent",
            "LongTermDebtAndCapitalLeaseObligationsCurrent",
            "LongTermDebtCurrent",
        ),
        False,
    ),  # fmt: skip
    "taxes_payable": (("TaxesPayableCurrent", "AccruedIncomeTaxesCurrent"), False),
    "liabilities": (("Liabilities",), False),
    "retained_earnings": (("RetainedEarningsAccumulatedDeficit",), False),
    "operating_income": (("OperatingIncomeLoss",), True),
    "pretax_income": (
        (
            "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
            "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
            # Some filers, such as Oracle and McDonald's, tag only the two parts (#5132).
            "IncomeLossFromContinuingOperationsBeforeIncomeTaxesDomestic+IncomeLossFromContinuingOperationsBeforeIncomeTaxesForeign",
        ),
        True,
    ),  # fmt: skip
    "preferred_stock": (("PreferredStockValue",), False),
    "minority_interest": (("MinorityInterest",), False),
    "shares_outstanding": (("dei:EntityCommonStockSharesOutstanding",), False),
    "shares_diluted": (
        (
            "WeightedAverageNumberOfDilutedSharesOutstanding",
            "WeightedAverageNumberOfSharesOutstandingBasic",
        ),
        True,
    ),  # fmt: skip
    "net_fixed_assets": (("PropertyPlantAndEquipmentNet",), False),
    # Pay in shares, a non-cash charge (#2398). The cash-flow statement's add-back comes first,
    # because the accruals score reads that statement. The expense is the fallback.
    "share_based_compensation": (
        ("ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"),
        True,
    ),  # fmt: skip
}
SUM = "+"  # joins the parts of a concept that is a sum
# The fields whose later concepts hold more than the first ones, or less (#2782, #5132). The
# cash-flow statement gives cash with restricted cash for older year-ends too. Such a total must
# not restate a period's cash. A statement of equity does the same with the total that includes
# noncontrolling interests (#5138). So these fields read their later concepts by the rule of
# _stand_ins. The number is the count of a field's first concepts that don't follow that rule.
STAND_INS = {"cash": 1, "equity": 1, "long_term_debt": 2, "capex": 2, "short_term_investments": 2,
             "short_term_debt": 2, "pretax_income": 2}  # fmt: skip
