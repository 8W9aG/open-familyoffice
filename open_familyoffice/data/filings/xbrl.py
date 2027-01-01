"""Point-in-time fundamentals from SEC EDGAR's XBRL company facts (#473).

The SEC's company-facts file holds each value that a company has filed in XBRL. Each value
has its concept, its period, its unit and the date of its filing. :func:`facts` reads one
field of it, such as annual revenue. Each value keeps its filing date, so a value that a
later filing restates is a second vintage. The fetcher (``fetchers.sec_xbrl``) makes each
one public from the day after its filing, as for FRED (#295). A backtest then reads only
what was filed by then (``Store.as_of``).

XBRL filing began in about 2009, so a series has at most that much history. Only
US-dollar values are read. A proxy statement's values are not read (:data:`PROXY_FORMS`, #2695).
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any

# Each field has the us-gaap concepts that carry it, in order of preference. Its flag is True
# for a flow over a period, such as revenue, and False for a balance at one date.
FIELDS: dict[str, tuple[tuple[str, ...], bool]] = {
    "revenue": (
        ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"),
        True,
    ),  # fmt: skip
    "current_assets": (("AssetsCurrent",), False),
    "current_liabilities": (("LiabilitiesCurrent",), False),
    "long_term_debt": (("LongTermDebtNoncurrent", "LongTermDebt"), False),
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
    "capex": (
        ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"),
        True,
    ),  # fmt: skip
    # Cash and short-term investments is their sum: few filers tag the total (#589).
    "short_term_investments": (("ShortTermInvestments", "MarketableSecuritiesCurrent"), False),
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
    "short_term_debt": (("DebtCurrent", "ShortTermBorrowings"), False),
    "taxes_payable": (("TaxesPayableCurrent", "AccruedIncomeTaxesCurrent"), False),
    "liabilities": (("Liabilities",), False),
    "retained_earnings": (("RetainedEarningsAccumulatedDeficit",), False),
    "operating_income": (("OperatingIncomeLoss",), True),
    "pretax_income": (
        (
            "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
            "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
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
# The fields whose later concepts hold more than the first, or less (#2782). The cash-flow
# statement gives cash with restricted cash for older year-ends too. Such a total must not
# restate a period's cash. So these fields read a later concept by the rule of _stand_ins.
STAND_INS = ("cash",)
UNITS = ("USD", "USD/shares", "shares")  # the units read: dollars, per share, and shares
YEAR = (350, 380)  # the days of a period that counts as a fiscal year, for a flow
QUARTER = (80, 100)  # the days of a period that counts as a quarter (#565)
HALF = (170, 190)  # the days of a six-month year-to-date period
NINE = (260, 290)  # the days of a nine-month year-to-date period
# Each quarterly field, and the annual field whose concepts carry it (#565).
QUARTERLY = {"revenue_q": "revenue", "eps_diluted_q": "eps_diluted",
             "dividends_per_share_q": "dividends_per_share"}  # fmt: skip
# The quarterly fields that add across quarters, so a quarter may be a difference of two
# periods. Diluted EPS doesn't: its share count changes, so it has direct quarters only.
ADDITIVE = ("revenue_q", "dividends_per_share_q")
# The fields that a stock split changes (#2311). A split of r divides a per-share value by r
# and multiplies a share count by r. A filed value has only the splits before its filing.
PER_SHARE = ("eps_diluted", "dividends_per_share", "eps_diluted_q", "dividends_per_share_q")
SHARE_COUNTS = ("shares_outstanding", "shares_diluted")
# Leave out small counts by default (#2532). Some filers tag
# the count in thousands or millions, such as McDonald's 721.9 for 2024. Others give a
# placeholder of 0, 100 or 1,000. See share_floor for the verified exception.
MIN_SHARES = 1e6
# The ends of the form types of a proxy or information statement, such as DEF 14A, DEFA14A,
# PRE 14A and DEF 14C (#2695). Their pay-versus-performance table tags net income for five
# years, and Schwab's of 2026 tagged it in thousands. A proxy only copies the 10-K's values, so
# its facts are left out. Other forms stay: an 8-K can recast past years, and a spin-off's first
# values come from its Form 10.
PROXY_FORMS = ("14A", "14C")
# The gross profit after the full cost of sales, and whether a year has one (gross_profit.py).
GROSS_PROFIT, GROSS_PROFIT_COMPLETE = "gross_profit", "gross_profit_complete"
DERIVED = (GROSS_PROFIT, GROSS_PROFIT_COMPLETE)
NAMES = (*FIELDS, *QUARTERLY, *DERIVED)  # every field that a symbol may name
# The fields that a multi-class filer tags with StatementClassOfStockAxis (#4565, #2723).
CLASS_FIELDS = ("eps_diluted", "eps_diluted_q", "shares_diluted", "shares_outstanding")
COVER_COUNT = "shares_outstanding"  # the cover page's count, which a ticker's share_count reads
ALL_CLASSES = "ALL"  # the share_count that adds every class of common stock (#2723)
COMMON = "COMMON"  # the share_count of common stock only, for a cover that lists units too
CLASS_SEP = ":"  # separates the CIK from the share class, as in "1403161:A.eps_diluted"
# Each longer period with the shorter one, of the same start, that a quarter is the rest of.
STEPS = ((HALF, QUARTER), (NINE, HALF), (YEAR, NINE))
Flow = tuple[str, str, str, float]  # a fact's start, end, filing date and value
Values = dict[tuple[str, str], float]  # one concept's values, by period end and filing date


def symbol(
    cik: str, field: str, share_class: str | None = None, share_count: str | None = None
) -> str:
    """The ``sec-xbrl`` symbol for one CIK and field, with its share class when needed (#4565).

    Args:
        cik: The CIK, with or without a date window (``symbol_windows``).
        field: One of :data:`NAMES`.
        share_class: The ticker's traded share class, such as "A" or "B", or None.
        share_count: The classes that :data:`COVER_COUNT` counts: :data:`ALL_CLASSES`, one
            class's code, or None (#2723). It wins over ``share_class`` for that field only.

    Returns:
        ``<CIK>:<class>.<field>`` for a field in :data:`CLASS_FIELDS` when ``share_class`` is
        set, with the class before any window. The same for :data:`COVER_COUNT` when
        ``share_count`` is set. Else ``<CIK>.<field>``.
    """
    code = share_class if field in CLASS_FIELDS else None
    if share_count and field == COVER_COUNT:
        code = share_count
    if code:
        head, at, rest = cik.partition("@")
        cik = f"{head}{CLASS_SEP}{code}{at}{rest}"
    return f"{cik}.{field}"


def parse_symbol(name: str) -> tuple[int, str | None, str]:
    """Split a ``sec-xbrl`` symbol (without its window) into CIK, optional share class and field.

    Args:
        name: ``<CIK>.<field>`` or ``<CIK>:<class>.<field>``.

    Returns:
        ``(cik, share_class, field)`` where ``share_class`` is None when absent.

    Raises:
        ValueError: The symbol has no field in :data:`NAMES`, or an empty share class.
    """
    head, _, field = name.partition(".")
    if field not in NAMES:
        raise ValueError(f"{name!r} is not <CIK>.<field> with a field of {', '.join(NAMES)}")
    cik, sep, share_class = head.partition(CLASS_SEP)
    if sep and not share_class:
        raise ValueError(f"{name!r} has an empty share class")
    return int(cik), (share_class if sep else None), field


def _units(document: Mapping[str, Any], concept: str) -> Mapping[str, Any]:
    """A concept's facts by unit. A concept such as "dei:X" names its taxonomy; else us-gaap.

    Args:
        document: The company-facts file.
        concept: The concept's name.

    Returns:
        Its facts, keyed by unit, or none.
    """
    taxonomy, _, name = concept.rpartition(":")
    units: Mapping[str, Any] = (
        document.get("facts", {}).get(taxonomy or "us-gaap", {}).get(name, {}).get("units", {})
    )
    return units


def _proxy(fact: Mapping[str, Any]) -> bool:
    """Whether a fact comes from a proxy or information statement (:data:`PROXY_FORMS`).

    Args:
        fact: One fact of the company-facts file.

    Returns:
        True when its form ends in one of :data:`PROXY_FORMS`. A fact with no form is not.
    """
    return str(fact.get("form")).endswith(PROXY_FORMS)


def reported(end: str, filed: str) -> bool:
    """Whether a period had ended when its filing came (#4800).

    A filer can write a wrong year. A rule that reads the newest period would then keep that one.
    A pull that starts at the newest bar would miss every later filing.

    Args:
        end: The period's end, as the filing writes it.
        filed: The filing date, YYYY-MM-DD.

    Returns:
        False for a day after ``filed``, or for a text that isn't a date.
    """
    try:
        day = date.fromisoformat(end[:10]).isoformat()
    except ValueError:
        return False
    return day == end[:10] and day <= filed  # Python also reads a date with no hyphens


def _counts(fact: Mapping[str, Any], since: str) -> bool:
    """Whether a fact is one to read, whatever its period.

    Args:
        fact: One fact of the company-facts file.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.

    Returns:
        True for a fact that was filed from ``since`` on, whose period had ended by then
        (:func:`reported`). A proxy statement's fact is never one to read.
    """
    filed: str = fact["filed"]
    return not _proxy(fact) and filed >= since and reported(fact["end"], filed)


def flows_of(document: Mapping[str, Any], concepts: Iterable[str], since: str) -> list[Flow]:
    """Every flow of some concepts, whatever its period. The first concept wins a tie.

    Args:
        document: The company-facts file.
        concepts: The concepts, in order of preference.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.

    Returns:
        ``(start, end, filed, value)`` for each period and filing.
    """
    found: dict[tuple[str, str, str], float] = {}
    for concept in concepts:
        units = _units(document, concept)
        for unit in UNITS:
            for fact in units.get(unit, []):
                if "start" in fact and _counts(fact, since):
                    key = (fact["start"], fact["end"], fact["filed"])
                    found.setdefault(key, float(fact["val"]))
    return [(start, end, filed, v) for (start, end, filed), v in found.items()]


def lasts(start: str, end: str, bounds: tuple[int, int]) -> bool:
    """Whether a period's length in days is within ``bounds``.

    Args:
        start: The first day, YYYY-MM-DD.
        end: The last day.
        bounds: The least and the most days.

    Returns:
        True when it is.
    """
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days
    return bounds[0] <= days <= bounds[1]


def first_and_restated(rows: list[tuple[str, str, float]]) -> list[tuple[str, str, float]]:
    """Each period's first value and each value that changes it, by period end, then filing.

    Args:
        rows: ``(period end, filing date, value)``.

    Returns:
        The rows, sorted, without a later filing that repeats a value unchanged.
    """
    kept: list[tuple[str, str, float]] = []
    for end, filed, value in sorted(rows):
        if not kept or kept[-1][0] != end or kept[-1][2] != value:
            kept.append((end, filed, value))
    return kept


def _values(
    document: Mapping[str, Any], concept: str, flow: bool, since: str, least: float
) -> Values:
    """One concept's annual flows, or its balances, by period end and filing date.

    Args:
        document: The company-facts file.
        concept: The concept's name.
        flow: Whether to read flows of a year (:data:`YEAR`), or else balances.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.
        least: The least value to read.

    Returns:
        ``{(period end, filing date): value}``. The first fact of a period and filing wins.
    """
    found: Values = {}
    units = _units(document, concept)
    for unit in UNITS:
        for fact in units.get(unit, []):
            if flow != ("start" in fact) or not _counts(fact, since):
                continue  # a flow needs a period, a balance a single date
            if flow and not lasts(fact["start"], fact["end"], YEAR):
                continue
            value = float(fact["val"])
            if value >= least:
                found.setdefault((fact["end"], fact["filed"]), value)
    return found


def _stand_ins(read: Iterable[Values]) -> Values:
    """The values of a field whose later concepts only stand in for the better ones (#2782).

    A later concept's value counts when both of these hold:

    - Its period ends after each period that a better concept gives in the same filing.
    - No better concept gave that period in the same filing or an earlier one.

    So a wider total never restates a period's own value. A better concept that comes later
    does restate a stand-in.

    Args:
        read: Each concept's values, by period end and filing date, in order of preference.

    Returns:
        The values that count, by period end and filing date.
    """
    found: Values = {}
    for values in read:
        newest: dict[str, str] = {}  # each filing's newest period end, of a better concept
        first: dict[str, str] = {}  # each period end's first filing, of a better concept
        for end, filed in found:
            newest[filed] = max(end, newest.get(filed, end))
            first[end] = min(filed, first.get(end, filed))
        found |= {
            (end, filed): value
            for (end, filed), value in values.items()
            # A period that a better concept gives in the same filing fails both tests. So an equal
            # end in one, or an equal filing in the other, changes nothing.
            if end > newest.get(filed, "")  # pragma: no mutate, equivalent
            and (end not in first or filed < first[end])  # pragma: no mutate, equivalent
        }
    return found


def share_floor(issuer: str | None, field: str) -> float:
    """Return the minimum count for a CIK with optional class and a share field.

    Berkshire reports hundreds of thousands of Class A shares on its covers (#5154).
    A count in thousands would still fall well below 100,000.

    Args:
        issuer: CIK with optional class, or None for the default floor.
        field: The share field.

    Returns:
        The smallest count to keep.
    """
    if issuer == "1067983:A" and field == COVER_COUNT:
        return 100_000
    return MIN_SHARES


def facts(
    document: Mapping[str, Any], field: str, since: str = "", *, issuer: str | None = None
) -> list[tuple[str, str, float]]:
    """One field's values from a company-facts file, each with the date it was filed.

    A flow is kept only for a period of a year (:data:`YEAR`), so quarterly and
    year-to-date values don't mix in. A balance is a value at one date. Where two of a
    field's concepts give a value for the same period end and filing, the first concept in
    :data:`FIELDS` wins. A field of :data:`STAND_INS` has a stricter rule. A later filing
    that repeats a period's value unchanged, as each 10-K repeats last year's, is left out.
    So each value after a period's first is a restatement. A share count below
    its :func:`share_floor` is left out (#2532), and so is a proxy statement's fact
    (:data:`PROXY_FORMS`, #2695). So is a fact that isn't :func:`reported` (#4805).

    Args:
        document: The parsed JSON of ``data.sec.gov/api/xbrl/companyfacts/CIK##########.json``.
        field: A key of :data:`FIELDS`.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.
        issuer: CIK with optional class, for the share floor.

    Returns:
        ``(period end, filing date, value)`` for each first value and each restatement,
        both dates YYYY-MM-DD, sorted by period end and then filing date.

    Raises:
        ValueError: The field isn't one of :data:`FIELDS`.
    """
    if field not in FIELDS:
        raise ValueError(f"unknown field {field!r}: one of {', '.join(FIELDS)}")
    concepts, flow = FIELDS[field]
    least = share_floor(issuer, field) if field in SHARE_COUNTS else -math.inf
    read = [_values(document, concept, flow, since, least) for concept in concepts]
    if field in STAND_INS:
        found = _stand_ins(read)
    else:
        found = {key: value for values in reversed(read) for key, value in values.items()}
    return first_and_restated([(end, filed, value) for (end, filed), value in found.items()])


def series(
    document: Mapping[str, Any], field: str, since: str = "", *, issuer: str | None = None
) -> list[tuple[str, str, float]]:
    """A field's values, by the reader of its kind.

    :func:`facts` reads an annual field or a balance, and :func:`quarters` a quarterly field.
    :func:`gross_profit.years` reads the fields of :data:`DERIVED` (#1886).

    ``since`` leaves out what another company filed under the same CIK (#4329). Without it, the
    fourth quarter of Merck's 2009 is its year less nine months of Schering-Plough's.

    Args:
        document: The company-facts file.
        field: One of :data:`NAMES`.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.
        issuer: CIK with optional class, for the share floor.

    Returns:
        ``(period end, filing date, value)``, sorted.
    """
    if field in DERIVED:
        from open_familyoffice.data.filings import gross_profit  # it imports this module

        return gross_profit.years(document, field, since)
    if field in QUARTERLY:
        return quarters(document, field, since)
    return facts(document, field, since, issuer=issuer)


def quarters(
    document: Mapping[str, Any], field: str, since: str = ""
) -> list[tuple[str, str, float]]:
    """A quarterly field's values, each known at the filing that gives it (#565).

    A quarter is a flow of 80 to 100 days. Where a 10-Q has none, an additive field's
    quarter is its year-to-date value less the one before it. Both have the same start.
    So the second quarter is six months less the first, and the third nine months less
    six. The fourth quarter is the 10-K's year less the nine months. Each difference is
    known at its longer period's filing, and uses the shorter period's value as filed by
    then. With no such value, the quarter is left out, not guessed. Diluted EPS doesn't
    add, so it has direct quarters only.

    Args:
        document: The company-facts file.
        field: A key of :data:`QUARTERLY`.
        since: The first filing date to read, YYYY-MM-DD, or "" for every filing.

    Returns:
        ``(quarter end, filing date, value)`` for each first value and each restatement.
    """
    flows = flows_of(document, FIELDS[QUARTERLY[field]][0], since)
    rows = [(e, f, v) for s, e, f, v in flows if lasts(s, e, QUARTER)]
    direct = {e for e, _, _ in rows}
    if field in ADDITIVE:
        for longer, shorter in STEPS:
            for start, end, filed, value in flows:
                if end in direct or not lasts(start, end, longer):
                    continue
                # The shorter period of the same start, as filed by then: the latest such.
                # A shorter period can't end on the same day, so "e < end" is "e <= end" here.
                known = sorted((e, f, v) for s, e, f, v in flows if s == start  # pragma: no mutate
                               and e < end and f <= filed  # pragma: no mutate
                               and lasts(s, e, shorter))  # fmt: skip
                if known:
                    rows.append((end, filed, round(value - known[-1][2], 6)))
    return first_and_restated(rows)
