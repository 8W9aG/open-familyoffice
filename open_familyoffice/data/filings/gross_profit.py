"""Annual gross profit after a company's full cost of sales, from its XBRL facts (#1886).

The field ``cogs`` of ``xbrl.FIELDS`` is the first cost concept that a filing tags. For some
companies that is only a part of the cost. UnitedHealth tags the cost of its products there,
and its medical costs elsewhere. So its revenue less ``cogs`` is most of its revenue.

:func:`years` reads each fiscal year from the facts of one filing at a time. So it never sets a
cost against the revenue of another year or another vintage. The gross profit is the filed one,
where there is one. Otherwise it is revenue less the full cost (:func:`cost`). A year whose
cost is only a part (:func:`partial`) has no gross profit.

The field ``gross_profit`` holds the values. The field ``gross_profit_complete`` is 1 for a
year with a value and 0 for a year without one. Some companies stop tagging their cost, as
FedEx did after 2019. Their last gross profit then stays the newest value of the first field,
and only the second field shows that it is old.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from open_familyoffice.data.filings import xbrl

FILED = "GrossProfit"
TOTALS = ("CostOfGoodsAndServicesSold", "CostOfRevenue")  # each can be the whole cost of sales
GOODS, SERVICES = "CostOfGoodsSold", "CostOfServices"  # the two parts of the whole cost
# The benefits that an insurer pays. The first is their total, and the other two are its parts.
BENEFITS = "PolicyholderBenefitsAndClaimsIncurredNet"
BENEFIT_PARTS = (
    "PolicyholderBenefitsAndClaimsIncurredHealthCare",
    "PolicyholderBenefitsAndClaimsIncurredOther",
)
PROFIT = "OperatingIncomeLoss"
ALL_COSTS = "CostsAndExpenses"
# The costs below gross profit that a filing names. A line can have several tags, and a tag can
# hold several lines. So each group is a choice of sums, and the largest sum counts. Each sum
# adds terms, and each term is the first of its concepts that the filing tags.
Term = tuple[str, ...]
OVERHEAD: tuple[tuple[tuple[Term, ...], ...], ...] = (
    (  # selling, general and administrative costs
        (("SellingGeneralAndAdministrativeExpense",),),
        (
            ("SellingAndMarketingExpense", "MarketingExpense", "MarketingAndAdvertisingExpense"),
            ("GeneralAndAdministrativeExpense",),
        ),
    ),
    (  # research, and the research bought with a company
        (
            (
                "ResearchAndDevelopmentExpense",
                "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost",
            ),
            (
                "ResearchAndDevelopmentInProcess",
                "ResearchAndDevelopmentAssetAcquiredOtherThanThroughBusinessCombinationWrittenOff",
            ),
        ),
    ),
    (  # depreciation and amortization
        *(((concept,),) for concept in xbrl.FIELDS["depreciation"][0]),
        (("AmortizationOfIntangibleAssets",),),
    ),
    (  # impairments
        (("AssetImpairmentCharges",),),
        (("GoodwillAndIntangibleAssetImpairment",),),
        (
            ("GoodwillImpairmentLoss",),
            (
                "ImpairmentOfIntangibleAssetsExcludingGoodwill",
                "ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill",
            ),
        ),
    ),
    (  # restructuring
        (
            (
                "RestructuringCharges",
                "RestructuringCosts",
                "RestructuringSettlementAndImpairmentProvisions",
            ),
        ),
    ),
)
Facts = Mapping[str, float]  # one filing's values for one fiscal year, by concept


def _concepts() -> Iterable[str]:
    """Every concept that this module reads.

    Returns:
        The concepts' names, each once.
    """
    below = (c for group in OVERHEAD for terms in group for term in terms for c in term)
    named = (FILED, *TOTALS, GOODS, SERVICES, BENEFITS, *BENEFIT_PARTS, PROFIT, ALL_COSTS)
    income = (*xbrl.FIELDS["revenue"][0], *xbrl.FIELDS["pretax_income"][0])
    return dict.fromkeys((*named, *income, *below))


def _first(facts: Facts, concepts: Iterable[str]) -> float | None:
    """The value of the first concept that a filing tags.

    Args:
        facts: One filing's values for one fiscal year.
        concepts: The concepts, in order of preference.

    Returns:
        The value, or None when it tags none of them.
    """
    return next((facts[c] for c in concepts if c in facts), None)


def cost(facts: Facts) -> float | None:
    """The full cost of sales: the largest cost that a filing tags, plus the benefits it paid.

    Caterpillar has tagged its whole cost with one concept and a small part of it with another
    since its 10-K for 2024 (#3209). So the largest counts, and not the first.

    Args:
        facts: One filing's values for one fiscal year.

    Returns:
        The cost, or None when the filing tags no cost of sales. Benefits alone are not one: an
        insurer that sells nothing else has no gross profit.

    Examples:
        >>> cost({"CostOfGoodsSold": 16.0, "CostOfServices": 3.0})
        19.0
        >>> cost({"CostOfGoodsAndServicesSold": 0.03, "CostOfRevenue": 40.0})
        40.0
        >>> cost({"PolicyholderBenefitsAndClaimsIncurredNet": 5.0}) is None
        True
    """
    found = [facts[c] for c in TOTALS if c in facts]
    if GOODS in facts:
        found.append(facts[GOODS] + facts.get(SERVICES, 0.0))
    if not found:
        return None
    parts = sum(facts.get(c, 0.0) for c in BENEFIT_PARTS)
    return max(found) + max(facts.get(BENEFITS, 0.0), parts)


def overhead(facts: Facts) -> float:
    """The costs below gross profit that a filing names (:data:`OVERHEAD`).

    Args:
        facts: One filing's values for one fiscal year.

    Returns:
        Their sum. Depreciation can also be in the cost of sales, so the sum can be too large.
        It then hides a partial cost, and never makes a whole cost look partial.

    Examples:
        >>> overhead({"SellingGeneralAndAdministrativeExpense": 9.0, "MarketingExpense": 2.0})
        9.0
    """
    return sum(
        max(sum(_first(facts, term) or 0.0 for term in terms) for terms in group)
        for group in OVERHEAD
    )


def partial(facts: Facts, revenue: float, sales_cost: float) -> bool:
    """Whether a cost of sales is only a part of it.

    The costs that a filing leaves unexplained are its revenue less its operating income, its
    cost of sales and its overhead. A filing with no operating income gives its total costs, or
    else its income before tax, in its place. A cost of sales is partial when the unexplained
    costs are more than the cost itself. Then most of the direct cost has another tag, as
    FedEx's wages and fuel do.

    Args:
        facts: One filing's values for one fiscal year.
        revenue: Its revenue.
        sales_cost: Its cost of sales (:func:`cost`).

    Returns:
        True when it is partial. False when the filing gives none of the three, because then
        nothing shows that the cost is partial.
    """
    profit = facts.get(PROFIT)
    if profit is None and ALL_COSTS in facts:
        profit = revenue - facts[ALL_COSTS]
    if profit is None:
        profit = _first(facts, xbrl.FIELDS["pretax_income"][0])
    if profit is None:
        return False
    return revenue - profit - sales_cost - overhead(facts) > sales_cost


def gross_profit(facts: Facts) -> float | None:
    """One fiscal year's gross profit, from the facts of one filing.

    Args:
        facts: The filing's values for the year.

    Returns:
        The filed gross profit, or else revenue less the full cost. None when the filing gives
        no revenue or no cost, or when the cost is partial.

    Examples:
        >>> gross_profit({"GrossProfit": 7.0, "Revenues": 30.0, "CostOfRevenue": 13.0})
        7.0
        >>> gross_profit({"Revenues": 30.0, "CostOfRevenue": 13.0})
        17.0
    """
    if FILED in facts:
        return facts[FILED]
    revenue, sales_cost = _first(facts, xbrl.FIELDS["revenue"][0]), cost(facts)
    if revenue is None or sales_cost is None or partial(facts, revenue, sales_cost):
        return None
    return round(revenue - sales_cost, 6)


def filings(document: Mapping[str, Any], since: str) -> dict[tuple[str, str], Facts]:
    """Each fiscal year's facts, by the filing that gave them.

    Args:
        document: The company-facts file.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.

    Returns:
        The values by concept, for each ``(period end, filing date)``, sorted. A proxy's facts
        are left out, as for every other field.
    """
    found: dict[tuple[str, str], dict[str, float]] = {}
    for concept in _concepts():
        for start, end, filed, value in xbrl.flows_of(document, (concept,), since):
            if xbrl.lasts(start, end, xbrl.YEAR):
                found.setdefault((end, filed), {}).setdefault(concept, value)
    return dict(sorted(found.items()))


def years(document: Mapping[str, Any], field: str, since: str) -> list[tuple[str, str, float]]:
    """One of the two fields, each value with the date of the filing that gave it.

    A later filing can repeat an earlier year with fewer facts, such as only its revenue. It
    then says nothing about that year's gross profit, so the earlier answer stays.

    Args:
        document: The company-facts file.
        field: ``gross_profit`` or ``gross_profit_complete``.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.

    Returns:
        ``(period end, filing date, value)`` for each first value and each one that changes it,
        sorted.
    """
    values: list[tuple[str, str, float]] = []
    complete: list[tuple[str, str, float]] = []
    answered: set[str] = set()  # the years that a filing has given a cost or a gross profit for
    for (end, filed), facts in filings(document, since).items():
        value = gross_profit(facts)
        says = FILED in facts or cost(facts) is not None
        if value is not None:
            values.append((end, filed, value))
        if says or (end not in answered and _first(facts, xbrl.FIELDS["revenue"][0]) is not None):
            complete.append((end, filed, float(value is not None)))
        if says:
            answered.add(end)
    return xbrl.first_and_restated(values if field == xbrl.GROSS_PROFIT else complete)
